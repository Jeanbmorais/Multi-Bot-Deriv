"""Rotas para gerenciamento de bots (stubs).

Endpoints mínimos:
- POST /bots
- GET /bots
- GET /bots/{id}
- POST /bots/{id}/start
- POST /bots/{id}/stop
"""
from fastapi import APIRouter, HTTPException, Depends
from typing import Any, List
from app.api.dependencies import get_bot_manager, get_repository
from app.api.schemas.bot import BotConfig, BotStatus

router = APIRouter()


@router.post("/bots", response_model=dict)
async def create_bot(payload: BotConfig, manager=Depends(get_bot_manager)):
    try:
        bot_id = await manager.create_bot(payload.dict())
        return {"bot_id": bot_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/bots", response_model=List[str])
async def list_bots(manager=Depends(get_bot_manager)):
    return manager.list_bots()


@router.get("/bots/{bot_id}", response_model=BotStatus)
async def get_bot(bot_id: str, manager=Depends(get_bot_manager)):
    try:
        status = manager.get_status(bot_id)
        return BotStatus(**status)
    except KeyError:
        raise HTTPException(status_code=404, detail="bot not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/bots/{bot_id}/start")
async def start_bot(bot_id: str, manager=Depends(get_bot_manager)):
    try:
        await manager.start_bot(bot_id)
        return {"status": "starting"}
    except KeyError:
        raise HTTPException(status_code=404, detail="bot not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/bots/{bot_id}/stop")
async def stop_bot(bot_id: str, manager=Depends(get_bot_manager)):
    try:
        await manager.stop_bot(bot_id)
        return {"status": "stopping"}
    except KeyError:
        raise HTTPException(status_code=404, detail="bot not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

