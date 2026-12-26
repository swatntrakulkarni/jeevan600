from datetime import datetime, timezone

def list_devices(conn):
    return [dict(r) for r in conn.execute("SELECT * FROM devices ORDER BY device_id").fetchall()]

def simulate_health_check(conn, device_id, healthy=True):
    status = "ONLINE" if healthy else "FAULT"
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    cur = conn.execute("UPDATE devices SET status=?,last_seen=? WHERE device_id=?",(status,now,device_id))
    conn.commit()
    if not cur.rowcount: raise ValueError("Unknown roadside device")
    return {"device_id":device_id,"status":status,"last_seen":now}
