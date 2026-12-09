
import threading

from app.engine.dag import DAG, Task
from app.engine.executor import execute_workflow


def test_independent_tasks_execute_in_parallel():
    barrier = threading.Barrier(2, timeout=5)

    def task_a():
        barrier.wait()
        return "Task A completed"

    def task_b():
        barrier.wait()
        return "Task B completed"

    dag = DAG(name="Actual Parallel Execution Test")

    dag.add_task(
        Task("parallel_a", "Parallel Task A", task_a)
    )

    dag.add_task(
        Task("parallel_b", "Parallel Task B", task_b)
    )

    results = execute_workflow(dag, max_workers=2)

    assert results["parallel_a"] == "Task A completed"
    assert results["parallel_b"] == "Task B completed"

    assert dag.tasks["parallel_a"].status == "SUCCESS"
    assert dag.tasks["parallel_b"].status == "SUCCESS"

import pytest


def test_parallel_task_failure_stops_next_level():
    dag = DAG(name="Parallel Failure Test")

    def successful_task():
        return "Success"

    def failing_task():
        raise ValueError("Parallel task failed")

    def dependent_task():
        return "Should not execute"

    dag.add_task(
        Task("A", "Successful Task", successful_task)
    )

    dag.add_task(
        Task("B", "Failing Task", failing_task)
    )

    dag.add_task(
        Task("C", "Dependent Task", dependent_task)
    )

    dag.add_dependency("C", "A")
    dag.add_dependency("C", "B")

    with pytest.raises(ValueError, match="Parallel task failed"):
        execute_workflow(dag, max_workers=2)

    assert dag.tasks["A"].status == "SUCCESS"
    assert dag.tasks["B"].status == "FAILED"
    assert dag.tasks["C"].status == "PENDING"
