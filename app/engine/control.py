from threading import Condition


class WorkflowCancelled(Exception):
    """Raised when a workflow is cancelled."""
    pass


class WorkflowControl:
    def __init__(self):
        self.status = "RUNNING"
        self.condition = Condition()

    def pause(self):
        with self.condition:
            if self.status == "RUNNING":
                self.status = "PAUSED"
                return True
            return False

    def resume(self):
        with self.condition:
            if self.status == "PAUSED":
                self.status = "RUNNING"
                self.condition.notify_all()
                return True
            return False

    def cancel(self):
        with self.condition:
            if self.status in ("RUNNING", "PAUSED"):
                self.status = "CANCELLED"
                self.condition.notify_all()
                return True
            return False

    def checkpoint(self):
        with self.condition:
            while self.status == "PAUSED":
                self.condition.wait()

            if self.status == "CANCELLED":
                raise WorkflowCancelled("Workflow was cancelled")

    def finish(self, final_status):
        with self.condition:
            if self.status != "CANCELLED":
                self.status = final_status

            self.condition.notify_all()

    def get_status(self):
        with self.condition:
            return self.status