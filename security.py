import bcrypt

MIN_LENGTH = 8
MAX_BYTES = 72


def hash_password(password: str) -> str:
    if len(password) < MIN_LENGTH:
        raise ValueError("password must be at least 8 characters")
    pwd_bytes = password.encode("utf-8")
    if len(pwd_bytes) > MAX_BYTES:
        raise ValueError("password must be at most 72 bytes")
    return bcrypt.hashpw(pwd_bytes, bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, hashed: str) -> bool:
    pwd_bytes = password.encode("utf-8")
    if len(pwd_bytes) > MAX_BYTES:
        return False
    try:
        return bcrypt.checkpw(pwd_bytes, hashed.encode("utf-8"))
    except ValueError:
        return False
