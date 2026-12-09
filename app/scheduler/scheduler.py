
from apscheduler.schedulers.background import BackgroundScheduler

from app.database import SessionLocal
from app.models.workflow import ScheduledWorkflow, Workflow
from app.services.dag_loader import load_dag_from_database
from app.services.task_registry import TASK_REGISTRY
from app.engine.executor import execute_workflow


scheduler = BackgroundScheduler(timezone="Asia/Kolkata")


def execute_scheduled_workflow(workflow_id: int):
    """Execute a scheduled workflow and record its trigger type."""

    db = SessionLocal()

    try:
        print(f"Starting scheduled workflow: {workflow_id}")

        dag = load_dag_from_database(
            workflow_id=workflow_id,
            db=db,
            task_functions=TASK_REGISTRY,
        )

        execute_workflow(
            dag,
            trigger_type="SCHEDULED",
        )

        print(f"Scheduled workflow {workflow_id} completed!")

    except Exception as error:
        print(
            f"Scheduled workflow {workflow_id} failed: {error}"
        )

    finally:
        db.close()


def _add_scheduler_job(workflow_id: int, hour: int, minute: int):
    """Add a daily job to APScheduler."""

    job_id = f"workflow_{workflow_id}"

    if scheduler.get_job(job_id):
        scheduler.remove_job(job_id)

    scheduler.add_job(
        execute_scheduled_workflow,
        trigger="cron",
        hour=hour,
        minute=minute,
        args=[workflow_id],
        id=job_id,
        replace_existing=True,
    )

    return job_id


def schedule_workflow(
    workflow_id: int,
    hour: int,
    minute: int,
):
    """Save a workflow schedule in PostgreSQL and APScheduler."""

    db = SessionLocal()

    try:
        workflow = (
            db.query(Workflow)
            .filter(Workflow.id == workflow_id)
            .first()
        )

        if workflow is None:
            raise ValueError(
                f"Workflow {workflow_id} does not exist"
            )

        schedule = (
            db.query(ScheduledWorkflow)
            .filter(
                ScheduledWorkflow.workflow_id == workflow_id
            )
            .first()
        )

        if schedule is None:
            schedule = ScheduledWorkflow(
                workflow_id=workflow_id,
                hour=hour,
                minute=minute,
                is_active=True,
            )

            db.add(schedule)

        else:
            schedule.hour = hour
            schedule.minute = minute
            schedule.is_active = True

        db.commit()

        job_id = _add_scheduler_job(
            workflow_id=workflow_id,
            hour=hour,
            minute=minute,
        )

        print(
            f"Workflow {workflow_id} schedule saved successfully!"
        )

        return job_id

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def remove_workflow_schedule(workflow_id: int):
    """Remove a scheduler job and deactivate its database record."""

    db = SessionLocal()

    try:
        job_id = f"workflow_{workflow_id}"

        if scheduler.get_job(job_id):
            scheduler.remove_job(job_id)

        schedule = (
            db.query(ScheduledWorkflow)
            .filter(
                ScheduledWorkflow.workflow_id == workflow_id
            )
            .first()
        )

        if schedule is not None:
            schedule.is_active = False
            db.commit()

        return job_id

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def restore_schedules():
    """Restore active schedules from PostgreSQL after startup."""

    db = SessionLocal()

    try:
        schedules = (
            db.query(ScheduledWorkflow)
            .filter(ScheduledWorkflow.is_active == True)
            .all()
        )

        restored_count = 0

        for schedule in schedules:
            try:
                _add_scheduler_job(
                    workflow_id=schedule.workflow_id,
                    hour=schedule.hour,
                    minute=schedule.minute,
                )

                restored_count += 1

                print(
                    f"Restored schedule for workflow "
                    f"{schedule.workflow_id} at "
                    f"{schedule.hour:02d}:{schedule.minute:02d}"
                )

            except Exception as error:
                print(
                    f"Could not restore schedule for workflow "
                    f"{schedule.workflow_id}: {error}"
                )

        print(
            f"Schedule restoration completed. "
            f"Restored {restored_count} schedule(s)."
        )

    finally:
        db.close()


def start_scheduler():
    """Start APScheduler and restore saved schedules."""

    if not scheduler.running:
        scheduler.start()

        print("PyFlow Scheduler started successfully!")

        restore_schedules()


def stop_scheduler():
    """Stop APScheduler."""

    if scheduler.running:
        scheduler.shutdown(wait=False)

        print("PyFlow Scheduler stopped successfully!")
