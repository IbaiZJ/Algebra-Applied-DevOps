from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

_hasher = PasswordHasher()

# Verified when the username does not exist, so that both cases take a similar time
# and the response does not reveal which usernames are valid.
UNKNOWN_ACCOUNT_HASH = _hasher.hash("no account uses this password")


def hash_password(password: str) -> str:
    """Return a salted Argon2id hash. The same password gives a different hash every time."""
    return _hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return _hasher.verify(password_hash, password)
    except VerificationError, InvalidHashError:
        return False
