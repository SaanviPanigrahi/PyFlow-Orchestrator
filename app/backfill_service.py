
from datetime import date, timedelta
from uuid import uuid4

from app.engine.executor import execute_workflow
from app.services.dag_loader import load_dag_from_database
from app.services.task_registry import TASK_REGISTRY
from app.models.workflow import WorkflowRunModel


class DuplicateBackfillError(Exception):
    """Raised when a historical date has already been processed."""
    pass


def generate_backfill_dates(start_date: date, end_date: date):
    """
    Generate every date between start_date and end_date,
    including both dates.
    """

    if start_date > end_date:
        raise ValueError(
            "Start date cannot be after end date"
        )

    dates = []
    current_date = start_date

    while current_date <= end_date:
        dates.append(current_date)
        current_date += timedelta(days=1)

    return dates


def execute_backfill(
    workflow_id: int,
    start_date: date,
    end_date: date,
    db,
    allow_rerun: bool = False,
):
    """
    Execute a workflow for every selected historical date.

    Duplicate dates are rejected unless allow_rerun=True.
    """

    backfill_dates = generate_backfill_dates(
        start_date,
        end_date,
    )

    # Check whether any selected dates have already been processed.
    if not allow_rerun:

        existing_runs = (
            db.query(WorkflowRunModel)
            .filter(
                WorkflowRunModel.workflow_id == workflow_id,
                WorkflowRunModel.execution_date.in_(backfill_dates),
            )
            .all()
        )

        existing_dates = sorted({
            run.execution_date
            for run in existing_runs
            if run.execution_date is not None
        })

        if existing_dates:
            duplicate_dates = [
                item.isoformat()
                for item in existing_dates
            ]

            raise DuplicateBackfillError(
                "Backfill already exists for these dates: "
                + ", ".join(duplicate_dates)
                + ". Set allow_rerun=true to execute them again."
            )

    results = []

    for execution_date in backfill_dates:
        print(
            f"Starting backfill for {execution_date}"
        )

        backfill_run_id = str(uuid4())

        try:
            dag = load_dag_from_database(
                workflow_id=workflow_id,
                db=db,
                task_functions=TASK_REGISTRY,
            )

            task_results = execute_workflow(
                dag,
                execution_date=execution_date,
                run_id=backfill_run_id,
            )

            results.append({
                "run_id": backfill_run_id,
                "date": execution_date.isoformat(),
                "status": "SUCCESS",
                "results": task_results,
            })

        except Exception as error:
            results.append({
                "run_id": backfill_run_id,
                "date": execution_date.isoformat(),
                "status": "FAILED",
                "error": str(error),
            })

    return {
        "workflow_id": workflow_id,
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "total_dates": len(backfill_dates),
        "successful_runs": sum(
            item["status"] == "SUCCESS"
            for item in results
        ),
        "failed_runs": sum(
            item["status"] == "FAILED"
            for item in results
        ),
        "allow_rerun": allow_rerun,
        "results": results,
    }
