def classify_incident(description, reported_indicators=None):
    """Rule-based demo categorisation only; not clinical triage or diagnosis."""
    text = (description or "").lower()
    terms = {str(x).lower() for x in (reported_indicators or [])}
    critical = {"unresponsive","trapped","multiple victims","fire","not breathing"}
    high = {"bleeding","head injury","collision","ejected","serious"}
    medium = {"pain","minor collision","fall"}
    if "minor collision" in text and not (terms & critical):
        level, why = "MEDIUM", "Configured moderate-risk indicator reported."
    elif terms & critical or any(x in text for x in critical):
        level, why = "CRITICAL", "Configured critical-risk indicator reported."
    elif terms & high or any(x in text for x in high):
        level, why = "HIGH", "Configured high-risk indicator reported."
    elif terms & medium or any(x in text for x in medium):
        level, why = "MEDIUM", "Configured moderate-risk indicator reported."
    else:
        level, why = "LOW", "No configured indicator detected; this does not establish safety."
    return {"severity": level, "rationale": why, "method": "RULE_BASED_DEMO"}
