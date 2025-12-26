"""Métricas simples para o sistema (Prometheus-friendly JSON)."""
from typing import Dict
import asyncio

_metrics_lock = asyncio.Lock()
_metrics: Dict[str, float] = {
    "bots_active": 0,
    "trades_total": 0,
    "pnl_total": 0.0,
}


async def inc(metric: str, amount: float = 1.0):
    async with _metrics_lock:
        _metrics[metric] = _metrics.get(metric, 0.0) + amount


async def set_metric(metric: str, value: float):
    async with _metrics_lock:
        _metrics[metric] = value


async def get_metrics() -> Dict[str, float]:
    async with _metrics_lock:
        return dict(_metrics)
