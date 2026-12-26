from models.incident import new_incident

def activate_sos(conn, device_id, latitude, longitude, description, severity):
    item = new_incident(device_id, latitude, longitude, description, severity)
    conn.execute("INSERT INTO incidents (incident_id,device_id,activated_at,latitude,longitude,description,severity,status) VALUES (?,?,?,?,?,?,?,?)",
                 (item.incident_id,item.device_id,item.activated_at,item.latitude,item.longitude,
                  item.description,item.severity,item.status))
    conn.commit()
    return item
