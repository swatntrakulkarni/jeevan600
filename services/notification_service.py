def notify(recipient, message):
    if not recipient or not message: raise ValueError("Recipient and message are required")
    return {"recipient":recipient,"message":message,"sent":False,"mode":"LOCAL_SIMULATION"}
