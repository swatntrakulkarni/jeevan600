import unittest,tempfile
from pathlib import Path
from database.initialize_db import initialize,get_connection
from app.sos_activation import activate_sos
from app.ambulance_dispatch import assign_ambulance

class DispatchTests(unittest.TestCase):
    def test_assign_and_exhaust(self):
        with tempfile.TemporaryDirectory() as td:
            db=Path(td)/"t.db"; initialize(db); c=get_connection(db)
            i=activate_sos(c,"CP1",17.4,78.4,"collision","HIGH")
            self.assertTrue(assign_ambulance(c,i.incident_id)["assigned"])
            c.execute("UPDATE ambulances SET status='BUSY'"); c.commit()
            self.assertFalse(assign_ambulance(c,i.incident_id)["assigned"])
            c.close()
