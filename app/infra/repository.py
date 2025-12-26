"""Repository simples para persistir bots e estado.

Implementação mínima que pode usar SQLite ou memória.
"""
from typing import Dict, Any


class Repository:
    def __init__(self, db_path: str | None = None):
        self.db_path = db_path
        self._bots: Dict[str, Dict[str, Any]] = {}

    async def save_bot_config(self, bot_id: str, config: Dict[str, Any]):
        self._bots[bot_id] = self._bots.get(bot_id, {})
        self._bots[bot_id]["config"] = config

    async def load_bot_config(self, bot_id: str) -> Dict[str, Any] | None:
        return self._bots.get(bot_id, {}).get("config")

    async def save_bot_state(self, bot_id: str, state: Dict[str, Any]):
        self._bots[bot_id] = self._bots.get(bot_id, {})
        self._bots[bot_id]["state"] = state

    async def list_bots(self):
        return list(self._bots.keys())
