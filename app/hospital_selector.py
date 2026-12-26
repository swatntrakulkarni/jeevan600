import math

def distance_km(a, b):
    dy = (a["latitude"] - b["latitude"]) * 111
    dx = (a["longitude"] - b["longitude"]) * 111 * math.cos(math.radians(a["latitude"]))
    return math.hypot(dx, dy)

def recommend_hospitals(conn, severity="HIGH", origin=None):
    ranked = []
    for h in conn.execute("SELECT * FROM hospitals").fetchall():
        fit = bool(h["trauma_capable"])
        penalty = 0 if fit else (30 if severity in {"HIGH","CRITICAL"} else 5)
        minutes = (round(distance_km(h, origin) * 1.3 / 40 * 60, 1) if origin is not None
                   else h["base_travel_minutes"])
        ranked.append({**dict(h),"estimated_minutes":minutes,"trauma_fit":fit,"score":minutes+penalty})
    return sorted(ranked,key=lambda x:(x["score"],x["estimated_minutes"]))

def select_hospital(conn, hospital_id):
    if not conn.execute("SELECT 1 FROM hospitals WHERE id=?",(hospital_id,)).fetchone():
        raise ValueError("Unknown hospital")
    return hospital_id
