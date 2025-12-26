"""Strategy base (interface).

Defina `on_tick` e `decide` como pontos de extensão.
"""
from typing import Any, Dict, Optional


class Strategy:
    """Interface mínima para estratégias.

    - on_tick(tick): consumir dados de mercado
    - decide() -> {'action': 'buy'|'sell'|'hold', 'size': float}
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}

    def on_tick(self, tick: Dict[str, Any]):
        raise NotImplementedError()

    def decide(self) -> Dict[str, Any]:
        raise NotImplementedError()
