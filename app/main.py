"""FastAPI application: route definitions and application lifecycle."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.database import init_db
from app.models import ShortenRequest, ShortenResponse
from app import repository
from app.shortener import generate_short_id


# Run database migrations once at startup, then yield control to the app
@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(title="URL Shortener", version="1.0.0", lifespan=lifespan)

# Serve files from the /static directory (CSS, JS, images if needed in the future)
app.mount("/static", StaticFiles(directory="static"), name="static")


# Excluded from OpenAPI schema — this is a browser-facing page, not an API endpoint
@app.get("/", include_in_schema=False)
async def ui() -> FileResponse:
    """Serve the single-page web UI."""
    return FileResponse("static/index.html")


@app.post("/", status_code=201, response_model=ShortenResponse)
async def shorten_url(body: ShortenRequest) -> ShortenResponse:
    """Shorten a URL and return its short_id.

    If the same URL was shortened before, the existing short_id is returned
    (idempotent behaviour — no duplicate rows are created).
    """
    original_url = str(body.url)

    # Return existing short_id if this URL was already shortened
    existing = await repository.find_by_original_url(original_url)
    if existing:
        return ShortenResponse(short_id=existing)

    # Generate a unique short_id; retry up to 5 times on the rare hash collision
    for _ in range(5):
        short_id = generate_short_id()
        if not await repository.find_by_short_id(short_id):
            break
    else:
        # All 5 candidates collided — extremely unlikely in normal operation
        raise HTTPException(status_code=500, detail="Could not generate a unique ID, please retry")

    await repository.save(short_id, original_url)
    return ShortenResponse(short_id=short_id)


@app.get("/{short_id}")
async def redirect(short_id: str) -> RedirectResponse:
    """Look up short_id and redirect the client to the original URL.

    Returns 307 Temporary Redirect so that browsers and HTTP clients
    always re-check the mapping (as opposed to caching a 301).
    """
    original_url = await repository.find_by_short_id(short_id)
    if not original_url:
        raise HTTPException(status_code=404, detail=f"Short ID '{short_id}' not found")
    return RedirectResponse(url=original_url, status_code=307)
