
import pytest

from app.engine.dag import Task, DAG
from app.engine.executor import execute_workflow
from app.engine.history import RunHistory


# TEST 1: Add tasks to workflow
def test_add_tasks():
    workflow = DAG()

    task1 = Task("1", "Collect Customer Data")
    task2 = Task("2", "Clean Customer Data")

    task2.add_dependency("1")

    workflow.add_task(task1)
    workflow.add_task(task2)

    assert len(workflow.tasks) == 2
    assert workflow.tasks["1"].name == "Collect Customer Data"
    assert workflow.tasks["2"].dependencies == ["1"]


# TEST 2: Check correct execution order
def test_execution_order():
    workflow = DAG()

    task1 = Task("1", "Collect Data")
    task2 = Task("2", "Clean Data")
    task3 = Task("3", "Generate Report")

    task2.add_dependency("1")
    task3.add_dependency("2")

    workflow.add_task(task1)
    workflow.add_task(task2)
    workflow.add_task(task3)

    order = workflow.get_execution_order()

    assert order == ["1", "2", "3"]


# TEST 3: Detect circular dependency
def test_circular_dependency():
    workflow = DAG()

    task1 = Task("1", "Task A")
    task2 = Task("2", "Task B")

    task1.add_dependency("2")
    task2.add_dependency("1")

    workflow.add_task(task1)
    workflow.add_task(task2)

    with pytest.raises(ValueError):
        workflow.get_execution_order()


# TEST 4: Detect missing dependency
def test_missing_dependency():
    workflow = DAG()

    task1 = Task("1", "Collect Data")
    task1.add_dependency("99")

    workflow.add_task(task1)

    with pytest.raises(ValueError):
        workflow.get_execution_order()


# TEST 5: Execute complete workflow
def test_execute_workflow():
    workflow = DAG()
    results = []

    def collect_data():
        results.append("Data collected")
        return "Customer data"

    def clean_data():
        results.append("Data cleaned")
        return "Clean customer data"

    def generate_report():
        results.append("Report generated")
        return "Final report"

    task1 = Task("1", "Collect Data", collect_data)
    task2 = Task("2", "Clean Data", clean_data)
    task3 = Task("3", "Generate Report", generate_report)

    task2.add_dependency("1")
    task3.add_dependency("2")

    workflow.add_task(task1)
    workflow.add_task(task2)
    workflow.add_task(task3)

    output = execute_workflow(workflow)

    assert results == [
        "Data collected",
        "Data cleaned",
        "Report generated"
    ]

    assert output["1"] == "Customer data"
    assert output["2"] == "Clean customer data"
    assert output["3"] == "Final report"

    assert task1.status == "SUCCESS"
    assert task2.status == "SUCCESS"
    assert task3.status == "SUCCESS"


# TEST 6: Retry failed task until successful
def test_task_retry_success(monkeypatch):
    from app.engine import executor

    workflow = DAG()
    attempts = []

    def unstable_task():
        attempts.append(1)

        if len(attempts) < 3:
            raise ValueError("Temporary error")

        return "Task completed"

    monkeypatch.setattr(
        executor.time,
        "sleep",
        lambda seconds: None
    )

    task = Task(
        "1",
        "Unstable Task",
        unstable_task,
        max_retries=3,
        retry_delay=1
    )

    workflow.add_task(task)

    output = execute_workflow(workflow)

    assert len(attempts) == 3
    assert output["1"] == "Task completed"
    assert task.status == "SUCCESS"


# TEST 7: Stop after maximum retries
def test_task_retry_exhausted(monkeypatch):
    from app.engine import executor

    workflow = DAG()
    attempts = []

    def failing_task():
        attempts.append(1)
        raise ValueError("Task keeps failing")

    monkeypatch.setattr(
        executor.time,
        "sleep",
        lambda seconds: None
    )

    task = Task(
        "1",
        "Failing Task",
        failing_task,
        max_retries=2,
        retry_delay=1
    )

    workflow.add_task(task)

    with pytest.raises(ValueError):
        execute_workflow(workflow)

    assert len(attempts) == 3
    assert task.status == "FAILED"


# TEST 8: Record successful workflow history
def test_workflow_history_success():
    workflow = DAG()
    history = RunHistory()

    task = Task(
        "1",
        "Collect Data",
        lambda: "Customer data"
    )

    workflow.add_task(task)

    output = execute_workflow(workflow, history)

    runs = history.get_all_runs()

    assert len(runs) == 1

    run = runs[0]

    assert run.status == "SUCCESS"
    assert run.run_id is not None
    assert run.started_at is not None
    assert run.finished_at is not None

    assert run.task_results["1"] == "Customer data"

    assert any(
        "Workflow execution started" in log["message"]
        for log in run.logs
    )

    assert any(
        "Task completed: Collect Data" in log["message"]
        for log in run.logs
    )

    assert history.get_run(run.run_id) is run


# TEST 9: Record failed workflow history
def test_workflow_history_failure():
    workflow = DAG()
    history = RunHistory()

    def failing_task():
        raise ValueError("Database connection failed")

    task = Task(
        "1",
        "Connect Database",
        failing_task,
        max_retries=0
    )

    workflow.add_task(task)

    with pytest.raises(ValueError):
        execute_workflow(workflow, history)

    runs = history.get_all_runs()

    assert len(runs) == 1

    run = runs[0]

    assert run.status == "FAILED"
    assert run.finished_at is not None

    assert any(
        "Database connection failed" in log["message"]
        for log in run.logs
    )
