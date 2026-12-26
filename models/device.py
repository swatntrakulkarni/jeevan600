from dataclasses import dataclass
@dataclass
class RoadsideDevice:
    device_id: str
    location_name: str
    latitude: float
    longitude: float
    status: str
    last_seen: str
