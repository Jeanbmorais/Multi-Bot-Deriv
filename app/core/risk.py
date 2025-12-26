"""RiskManager: controles e validações de risco."""

from typing import Dict, Any
import datetime
import math


class RiskManager:
    """Gerencia regras de risco básicas por bot.

    Funcionalidades mínimas:
    - Limite de perda diária
    - Limite máximo de martingale (multiplicador)
    - Check pré-ordem que retorna (allow: bool, reason: Optional[str])
    """

    def __init__(self, daily_loss_limit: float = 100.0, max_martingale_multiplier: float = 8.0):
        self.daily_loss_limit = daily_loss_limit
        self.max_martingale_multiplier = max_martingale_multiplier
        # tracking: {bot_id: {'date': date, 'loss': float}}
        self._daily: Dict[str, Dict[str, Any]] = {}

    def _today_key(self) -> str:
        return datetime.date.today().isoformat()

    def check_order(self, bot_id: str, bot_state: Dict[str, Any], order: Dict[str, Any]) -> (bool, str):
        """Verifica se ordem satisfaz regras de risco.

        Retorna tupla (allow, reason).
        """
        # 1) Verificar perda diária
        today = self._today_key()
        entry = self._daily.get(bot_id)
        if entry is None or entry.get("date") != today:
            self._daily[bot_id] = {"date": today, "loss": 0.0}

        loss = self._daily[bot_id]["loss"]
        if loss >= self.daily_loss_limit:
            return False, "daily loss limit reached"

        # 2) martingale cap: se existe multiplicador no estado
        last_multiplier = bot_state.get("martingale_multiplier", 1)
        if last_multiplier and last_multiplier > self.max_martingale_multiplier:
            return False, "martingale multiplier exceeds limit"

        # 3) stake sanity
        stake = order.get("size") or order.get("stake") or 0
        if stake <= 0 or math.isnan(float(stake)):
            return False, "invalid stake"

        return True, "ok"

    def update_on_trade(self, bot_id: str, profit_loss: float):
        """Atualiza contadores de risco com P/L resultante de um trade.

        profit_loss: positivo = lucro, negativo = perda
        """
        today = self._today_key()
        entry = self._daily.get(bot_id)
        if entry is None or entry.get("date") != today:
            self._daily[bot_id] = {"date": today, "loss": 0.0}
            entry = self._daily[bot_id]

        if profit_loss < 0:
            entry["loss"] += abs(profit_loss)

