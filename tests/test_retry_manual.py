
from app.engine.dag import DAG, Task
from app.engine.executor import execute_workflow
from app.services.task_registry import retry_test_task


def main():
    # Reset the test counter
    import app.services.task_registry as registry
    registry.retry_test_attempts = 0

    dag = DAG(name="Retry Test Workflow")
    dag.workflow_id = 10

    retry_task = Task(
        task_id="retry_test",
        name="Retry Test Task",
        func=retry_test_task,
        max_retries=2,
        retry_delay=1,
    )

    dag.add_task(retry_task)

    print("\nStarting retry test...\n")

    try:
        result = execute_workflow(dag)
        print("\nFinal result:")
        print(result)

    except Exception as error:
        print("\nRetry test failed:")
        print(error)


if __name__ == "__main__":
    main()
