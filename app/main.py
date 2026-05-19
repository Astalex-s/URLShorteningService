from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.database import init_db
from app.models import ShortenRequest, ShortenResponse
from app import repository
from app.shortener import generate_short_id


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(title="URL Shortener", version="1.0.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/", include_in_schema=False)
async def ui() -> FileResponse:
    return FileResponse("static/index.html")


@app.post("/", status_code=201, response_model=ShortenResponse)
async def shorten_url(body: ShortenRequest) -> ShortenResponse:
    original_url = str(body.url)

    # Return existing short_id if this URL was already shortened
    existing = await repository.find_by_original_url(original_url)
    if existing:
        return ShortenResponse(short_id=existing)

    # Generate a unique short_id, retry on the rare collision
    for _ in range(5):
        short_id = generate_short_id()
        if not await repository.find_by_short_id(short_id):
            break
    else:
        raise HTTPException(status_code=500, detail="Could not generate a unique ID, please retry")

    await repository.save(short_id, original_url)
    return ShortenResponse(short_id=short_id)


@app.get("/{short_id}")
async def redirect(short_id: str) -> RedirectResponse:
    original_url = await repository.find_by_short_id(short_id)
    if not original_url:
        raise HTTPException(status_code=404, detail=f"Short ID '{short_id}' not found")
    return RedirectResponse(url=original_url, status_code=307)
