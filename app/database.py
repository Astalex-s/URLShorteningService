import aiosqlite
from pathlib import Path

DB_PATH = Path("urls.db")


async def init_db() -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS urls (
                short_id     TEXT PRIMARY KEY,
                original_url TEXT NOT NULL UNIQUE,
                created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.commit()
