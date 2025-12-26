"""Stub para futura camada de IA que consome logs/eventos e gera recomendações.

Implementação mínima: mantém buffer de eventos, produz insights sintéticos.
"""
from typing import Any, Dict, List
from collections import deque
from app.core.events import Event, EventBus
import asyncio


class AIAnalyzer:
    def __init__(self, buffer_size: int = 1000):
        self._buffer: deque[Event] = deque(maxlen=buffer_size)
        self._lock = asyncio.Lock()

    async def start_listening(self, event_bus: EventBus):
        # subscreve genericamente a eventos relevantes
        await event_bus.subscribe("trade.executed", self._on_event)
        await event_bus.subscribe("bot.started", self._on_event)
        await event_bus.subscribe("bot.stopped", self._on_event)

    async def _on_event(self, event: Event):
        async with self._lock:
            self._buffer.append(event)

    async def analyze(self, events: List[Event]) -> Dict[str, Any]:
        # Placeholder para integração futura com modelos
        return {"insights": [f"processed {len(events)} events"]}

    async def get_insights(self) -> Dict[str, Any]:
        async with self._lock:
            snapshot = list(self._buffer)
        return await self.analyze(snapshot)

