"""Pydantic schemas for request and response payloads."""

from pydantic import BaseModel, HttpUrl


# Body accepted by POST /
# Pydantic validates that `url` is a well-formed absolute URL (e.g. https://...)
class ShortenRequest(BaseModel):
    url: HttpUrl


# Body returned on successful shortening (HTTP 201)
class ShortenResponse(BaseModel):
    short_id: str  # 6-character base-62 identifier, e.g. "aB3xZ9"
