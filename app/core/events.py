"""Sistema de eventos interno (EventBus) para publish/subscribe assíncrono.

Eventos são dicionários leves com campos: `type`, `bot_id`, `payload`, `timestamp`.
"""
from dataclasses import dataclass, asdict
from typing import Any, Callable, Dict, Set, Coroutine
import asyncio
import time


@dataclass
class Event:
    type: str
    bot_id: str | None = None
    payload: Dict[str, Any] | None = None
    timestamp: float = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = time.time()


class EventBus:
    """Bus simples: subscribe(event_type, callback) e publish(event).

    Callbacks podem ser funções síncronas ou assíncronas que recebem um
    `Event` como argumento.
    """

    def __init__(self):
        self._subs: Dict[str, Set[Callable[[Event], Any]]] = {}
        self._lock = asyncio.Lock()

    async def subscribe(self, event_type: str, callback: Callable[[Event], Any]):
        async with self._lock:
            self._subs.setdefault(event_type, set()).add(callback)

    async def unsubscribe(self, event_type: str, callback: Callable[[Event], Any]):
        async with self._lock:
            if event_type in self._subs:
                self._subs[event_type].discard(callback)

    async def publish(self, event: Event):
        # Entrega assíncrona aos inscritos; não bloqueia o emissor.
        callbacks = []
        async with self._lock:
            callbacks = list(self._subs.get(event.type, set()))

        for cb in callbacks:
            try:
                res = cb(event)
                if asyncio.iscoroutine(res):
                    asyncio.create_task(res)
            except Exception:
                # swallow exceptions para não quebrar o produtor
                pass
