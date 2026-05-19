"""SQLite database initialisation via aiosqlite."""

import aiosqlite
from pathlib import Path

# SQLite database file, created automatically on first run
DB_PATH = Path("urls.db")


async def init_db() -> None:
    """Create the urls table if it does not exist yet."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS urls (
                short_id     TEXT PRIMARY KEY,           -- 6-char base-62 identifier
                original_url TEXT NOT NULL UNIQUE,       -- UNIQUE prevents duplicate entries for the same URL
                created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.commit()
