"""Authentication primitives for the upcoming access-control integration."""
import hashlib
import hmac
import secrets

ROLES = {
    "guest": frozenset({"read", "report"}),
    "admin": frozenset({"read", "move", "create", "report", "users"}),
    "supervisor": frozenset({"read", "move", "create", "report"}),
    "warehouse": frozenset({"read", "move"}),
}

def hash_password(password: str) -> str:
    if len(password) < 12:
        raise ValueError("Password must contain at least 12 characters")
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=16384, r=8, p=1)
    return salt.hex() + ":" + digest.hex()

def verify_password(password: str, encoded: str) -> bool:
    try:
        salt, digest = encoded.split(":")
        actual = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=16384, r=8, p=1)
        return hmac.compare_digest(actual, bytes.fromhex(digest))
    except (ValueError, TypeError):
        return False

def new_session() -> tuple[str, str]:
    token = secrets.token_urlsafe(32)
    return token, session_digest(token)

def session_digest(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()

def permitted(role: str, permission: str) -> bool:
    return permission in ROLES.get(role, ())
