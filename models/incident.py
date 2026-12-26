from dataclasses import dataclass
from datetime import datetime, timezone
import uuid

@dataclass
class Incident:
    incident_id: str
    device_id: str
    activated_at: str
    latitude: float
    longitude: float
    description: str
    severity: str
    status: str = "OPEN"

def new_incident(device_id, latitude, longitude, description, severity):
    if not device_id or not device_id.strip():
        raise ValueError("Device ID is required")
    if not (-90 <= float(latitude) <= 90 and -180 <= float(longitude) <= 180):
        raise ValueError("Invalid coordinates")
    if not description or not description.strip():
        raise ValueError("Description is required")
    if severity not in {"LOW", "MEDIUM", "HIGH", "CRITICAL"}:
        raise ValueError("Invalid severity")
    return Incident("J600-" + uuid.uuid4().hex[:10].upper(), device_id.strip(),
                    datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    float(latitude), float(longitude), description.strip(), severity)
