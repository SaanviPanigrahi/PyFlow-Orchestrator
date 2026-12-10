
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.workflow import (
    Workflow,
    WorkflowRunModel,
    TaskRunModel,
    ExecutionLogModel,
)


router = APIRouter(
    prefix="/workflows",
    tags=["Execution History"],
)

# --------------------------------------------------
# GET EXECUTION HISTORY FOR ALL WORKFLOWS
# --------------------------------------------------

@router.get("/runs/")
def get_all_workflow_runs(
    db: Session = Depends(get_db),
):
    runs = (
        db.query(
            WorkflowRunModel,
            Workflow.name.label("workflow_name"),
        )
        .join(
            Workflow,
            Workflow.id == WorkflowRunModel.workflow_id,
        )
        .order_by(WorkflowRunModel.id.desc())
        .all()
    )

    return [
        {
            "id": run.id,
            "run_id": run.run_id,
            "workflow_id": run.workflow_id,
            "workflow_name": workflow_name,
            "execution_date": run.execution_date,
            "trigger_type": run.trigger_type,
            "status": run.status,
            "started_at": run.started_at,
            "finished_at": run.finished_at,
            "error_message": run.error_message,
        }
        for run, workflow_name in runs
    ]
# --------------------------------------------------
# GET WORKFLOW EXECUTION HISTORY
# --------------------------------------------------

@router.get("/{workflow_id}/runs/")
def get_workflow_runs(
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
        .order_by(WorkflowRunModel.id.desc())
        .all()
    )

    return [
        {
            "id": run.id,
            "run_id": run.run_id,
            "workflow_id": run.workflow_id,
            "execution_date": run.execution_date,
            "trigger_type": run.trigger_type,
            "status": run.status,
            "started_at": run.started_at,
            "finished_at": run.finished_at,
            "error_message": run.error_message,
        }
        for run in runs
    ]


# --------------------------------------------------
# GET TASKS FOR A PARTICULAR WORKFLOW RUN
# --------------------------------------------------

@router.get("/{workflow_id}/runs/{run_id}/tasks/")
def get_run_tasks(
    workflow_id: int,
    run_id: int,
    db: Session = Depends(get_db),
):
    workflow_run = (
        db.query(WorkflowRunModel)
        .filter(
            WorkflowRunModel.id == run_id,
            WorkflowRunModel.workflow_id == workflow_id,
        )
        .first()
    )

    if workflow_run is None:
        raise HTTPException(
            status_code=404,
            detail="Workflow run not found",
        )

    task_runs = (
        db.query(TaskRunModel)
        .filter(
            TaskRunModel.workflow_run_id == workflow_run.id
        )
        .order_by(TaskRunModel.id.asc())
        .all()
    )

    return [
        {
            "id": task_run.id,
            "task_id": task_run.task_id,
            "status": task_run.status,
            "attempts": task_run.attempts,
            "started_at": task_run.started_at,
            "finished_at": task_run.finished_at,
            "error_message": task_run.error_message,
        }
        for task_run in task_runs
    ]


# --------------------------------------------------
# GET EXECUTION LOGS FOR A PARTICULAR WORKFLOW RUN
# --------------------------------------------------

@router.get("/{workflow_id}/runs/{run_id}/logs/")
def get_run_logs(
    workflow_id: int,
    run_id: int,
    db: Session = Depends(get_db),
):
    workflow_run = (
        db.query(WorkflowRunModel)
        .filter(
            WorkflowRunModel.id == run_id,
            WorkflowRunModel.workflow_id == workflow_id,
        )
        .first()
    )

    if workflow_run is None:
        raise HTTPException(
            status_code=404,
            detail="Workflow run not found",
        )

    logs = (
        db.query(ExecutionLogModel)
        .filter(
            ExecutionLogModel.workflow_run_id == workflow_run.id
        )
        .order_by(ExecutionLogModel.created_at.asc())
        .all()
    )

    return [
        {
            "id": log.id,
            "task_run_id": log.task_run_id,
            "level": log.level,
            "message": log.message,
            "created_at": log.created_at,
        }
        for log in logs
    ]
# --------------------------------------------------
# GET RECENT WORKFLOW FAILURE ALERTS
# --------------------------------------------------

@router.get("/alerts/failures/")
def get_failure_alerts(
    db: Session = Depends(get_db),
):
    failures = (
        db.query(
            WorkflowRunModel,
            Workflow.name.label("workflow_name"),
        )
        .join(
            Workflow,
            Workflow.id == WorkflowRunModel.workflow_id,
        )
        .filter(WorkflowRunModel.status == "FAILED")
        .order_by(WorkflowRunModel.id.desc())
        .limit(20)
        .all()
    )

    return [
        {
            "run_id": run.run_id,
            "workflow_id": run.workflow_id,
            "workflow_name": workflow_name,
            "status": run.status,
            "error_message": run.error_message,
            "started_at": run.started_at,
            "finished_at": run.finished_at,
        }
        for run, workflow_name in failures
    ]