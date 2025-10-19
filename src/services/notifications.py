from __future__ import annotations
from datetime import datetime, timedelta, time
from typing import Dict, Any, List
try:
    from zoneinfo import ZoneInfo
    TZ = ZoneInfo("America/Panama")
except Exception:
    TZ = None
from threading import Timer
from plyer import notification
from services.neon_integration import get_client  # opcional; aquí no lo usamos

def _now():
    return datetime.now(TZ) if TZ else datetime.now()

def _local(d: datetime) -> datetime:
    if TZ and d.tzinfo is None:
        return d.replace(tzinfo=TZ)
    return d

def _at(run_at: datetime, title: str, msg: str):
    run_at = _local(run_at)
    delay = (run_at - _now()).total_seconds()
    if delay <= 0: return
    def fire():
        try:
            notification.notify(title=title, message=msg, timeout=10)
        except Exception:
            print(f"[NOTIF] {title} - {msg}")
    t = Timer(delay, fire); t.daemon = True; t.start()

def schedule_notifications():
    # Placeholder: normalmente listarías clientes desde Neon y programarías aquí.
    # Lo activamos tras login para demostrar la integración. Implementación completa
    # depende de cómo y cuándo recuperes 'exec_at' de cada cliente.
    print("[INFO] Notificaciones activadas (stub). Integra listado y programa 07:00 y día anterior.")
