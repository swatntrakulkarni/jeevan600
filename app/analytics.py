import pandas as pd

def incident_frame(conn):
    return pd.read_sql_query("SELECT * FROM incidents ORDER BY activated_at DESC",conn)

def alert_frame(conn):
    return pd.read_sql_query("SELECT * FROM alerts ORDER BY sent_at DESC",conn)

def response_metrics(conn):
    df = incident_frame(conn)
    if df.empty: return {"incidents":0,"open":0,"closed":0,"avg_activation_to_dispatch_seconds":None}
    df["activated_at"] = pd.to_datetime(df["activated_at"],utc=True)
    df["dispatched_at"] = pd.to_datetime(df["dispatched_at"],utc=True,errors="coerce")
    elapsed = (df["dispatched_at"]-df["activated_at"]).dt.total_seconds().dropna()
    return {"incidents":len(df),"open":int((df.status=="OPEN").sum()),
            "closed":int((df.status=="CLOSED").sum()),
            "avg_activation_to_dispatch_seconds":round(float(elapsed.mean()),1) if len(elapsed) else None}
