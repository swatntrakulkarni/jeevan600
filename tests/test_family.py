import unittest
from services.family_alert import whatsapp_link

class FamilyAlertTests(unittest.TestCase):
    def test_link_and_bad_numbers(self):
        link = whatsapp_link("9000000000", "J600-X", 17.4, 78.4)
        self.assertTrue(link.startswith("https://wa.me/919000000000?text=TEST"))
        self.assertIsNone(whatsapp_link("112", "J600-X", 17.4, 78.4))
