from __future__ import annotations
import os, ssl
from typing import Optional, Dict, Any, List, Tuple
from dotenv import load_dotenv
import pg8000

load_dotenv()

def _conn_params() -> Dict[str, Any]:
    ctx = ssl.create_default_context()
    if os.getenv("NEON_SSL", "require").lower() in ("require","true","1"):
        ctx.check_hostname = True
        ctx.verify_mode = ssl.CERT_REQUIRED
    return {
        "user": os.getenv("NEON_USER"),
        "password": os.getenv("NEON_PASSWORD"),
        "host": os.getenv("NEON_HOST"),
        "database": os.getenv("NEON_DB"),
        "port": int(os.getenv("NEON_PORT", "5432")),
        "ssl_context": ctx,
    }

def get_conn():
    return pg8000.native.Connection(**_conn_params())

def get_user(username: str) -> Optional[Dict[str, Any]]:
    with get_conn() as con:
        rows = con.run("SELECT id, username, password_hash, can_edit FROM users WHERE username=:u", {"u": username})
        if not rows: return None
        id_, user, pwh, edit = rows[0]
        return {"id": id_, "username": user, "password_hash": pwh, "can_edit": bool(edit)}

def upsert_client(c: Dict[str, Any]) -> None:
    sql = """
    INSERT INTO clients (phone, name, address, location, equipment, exec_at, has_images, updated_at)
    VALUES (:phone,:name,:address,:location,:equipment,:exec_at,:has_images, NOW())
    ON CONFLICT (phone) DO UPDATE SET
      name=EXCLUDED.name,
      address=EXCLUDED.address,
      location=EXCLUDED.location,
      equipment=EXCLUDED.equipment,
      exec_at=EXCLUDED.exec_at,
      has_images=EXCLUDED.has_images,
      updated_at=NOW();
    """
    with get_conn() as con:
        con.run(sql, c)

def get_client(phone: str) -> Optional[Dict[str, Any]]:
    with get_conn() as con:
        rows = con.run("""SELECT phone, name, address, location, equipment, exec_at, has_images
                          FROM clients WHERE phone=:p""", {"p": phone})
        if not rows: return None
        phone, name, address, location, equipment, exec_at, has_images = rows[0]
        return {"phone": phone, "name": name, "address": address, "location": location,
                "equipment": equipment, "exec_at": exec_at, "has_images": bool(has_images)}

def list_attachments(phone: str) -> List[Tuple[int,str,str]]:
    with get_conn() as con:
        rows = con.run("""SELECT id, filename, mime_type FROM attachments
                          WHERE phone=:p ORDER BY created_at DESC""", {"p": phone})
        return [(r[0], r[1], r[2]) for r in rows]

def save_attachment(phone: str, filename: str, mime_type: str, data: bytes) -> None:
    with get_conn() as con:
        con.run("""INSERT INTO attachments (phone, filename, mime_type, data)
                   VALUES (:p,:f,:m,:d)""", {"p": phone, "f": filename, "m": mime_type, "d": data})
        con.run("UPDATE clients SET has_images=TRUE, updated_at=NOW() WHERE phone=:p", {"p": phone})

def get_attachment_data(att_id: int):
    with get_conn() as con:
        rows = con.run("""SELECT filename, mime_type, data FROM attachments WHERE id=:i""", {"i": att_id})
        if not rows: return None
        return rows[0]
