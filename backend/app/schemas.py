from pydantic import BaseModel, Field
from typing import Any


class TaskCreate(BaseModel):
    name: str
    task_type: str = "demo"
    config: dict[str, Any] = Field(default_factory=dict)
    dependencies: list[str] = Field(default_factory=list)


class PipelineCreate(BaseModel):
    name: str
    description: str = ""
    tasks: list[TaskCreate]


class PipelineResponse(BaseModel):
    id: int
    name: str
    description: str

    class Config:
        from_attributes = True
