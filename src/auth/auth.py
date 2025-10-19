import bcrypt
from services.neon_integration import get_user

def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode(), password_hash.encode())
    except Exception:
        return False

def login(username: str, password: str):
    row = get_user(username)
    if not row: return None
    if not verify_password(password, row["password_hash"]):
        return None
    return {"username": row["username"], "can_edit": bool(row["can_edit"])}
