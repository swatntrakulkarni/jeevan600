import unittest,tempfile
from pathlib import Path
from database.initialize_db import initialize,get_connection
from app.hospital_selector import recommend_hospitals,select_hospital

class HospitalTests(unittest.TestCase):
    def test_rank_and_validate(self):
        with tempfile.TemporaryDirectory() as td:
            db=Path(td)/"t.db"; initialize(db); c=get_connection(db)
            self.assertTrue(recommend_hospitals(c,"CRITICAL")[0]["trauma_fit"])
            with self.assertRaises(ValueError): select_hospital(c,999)
            c.close()
