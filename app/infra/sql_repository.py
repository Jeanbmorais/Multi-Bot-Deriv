"""Repository assíncrono usando aiosqlite para persistência leve.

Cria tabela `bots` com colunas: id TEXT PRIMARY KEY, config TEXT, state TEXT
Armazena JSON como texto.
"""
import json
import aiosqlite
from typing import Optional, Dict, Any
import os


class SQLRepository:
    def __init__(self, db_path: Optional[str] = None):
        self.db_path = db_path or os.getenv("MULTIBOT_DB_PATH", "./multibot.db")
        self._init_task = None

    async def _ensure(self):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS bots (
                    id TEXT PRIMARY KEY,
                    config TEXT,
                    state TEXT
                )
                """
            )
            await db.commit()

    async def save_bot_config(self, bot_id: str, config: Dict[str, Any]):
        await self._ensure()
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("REPLACE INTO bots (id, config) VALUES (?, ?)", (bot_id, json.dumps(config)))
            await db.commit()

    async def load_bot_config(self, bot_id: str) -> Optional[Dict[str, Any]]:
        await self._ensure()
        async with aiosqlite.connect(self.db_path) as db:
            cur = await db.execute("SELECT config FROM bots WHERE id = ?", (bot_id,))
            row = await cur.fetchone()
            if not row or not row[0]:
                return None
            return json.loads(row[0])

    async def save_bot_state(self, bot_id: str, state: Dict[str, Any]):
        await self._ensure()
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("UPDATE bots SET state = ? WHERE id = ?", (json.dumps(state), bot_id))
            await db.commit()

    async def list_bots(self):
        await self._ensure()
        async with aiosqlite.connect(self.db_path) as db:
            cur = await db.execute("SELECT id FROM bots")
            rows = await cur.fetchall()
            return [r[0] for r in rows]
