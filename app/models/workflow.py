
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.database import Base


class Workflow(Base):
    __tablename__ = "workflows"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    description = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )

    tasks = relationship(
        "TaskModel",
        back_populates="workflow",
        cascade="all, delete-orphan",
    )

    runs = relationship(
        "WorkflowRunModel",
        back_populates="workflow",
        cascade="all, delete-orphan",
    )


class TaskModel(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(String(100), nullable=False)
    name = Column(String(150), nullable=False)

    workflow_id = Column(
        Integer,
        ForeignKey("workflows.id"),
        nullable=False,
    )

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )

    workflow = relationship("Workflow", back_populates="tasks")

    dependencies = relationship(
        "TaskDependency",
        foreign_keys="TaskDependency.task_id",
        back_populates="task",
        cascade="all, delete-orphan",
    )

    dependents = relationship(
        "TaskDependency",
        foreign_keys="TaskDependency.depends_on_task_id",
        back_populates="depends_on_task",
        cascade="all, delete-orphan",
    )


class TaskDependency(Base):
    __tablename__ = "task_dependencies"

    __table_args__ = (
        UniqueConstraint(
            "task_id",
            "depends_on_task_id",
            name="unique_task_dependency",
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    task_id = Column(
        Integer,
        ForeignKey("tasks.id"),
        nullable=False,
    )

    depends_on_task_id = Column(
        Integer,
        ForeignKey("tasks.id"),
        nullable=False,
    )

    task = relationship(
        "TaskModel",
        foreign_keys=[task_id],
        back_populates="dependencies",
    )

    depends_on_task = relationship(
        "TaskModel",
        foreign_keys=[depends_on_task_id],
        back_populates="dependents",
    )


class WorkflowRunModel(Base):
    __tablename__ = "workflow_runs"

    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(String(100), unique=True, nullable=False, index=True)

    workflow_id = Column(
        Integer,
        ForeignKey("workflows.id"),
        nullable=False,
    )

    execution_date = Column(Date, nullable=True)

    trigger_type = Column(
        String(30),
        default="MANUAL",
        nullable=False,
    )

    status = Column(String(30), default="PENDING")

    started_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )

    finished_at = Column(DateTime(timezone=True), nullable=True)
    error_message = Column(Text, nullable=True)

    workflow = relationship("Workflow", back_populates="runs")


class TaskRunModel(Base):
    __tablename__ = "task_runs"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(String(100), nullable=False)

    workflow_run_id = Column(
        Integer,
        ForeignKey("workflow_runs.id"),
        nullable=False,
    )

    status = Column(String(30), default="PENDING")
    attempts = Column(Integer, default=1, nullable=False)

    started_at = Column(DateTime(timezone=True), nullable=True)
    finished_at = Column(DateTime(timezone=True), nullable=True)
    error_message = Column(Text, nullable=True)


class ExecutionLogModel(Base):
    __tablename__ = "execution_logs"

    id = Column(Integer, primary_key=True, index=True)

    workflow_run_id = Column(
        Integer,
        ForeignKey("workflow_runs.id"),
        nullable=False,
    )

    task_run_id = Column(
        Integer,
        ForeignKey("task_runs.id"),
        nullable=True,
    )

    level = Column(
        String(20),
        default="INFO",
        nullable=False,
    )

    message = Column(Text, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class ScheduledWorkflow(Base):
    __tablename__ = "scheduled_workflows"

    id = Column(Integer, primary_key=True, index=True)

    workflow_id = Column(
        Integer,
        ForeignKey("workflows.id"),
        nullable=False,
    )

    hour = Column(Integer, nullable=False)
    minute = Column(Integer, nullable=False)

    is_active = Column(
        Boolean,
        default=True,
        nullable=False,
    )

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    workflow = relationship("Workflow")
