import enum
from datetime import datetime, timezone

from sqlalchemy import (
    Column, Integer, String, Text,
    DateTime, ForeignKey, Enum
)
from sqlalchemy.orm import relationship

from app.database import Base


def utc_now():
    return datetime.now(timezone.utc)


class Status(str, enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"
    RETRYING = "retrying"


class Pipeline(Base):
    __tablename__ = "pipelines"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), default=utc_now)

    tasks = relationship(
        "Task",
        back_populates="pipeline",
        cascade="all, delete-orphan"
    )


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True)
    pipeline_id = Column(
        Integer,
        ForeignKey("pipelines.id", ondelete="CASCADE")
    )

    name = Column(String(255), nullable=False)
    task_type = Column(String(100), default="demo")
    config = Column(Text, default="{}")
    dependencies = Column(Text, default="[]")

    pipeline = relationship("Pipeline", back_populates="tasks")


class Execution(Base):
    __tablename__ = "executions"

    id = Column(Integer, primary_key=True)
    pipeline_id = Column(Integer, ForeignKey("pipelines.id"))

    status = Column(Enum(Status), default=Status.PENDING)
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    error = Column(Text, nullable=True)

    tasks = relationship(
        "TaskExecution",
        back_populates="execution",
        cascade="all, delete-orphan"
    )


class TaskExecution(Base):
    __tablename__ = "task_executions"

    id = Column(Integer, primary_key=True)

    execution_id = Column(Integer, ForeignKey("executions.id"))
    task_id = Column(Integer, ForeignKey("tasks.id"))

    status = Column(Enum(Status), default=Status.PENDING)
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))

    duration_ms = Column(Integer, default=0)
    output = Column(Text, nullable=True)
    error = Column(Text, nullable=True)

    execution = relationship("Execution", back_populates="tasks")
