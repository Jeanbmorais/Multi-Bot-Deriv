"""Pydantic schemas para bots (stubs)."""
from pydantic import BaseModel
from typing import Optional, Dict, Any


class BotConfig(BaseModel):
    name: str
    strategy: str
    stake: float = 1.0
    asset: str = "R_100"
    max_daily_loss: Optional[float] = None
    extra: Optional[Dict[str, Any]] = None


class BotStatus(BaseModel):
    bot_id: str
    running: bool
    state: Dict[str, Any]
