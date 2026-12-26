import unittest, tempfile
from pathlib import Path
from database.initialize_db import initialize, get_connection
from app.sos_activation import activate_sos
from app.alert_manager import send_parallel_alerts
from app.ambulance_dispatch import assign_ambulance, mark_arrived

class SafetyTests(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        db = Path(self.td.name) / "t.db"; initialize(db); self.c = get_connection(db)
        self.i = activate_sos(self.c, "CP1", 17.421, 78.429, "collision", "HIGH").incident_id
    def tearDown(self):
        self.c.close(); self.td.cleanup()
    def test_no_dispatch_when_alert_failed(self):
        send_parallel_alerts(self.c, self.i, False, False)
        self.assertFalse(assign_ambulance(self.c, self.i)["assigned"])
    def test_nearest_once_then_released(self):
        self.assertEqual(assign_ambulance(self.c, self.i)["ambulance"]["call_sign"], "DEMO-BLS-02")
        self.assertFalse(assign_ambulance(self.c, self.i)["assigned"])
        self.assertTrue(mark_arrived(self.c, self.i))
        self.assertFalse(mark_arrived(self.c, self.i))
