import unittest
from models.incident import new_incident
from app.incident_engine import classify_incident

class IncidentTests(unittest.TestCase):
    def test_create(self):
        self.assertTrue(new_incident("CP1",17.4,78.4,"collision","HIGH").incident_id.startswith("J600-"))
    def test_bad_coordinates(self):
        with self.assertRaises(ValueError): new_incident("CP1",100,78,"x","LOW")
    def test_rules(self):
        self.assertEqual(classify_incident("unresponsive victim")["severity"],"CRITICAL")
        self.assertEqual(classify_incident("minor collision")["severity"],"MEDIUM")
