import asyncio
import json
import time

from datetime import datetime, timezone

from app.database import SessionLocal
from app.models import (
    Execution,
    TaskExecution,
    Status
)


def utc_now():
    return datetime.now(timezone.utc)


class PipelineScheduler:

    def __init__(self, event_manager):
        self.event_manager = event_manager

    async def publish(self, execution_id, task_id=None):
        db = SessionLocal()

        try:
            execution = db.query(Execution).filter(
                Execution.id == execution_id
            ).first()

            if not execution:
                return

            tasks = db.query(TaskExecution).filter(
                TaskExecution.execution_id == execution_id
            ).all()

            payload = {
                "execution_id": execution.id,
                "status": execution.status.value,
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
                    for task in tasks
                ]
            }

        finally:
            db.close()

        await self.event_manager.broadcast(
            execution_id,
            payload
        )

    async def run_task(self, execution_id, task_execution_id):
        db = SessionLocal()

        try:
            record = db.query(TaskExecution).filter(
                TaskExecution.id == task_execution_id
            ).first()

            if not record:
                return

            record.status = Status.RUNNING
            record.started_at = utc_now()
            db.commit()

            task_id = record.task_id

        finally:
            db.close()

        await self.publish(execution_id)

        start = time.monotonic()

        try:
            db = SessionLocal()

            try:
                from app.models import Task

                task = db.query(Task).filter(
                    Task.id == task_id
                ).first()

                if not task:
                    raise ValueError("Task definition not found")

                config = json.loads(task.config or "{}")
                task_type = task.task_type

            finally:
                db.close()

            result = await self.execute_task(
                task_type,
                config
            )

            status = Status.COMPLETED
            error = None

        except Exception as exc:
            result = None
            status = Status.FAILED
            error = str(exc)

        finally:
            duration = int(
                (time.monotonic() - start) * 1000
            )

        db = SessionLocal()

        try:
            record = db.query(TaskExecution).filter(
                TaskExecution.id == task_execution_id
            ).first()

            if record:
                record.status = status
                record.completed_at = utc_now()
                record.duration_ms = duration
                record.output = (
                    json.dumps(result)
                    if result is not None else None
                )
                record.error = error

                db.commit()

        finally:
            db.close()

        await self.publish(execution_id)

        return status

    async def execute_task(self, task_type, config):

        # Controlled task registry.
        # Never execute arbitrary LLM-generated Python code.

        if task_type == "demo":
            delay = float(config.get("delay", 2))

            if delay < 0 or delay > 300:
                raise ValueError("Invalid task delay")

            await asyncio.sleep(delay)

            if config.get("should_fail", False):
                raise RuntimeError(
                    "Simulated task failure"
                )

            return {
                "message": "Task completed successfully",
                "config": config
            }

        elif task_type == "transform":
            return {
                "message": "Data transformation completed",
                "records_processed": config.get(
                    "records",
                    100
                )
            }

        elif task_type == "ai_analysis":
            from app.services.ai_service import generate_pipeline

            # AI task should use a separate analysis prompt
            # in the production implementation.
            return {
                "message": "AI task type registered",
                "status": "ready"
            }

        raise ValueError(
            f"Unsupported task type: {task_type}"
        )

    async def execute_pipeline(self, execution_id):
        db = SessionLocal()

        try:
            execution = db.query(Execution).filter(
                Execution.id == execution_id
            ).first()

            if not execution:
                return

            execution.status = Status.RUNNING
            execution.started_at = utc_now()
            db.commit()

            records = db.query(TaskExecution).filter(
                TaskExecution.execution_id == execution_id
            ).all()

            from app.models import Task

            task_ids = [record.task_id for record in records]

            definitions = db.query(Task).filter(
                Task.id.in_(task_ids)
            ).all()

            definition_map = {
                task.id: task for task in definitions
            }

            records_map = {
                record.task_id: record for record in records
            }

            dependencies = {}

            for task_id, definition in definition_map.items():
                names = json.loads(
                    definition.dependencies or "[]"
                )

                name_to_id = {
                    task.name: task.id for task in definitions
                }

                dependencies[task_id] = {
                    name_to_id[name] for name in names
                }

        finally:
            db.close()

        await self.publish(execution_id)

        pending = set(records_map.keys())
        running = {}
        failed = set()
        completed = set()
        skipped = set()

        semaphore = asyncio.Semaphore(5)

        async def bounded_run(task_id):
            async with semaphore:
                return await self.run_task(
                    execution_id,
                    records_map[task_id].id
                )

        while pending or running:

            # Skip tasks whose dependency failed or was skipped.
            for task_id in list(pending):
                if dependencies[task_id] & (failed | skipped):
                    pending.remove(task_id)
                    skipped.add(task_id)

                    db = SessionLocal()

                    try:
                        record = db.query(TaskExecution).filter(
                            TaskExecution.id ==
                            records_map[task_id].id
                        ).first()

                        record.status = Status.SKIPPED
                        record.completed_at = utc_now()
                        record.error = (
                            "Dependency failed or was skipped"
                        )

                        db.commit()

                    finally:
                        db.close()

                    await self.publish(execution_id)

            # Find tasks whose dependencies have completed.
            ready = [
                task_id
                for task_id in pending
                if dependencies[task_id].issubset(completed)
            ]

            for task_id in ready:
                pending.remove(task_id)

                running[task_id] = asyncio.create_task(
                    bounded_run(task_id)
                )

            if not running:
                break

            done, _ = await asyncio.wait(
                running.values(),
                return_when=asyncio.FIRST_COMPLETED
            )

            for task_id, future in list(running.items()):
                if future in done:
                    try:
                        result = future.result()

                        if result == Status.COMPLETED:
                            completed.add(task_id)
                        else:
                            failed.add(task_id)

                    except Exception:
                        failed.add(task_id)

                    del running[task_id]

        db = SessionLocal()

        try:
            execution = db.query(Execution).filter(
                Execution.id == execution_id
            ).first()

            if failed:
                execution.status = Status.FAILED
            elif skipped:
                execution.status = Status.FAILED
            else:
                execution.status = Status.COMPLETED

            execution.completed_at = utc_now()
            db.commit()

        finally:
            db.close()

        await self.publish(execution_id)
