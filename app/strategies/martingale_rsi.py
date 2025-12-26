"""Estratégia exemplo: Martingale básico com sinais de RSI (stub).

Implementação demonstrativa — não pronta para produção.
"""
from .base import Strategy
from typing import Dict, Any


class MartingaleRSIStrategy(Strategy):
    def __init__(self, config: Dict[str, Any] | None = None):
        super().__init__(config)
        self._last_tick = None

    def on_tick(self, tick: Dict[str, Any]):
        self._last_tick = tick

    def decide(self) -> Dict[str, Any]:
        # Placeholder: calcular RSI e sinal
        return {"action": "hold", "size": 0}
