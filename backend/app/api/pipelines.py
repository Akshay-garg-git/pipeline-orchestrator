import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Pipeline, Task
from app.schemas import PipelineCreate
from app.engine.dag_validator import validate_dag
from app.services.ai_service import generate_pipeline

router = APIRouter(prefix="/api/pipelines", tags=["Pipelines"])


@router.post("")
def create_pipeline(
    payload: PipelineCreate,
    db: Session = Depends(get_db)
):
    try:
        validate_dag(payload.tasks)
    except ValueError as exc:
        raise HTTPException(400, str(exc))

    pipeline = Pipeline(
        name=payload.name,
        description=payload.description
    )

    db.add(pipeline)
    db.flush()

    task_ids = {}

    for task in payload.tasks:
        record = Task(
            pipeline_id=pipeline.id,
            name=task.name,
            task_type=task.task_type,
            config=json.dumps(task.config),
            dependencies=json.dumps(task.dependencies)
        )

        db.add(record)
        db.flush()

        task_ids[task.name] = record.id

    db.commit()
    db.refresh(pipeline)

    return {
        "id": pipeline.id,
        "name": pipeline.name,
        "description": pipeline.description,
        "tasks": [
            {
                "id": task.id,
                "name": task.name,
                "task_type": task.task_type,
                "dependencies": json.loads(
                    task.dependencies
                )
            }
            for task in pipeline.tasks
        ]
    }


@router.get("")
def list_pipelines(db: Session = Depends(get_db)):

    pipelines = db.query(Pipeline).all()

    return [
        {
            "id": pipeline.id,
            "name": pipeline.name,
            "description": pipeline.description,
            "task_count": len(pipeline.tasks)
        }
        for pipeline in pipelines
    ]


@router.get("/{pipeline_id}")
def get_pipeline(
    pipeline_id: int,
    db: Session = Depends(get_db)
):

    pipeline = db.query(Pipeline).filter(
        Pipeline.id == pipeline_id
    ).first()

    if not pipeline:
        raise HTTPException(404, "Pipeline not found")

    return {
        "id": pipeline.id,
        "name": pipeline.name,
        "description": pipeline.description,
        "tasks": [
            {
                "id": task.id,
                "name": task.name,
                "task_type": task.task_type,
                "config": json.loads(task.config),
                "dependencies": json.loads(task.dependencies)
            }
            for task in pipeline.tasks
        ]
    }


@router.delete("/{pipeline_id}")
def delete_pipeline(
    pipeline_id: int,
    db: Session = Depends(get_db)
):
    pipeline = db.query(Pipeline).filter(
        Pipeline.id == pipeline_id
    ).first()

    if not pipeline:
        raise HTTPException(404, "Pipeline not found")

    db.delete(pipeline)
    db.commit()

    return {"message": "Pipeline deleted"}


@router.post("/generate-with-ai")
async def generate_with_ai(payload: dict):

    description = payload.get("description", "").strip()

    if not description:
        raise HTTPException(
            400,
            "Please provide a pipeline description"
        )

    try:
        generated = await generate_pipeline(description)

        from app.schemas import PipelineCreate

        validated = PipelineCreate.model_validate(generated)

        validate_dag(validated.tasks)

        return validated.model_dump()

    except ValueError as exc:
        raise HTTPException(422, str(exc))

    except Exception as exc:
        raise HTTPException(
            502,
            f"AI generation error: {str(exc)}"
        )
