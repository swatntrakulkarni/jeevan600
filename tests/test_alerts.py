import unittest,tempfile
from pathlib import Path
from database.initialize_db import initialize,get_connection
from app.sos_activation import activate_sos
from app.alert_manager import send_parallel_alerts,RECIPIENTS

class AlertTests(unittest.TestCase):
    def test_alerts_and_network_failure(self):
        with tempfile.TemporaryDirectory() as td:
            db=Path(td)/"test.db"; initialize(db); c=get_connection(db)
            i=activate_sos(c,"CP1",17.4,78.4,"collision","HIGH")
            result=send_parallel_alerts(c,i.incident_id,False,False)
            self.assertEqual(len(result["alerts"]),len(RECIPIENTS))
            self.assertTrue(all(x["status"]=="FAILED" for x in result["alerts"]))
            c.close()
