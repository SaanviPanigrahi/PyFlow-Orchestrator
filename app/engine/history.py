
from datetime import datetime, timezone
from uuid import uuid4


class WorkflowRun:

    def __init__(self):
        self.run_id = str(uuid4())
        self.status = "RUNNING"
        self.started_at = datetime.now(timezone.utc)
        self.finished_at = None
        self.task_results = {}
        self.logs = []

    def add_log(self, message):
        timestamp = datetime.now(timezone.utc)

        log_entry = {
            "timestamp": timestamp.isoformat(),
            "message": message
        }

        self.logs.append(log_entry)

    def complete(self):
        self.status = "SUCCESS"
        self.finished_at = datetime.now(timezone.utc)

    def fail(self, error):
        self.status = "FAILED"
        self.finished_at = datetime.now(timezone.utc)
        self.add_log(f"Workflow failed: {error}")


class RunHistory:

    def __init__(self):
        self.runs = {}

    def create_run(self):
        run = WorkflowRun()
        self.runs[run.run_id] = run
        return run

    def get_run(self, run_id):
        return self.runs.get(run_id)

    def get_all_runs(self):
        return list(self.runs.values())
