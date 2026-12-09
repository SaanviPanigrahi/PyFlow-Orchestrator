
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.workflow import (
    Workflow,
    WorkflowRunModel,
    TaskRunModel,
)

router = APIRouter(
    prefix="/workflows",
    tags=["Monitoring"],
)


@router.get("/{workflow_id}/monitoring/")
def get_workflow_monitoring(
    workflow_id: int,
    db: Session = Depends(get_db),
):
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

    runs = (
        db.query(WorkflowRunModel)
        .filter(WorkflowRunModel.workflow_id == workflow_id)
        .all()
    )

    total_runs = len(runs)
    successful_runs = sum(run.status == "SUCCESS" for run in runs)
    failed_runs = sum(run.status == "FAILED" for run in runs)
    running_runs = sum(run.status == "RUNNING" for run in runs)
    pending_runs = sum(run.status == "PENDING" for run in runs)
    cancelled_runs = sum(run.status == "CANCELLED" for run in runs)

    success_rate = (
        round((successful_runs / total_runs) * 100, 2)
        if total_runs > 0 else 0
    )

    recent_runs = (
        db.query(WorkflowRunModel)
        .filter(WorkflowRunModel.workflow_id == workflow_id)
        .order_by(WorkflowRunModel.started_at.desc())
        .limit(10)
        .all()
    )

    recent_run_details = [
        {
            "run_id": run.run_id,
            "execution_date": (
                run.execution_date.isoformat()
                if run.execution_date else None
            ),
            "status": run.status,
            "started_at": run.started_at,
            "finished_at": run.finished_at,
            "error_message": run.error_message,
        }
        for run in recent_runs
    ]

    return {
        "workflow_id": workflow.id,
        "workflow_name": workflow.name,
        "total_runs": total_runs,
        "successful_runs": successful_runs,
        "failed_runs": failed_runs,
        "running_runs": running_runs,
        "pending_runs": pending_runs,
        "cancelled_runs": cancelled_runs,
        "success_rate": success_rate,
        "recent_runs": recent_run_details,
    }


@router.get("/{workflow_id}/monitoring/tasks/")
def get_task_monitoring(
    workflow_id: int,
    db: Session = Depends(get_db),
):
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

    task_runs = (
        db.query(TaskRunModel)
        .join(
            WorkflowRunModel,
            TaskRunModel.workflow_run_id == WorkflowRunModel.id,
        )
        .filter(WorkflowRunModel.workflow_id == workflow_id)
        .order_by(TaskRunModel.started_at.desc())
        .all()
    )

    total_tasks = len(task_runs)

    recent_tasks = [
        {
            "task_run_id": task.id,
            "task_id": task.task_id,
            "workflow_run_id": task.workflow_run_id,
            "status": task.status,
            "attempts": task.attempts,
            "started_at": task.started_at,
            "finished_at": task.finished_at,
            "duration_seconds": (
                round(
                    (task.finished_at - task.started_at).total_seconds(),
                    3,
                )
                if task.started_at and task.finished_at
                else None
            ),
            "error_message": task.error_message,
        }
        for task in task_runs[:20]
    ]

    return {
        "workflow_id": workflow.id,
        "workflow_name": workflow.name,
        "total_task_runs": total_tasks,
        "successful_tasks": sum(
            task.status == "SUCCESS" for task in task_runs
        ),
        "failed_tasks": sum(
            task.status == "FAILED" for task in task_runs
        ),
        "running_tasks": sum(
            task.status == "RUNNING" for task in task_runs
        ),
        "pending_tasks": sum(
            task.status == "PENDING" for task in task_runs
        ),
        "cancelled_tasks": sum(
            task.status == "CANCELLED" for task in task_runs
        ),
        "recent_tasks": recent_tasks,
    }
