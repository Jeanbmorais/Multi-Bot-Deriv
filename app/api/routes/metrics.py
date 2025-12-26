"""Endpoints de health e métricas."""
from fastapi import APIRouter
from app.core.metrics import get_metrics

router = APIRouter()


@router.get("/health")
async def health():
    return {"status": "ok"}


@router.get("/metrics")
async def metrics():
    data = await get_metrics()
    return data
