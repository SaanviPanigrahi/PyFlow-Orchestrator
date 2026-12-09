
from app.database import engine, Base

from app.models.workflow import (
    Workflow,
    TaskModel,
    TaskDependency,
    WorkflowRunModel,
    TaskRunModel,
    ExecutionLogModel,
    ScheduledWorkflow,
)


def create_tables():
    Base.metadata.create_all(bind=engine)
    print("SUCCESS: All database tables created!")


if __name__ == "__main__":
    create_tables()
