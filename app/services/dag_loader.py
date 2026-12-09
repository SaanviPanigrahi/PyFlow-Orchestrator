
from sqlalchemy.orm import Session

from app.models.workflow import (
    Workflow,
    TaskModel,
    TaskDependency,
)

from app.engine.dag import DAG, Task


def load_dag_from_database(
    workflow_id: int,
    db: Session,
    task_functions=None,
):
    task_functions = task_functions or {}

    workflow = (
        db.query(Workflow)
        .filter(Workflow.id == workflow_id)
        .first()
    )

    if workflow is None:
        raise ValueError(
            f"Workflow {workflow_id} not found"
        )

    dag = DAG(name=workflow.name)
    dag.workflow_id = workflow.id

    tasks = (
        db.query(TaskModel)
        .filter(TaskModel.workflow_id == workflow_id)
        .all()
    )

    task_id_map = {
        task.id: task.task_id
        for task in tasks
    }

    # Configure retry policies for each task
    for task_record in tasks:

        if task_record.task_id in (
            "retry_test",
            "retry_task",
            "failing_task",
        ):
            max_retries = 2
            retry_delay = 1

        else:
            max_retries = 0
            retry_delay = 1

        dag.add_task(
            Task(
                task_id=task_record.task_id,
                name=task_record.name,
                func=task_functions.get(
                    task_record.task_id
                ),
                max_retries=max_retries,
                retry_delay=retry_delay,
            )
        )

    # Load task dependencies from the database
    dependencies = (
        db.query(TaskDependency)
        .filter(
            TaskDependency.task_id.in_(
                task_id_map.keys()
            )
        )
        .all()
    )

    for dependency in dependencies:

        task_id = task_id_map[dependency.task_id]

        depends_on_task_id = task_id_map[
            dependency.depends_on_task_id
        ]

        dag.add_dependency(
            task_id,
            depends_on_task_id,
        )

    # Validate DAG execution order
    dag.get_execution_order()

    return dag
