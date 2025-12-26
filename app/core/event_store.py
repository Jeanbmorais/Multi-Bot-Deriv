"""Armazenamento simples de eventos e fila para streaming.

Mantém um buffer circular em memória e uma fila async para consumidores SSE.
"""
from collections import deque
from typing import Deque, List
import asyncio
from app.core.events import Event


class EventStore:
    def __init__(self, maxlen: int = 1000):
        self._buffer: Deque[Event] = deque(maxlen=maxlen)
        self._queue: asyncio.Queue[Event] = asyncio.Queue()

    async def on_event(self, event: Event):
        self._buffer.append(event)
        # non-blocking put for listeners
        try:
            self._queue.put_nowait(event)
        except asyncio.QueueFull:
            pass

    def recent(self, limit: int | None = None) -> List[Event]:
        if limit is None:
            return list(self._buffer)
        return list(self._buffer)[-limit:]

    def get_queue(self) -> asyncio.Queue:
        return self._queue
