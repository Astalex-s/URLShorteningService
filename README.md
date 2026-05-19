# URL Shortener

A minimal, async URL shortening service built with **FastAPI** and **SQLite**.

## Features

- `POST /` — shorten any URL, returns a `short_id`
- `GET /{short_id}` — redirects (307) to the original URL
- `GET /` — web UI with copy-to-clipboard and local history
- Idempotent: re-shortening the same URL returns the same `short_id`
- Persistent storage via SQLite (no external database required)

## Stack

| Layer     | Technology                  |
|-----------|-----------------------------|
| Framework | FastAPI                     |
| Server    | Uvicorn                     |
| Storage   | SQLite via aiosqlite        |
| Runtime   | Python 3.12+                |

## Project Structure

```
app/
  main.py        # FastAPI application, routes
  database.py    # DB initialisation
  repository.py  # Async data-access layer
  models.py      # Pydantic request / response schemas
  shortener.py   # Short-ID generation (6-char base-62)
static/
  index.html     # Single-page UI
requirements.txt
README.md
```

## Quick Start

### 1. Create and activate a virtual environment

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the server

```bash
uvicorn app.main:app --reload
```

The service will be available at **http://127.0.0.1:8000**

## API Reference

### Shorten a URL

```http
POST /
Content-Type: application/json

{"url": "https://example.com/some/long/path"}
```

**Response `201 Created`**

```json
{"short_id": "abc123"}
```

### Redirect

```http
GET /{short_id}
```

**Response `307 Temporary Redirect`** → `Location: <original_url>`

Returns `404` if the `short_id` does not exist.

### Web UI

Open **http://127.0.0.1:8000** in your browser.

## Interactive API Docs

FastAPI auto-generates Swagger UI at **http://127.0.0.1:8000/docs**
