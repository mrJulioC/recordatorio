import re
PHONE_RE = re.compile(r"^\d{7,15}$")
def is_valid_phone(s: str) -> bool:
    return bool(PHONE_RE.match(s or ""))
