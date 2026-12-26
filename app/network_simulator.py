def choose_channel(cellular_available=True, lora_available=True):
    if cellular_available:
        return {"channel":"CELLULAR (SIMULATED)","delivered":True,
                "note":"Primary route selected; no real message transmitted."}
    if lora_available:
        return {"channel":"LoRa (SIMULATED)","delivered":True,
                "note":"Fallback simulated; no LoRa radio hardware used."}
    return {"channel":"NONE","delivered":False,
            "note":"All demo channels unavailable; manual escalation required."}
