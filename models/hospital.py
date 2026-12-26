from dataclasses import dataclass
@dataclass
class Hospital:
    id: int
    name: str
    latitude: float
    longitude: float
    trauma_capable: bool
    facilities: str
    estimated_minutes: int
