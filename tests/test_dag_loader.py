from app.database import SessionLocal
from app.services.dag_loader import load_dag_from_database


def test_load_dag_from_database():

    db = SessionLocal()

    try:
        dag = load_dag_from_database(
            workflow_id=4,
            db=db,
        )

        execution_order = dag.get_execution_order()

        print("Workflow:", dag.name)
        print("Execution order:", execution_order)

        assert "task_1" in execution_order
        assert "task_2" in execution_order

        # Task 1 must execute before Task 2
        assert (
            execution_order.index("task_1")
            < execution_order.index("task_2")
        )

    finally:
        db.close()