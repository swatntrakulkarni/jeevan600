from datetime import datetime, timezone
from app.hospital_selector import distance_km

def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def assign_ambulance(conn, incident_id):
    inc = conn.execute("SELECT * FROM incidents WHERE incident_id=?", (incident_id,)).fetchone()
    if not inc:
        raise ValueError("Unknown incident")
    if inc["ambulance_id"]:
        return {"assigned": False, "message": "An ambulance is already recorded for this incident."}
    sent = conn.execute("SELECT 1 FROM alerts WHERE incident_id=? AND status='FAILED'", (incident_id,)).fetchone()
    if sent:
        return {"assigned": False, "message": "Alert was not delivered. Escalate manually (call 112)."}
    rows = conn.execute("SELECT * FROM ambulances WHERE status='AVAILABLE'").fetchall()
    if not rows:
        return {"assigned": False, "message": "No demo ambulance is available."}
    row = min(rows, key=lambda r: distance_km(r, inc))
    # assumed: road = 1.3 x straight line, 40 km/h, 2 min turnout
    eta = round(2 + distance_km(row, inc) * 1.3 / 40 * 60, 1)
    now = _now()
    conn.execute("UPDATE ambulances SET status='ASSIGNED' WHERE id=?", (row["id"],))
    conn.execute("UPDATE incidents SET ambulance_id=?,dispatched_at=? WHERE incident_id=?", (row["id"], now, incident_id))
    conn.commit()
    return {"assigned": True, "ambulance": dict(row), "dispatched_at": now,
            "estimated_arrival_minutes": eta, "simulation": True}

def mark_arrived(conn, incident_id):
    row = conn.execute("SELECT ambulance_id, arrived_at FROM incidents WHERE incident_id=?", (incident_id,)).fetchone()
    if not row:
        raise ValueError("Unknown incident")
    if not row["ambulance_id"] or row["arrived_at"]:
        return False
    conn.execute("UPDATE incidents SET arrived_at=?, status='CLOSED' WHERE incident_id=?", (_now(), incident_id))
    conn.execute("UPDATE ambulances SET status='AVAILABLE' WHERE id=?", (row["ambulance_id"],))
    conn.commit()
    return True

def reset_fleet(conn):
    conn.execute("UPDATE ambulances SET status = CASE WHEN id=3 THEN 'BUSY' ELSE 'AVAILABLE' END")
    conn.commit()
