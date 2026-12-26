from app.alert_manager import send_parallel_alerts
from app.hospital_selector import recommend_hospitals
from app.ambulance_dispatch import assign_ambulance

def coordinate_response(conn, incident_id, severity, cellular=True, lora=True, delayed_recipient=None):
    return {"alerts":send_parallel_alerts(conn,incident_id,cellular,lora,delayed_recipient),
            "hospitals":recommend_hospitals(conn,severity),
            "ambulance":assign_ambulance(conn,incident_id)}
