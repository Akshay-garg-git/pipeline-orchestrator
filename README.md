# AI Pipeline Orchestrator

A full-stack workflow automation application
built using Angular, Python FastAPI, SQLite,
AsyncIO and Ollama.

## Features

- Create custom workflow pipelines.
- Define dependencies between tasks.
- Detect circular dependencies.
- Execute independent tasks concurrently.
- Monitor execution in real time using SSE.
- Inspect individual task status and duration.
- Capture task failures and error messages.
- Skip tasks with failed dependencies.
- Retry failed executions.
- Generate pipeline definitions using GenAI.

## Architecture

Frontend: Angular 19
Backend: Python FastAPI
Database: SQLite
Execution: AsyncIO
AI: Ollama
Real-time: Server-Sent Events

## Run locally

Prerequisites:
- Docker
- Docker Compose

Start:

docker compose up --build

Frontend:
http://localhost:4200

Backend:
http://localhost:8000

API documentation:
http://localhost:8000/docs

## Execution design

The scheduler uses a directed acyclic graph.

A task can execute only when all of its
dependencies have completed successfully.

Independent tasks execute concurrently.

When a task fails:
- The failure is persisted.
- Unrelated tasks continue.
- Dependent tasks are skipped.
- Pipeline execution is marked failed.

## Tradeoffs

1. SQLite keeps local setup simple.
2. AsyncIO provides lightweight concurrency.
3. SSE is sufficient for server-to-browser updates.
4. Ollama avoids mandatory paid API usage.
5. Task definitions use a controlled registry
   instead of arbitrary Python execution.

## Limitations

The starter scheduler uses in-process background
execution. A production deployment should use
a durable worker queue and recovery mechanism.

The retry implementation does not yet provide
persistent attempt history or automatic retries.

## Future improvements

- Redis and Celery workers.
- PostgreSQL persistence.
- Authentication and authorization.
- Visual DAG editor.
- LLM-generated failure explanations.
- Pipeline versioning.
- Execution cancellation.
- Distributed worker execution.
