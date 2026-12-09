
from app.engine.dag import DAG, Task
from app.engine.executor import execute_workflow
from app.database import SessionLocal
from app.models.workflow import (
    Workflow,
    WorkflowRunModel,
    TaskRunModel,
)


def test_workflow_execution_saved_in_database():

    dag = DAG(name="Database Integration Test")

    task1 = Task(
        task_id="task_1",
        name="First Task",
        func=lambda: "First task completed",
    )

    task2 = Task(
        task_id="task_2",
        name="Second Task",
        func=lambda: "Second task completed",
    )

    task2.add_dependency("task_1")

    dag.add_task(task1)
    dag.add_task(task2)

    results = execute_workflow(dag)

    assert results["task_1"] == "First task completed"
    assert results["task_2"] == "Second task completed"

    db = SessionLocal()

    try:
        workflow = (
            db.query(Workflow)
            .filter(
                Workflow.name == "Database Integration Test"
            )
            .first()
        )

        assert workflow is not None

        workflow_run = (
            db.query(WorkflowRunModel)
            .filter(
                WorkflowRunModel.workflow_id == workflow.id
            )
            .order_by(WorkflowRunModel.id.desc())
            .first()
        )

        assert workflow_run is not None
        assert workflow_run.status == "SUCCESS"

        task_runs = (
            db.query(TaskRunModel)
            .filter(
                TaskRunModel.workflow_run_id == workflow_run.id
            )
            .all()
        )

        assert len(task_runs) == 2

        assert all(
            task_run.status == "SUCCESS"
            for task_run in task_runs
        )

    finally:
        db.close()
