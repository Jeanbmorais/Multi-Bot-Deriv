"""Bootstrap FastAPI + inicialização do BotManager (scaffold).

Arquivo de entrada para desenvolvimento local com Uvicorn.
"""
from fastapi import FastAPI
from app.api.routes import bots
from app.api.routes import analysis
from app.api.routes import metrics
from app.api.routes import events
from app.api.dependencies import get_bot_manager, get_repository
from app.config import get_settings


def create_app() -> FastAPI:
    app = FastAPI(title="Multi-Bot-Deriv")
    app.include_router(bots.router)
    app.include_router(analysis.router)
    app.include_router(metrics.router)
    app.include_router(events.router)

    settings = get_settings()

    @app.on_event("startup")
    async def startup_event():
        # Inicializar singletons e conexões
        get_bot_manager()

    @app.on_event("shutdown")
    async def shutdown_event():
        # Graceful shutdown: parar bots, persistir estado
        manager = get_bot_manager()
        try:
            await manager.shutdown(timeout=settings.SHUTDOWN_TIMEOUT)
        except Exception:
            pass
        # fechar repository se suportado
        repo = get_repository()
        try:
            if repo and hasattr(repo, "close"):
                await repo.close()
        except Exception:
            pass

    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
