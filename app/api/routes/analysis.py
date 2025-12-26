"""Rotas para análises/insights gerados pela AIAnalyzer."""
from fastapi import APIRouter, Depends
from app.api.dependencies import get_ai_analyzer

router = APIRouter()


@router.get("/analysis")
async def get_analysis(ai = Depends(get_ai_analyzer)):
    insights = await ai.get_insights()
    return insights
