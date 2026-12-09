from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.workflow import TaskModel, TaskDependency
from app.schemas.dependency import (
    DependencyCreate,
    DependencyResponse,
)


router = APIRouter(
    prefix="/tasks",
    tags=["Dependencies"],
)


@router.post(
    "/{task_id}/dependencies/",
    response_model=DependencyResponse,
    status_code=201,
)
def create_dependency(
    task_id: int,
    dependency_data: DependencyCreate,
    db: Session = Depends(get_db),
):
    # Find the task that will depend on another task
    task = (
        db.query(TaskModel)
        .filter(TaskModel.id == task_id)
        .first()
    )

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found",
        )

    # Find the prerequisite task
    prerequisite = (
        db.query(TaskModel)
        .filter(
            TaskModel.id == dependency_data.depends_on_task_id
        )
        .first()
    )

    if prerequisite is None:
        raise HTTPException(
            status_code=404,
            detail="Prerequisite task not found",
        )

    if task.id == prerequisite.id:
        raise HTTPException(
            status_code=400,
            detail="A task cannot depend on itself",
        )

    if task.workflow_id != prerequisite.workflow_id:
        raise HTTPException(
            status_code=400,
            detail="Tasks must belong to the same workflow",
        )

    # Check for an existing dependency
    existing = (
        db.query(TaskDependency)
        .filter(
            TaskDependency.task_id == task.id,
            TaskDependency.depends_on_task_id == prerequisite.id,
        )
        .first()
    )

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Dependency already exists",
        )

    # Prevent circular dependencies
    visited = set()
    stack = [prerequisite.id]

    while stack:
        current_id = stack.pop()

        if current_id == task.id:
            raise HTTPException(
                status_code=400,
                detail="Circular dependency detected",
            )

        if current_id in visited:
            continue

        visited.add(current_id)

        next_dependencies = (
            db.query(TaskDependency.depends_on_task_id)
            .filter(TaskDependency.task_id == current_id)
            .all()
        )

        stack.extend(
            dependency_id
            for (dependency_id,) in next_dependencies
        )

    # Save the dependency
    dependency = TaskDependency(
        task_id=task.id,
        depends_on_task_id=prerequisite.id,
    )

    db.add(dependency)
    db.commit()
    db.refresh(dependency)

    return dependency


@router.get(
    "/{task_id}/dependencies/",
    response_model=list[DependencyResponse],
)
def get_task_dependencies(
    task_id: int,
    db: Session = Depends(get_db),
):
    task = (
        db.query(TaskModel)
        .filter(TaskModel.id == task_id)
        .first()
    )

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found",
        )

    return (
        db.query(TaskDependency)
        .filter(TaskDependency.task_id == task_id)
        .all()
    )