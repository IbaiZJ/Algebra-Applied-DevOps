import hashlib
import secrets


def new_token() -> str:
    """Return a random session token with 256 bits of entropy."""
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    """Return the value stored in the database, so that a leaked table contains no usable tokens.

    A fast hash is enough here: unlike a password, the token is random and cannot be guessed.
    """
    return hashlib.sha256(token.encode()).hexdigest()
