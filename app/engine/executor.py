
import time
import inspect

from datetime import datetime, timezone
from uuid import uuid4
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Lock

from app.database import SessionLocal
from app.models.workflow import (
    Workflow,
    TaskModel,
    WorkflowRunModel,
    TaskRunModel,
    ExecutionLogModel,
)
from app.engine.control import WorkflowCancelled


def save_execution_log(
    db,
    workflow_run_id,
    message,
    level="INFO",
    task_run_id=None,
):
    """Save an execution log permanently in PostgreSQL."""

    log_entry = ExecutionLogModel(
        workflow_run_id=workflow_run_id,
        task_run_id=task_run_id,
        level=level,
        message=str(message),
        created_at=datetime.now(timezone.utc),
    )

    db.add(log_entry)
    db.commit()


def call_task_function(task_function, execution_date=None):
    """
    Pass execution_date only when the task function supports it.
    This keeps older no-argument task functions compatible.
    """

    try:
        signature = inspect.signature(task_function)

        supports_date = (
            "execution_date" in signature.parameters
            or any(
                parameter.kind == inspect.Parameter.VAR_KEYWORD
                for parameter in signature.parameters.values()
            )
        )

    except (TypeError, ValueError):
        supports_date = False

    if supports_date:
        return task_function(execution_date=execution_date)

    return task_function()


def execute_single_task(
    task,
    task_run_id,
    run_history=None,
    log_lock=None,
    execution_date=None,
):
    """Execute one task with retries and persistent logging."""

    db = SessionLocal()
    task_run = None

    def add_log(message, level="INFO"):
        if task_run is not None:
            try:
                save_execution_log(
                    db=db,
                    workflow_run_id=task_run.workflow_run_id,
                    task_run_id=task_run.id,
                    message=message,
                    level=level,
                )
            except Exception as log_error:
                db.rollback()
                print(f"Could not save execution log: {log_error}")

        if run_history is not None:
            if log_lock is not None:
                with log_lock:
                    run_history.add_log(message)
            else:
                run_history.add_log(message)

    try:
        task_run = (
            db.query(TaskRunModel)
            .filter(TaskRunModel.id == task_run_id)
            .first()
        )

        if task_run is None:
            raise ValueError(f"Task run {task_run_id} not found")

        task.status = "RUNNING"
        task_run.status = "RUNNING"
        task_run.started_at = datetime.now(timezone.utc)
        task_run.attempts = 1
        db.commit()

        add_log(f"Task started: {task.name}")

        if task.func is None:
            raise ValueError(
                f"Task {task.task_id} has no function assigned"
            )

        attempt = 1

        while True:
            try:
                print(
                    f"Executing: {task.name} "
                    f"(Attempt {attempt})"
                )

                result = call_task_function(
                    task.func,
                    execution_date=execution_date,
                )

                task.status = "SUCCESS"
                task_run.status = "SUCCESS"
                task_run.attempts = attempt
                task_run.finished_at = datetime.now(timezone.utc)
                task_run.error_message = None

                db.commit()

                add_log(
                    f"Task completed: {task.name} "
                    f"after {attempt} attempt(s)"
                )

                print(f"Completed: {task.name}")

                return task.task_id, result

            except Exception as error:
                if attempt > task.max_retries:
                    raise error

                wait_time = task.retry_delay * (2 ** (attempt - 1))
                attempt += 1

                task_run.attempts = attempt
                db.commit()

                add_log(
                    f"Retrying {task.name}, attempt {attempt}",
                    level="WARNING",
                )

                print(
                    f"Task failed. Retrying in "
                    f"{wait_time} seconds..."
                )

                time.sleep(wait_time)

    except Exception as error:
        task.status = "FAILED"

        try:
            if task_run is not None:
                task_run.status = "FAILED"
                task_run.error_message = str(error)
                task_run.finished_at = datetime.now(timezone.utc)
                db.commit()

        except Exception:
            db.rollback()

        add_log(
            f"Task failed: {task.name}: {error}",
            level="ERROR",
        )

        raise

    finally:
        db.close()


def execute_workflow(
    dag,
    run_history=None,
    max_workers=None,
    control=None,
    execution_date=None,
    run_id=None,
    trigger_type="MANUAL",
):
    """
    Execute independent tasks in parallel while respecting
    dependencies and workflow pause/resume/cancel controls.

    execution_date: Optional historical date for backfill.
    run_id: Optional unique ID supplied by the backfill service.
    trigger_type: MANUAL, SCHEDULED, or BACKFILL.
    """

    execution_levels = dag.get_execution_levels()
    results = {}

    if max_workers is not None and max_workers < 1:
        raise ValueError("max_workers must be at least 1")

    if trigger_type not in ("MANUAL", "SCHEDULED", "BACKFILL"):
        raise ValueError(
            "trigger_type must be MANUAL, SCHEDULED, or BACKFILL"
        )

    if run_history is not None:
        run = run_history.create_run()
    else:
        run = None

    log_lock = Lock()

    db = SessionLocal()
    workflow_run = None

    def log_event(message, level="INFO"):
        """Save workflow-level logs and preserve in-memory history."""

        if workflow_run is not None:
            try:
                save_execution_log(
                    db=db,
                    workflow_run_id=workflow_run.id,
                    message=message,
                    level=level,
                )
            except Exception as log_error:
                db.rollback()
                print(f"Could not save execution log: {log_error}")

        if run is not None:
            run.add_log(message)

    try:
        # IMPORTANT: Use the actual database workflow ID.
        # This prevents selecting another workflow with the same name.

        workflow_id = getattr(dag, "workflow_id", None)

        if workflow_id is not None:
            workflow = (
                db.query(Workflow)
                .filter(Workflow.id == workflow_id)
                .first()
            )

            if workflow is None:
                raise ValueError(
                    f"Workflow {workflow_id} not found"
                )

        else:
            # Compatibility fallback for DAGs created outside
            # the database loader.

            workflow_name = getattr(
                dag,
                "name",
                "PyFlow Workflow",
            )

            workflow = (
                db.query(Workflow)
                .filter(Workflow.name == workflow_name)
                .first()
            )

            if workflow is None:
                workflow = Workflow(
                    name=workflow_name,
                    description="Workflow managed by PyFlow Orchestrator",
                )

                db.add(workflow)
                db.commit()
                db.refresh(workflow)

        # Create workflow execution history.

        workflow_run = WorkflowRunModel(
            run_id=run_id or str(uuid4()),
            workflow_id=workflow.id,
            execution_date=execution_date,
            trigger_type=trigger_type,
            status="RUNNING",
            started_at=datetime.now(timezone.utc),
        )

        db.add(workflow_run)
        db.commit()
        db.refresh(workflow_run)

        log_event(
            f"Workflow execution started. Trigger: {trigger_type}"
        )
        log_event("Workflow execution saved to PostgreSQL")

        task_run_ids = {}

        # Create task-run records before starting worker threads.

        for level in execution_levels:
            for task_id in level:
                task = dag.tasks[task_id]

                task_record = (
                    db.query(TaskModel)
                    .filter(
                        TaskModel.workflow_id == workflow.id,
                        TaskModel.task_id == task_id,
                    )
                    .first()
                )

                if task_record is None:
                    task_record = TaskModel(
                        task_id=task_id,
                        name=task.name,
                        workflow_id=workflow.id,
                    )

                    db.add(task_record)
                    db.commit()

                task_run = TaskRunModel(
                    task_id=task_id,
                    workflow_run_id=workflow_run.id,
                    status="PENDING",
                    attempts=1,
                    started_at=None,
                )

                db.add(task_run)
                db.commit()
                db.refresh(task_run)

                task_run_ids[task_id] = task_run.id

        # Execute one dependency level at a time.

        for level_number, level in enumerate(
            execution_levels,
            start=1,
        ):
            if control is not None:
                control.checkpoint()

            print(
                f"Starting execution level {level_number}: {level}"
            )

            log_event(
                f"Starting execution level {level_number}"
            )

            worker_count = max_workers or len(level)

            level_results = {}
            level_errors = {}

            with ThreadPoolExecutor(
                max_workers=worker_count
            ) as executor:

                futures = {}

                for task_id in level:
                    task = dag.tasks[task_id]

                    future = executor.submit(
                        execute_single_task,
                        task,
                        task_run_ids[task_id],
                        run,
                        log_lock,
                        execution_date,
                    )

                    futures[future] = task_id

                for future in as_completed(futures):
                    task_id = futures[future]

                    try:
                        completed_task_id, result = future.result()
                        level_results[completed_task_id] = result

                    except Exception as error:
                        level_errors[task_id] = error

            results.update(level_results)

            if level_errors:
                failed_task_id = next(
                    task_id
                    for task_id in level
                    if task_id in level_errors
                )

                error = level_errors[failed_task_id]

                print(
                    f"Workflow stopped because task "
                    f"{failed_task_id} failed: {error}"
                )

                raise error

            print(
                f"Execution level {level_number} completed!"
            )

            log_event(
                f"Execution level {level_number} completed"
            )

            if control is not None:
                control.checkpoint()

        workflow_run.status = "SUCCESS"
        workflow_run.finished_at = datetime.now(timezone.utc)

        db.commit()

        log_event("Workflow execution completed")

        if run:
            run.task_results = results.copy()
            run.complete()

        print("Workflow execution saved successfully!")

        return results

    except WorkflowCancelled as error:
        if workflow_run is not None:
            now = datetime.now(timezone.utc)

            workflow_run.status = "CANCELLED"
            workflow_run.error_message = str(error)
            workflow_run.finished_at = now

            db.query(TaskRunModel).filter(
                TaskRunModel.workflow_run_id == workflow_run.id,
                TaskRunModel.status == "PENDING",
            ).update(
                {
                    "status": "CANCELLED",
                    "finished_at": now,
                },
                synchronize_session=False,
            )

            db.commit()

            log_event(
                f"Workflow execution cancelled: {error}",
                level="WARNING",
            )

        for task in dag.tasks.values():
            if task.status == "PENDING":
                task.status = "CANCELLED"

        if run:
            run.status = "CANCELLED"
            run.finished_at = datetime.now(timezone.utc)

        print("Workflow was cancelled.")

        raise

    except Exception as error:
        if workflow_run is not None:
            try:
                workflow_run.status = "FAILED"
                workflow_run.error_message = str(error)
                workflow_run.finished_at = datetime.now(timezone.utc)

                db.commit()

                log_event(
                    f"Workflow execution failed: {error}",
                    level="ERROR",
                )

            except Exception as db_error:
                db.rollback()
                print(
                    f"Could not save workflow failure log: {db_error}"
                )

        if run:
            run.status = "FAILED"
            run.finished_at = datetime.now(timezone.utc)

        raise

    finally:
        db.close()
