import re
from urllib.parse import quote

def whatsapp_link(number, incident_id, lat, lon):
    """Return a wa.me link with a TEST message, or None for an invalid number. Nothing is stored or sent."""
    if not re.fullmatch(r"[6-9]\d{9}", (number or "").strip()):
        return None
    text = (f"TEST ONLY, not a real emergency. Jeevan 600 demo alert {incident_id}. "
            f"Call point location: https://maps.google.com/?q={lat:.6f},{lon:.6f}")
    return f"https://wa.me/91{number.strip()}?text={quote(text)}"
