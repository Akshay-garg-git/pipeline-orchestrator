import asyncio

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    Pipeline, Execution, TaskExecution, Status
)
from app.engine.scheduler import PipelineScheduler
from app.services.event_manager import event_manager

router = APIRouter(
    prefix="/api/executions",
    tags=["Executions"]
)

scheduler = PipelineScheduler(event_manager)


@router.post("/pipeline/{pipeline_id}")
async def start_execution(
    pipeline_id: int,
    db: Session = Depends(get_db)
):

    pipeline = db.query(Pipeline).filter(
        Pipeline.id == pipeline_id
    ).first()

    if not pipeline:
        raise HTTPException(404, "Pipeline not found")

    execution = Execution(
        pipeline_id=pipeline_id,
        status=Status.PENDING
    )

    db.add(execution)
    db.flush()

    for task in pipeline.tasks:
        db.add(
            TaskExecution(
                execution_id=execution.id,
                task_id=task.id,
                status=Status.PENDING
            )
        )

    db.commit()
    db.refresh(execution)

    execution_id = execution.id

    # Background execution, independent of HTTP request.
    asyncio.create_task(
        scheduler.execute_pipeline(execution_id)
    )

    return {
        "execution_id": execution_id,
        "status": "pending",
        "message": "Pipeline queued successfully"
    }


@router.get("")
def list_executions(
    db: Session = Depends(get_db)
):

    executions = db.query(Execution).order_by(
        Execution.id.desc()
    ).all()

    return [
        {
            "id": item.id,
            "pipeline_id": item.pipeline_id,
            "status": item.status.value,
            "started_at": (
                item.started_at.isoformat()
                if item.started_at else None
            ),
            "completed_at": (
                item.completed_at.isoformat()
                if item.completed_at else None
            )
        }
        for item in executions
    ]


@router.get("/{execution_id}")
def get_execution(
    execution_id: int,
    db: Session = Depends(get_db)
):

    execution = db.query(Execution).filter(
        Execution.id == execution_id
    ).first()

    if not execution:
        raise HTTPException(404, "Execution not found")

    return {
        "id": execution.id,
        "pipeline_id": execution.pipeline_id,
        "status": execution.status.value,
        "started_at": (
            execution.started_at.isoformat()
            if execution.started_at else None
        ),
        "completed_at": (
            execution.completed_at.isoformat()
            if execution.completed_at else None
        ),
        "tasks": [
            {
                "id": task.id,
                "task_id": task.task_id,
                "status": task.status.value,
                "started_at": (
                    task.started_at.isoformat()
                    if task.started_at else None
                ),
                "completed_at": (
                    task.completed_at.isoformat()
                    if task.completed_at else None
                ),
                "duration_ms": task.duration_ms,
                "output": task.output,
                "error": task.error
            }
            for task in execution.tasks
        ]
    }


@router.post("/{execution_id}/retry")
async def retry_execution(
    execution_id: int,
    db: Session = Depends(get_db)
):
    execution = db.query(Execution).filter(
        Execution.id == execution_id
    ).first()

    if not execution:
        raise HTTPException(404, "Execution not found")

    if execution.status == Status.RUNNING:
        raise HTTPException(
            409,
            "Execution is already running"
        )

    records = db.query(TaskExecution).filter(
        TaskExecution.execution_id == execution_id
    ).all()

    failed = [
        record for record in records
        if record.status == Status.FAILED
    ]

    if not failed:
        raise HTTPException(
            400,
            "No failed tasks available for retry"
        )

    # Reset failed and skipped task states.
    for record in records:
        if record.status in (
            Status.FAILED,
            Status.SKIPPED
        ):
            record.status = Status.PENDING
            record.started_at = None
            record.completed_at = None
            record.duration_ms = 0
            record.error = None
            record.output = None

    execution.status = Status.PENDING
    execution.started_at = None
    execution.completed_at = None
    execution.error = None

    db.commit()

    asyncio.create_task(
        scheduler.execute_pipeline(execution_id)
    )

    return {
        "execution_id": execution_id,
        "message": "Retry queued successfully"
    }

