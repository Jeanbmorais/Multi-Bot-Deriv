"""Dependências globais da API (injeção de singletons)."""
from typing import AsyncGenerator
import os
from app.infra.repository import Repository as MemRepository
from app.infra.sql_repository import SQLRepository
from app.core.events import EventBus
from app.services.ai_analyzer import AIAnalyzer
from app.core.engine import BotManager
from app.infra.deriv.client import DerivClient
from app.core.risk import RiskManager
from app.config import get_settings

_repo = None
_manager = None
_settings = None


def get_repository():
    global _repo
    if _repo is None:
        settings = get_settings()
        use_sql = settings.MULTIBOT_USE_SQLITE or os.getenv("MULTIBOT_USE_SQLITE", "false").lower() in ("1", "true", "yes")
        if use_sql:
            _repo = SQLRepository(settings.MULTIBOT_DB_PATH or os.getenv("MULTIBOT_DB_PATH", None))
        else:
            _repo = MemRepository()
    return _repo


def get_bot_manager() -> BotManager:
    global _manager
    if _manager is None:
        # criar event bus e ai analyzer singletons e injetar no manager
        event_bus = get_event_bus()
        ai = get_ai_analyzer()
        # iniciar escuta da AI (não bloqueante)
        try:
            import asyncio
            asyncio.create_task(ai.start_listening(event_bus))
        except Exception:
            pass
        settings = get_settings()
        _manager = BotManager(repository=get_repository(), deriv_client=DerivClient(token=settings.DERIV_API_KEY, simulate=settings.SIMULATOR_ENABLED), risk_manager=RiskManager(), event_bus=event_bus)
    return _manager


def get_event_bus() -> EventBus:
    global _event_bus
    if _event_bus is None:
        _event_bus = EventBus()
    return _event_bus


def get_ai_analyzer() -> AIAnalyzer:
    global _ai_analyzer
    if _ai_analyzer is None:
        _ai_analyzer = AIAnalyzer()
    return _ai_analyzer


_event_store = None


def get_event_store():
    global _event_store
    if _event_store is None:
        from app.core.event_store import EventStore

        _event_store = EventStore()
        # subscrever armazenamento ao bus
        try:
            eb = get_event_bus()
            # registrar callback
            import asyncio

            asyncio.create_task(eb.subscribe("trade.executed", _event_store.on_event))
            asyncio.create_task(eb.subscribe("bot.started", _event_store.on_event))
            asyncio.create_task(eb.subscribe("bot.stopped", _event_store.on_event))
        except Exception:
            pass
    return _event_store
