
from datetime import date
from typing import Optional

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.workflow import (
    Workflow,
    WorkflowRunModel,
    TaskRunModel,
)
from app.services.backfill_service import (
    execute_backfill,
    DuplicateBackfillError,
)


router = APIRouter(
    prefix="/workflows",
    tags=["Historical Backfill"],
)


class BackfillRequest(BaseModel):
    start_date: date
    end_date: date
    allow_rerun: bool = False


@router.post("/{workflow_id}/backfill")
def start_backfill(
    workflow_id: int,
    request: BackfillRequest,
    db: Session = Depends(get_db),
):
    """
    Execute a workflow for a selected historical date range.
    """

    workflow = (
        db.query(Workflow)
        .filter(Workflow.id == workflow_id)
        .first()
    )

    if workflow is None:
        raise HTTPException(
            status_code=404,
            detail="Workflow not found",
        )

    try:
        result = execute_backfill(
            workflow_id=workflow_id,
            start_date=request.start_date,
            end_date=request.end_date,
            db=db,
            allow_rerun=request.allow_rerun,
        )

        return {
            "message": "Historical backfill execution completed",
            **result,
        }

    except DuplicateBackfillError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error),
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Backfill failed: {str(error)}",
        )


@router.get("/{workflow_id}/backfill/history")
def get_backfill_history(
    workflow_id: int,
    start_date: Optional[date] = Query(default=None),
    end_date: Optional[date] = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    """
    Retrieve historical backfill executions.

    Optional filters:
    - start_date
    - end_date
    - limit
    """

    workflow = (
        db.query(Workflow)
        .filter(Workflow.id == workflow_id)
        .first()
    )

    if workflow is None:
        raise HTTPException(
            status_code=404,
            detail="Workflow not found",
        )

    if (
        start_date is not None
        and end_date is not None
        and start_date > end_date
    ):
        raise HTTPException(
            status_code=400,
            detail="Start date cannot be after end date",
        )

    query = (
        db.query(WorkflowRunModel)
        .filter(
            WorkflowRunModel.workflow_id == workflow_id,
            WorkflowRunModel.execution_date.isnot(None),
        )
    )

    if start_date is not None:
        query = query.filter(
            WorkflowRunModel.execution_date >= start_date
        )

    if end_date is not None:
        query = query.filter(
            WorkflowRunModel.execution_date <= end_date
        )

    total_backfill_runs = query.count()

    workflow_runs = (
        query
        .order_by(
            WorkflowRunModel.execution_date.desc(),
            WorkflowRunModel.started_at.desc(),
        )
        .limit(limit)
        .all()
    )

    history = []

    for run in workflow_runs:

        task_runs = (
            db.query(TaskRunModel)
            .filter(
                TaskRunModel.workflow_run_id == run.id
            )
            .order_by(TaskRunModel.id.asc())
            .all()
        )

        tasks = []

        for task in task_runs:
            tasks.append({
                "task_id": task.task_id,
                "status": task.status,
                "attempts": task.attempts,
                "started_at": (
                    task.started_at.isoformat()
                    if task.started_at else None
                ),
                "finished_at": (
                    task.finished_at.isoformat()
                    if task.finished_at else None
                ),
                "error_message": task.error_message,
            })

        history.append({
            "run_id": run.run_id,
            "workflow_id": run.workflow_id,
            "execution_date": (
                run.execution_date.isoformat()
                if run.execution_date else None
            ),
            "status": run.status,
            "started_at": (
                run.started_at.isoformat()
                if run.started_at else None
            ),
            "finished_at": (
                run.finished_at.isoformat()
                if run.finished_at else None
            ),
            "error_message": run.error_message,
            "tasks": tasks,
        })

    return {
        "workflow_id": workflow_id,
        "total_backfill_runs": total_backfill_runs,
        "returned_runs": len(history),
        "filters": {
            "start_date": (
                start_date.isoformat()
                if start_date else None
            ),
            "end_date": (
                end_date.isoformat()
                if end_date else None
            ),
        },
        "history": history,
    }
