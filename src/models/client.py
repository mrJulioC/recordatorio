from dataclasses import dataclass
from typing import Optional
from datetime import datetime

@dataclass
class Client:
    phone: str
    name: Optional[str] = None
    address: Optional[str] = None
    location: Optional[str] = None
    equipment: Optional[str] = None
    exec_at: Optional[datetime] = None
    has_images: bool = False
