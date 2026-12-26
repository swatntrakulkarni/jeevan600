from dataclasses import dataclass
@dataclass
class Ambulance:
    id: int
    call_sign: str
    latitude: float
    longitude: float
    status: str
    capability: str
