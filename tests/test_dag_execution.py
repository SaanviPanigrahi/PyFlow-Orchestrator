from app.database import SessionLocal
from app.services.dag_loader import load_dag_from_database
from app.engine.executor import execute_workflow


def collect_customer_data():
    print("Collecting customer data...")
    return "Customer data collected"


def process_customer_data():
    print("Processing customer data...")
    return "Customer data processed"


def test_execute_database_loaded_dag():

    db = SessionLocal()

    try:
        # Connect task IDs to their Python functions
        task_functions = {
            "task_1": collect_customer_data,
            "task_2": process_customer_data,
        }

        # Load workflow and dependencies from PostgreSQL
        dag = load_dag_from_database(
            workflow_id=4,
            db=db,
            task_functions=task_functions,
        )

        # Verify execution order
        execution_order = dag.get_execution_order()

        assert execution_order.index("task_1") < execution_order.index("task_2")

        # Execute the workflow
        results = execute_workflow(dag)

        assert results["task_1"] == "Customer data collected"
        assert results["task_2"] == "Customer data processed"

    finally:
        db.close()