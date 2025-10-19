from plyer import notification
def toast_ok(msg: str):
    try:
        notification.notify(title="Recordatorio", message=msg, timeout=3)
    except Exception:
        print(f"[TOAST] {msg}")
