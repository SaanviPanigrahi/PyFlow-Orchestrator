
import pytest

from app.engine.dag import DAG, Task
from app.engine.executor import execute_workflow


def test_task_retries_and_succeeds():
    attempts = {"count": 0}

    def unstable_task():
        attempts["count"] += 1

        if attempts["count"] == 1:
            raise ValueError("Temporary failure")

        return "Task completed successfully"

    dag = DAG(name="Retry Success Test")

    task = Task(
        task_id="retry_task",
        name="Retry Test Task",
        func=unstable_task,
        max_retries=2,
        retry_delay=0,
    )

    dag.add_task(task)
    results = execute_workflow(dag)

    assert attempts["count"] == 2
    assert results["retry_task"] == "Task completed successfully"
    assert task.status == "SUCCESS"


def test_task_fails_after_all_retries():
    attempts = {"count": 0}

    def failing_task():
        attempts["count"] += 1
        raise ValueError("Permanent failure")

    dag = DAG(name="Retry Exhaustion Test")

    task = Task(
        task_id="failing_task",
        name="Failing Test Task",
        func=failing_task,
        max_retries=2,
        retry_delay=0,
    )

    dag.add_task(task)

    with pytest.raises(ValueError, match="Permanent failure"):
        execute_workflow(dag)

    assert attempts["count"] == 3
    assert task.status == "FAILED"


def test_task_without_function_is_marked_failed():
    dag = DAG(name="Missing Function Test")

    task = Task(
        task_id="missing_function",
        name="Task Without Function",
        func=None,
    )

    dag.add_task(task)

    with pytest.raises(ValueError, match="has no function assigned"):
        execute_workflow(dag)

    assert task.status == "FAILED"
