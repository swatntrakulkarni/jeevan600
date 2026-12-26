from pathlib import Path
import sys
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st
from services.family_alert import whatsapp_link
import plotly.express as px
import pandas as pd
from database.initialize_db import initialize, get_connection
from app.incident_engine import classify_incident
from app.sos_activation import activate_sos
from app.alert_manager import send_parallel_alerts
from app.hospital_selector import recommend_hospitals
from app.ambulance_dispatch import assign_ambulance, mark_arrived, reset_fleet
from app.device_monitor import list_devices, simulate_health_check
from app.analytics import incident_frame, alert_frame, response_metrics

st.set_page_config(page_title="Jeevan 600 | Emergency Response PoC", page_icon="🚨", layout="wide")

# --- Visual identity: navy + restrained gold ---
st.markdown("""
<style>
:root { --j600-navy:#07182E; --j600-navy2:#102B4C; --j600-gold:#D6AD55; --j600-cream:#F5F1E7; }
.stApp { background: linear-gradient(180deg,#07182E 0%,#0B1E35 235px,#F4F6F9 235px,#F4F6F9 100%); }
header[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 1.5rem; max-width: 1450px; }
.j600-hero { background:linear-gradient(110deg,#07182E,#15395D); border:1px solid #D6AD55; border-radius:18px; padding:25px 28px; color:#fff; margin-bottom:14px; box-shadow:0 10px 28px rgba(0,0,0,.18); }
.j600-kicker { color:#E6C77F; font-size:.78rem; letter-spacing:.18em; font-weight:800; }
.j600-title { font-size:2.25rem; line-height:1.1; font-weight:850; margin:.35rem 0; color:#fff; }
.j600-sub { color:#E7EDF5; font-size:1rem; }
.j600-pill { display:inline-block; border:1px solid #D6AD55; color:#F3D58D; border-radius:99px; padding:5px 12px; font-size:.76rem; font-weight:800; letter-spacing:.06em; }
.j600-call { background:#102B4C; border:1px solid #D6AD55; border-radius:13px; padding:14px 16px; color:#fff; min-height:105px; }
.j600-call small { color:#D9E2EF; }
.j600-call strong { color:#F0CC78; font-size:1.7rem; }
.j600-section { color:#102B4C; font-weight:800; font-size:1.15rem; margin:.35rem 0 .7rem; }
div[data-testid="stMetric"] { background:white; border:1px solid #DCE3EC; border-left:4px solid #D6AD55; padding:12px 14px; border-radius:10px; }
.stTabs [data-baseweb="tab-list"] { gap:8px; }
.stTabs [data-baseweb="tab"] { background:#E8EDF3; border-radius:8px 8px 0 0; padding:10px 16px; }
.stTabs [aria-selected="true"] { background:#102B4C !important; color:white !important; }
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] { background:#D6AD55; color:#07182E; border:0; font-weight:800; }
div[data-testid="stAlert"] { border-radius:10px; }
footer { visibility:hidden; }
</style>
""", unsafe_allow_html=True)

initialize()
conn = get_connection()

# A truthful health check: this only tests the local app process and local SQLite database.
try:
    conn.execute("SELECT 1").fetchone()
    database_ok = True
except Exception:
    database_ok = False

st.markdown("""
<div class="j600-hero">
  <div class="j600-kicker">ROAD SAFETY • RAPID RESPONSE • PROOF OF CONCEPT</div>
  <div class="j600-title">🚨 JEEVAN 600</div>
  <div class="j600-sub">One press. Help moves within the first 600 seconds.</div>
  <div style="margin-top:15px"><span class="j600-pill">SOFTWARE PoC</span>&nbsp;&nbsp;<span class="j600-pill">LOCAL DEMONSTRATION</span></div>
</div>
""", unsafe_allow_html=True)

# Emergency contacts are real public helplines, separate from the simulated PoC workflow.
st.markdown('<div class="j600-section">Emergency numbers — Telangana</div>', unsafe_allow_html=True)
c1, c2, c3, c4 = st.columns(4)
for col, number, label, note in [
    (c1, "112", "Unified emergency", "Police • Fire • Ambulance"),
    (c2, "108", "Ambulance", "Medical emergency"),
    (c3, "101", "Fire & rescue", "Fire / rescue"),
    (c4, "100", "Police", "Police assistance"),
]:
    with col:
        st.markdown(f'<div class="j600-call"><small>{label}</small><br><strong>{number}</strong><br><small>{note}</small></div>', unsafe_allow_html=True)
st.caption("These are real public helpline numbers. Jeevan 600 does not call or connect to them. In a real emergency in Telangana, call 112; do not use the demo button.")

# Visible runtime status so the presenter can prove the local app and DB are responding.
st.markdown('<div class="j600-section">Live prototype status</div>', unsafe_allow_html=True)
s1, s2, s3, s4 = st.columns(4)
s1.metric("Web application", "ONLINE", "This page is responding")
s2.metric("Local database", "ONLINE" if database_ok else "OFFLINE", "SQLite connection test")
s3.metric("Demo workflow", "READY", "Local simulation only")
s4.metric("External services", "NOT CONNECTED", "No live dispatch / GPS / radio")

if not database_ok:
    st.error("Local database health check failed. The dashboard cannot safely continue.")
    st.stop()

st.warning("JUDGES' NOTE — This is a software proof of concept. Incidents, GPS coordinates, hospitals, ambulance availability, ETAs, acknowledgements, cellular and LoRa behaviour are simulated. No real emergency message is sent and no ambulance is dispatched.")

tabs = st.tabs(["Mission Control", "Activate SOS", "Network & Devices", "Impact Analytics", "Architecture & Safety"])

with tabs[0]:
    st.markdown("### Mission control")
    m = response_metrics(conn)
    a, b, c, d = st.columns(4)
    a.metric("Incidents created", m["incidents"])
    b.metric("Open incidents", m["open"])
    c.metric("Closed incidents", m["closed"])
    d.metric("Avg. activation → dispatch", f'{m["avg_activation_to_dispatch_seconds"]} sec' if m["avg_activation_to_dispatch_seconds"] is not None else "—")
    df = incident_frame(conn)
    if df.empty:
        st.info("No demo incidents yet. Open **Activate SOS** and run a fictional scenario to populate the control room.")
    else:
        st.markdown("#### Incident register")
        st.dataframe(df, width="stretch", hide_index=True)
        chosen = st.selectbox("Inspect incident", df.incident_id.tolist())
        ir = conn.execute("SELECT * FROM incidents WHERE incident_id=?", (chosen,)).fetchone()
        x, y = st.columns(2)
        with x:
            st.markdown("#### Hospital decision support · sample data")
            ranked = recommend_hospitals(conn, ir["severity"], ir)
            st.dataframe(ranked, width="stretch", hide_index=True)
            if ranked:
                options = {f'{h["name"]} · illustrative {h["estimated_minutes"]} min': h["id"] for h in ranked}
                selected_label = st.selectbox("Human operator: select / override facility", list(options))
                if st.button("Save operator-selected facility"):
                    conn.execute("UPDATE incidents SET hospital_id=? WHERE incident_id=?", (options[selected_label], chosen))
                    conn.commit()
                    st.success("Operator selection saved in the local demo database.")
        with y:
            st.markdown("#### Multi-agency alert acknowledgements · simulated")
            alerts = alert_frame(conn)
            chosen_alerts = alerts[alerts.incident_id == chosen] if not alerts.empty else alerts
            if chosen_alerts.empty:
                st.info("No alert records for this incident.")
            else:
                st.dataframe(chosen_alerts, width="stretch", hide_index=True)
        bx, by = st.columns(2)
        with bx:
            if st.button("Assign next available demo ambulance", width="stretch"):
                r = assign_ambulance(conn, chosen)
                if r["assigned"]:
                    st.success(f'{r["ambulance"]["call_sign"]} assigned; illustrative ETA {r["estimated_arrival_minutes"]} min.')
                else:
                    st.error(r["message"])
        with by:
            if st.button("Record demo ambulance arrival", width="stretch"):
                if mark_arrived(conn, chosen):
                    st.success("Arrival recorded; ambulance is free again.")
                else:
                    st.error("No ambulance is on the way for this incident.")

with tabs[1]:
    st.markdown("### Simulated roadside SOS")
    st.info("Use fictional details only. This button creates a local test incident; it does not contact 112 or any responder.")
    scenarios = ["Serious accident — cellular available", "Minor accident", "No mobile connectivity — LoRa fallback", "Cellular failure — LoRa fallback", "Delayed acknowledgement", "No available ambulance", "All channels unavailable"]
    with st.form("sos_form"):
        scenario = st.selectbox("Choose a judge demonstration scenario", scenarios)
        devs = list_devices(conn)
        device = st.selectbox("Roadside call point", [x["device_id"] for x in devs])
        description = st.text_area("Fictional incident description", "Serious collision; reported bleeding.")
        lat = st.number_input("Latitude (demo only)", value=17.445000, format="%.6f")
        lon = st.number_input("Longitude (demo only)", value=78.405000, format="%.6f")
        contact = st.text_input("Family contact for a TEST WhatsApp alert (optional, 10-digit mobile, not stored)", max_chars=10)
        submitted = st.form_submit_button("🚨 Run simulated SOS workflow", type="primary", width="stretch")
    if submitted:
        if scenario == "Minor accident":
            description = "Minor collision; reported pain."
        elif scenario in scenarios[2:4] or scenario == "All channels unavailable":
            description = "Collision; reported bleeding."
        reset_fleet(conn)  # each scenario starts with the same demo fleet
        classified = classify_incident(description)
        incident = activate_sos(conn, device, lat, lon, description, classified["severity"])
        cellular = scenario not in scenarios[2:4] and scenario != "All channels unavailable"
        lora = scenario != "All channels unavailable"
        if scenario == "No available ambulance":
            conn.execute("UPDATE ambulances SET status='BUSY'")
            conn.commit()
        result = send_parallel_alerts(conn, incident.incident_id, cellular, lora,
                                      "Hospital" if scenario == "Delayed acknowledgement" else None)
        hospitals = recommend_hospitals(conn, incident.severity, {"latitude": lat, "longitude": lon})
        delivered = result["route"]["delivered"]
        free = conn.execute("SELECT COUNT(*) FROM ambulances WHERE status='AVAILABLE'").fetchone()[0]
        next_step = ("Alert NOT delivered: call 112" if not delivered else
                     f"{free} free: dispatcher assigns in Mission Control" if free else "No ambulance available: escalate")
        st.success(f"TEST INCIDENT CREATED: {incident.incident_id}")
        q1, q2, q3 = st.columns(3)
        q1.metric("Rule-based priority", incident.severity)
        q2.metric("Selected route", result["route"]["channel"])
        q3.metric("Free demo ambulances", free if delivered else 0)
        if not delivered:
            st.error("Alert NOT delivered on any channel.")
        if contact:
            link = whatsapp_link(contact, incident.incident_id, lat, lon)
            if link:
                st.link_button("Send TEST family alert on WhatsApp", link)
                st.caption("Opens WhatsApp with the message ready; you press send. A real system would send it automatically.")
            else:
                st.error("Enter a 10-digit Indian mobile number.")
        st.markdown("#### Response workflow trace")
        workflow = pd.DataFrame([
            {"Stage": "1 · SOS received", "Result": "Incident ID generated", "Mode": "SIMULATED"},
            {"Stage": "2 · Incident categorised", "Result": f'{incident.severity} · {classified["rationale"]}', "Mode": "RULE-BASED"},
            {"Stage": "3 · Network route", "Result": f'{result["route"]["channel"]} · {result["route"]["note"]}', "Mode": "SIMULATED"},
            {"Stage": "4 · Facility recommendation", "Result": hospitals[0]["name"] if hospitals else "No sample facility", "Mode": "SAMPLE DATA"},
            {"Stage": "5 · Dispatcher action", "Result": next_step, "Mode": "SIMULATED"},
            {"Stage": "6 · Agency notifications", "Result": f'{len(result["alerts"])} alert records created', "Mode": "SIMULATED"},
        ])
        st.dataframe(workflow, width="stretch", hide_index=True)
        st.markdown("#### Agency acknowledgement log")
        st.dataframe(result["alerts"], width="stretch", hide_index=True)
        st.caption("The 600-second phrase is the project's response-time design objective, not a measured or guaranteed response time. Current ETAs and acknowledgements are illustrative simulation outputs.")

with tabs[2]:
    st.markdown("### Network resilience & roadside device health")
    st.markdown("The PoC lets reviewers compare the selected software route under cellular and LoRa availability scenarios. No radio hardware or live network is connected.")
    devs = list_devices(conn)
    st.dataframe(devs, width="stretch", hide_index=True)
    if devs:
        target = st.selectbox("Select call-point device", [x["device_id"] for x in devs])
        healthy = st.toggle("Simulate device as healthy", value=True)
        if st.button("Run device self-test"):
            st.json(simulate_health_check(conn, target, healthy))
            st.rerun()
    st.markdown("#### Judge test plan")
    st.table(pd.DataFrame([
        ["Cellular available", "Primary route selected", "Run serious accident scenario"],
        ["Cellular unavailable", "LoRa fallback simulated", "Run no mobile connectivity scenario"],
        ["All channels unavailable", "Delivery failure represented", "Run all channels unavailable scenario"],
        ["Delayed acknowledgement", "One agency acknowledgement delayed", "Run delayed acknowledgement scenario"],
        ["No ambulance available", "Allocation failure represented", "Run no available ambulance scenario"],
    ], columns=["Test condition", "Expected demonstration", "How to test"]))

with tabs[3]:
    st.markdown("### Evidence & impact analytics")
    df = incident_frame(conn)
    af = alert_frame(conn)
    if df.empty:
        st.info("Run at least one fictional SOS scenario to unlock incident analytics.")
    else:
        total = len(df)
        acked = int(af.status.astype(str).str.startswith("ACKNOWLEDGED").sum()) if not af.empty else 0
        ack_rate = (100 * acked / len(af)) if not af.empty and len(af) else 0
        p1, p2, p3 = st.columns(3)
        p1.metric("Demo incidents", total)
        p2.metric("Simulated agency alerts", len(af))
        p3.metric("Simulated acknowledgement rate", f"{ack_rate:.1f}%")
        counts = df.groupby("severity").size().reset_index(name="incidents")
        st.plotly_chart(px.bar(counts, x="severity", y="incidents", title="Incidents by rule-based demo priority", color="severity"), width="stretch")
        if not af.empty:
            channel_counts = af.groupby(["channel", "status"]).size().reset_index(name="records")
            st.plotly_chart(px.bar(channel_counts, x="channel", y="records", color="status", barmode="group", title="Simulated alert delivery and acknowledgement outcomes"), width="stretch")
        st.download_button("Download incident evidence (CSV)", df.to_csv(index=False), "jeevan_600_incidents.csv", "text/csv")
        if not af.empty:
            st.download_button("Download alert evidence (CSV)", af.to_csv(index=False), "jeevan_600_alerts.csv", "text/csv")
        st.caption("These are counts from the local demo database, not real-world response performance or validated impact metrics.")

with tabs[4]:
    st.markdown("### Architecture, validation & responsible use")
    st.markdown("""
    **Prototype workflow**

    `Roadside SOS → Incident ID → Rule-based categorisation → Network route simulation → Multi-agency alert log → Sample hospital ranking → Demo ambulance assignment → Analytics`

    **What is implemented**
    - Streamlit user interface and SQLite incident store.
    - Deterministic, explainable keyword/rule categorisation (not a trained AI model).
    - Simulated cellular / LoRa route selection and agency alert records.
    - Sample hospital ranking and human-operator override.
    - Demo ambulance assignment, device self-test and CSV evidence export.
    - Automated unit tests included in the repository.

    **What is not implemented**
    - No live emergency call, SMS, WhatsApp, control-room, hospital or ambulance integration.
    - No live GPS, GIS routing, traffic-aware ETA, cellular modem or LoRa hardware.
    - No clinical triage, diagnosis, autonomous medical decision or validated AI model.
    - No production authentication, encryption, security certification or field validation.

    **Next validation milestones**
    1. Review workflow with emergency responders and trauma-care professionals.
    2. Build and bench-test an authenticated physical roadside SOS call point.
    3. Test cellular and LoRa hardware, backup power and connectivity failure modes.
    4. Obtain authorised integration agreements and conduct privacy / security review.
    5. Run supervised field trials and independently measure end-to-end response times.
    """)
    st.markdown("**Project owner:** Swatantra Kulkarni · **Entry:** Individual / solo · **Event:** IIT Madras Road Safety Hackathon 2027")
    st.caption("For a real emergency in Telangana, call 112. Jeevan 600 is a demonstration prototype and must never be used to request real assistance.")

st.divider()
st.caption(f"JEEVAN 600 · PoC build · Local database · Last page render: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')} · Demo only")
conn.close()
