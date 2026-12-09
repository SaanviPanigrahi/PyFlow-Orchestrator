from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.workflow import Workflow, TaskModel
from app.schemas.task import TaskCreate, TaskResponse


router = APIRouter(
    prefix="/workflows",
    tags=["Tasks"],
)


@router.post(
    "/{workflow_id}/tasks/",
    response_model=TaskResponse,
    status_code=201,
)
def create_task(
    workflow_id: int,
    task_data: TaskCreate,
    db: Session = Depends(get_db),
):
    # Check whether the workflow exists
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

    # Prevent duplicate task IDs inside the same workflow
    existing_task = (
        db.query(TaskModel)
        .filter(
            TaskModel.workflow_id == workflow_id,
            TaskModel.task_id == task_data.task_id,
        )
        .first()
    )

    if existing_task:
        raise HTTPException(
            status_code=409,
            detail="Task ID already exists in this workflow",
        )

    # Create and save the task
    task = TaskModel(
        task_id=task_data.task_id,
        name=task_data.name,
        workflow_id=workflow_id,
    )

    db.add(task)
    db.commit()
    db.refresh(task)

    return task


@router.get(
    "/{workflow_id}/tasks/",
    response_model=list[TaskResponse],
)
def get_workflow_tasks(
    workflow_id: int,
    db: Session = Depends(get_db),
):
    # Check whether the workflow exists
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

    tasks = (
        db.query(TaskModel)
        .filter(TaskModel.workflow_id == workflow_id)
        .order_by(TaskModel.id.asc())
        .all()
    )

    return tasks