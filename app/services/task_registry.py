
import time


# ==========================================
# TASK 1: CUSTOMER DATA COLLECTION
# ==========================================

def collect_customer_data(execution_date=None):
    if execution_date:
        print(f"Collecting customer data for {execution_date}...")
    else:
        print("Collecting customer data...")

    customer_data = [
        {"id": 1, "name": "Alice", "age": 25},
        {"id": 2, "name": "Bob", "age": 30},
        {"id": 3, "name": "Charlie", "age": 28},
    ]

    print("Customer data collected successfully!")

    return {
        "message": "Customer data collected successfully",
        "records": customer_data,
        "execution_date": (
            execution_date.isoformat()
            if execution_date else None
        ),
    }


# ==========================================
# TASK 2: CUSTOMER DATA CLEANING
# ==========================================

def process_customer_data(execution_date=None):
    if execution_date:
        print(f"Cleaning customer data for {execution_date}...")
    else:
        print("Cleaning customer data...")

    customer_data = [
        {"id": 1, "name": "Alice", "age": 25},
        {"id": 2, "name": "Bob", "age": 30},
        {"id": 3, "name": "Charlie", "age": 28},
    ]

    cleaned_data = [
        customer
        for customer in customer_data
        if customer.get("name") and customer.get("age") is not None
    ]

    print("Customer data cleaned successfully!")

    return {
        "message": "Customer data cleaned successfully",
        "cleaned_records": cleaned_data,
        "execution_date": (
            execution_date.isoformat()
            if execution_date else None
        ),
    }


# ==========================================
# TASK 3: CUSTOMER DATA ANALYSIS
# ==========================================

def analyze_customer_data(execution_date=None):
    if execution_date:
        print(f"Analyzing customer data for {execution_date}...")
    else:
        print("Analyzing customer data...")

    customer_data = [
        {"id": 1, "name": "Alice", "age": 25},
        {"id": 2, "name": "Bob", "age": 30},
        {"id": 3, "name": "Charlie", "age": 28},
    ]

    total_customers = len(customer_data)

    average_age = (
        sum(customer["age"] for customer in customer_data)
        / total_customers
        if total_customers else 0
    )

    print(f"Total customers: {total_customers}")
    print(f"Average customer age: {average_age}")

    return {
        "message": "Customer data analysis completed",
        "total_customers": total_customers,
        "average_age": average_age,
        "execution_date": (
            execution_date.isoformat()
            if execution_date else None
        ),
    }


# ==========================================
# PARALLEL TASKS
# ==========================================

def parallel_task_a(execution_date=None):
    if execution_date:
        print(f"Parallel task A started for {execution_date}...")
    else:
        print("Parallel task A started...")

    time.sleep(1)

    print("Parallel task A completed!")

    return {
        "message": "Parallel task A completed successfully",
        "execution_date": (
            execution_date.isoformat()
            if execution_date else None
        ),
    }


def parallel_task_b(execution_date=None):
    if execution_date:
        print(f"Parallel task B started for {execution_date}...")
    else:
        print("Parallel task B started...")

    time.sleep(1)

    print("Parallel task B completed!")

    return {
        "message": "Parallel task B completed successfully",
        "execution_date": (
            execution_date.isoformat()
            if execution_date else None
        ),
    }


# ==========================================
# RETRY TEST TASK
# ==========================================

retry_test_attempts = 0


def reset_retry_test_attempts():
    """Reset retry counter before each backfill date."""
    global retry_test_attempts
    retry_test_attempts = 0


def retry_test_task(execution_date=None):
    """Fail twice and succeed on the third attempt."""

    global retry_test_attempts

    retry_test_attempts += 1

    print(f"Retry test: Attempt {retry_test_attempts}")

    if retry_test_attempts <= 2:
        raise Exception(
            f"Temporary failure on attempt {retry_test_attempts}"
        )

    print("Retry test succeeded!")

    return {
        "message": "Task succeeded after retries",
        "total_attempts": retry_test_attempts,
        "execution_date": (
            execution_date.isoformat()
            if execution_date else None
        ),
    }


# ==========================================
# PERMANENT FAILURE TASK
# ==========================================

def permanent_failure_task(execution_date=None):
    """Always fail to test retry exhaustion."""

    print("Permanent failure task started!")

    raise Exception("Permanent failure")


# ==========================================
# WORKFLOW 9: DEPENDENT TASK C
# ==========================================

def dependent_task(execution_date=None):
    """Task C should run only when its dependencies succeed."""

    print("Dependent task C started!")

    return {
        "message": "Dependent task C completed successfully",
        "execution_date": (
            execution_date.isoformat()
            if execution_date else None
        ),
    }


# ==========================================
# PAUSE / RESUME TEST TASK
# ==========================================

def pause_test_task(execution_date=None):
    """Long-running task for pause and resume testing."""

    print("Pause test task started...")

    time.sleep(15)

    print("Pause test task completed!")

    return {
        "message": "Pause test task completed successfully",
        "execution_date": (
            execution_date.isoformat()
            if execution_date else None
        ),
    }


# ==========================================
# TASK REGISTRY
# ==========================================

TASK_REGISTRY = {
    # Existing workflow tasks
    "task_1": collect_customer_data,
    "task_2": process_customer_data,
    "task_3": analyze_customer_data,

    # Workflow 10 tasks
    "collect_data": collect_customer_data,
    "clean_data": process_customer_data,
    "analyze_data": analyze_customer_data,

    # Parallel tasks
    "parallel_a": parallel_task_a,
    "parallel_b": parallel_task_b,

    # Retry testing
    "retry_test": retry_test_task,
    "retry_task": retry_test_task,

    # Permanent failure testing
    "failing_task": permanent_failure_task,

    # Workflow 9 tasks
    "A": parallel_task_a,
    "B": permanent_failure_task,
    "C": dependent_task,

    # Pause and resume testing
    "pause_test": pause_test_task,
}
