"""Engine / BotManager.

Define a assinatura básica de `BotManager` e um stub de implementação.

Responsabilidades mínimas:
- Gerenciar coleção de bots
- Criar / iniciar / parar bots
- Persistir estado via repository (injeção)
"""
from typing import Dict, Optional
import asyncio
import uuid
import importlib
from app.core.bot import TradingBot
from app.core.events import Event


class BotManager:
    """Gerencia várias instâncias de `TradingBot`.

    Implementação mínima com métodos assíncronos para criar, iniciar,
    parar e consultar status de bots. Persiste configuração via
    `repository` quando disponível.
    """

    def __init__(self, repository=None, deriv_client=None, risk_manager=None, event_bus=None):
        self._bots: Dict[str, TradingBot] = {}
        self._tasks: Dict[str, asyncio.Task] = {}
        self.repository = repository
        self.deriv_client = deriv_client
        self.risk_manager = risk_manager
        self.event_bus = event_bus

    async def create_bot(self, config: dict) -> str:
        bot_id = str(uuid.uuid4())
        # persistir config se houver repository
        if self.repository:
            try:
                await self.repository.save_bot_config(bot_id, config)
            except Exception:
                pass

        strategy = None
        strategy_name = config.get("strategy") if isinstance(config, dict) else None
        if strategy_name:
            strategy = self._load_strategy(strategy_name, config.get("strategy_config"))

        bot = TradingBot(bot_id=bot_id, config=config, strategy=strategy, deriv_client=self.deriv_client, risk_manager=self.risk_manager, repository=self.repository, event_bus=self.event_bus)
        self._bots[bot_id] = bot
        return bot_id

    def list_bots(self):
        return list(self._bots.keys())

    async def start_bot(self, bot_id: str) -> bool:
        bot = self._bots.get(bot_id)
        if not bot:
            raise KeyError("bot not found")
        if bot._running:
            return True

        # start and supervise
        await bot.start()
        task = asyncio.create_task(self._supervise(bot_id, bot))
        self._tasks[bot_id] = task
        # emitir evento de engine
        if self.event_bus:
            try:
                await self.event_bus.publish(Event(type="bot.manager.start", bot_id=bot_id, payload={}))
            except Exception:
                pass
        return True

    async def stop_bot(self, bot_id: str) -> bool:
        bot = self._bots.get(bot_id)
        if not bot:
            raise KeyError("bot not found")
        await bot.stop()
        task = self._tasks.pop(bot_id, None)
        if task and not task.done():
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass
        # persist final state
        if self.repository:
            try:
                await self.repository.save_bot_state(bot_id, bot.state)
            except Exception:
                pass
        # emitir evento de engine stop
        if self.event_bus:
            try:
                await self.event_bus.publish(Event(type="bot.manager.stop", bot_id=bot_id, payload={}))
            except Exception:
                pass
        return True

    def get_status(self, bot_id: str) -> dict:
        bot = self._bots.get(bot_id)
        if not bot:
            raise KeyError("bot not found")
        return bot.status()

    async def _supervise(self, bot_id: str, bot: TradingBot):
        """Supervisão: aguarda término do loop do bot e limpa estados."""
        try:
            # aguarda o _task interno do bot
            if bot._task:
                await bot._task
        except asyncio.CancelledError:
            pass
        finally:
            # salvar estado final
            if self.repository:
                try:
                    await self.repository.save_bot_state(bot_id, bot.state)
                except Exception:
                    pass
            # limpar entradas
            self._tasks.pop(bot_id, None)

    def _load_strategy(self, name: str, cfg: Optional[dict] = None):
        """Tentativa simples de carregar uma estratégia por módulo em `app.strategies`.

        Procura por `Strategy` ou por uma classe com sufixo 'Strategy'.
        Retorna uma instância ou None.
        """
        try:
            module = importlib.import_module(f"app.strategies.{name}")
        except Exception:
            return None

        klass = getattr(module, "Strategy", None)
        if not klass:
            # buscar primeira classe que termine com 'Strategy'
            for attr in dir(module):
                if attr.lower().endswith("strategy"):
                    candidate = getattr(module, attr)
                    if isinstance(candidate, type):
                        klass = candidate
                        break

        if not klass:
            return None

        try:
            return klass(cfg)
        except Exception:
            return None

    async def shutdown(self, timeout: float | None = None):
        """Realiza shutdown gracioso dos bots gerenciados.

        - chama `stop_bot` para cada bot e aguarda conclusão
        - fecha `deriv_client` e `repository` se suportados
        - cancela tasks não finalizadas após `timeout`
        """
        if timeout is None:
            timeout = 30.0

        # solicitar parada para todos os bots
        coros = []
        for bot_id in list(self._bots.keys()):
            try:
                coros.append(self.stop_bot(bot_id))
            except Exception:
                pass

        try:
            await asyncio.wait_for(asyncio.gather(*coros, return_exceptions=True), timeout=timeout)
        except asyncio.TimeoutError:
            # forçar cancelamento das tasks supervisores
            for t in list(self._tasks.values()):
                if not t.done():
                    t.cancel()

        # fechar client de mercado
        try:
            if self.deriv_client and hasattr(self.deriv_client, "close"):
                await self.deriv_client.close()
        except Exception:
            pass

        # fechar repository se suportar
        try:
            if self.repository and hasattr(self.repository, "close"):
                await self.repository.close()
        except Exception:
            pass

        # emitir evento de shutdown
        if self.event_bus:
            try:
                await self.event_bus.publish(Event(type="engine.shutdown", bot_id="", payload={}))
            except Exception:
                pass
