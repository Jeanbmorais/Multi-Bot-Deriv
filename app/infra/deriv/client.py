"""DerivClient: cliente WebSocket com reconexão (stub).

Implementação assíncrona com hooks para enviar ordens e receber ticks.
"""
from typing import Any, Callable, Optional, Dict, Set
import asyncio
import random
import time


class DerivClient:
    """Cliente minimal para conectar ao Deriv via WebSocket.

    Implementação com loop de reconexão/backoff e suporte a callbacks de ticks.
    Este é um stub para desenvolvimento — trocar por implementação real
    baseada em `websockets` ou `aiohttp` para produção.
    """

    def __init__(self, token: Optional[str] = None, simulate: bool = True):
        self.token = token
        self._connected = False
        self._simulate = simulate
        self._tick_callbacks: Dict[str, Set[Callable[[dict], None]]] = {}
        self._worker: Optional[asyncio.Task] = None
        ```python
        """DerivClient: cliente WebSocket com reconexão (melhorias mínimas).

        Este stub adiciona:
        - exceção `WebSocketConnectionError`
        - `ensure_connected()` que realiza reconexões com backoff e jitter
        - `close()` para fechamento limpo
        Mantém o simulador de ticks para desenvolvimento.
        """
        from typing import Any, Callable, Optional, Dict, Set
        import asyncio
        import random
        import time
        import math
        from app.config import get_settings


        class WebSocketConnectionError(Exception):
            def __init__(self, message: str, retryable: bool = True, last_exception: Exception | None = None):
                super().__init__(message)
                self.retryable = retryable
                self.last_exception = last_exception


        class DerivClient:
            """Cliente minimal para conectar ao Deriv via WebSocket.

            Implementação simples de backoff/retry para conexões transitórias.
            """

            def __init__(self, token: Optional[str] = None, simulate: bool = True):
                settings = get_settings()
                self.token = token
                self._connected = False
                self._simulate = simulate
                self._tick_callbacks: Dict[str, Set[Callable[[dict], None]]] = {}
                self._worker: Optional[asyncio.Task] = None
                self._stop_event = asyncio.Event()
                self._retry_max = settings.WS_RETRY_MAX
                self._backoff_base = settings.WS_BACKOFF_BASE
                self._backoff_max = settings.WS_BACKOFF_MAX

            async def connect(self):
                """Estabelece conexão inicial; em falha levanta WebSocketConnectionError."""
                try:
                    # Em implementação real: abrir websocket aqui
                    self._connected = True
                    self._stop_event.clear()
                    if self._simulate and self._worker is None:
                        self._worker = asyncio.create_task(self._simulate_ticks())
                except Exception as exc:
                    raise WebSocketConnectionError("failed to connect to deriv", retryable=True, last_exception=exc)

            async def ensure_connected(self):
                """Garante que há uma conexão ativa; tenta reconectar com backoff se necessário."""
                if self._connected:
                    return

                attempt = 0
                while attempt < self._retry_max:
                    try:
                        await self.connect()
                        return
                    except WebSocketConnectionError as exc:
                        attempt += 1
                        if not exc.retryable:
                            raise
                        # backoff exponencial com jitter
                        backoff = min(self._backoff_base * (2 ** (attempt - 1)), self._backoff_max)
                        jitter = random.random() * 0.1 * backoff
                        await asyncio.sleep(backoff + jitter)

                raise WebSocketConnectionError("exceeded reconnect attempts", retryable=False)

            async def close(self):
                """Fecha a conexão e libera recursos."""
                self._connected = False
                self._stop_event.set()
                if self._worker:
                    self._worker.cancel()
                    try:
                        await self._worker
                    except asyncio.CancelledError:
                        pass
                    self._worker = None

            async def send_order(self, order: dict) -> dict:
                # Enviar ordem; retornar confirmação/erro — aqui simulação de latência
                await asyncio.sleep(0.05)
                return {"status": "ok", "order": order}

            def subscribe_ticks(self, symbol: str, callback: Callable[[dict], None]):
                s = self._tick_callbacks.setdefault(symbol, set())
                s.add(callback)

            def unsubscribe_ticks(self, symbol: str, callback: Callable[[dict], None]):
                if symbol in self._tick_callbacks:
                    self._tick_callbacks[symbol].discard(callback)

            async def _simulate_ticks(self):
                """Gera ticks simulados para desenvolvimento e dispara callbacks."""
                try:
                    while not self._stop_event.is_set():
                        # For each subscribed symbol, create a fake tick
                        for symbol, callbacks in list(self._tick_callbacks.items()):
                            tick = {
                                "symbol": symbol,
                                "timestamp": time.time(),
                                "price": round(100 * random.random(), 5),
                            }
                            for cb in list(callbacks):
                                try:
                                    cb(tick)
                                except Exception:
                                    pass
                        await asyncio.sleep(0.5)
                except asyncio.CancelledError:
                    pass


        ```

