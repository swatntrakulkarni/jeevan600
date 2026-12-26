import sqlite3
from pathlib import Path
from database.sample_data import HOSPITALS, AMBULANCES, DEVICES

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "database" / "jeevan_600.db"

def get_connection(path=None):
    db = Path(path) if path else DB_PATH
    db.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    return conn

def initialize(path=None):
    conn = get_connection(path)
    try:
        conn.executescript((ROOT / "database" / "schema.sql").read_text(encoding="utf-8"))
        conn.executemany("INSERT OR IGNORE INTO hospitals VALUES (?,?,?,?,?,?,?)", HOSPITALS)
        conn.executemany("INSERT OR IGNORE INTO ambulances VALUES (?,?,?,?,?,?)", AMBULANCES)
        conn.executemany("INSERT OR IGNORE INTO devices VALUES (?,?,?,?,?,?)", DEVICES)
        conn.commit()
    finally:
        conn.close()
    return Path(path) if path else DB_PATH
