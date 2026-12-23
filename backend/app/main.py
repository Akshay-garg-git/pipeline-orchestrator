
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine

from app.api.pipelines import router as pipeline_router
from app.api.executions import router as execution_router
from app.api.events import router as events_router

app = FastAPI(
    title="AI Pipeline Orchestrator",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

Base.metadata.create_all(bind=engine)

app.include_router(pipeline_router)
app.include_router(execution_router)
app.include_router(events_router)


@app.get("/")
def root():
    return {
        "application": "AI Pipeline Orchestrator",
        "status": "running"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}
