# JEEVAN 600 — Roadside Emergency Response Proof of Concept

**One press. Help moves within the first 600 seconds.**  
IIT Madras Road Safety Hackathon 2027 · Individual entry · Built by Swatantra Kulkarni

> **Safety boundary:** This is a software PoC only. Incidents, locations, hospitals, ambulances, ETAs, acknowledgements, device health, cellular and LoRa behaviour are simulated. It does not contact 112, any control room, hospital, ambulance, police, fire service or real device. Do not use it to request emergency help. In Telangana, call 112 for a real emergency.

## 1. Theme and problem
Road crashes require rapid communication, location identification and coordination among responders. Fragmented information and unreliable connectivity can complicate the early response. Jeevan 600 explores a roadside SOS workflow that records an incident and demonstrates a coordinated response sequence, including a fallback-network concept.

## 2. Solution overview
Jeevan 600 is a local, browser-based demonstration for hackathon reviewers. A simulated roadside call point initiates an incident record. The software then demonstrates:
- Unique incident ID and timestamp creation.
- Transparent rule-based incident categorisation (not clinical triage).
- Cellular / LoRa route-selection simulation.
- Parallel alert records for control room, ambulance, hospital, police and fire/rescue.
- Ranking of fictional sample hospitals and a human-operator override.
- Dispatcher-confirmed assignment of the nearest free demo ambulance, with a distance-based illustrative ETA.
- Optional TEST family alert: a ready-to-send WhatsApp message with the call point location (sent by the user, number not stored).
- Device self-test, incident analytics and CSV evidence export.

Primary PoC users: a reviewer or operator evaluating the proposed workflow. No public operational use is supported.

## 3. How it works / architecture
```text
Simulated roadside call point
          |
          v
SOS intake + unique incident ID
          |
          v
Rule-based categorisation (explainable rules)
          |
          v
Network route simulator (cellular / LoRa)
          |
          +------> Simulated multi-agency alert log
          |
          +------> Sample hospital ranking + operator override
          |
          +------> Dispatcher assigns nearest free ambulance
          |
          v
SQLite incident / alert records → Analytics + CSV export
```

**Technology:** Python, Streamlit, SQLite, Pandas, Plotly. The application runs locally; ngrok is optional for a temporary public judging/demo link and is not required for local operation.

## 4. Setup and run
Requirements: Python 3.10 or newer.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS / Linux: source .venv/bin/activate
pip install -r requirements.txt
python run.py --init-db
streamlit run app/dashboard.py
```

Open the local URL printed by Streamlit (normally `http://localhost:8501`). The home page displays application and local-database status. `ONLINE` means the page and local SQLite query are responding; it does **not** mean external emergency services are connected.

To expose a temporary demo URL from a hosted notebook, configure ngrok separately. Never publish an authtoken in the repository or screenshots. A public demo has no production authentication; use fictional data only.

## 5. Data / components
This PoC is software-only; there is no physical hardware in this repository. Sample CSV data and SQLite seed records are fictional. No external dataset, trained model, paid API or live service is required. The deterministic rules are implemented in `app/incident_engine.py`.

## 6. Results, tests and failure conditions
Run automated tests:

```bash
python -m unittest discover -s tests -v
```

The repository includes unit tests for incident creation/rules, network alert failure behaviour, hospital ranking and ambulance assignment/exhaustion. 9 tests pass, including: no ambulance is dispatched when every channel fails, and an ambulance cannot be assigned twice. ETAs assume road distance 1.3 x straight line, 40 km/h and 2 min turnout.

Google Colab: run `colab_launcher.py` in one cell and upload this project as a ZIP.

The dashboard also supports demonstration scenarios for cellular availability, simulated LoRa fallback, delayed acknowledgement, ambulance unavailability and total channel failure. These are software simulations, not field-test results. No real-world response-time, accuracy, reliability or lives-saved claim is made. The phrase “600 seconds” is a design objective, not a measured or guaranteed outcome.

Known failure boundaries: all channels can be unavailable; no ambulance may be available in the sample fleet; sample facilities and travel times may not reflect reality; a browser or local database failure stops the PoC. There is no live connectivity, GPS, traffic routing, hardware, authentication, encryption or operational integration.

## 7. Demo and pitch links
- Live demo: **[Add the current temporary demo URL before submission]**. Temporary ngrok URLs can expire; verify the link immediately before sharing.
- Demo video: **[Add link]**.
- Pitch deck: **[Add link]**.

## 8. Team — who built what
**Swatantra Kulkarni — Individual / solo entry.** Project concept, software architecture, implementation, sample data, testing, documentation and demonstration. No additional team members are claimed.

## Repository map
- `app/` — Streamlit dashboard and workflow modules.
- `database/` — SQLite schema, initialization and sample data.
- `models/` — incident, hospital, ambulance and device models.
- `services/` — location, response and notification abstractions.
- `tests/` — automated unit tests.
- `docs/` — architecture, workflow, limitations, responsible AI and data dictionary.
- `sample_data/` — fictional CSV examples.
- `assets/` — architecture diagram and illustrative UI asset.

## Responsible AI and future work
The classifier is deterministic rule logic, not machine learning, medical diagnosis or validated triage. Absence of a keyword does not imply an incident is safe. Human emergency professionals must make operational decisions. Before any real deployment, the project would need responder-led requirements validation, hardware and network testing, authorised integrations, privacy and security controls, clinical/safety governance, and supervised field trials.
