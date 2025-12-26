"""Eventos: endpoint SSE para stream em tempo real e histórico."""
from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.responses import StreamingResponse, JSONResponse
import asyncio
import json
from app.api.dependencies import get_event_bus, get_event_store

router = APIRouter()


def _format_sse(event):
    # event is Event dataclass; convert to JSON in data field
    payload = json.dumps({"type": event.type, "bot_id": event.bot_id, "payload": event.payload, "timestamp": event.timestamp})
    return f"data: {payload}\n\n"


@router.get("/events")
async def events_stream(request: Request, event_bus=Depends(get_event_bus), store=Depends(get_event_store)):
    q: asyncio.Queue = asyncio.Queue()

    async def _push(event):
        try:
            await q.put(event)
        except asyncio.CancelledError:
            pass

    # subscrever temporariamente ao event bus
    await event_bus.subscribe("trade.executed", _push)
    await event_bus.subscribe("bot.started", _push)
    await event_bus.subscribe("bot.stopped", _push)

    async def event_generator():
        try:
            # enviar backlog primeiro
            for e in store.recent(100):
                yield _format_sse(e)

            while True:
                if await request.is_disconnected():
                    break
                try:
                    event = await q.get()
                    yield _format_sse(event)
                except asyncio.CancelledError:
                    break
        finally:
            # tentativa de cleanup: unsubscribes não triviais via api do bus
            pass

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@router.get("/events/history")
async def events_history(store=Depends(get_event_store)):
    data = [ {"type": e.type, "bot_id": e.bot_id, "payload": e.payload, "timestamp": e.timestamp} for e in store.recent(500) ]
    return JSONResponse(content=data)
