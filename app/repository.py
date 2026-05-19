"""Async data-access layer for the urls table."""

import aiosqlite
from app.database import DB_PATH


# Each function opens its own connection; aiosqlite handles thread safety internally.
# For higher traffic a shared connection pool (e.g. via a lifespan dependency) could
# be introduced without changing the function signatures.

async def find_by_short_id(short_id: str) -> str | None:
    """Return the original URL for the given short_id, or None if not found."""
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT original_url FROM urls WHERE short_id = ?", (short_id,)
        ) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else None


async def find_by_original_url(original_url: str) -> str | None:
    """Return an existing short_id for this URL, or None if it was never shortened."""
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT short_id FROM urls WHERE original_url = ?", (original_url,)
        ) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else None


async def save(short_id: str, original_url: str) -> None:
    """Persist a new short_id ↔ original_url mapping."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO urls (short_id, original_url) VALUES (?, ?)",
            (short_id, original_url),
        )
        await db.commit()
