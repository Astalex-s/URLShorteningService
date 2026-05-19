"""Short ID generation using a cryptographically secure random source."""

import secrets
import string

# 62 characters: a-z, A-Z, 0-9 — no special chars so IDs are URL-safe
_ALPHABET = string.ascii_letters + string.digits

# 6 chars gives 62^6 ≈ 56 billion unique combinations
_ID_LENGTH = 6


def generate_short_id() -> str:
    # secrets.choice uses the OS CSPRNG, making IDs unpredictable
    return "".join(secrets.choice(_ALPHABET) for _ in range(_ID_LENGTH))
