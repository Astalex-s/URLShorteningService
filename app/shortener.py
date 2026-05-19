import secrets
import string

_ALPHABET = string.ascii_letters + string.digits
_ID_LENGTH = 6


def generate_short_id() -> str:
    return "".join(secrets.choice(_ALPHABET) for _ in range(_ID_LENGTH))
