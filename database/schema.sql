CREATE TABLE IF NOT EXISTS incidents (
 incident_id TEXT PRIMARY KEY, device_id TEXT NOT NULL, activated_at TEXT NOT NULL,
 latitude REAL NOT NULL, longitude REAL NOT NULL, description TEXT NOT NULL,
 severity TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'OPEN',
 hospital_id INTEGER, ambulance_id INTEGER, dispatched_at TEXT, arrived_at TEXT, closed_at TEXT
);
CREATE TABLE IF NOT EXISTS alerts (
 id INTEGER PRIMARY KEY AUTOINCREMENT, incident_id TEXT NOT NULL, recipient TEXT NOT NULL,
 channel TEXT NOT NULL, status TEXT NOT NULL, sent_at TEXT NOT NULL, acknowledged_at TEXT,
 FOREIGN KEY(incident_id) REFERENCES incidents(incident_id)
);
CREATE TABLE IF NOT EXISTS hospitals (
 id INTEGER PRIMARY KEY, name TEXT NOT NULL, latitude REAL NOT NULL, longitude REAL NOT NULL,
 trauma_capable INTEGER NOT NULL, facilities TEXT NOT NULL, base_travel_minutes INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS ambulances (
 id INTEGER PRIMARY KEY, call_sign TEXT NOT NULL, latitude REAL NOT NULL, longitude REAL NOT NULL,
 status TEXT NOT NULL, capability TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS devices (
 device_id TEXT PRIMARY KEY, location_name TEXT NOT NULL, latitude REAL NOT NULL,
 longitude REAL NOT NULL, status TEXT NOT NULL, last_seen TEXT NOT NULL
);
