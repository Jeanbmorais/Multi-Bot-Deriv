"""TradingBot: ciclo de vida e loop principal.

Contém o stub da classe `TradingBot` com métodos async básicos.
"""
from typing import Any, Dict
import asyncio
from app.core.events import Event



class TradingBot:
    """Representa um bot de trading isolado.

    API mínima:
    - start()
    - stop()
    - status (propriedade)
    - apply_config(config)
    - save_state()
    """

    def __init__(self, bot_id: str, config: Dict[str, Any], strategy=None, deriv_client=None, risk_manager=None, repository=None, event_bus=None):
        self.bot_id = bot_id
        self.config = config
        self.strategy = strategy
        self.deriv_client = deriv_client
        self.risk_manager = risk_manager
        self._task: asyncio.Task | None = None
        self._running = False
        self.state: Dict[str, Any] = {"pl": 0.0, "trades": []}
        self.repository = repository
        self.event_bus = event_bus

    async def start(self):
        """Inicia o loop principal do bot (stub)."""
        if self._running:
            return
        self._running = True
        # criar task que executa o loop; preservar referência para supervisão
        self._task = asyncio.create_task(self._run_loop())
        # emitir evento de status
        if self.event_bus:
            try:
                await self.event_bus.publish(Event(type="bot.started", bot_id=self.bot_id, payload={"config": self.config}))
            except Exception:
                pass

    async def stop(self):
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass

    async def _run_loop(self):
        """Loop principal que obtém ticks e solicita decisões à strategy.

        Implementação real deve lidar com reconexão, backoffs e checkpoints.
        """
        try:
            while self._running:
                # loop mínimo: pedir decisão da strategy se houver
                if self.strategy:
                    try:
                        decision = self.strategy.decide()
                        # ação de placeholder: registrar decisão nos trades
                        if decision and decision.get("action") in ("buy", "sell"):
                            trade = {**decision, "ts": asyncio.get_event_loop().time()}
                            self.state["trades"].append(trade)
                            # emitir evento de trade
                            if self.event_bus:
                                try:
                                    await self.event_bus.publish(Event(type="trade.executed", bot_id=self.bot_id, payload=trade))
                                except Exception:
                                    pass
                    except Exception:
                        pass
                await asyncio.sleep(1)
        except asyncio.CancelledError:
            pass
        finally:
            self._running = False
            # salvar checkpoint se houver repository
            if self.repository:
                try:
                    await self.save_state()
                except Exception:
                    pass
            # emitir evento de stopped
            if self.event_bus:
                try:
                    await self.event_bus.publish(Event(type="bot.stopped", bot_id=self.bot_id, payload={"state": self.state}))
                except Exception:
                    pass

    def status(self) -> Dict[str, Any]:
        return {"bot_id": self.bot_id, "running": self._running, "state": self.state}

    def apply_config(self, config: Dict[str, Any]):
        self.config.update(config)

    async def save_state(self):
        if self.repository:
            await self.repository.save_bot_state(self.bot_id, self.state)
