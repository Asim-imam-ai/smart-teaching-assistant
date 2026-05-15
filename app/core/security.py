from __future__ import annotations
import bcrypt
from typing import Final

BCRYPT_ROUNDS: Final[int] = 12

def hash_password(password: str) -> str:


    if not password or not password.strip():
        raise ValueError("Password cannot be empty.")

    password_bytes = password.encode("utf-8")

    salt = bcrypt.gensalt(rounds=BCRYPT_ROUNDS)

    hashed_password = bcrypt.hashpw(password_bytes, salt)

    return hashed_password.decode("utf-8")


def verify_password(password: str, hashed_password: str) -> bool:

    if not password or not hashed_password:
        return False

    try:
        password_bytes = password.encode("utf-8")
        hashed_bytes = hashed_password.encode("utf-8")

        return bcrypt.checkpw(password_bytes, hashed_bytes)

    except ValueError:
        return False