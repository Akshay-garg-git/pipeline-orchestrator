import json
import asyncio

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from app.services.event_manager import event_manager

router = APIRouter(prefix="/api/events", tags=["Events"])


@router.get("/{execution_id}")
async def execution_events(execution_id: int):

    async def event_stream():
        queue = await event_manager.connect(execution_id)

        try:
            while True:
                try:
                    data = await asyncio.wait_for(
                        queue.get(),
                        timeout=20
                    )

                    yield (
                        f"data: {json.dumps(data)}\n\n"
                    )

                except asyncio.TimeoutError:
                    yield ": heartbeat\n\n"

        finally:
            await event_manager.disconnect(
                execution_id,
                queue
            )

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no"
        }
    )
