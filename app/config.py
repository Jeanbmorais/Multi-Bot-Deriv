```python
from pydantic import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    DERIV_API_KEY: Optional[str] = None
    SIMULATOR_ENABLED: bool = True
    MULTIBOT_USE_SQLITE: bool = False
    MULTIBOT_DB_PATH: Optional[str] = None
    WS_RETRY_MAX: int = 6
    WS_BACKOFF_BASE: float = 1.0
    WS_BACKOFF_MAX: float = 30.0
    SHUTDOWN_TIMEOUT: float = 30.0
    LOG_LEVEL: str = "INFO"

    class Config:
        env_file = ".env"


_settings: Settings | None = None


def get_settings() -> Settings:
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings

```
