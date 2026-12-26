from datetime import datetime, timezone
from app.network_simulator import choose_channel

RECIPIENTS = ["Emergency control room","Ambulance service","Hospital","Police patrol","Fire and rescue"]

def send_parallel_alerts(conn, incident_id, cellular=True, lora=True, delayed_recipient=None):
    route = choose_channel(cellular, lora)
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    result = []
    for recipient in RECIPIENTS:
        if not route["delivered"]:
            status, ack = "FAILED", None
        elif recipient == delayed_recipient:
            status, ack = "PENDING", None
        else:
            status, ack = "ACKNOWLEDGED (SIMULATED)", now
        conn.execute("INSERT INTO alerts (incident_id,recipient,channel,status,sent_at,acknowledged_at) VALUES (?,?,?,?,?,?)",
                     (incident_id,recipient,route["channel"],status,now,ack))
        result.append({"recipient":recipient,"channel":route["channel"],"status":status,"acknowledged_at":ack})
    conn.commit()
    return {"route":route,"alerts":result}
