# BeaconShield

BeaconShield is a local-first community crisis orchestration platform designed for hackathon-ready demonstrations. It fuses simulated multi-hazard data (wildfire, flood, extreme heat) with lightweight AI modules to surface risk insights, generate action plans, and draft communications for residents, responders, and volunteers.

## Features

- **Offline-friendly ingestion** – deterministic simulators mimic live feeds for three hazard types.
- **Analytics engine** – rule-based + statistical models compute risk scores and affected asset summaries.
- **AI action planner** – local `t5-small` model (configurable) drafts tailored response checklists and outreach messages.
- **Volunteer orchestration** – constraint-aware matcher assigns volunteers to needs based on skills and travel time.
- **Web dashboard** – single-page frontend for scenario selection, real-time risk visualization, and generated plans.

## Repository layout

```
BeaconShield/
├── backend/              # FastAPI application
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── schemas.py
│   │   └── services/
│   │       ├── __init__.py
│   │       ├── simulation.py
│   │       ├── analysis.py
│   │       ├── planning.py
│   │       └── volunteering.py
│   ├── requirements.txt
│   └── tests/
├── frontend/
│   ├── index.html
│   ├── styles.css
│   └── app.js
└── data/
    └── samples/          # Example scenario payloads for testing (wildfire, flood, heat)
```

## Quickstart

1. **Create virtual environment (Python 3.10+ recommended):**

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. **Install backend dependencies:**

   ```bash
   pip install -r backend/requirements.txt
   ```

   > The first run downloads the `t5-small` model weights (~240 MB) for offline reuse.

3. **Run the backend API:**

   ```bash
   uvicorn backend.app.main:app --reload --port 8000
   ```

4. **Open the frontend:**
   Use any static server (or open `frontend/index.html` directly) and point it at `http://localhost:8000`.

   Example using Python:

   ```bash
   python3 -m http.server 5173 --directory frontend
   ```

5. **Simulate scenarios:**
   Select a hazard type, severity, and optional parameters. BeaconShield streams generated risk metrics, action plans, and volunteer assignments.
   Sample payloads live under `data/samples/` if you want to replay preconfigured scenarios with `curl`:

   ```bash
   curl -X POST http://localhost:8000/api/scenario \
     -H "Content-Type: application/json" \
     -d @data/samples/wildfire_high.json | jq
   ```

## Demo workflow

1. Kick off a wildfire scenario at high severity.
2. Review the live incident dashboard as risk indicators update.
3. Trigger the AI planner to produce resident alerts, responder checklists, and volunteer deployments.
4. Export the generated after-action summary for documentation.

## Local AI configuration

- Default planner uses Hugging Face `t5-small`. To swap models, edit `backend/app/config.py` and provide the local path or identifier.
- If GPU acceleration is available, set `TORCH_DEVICE=cuda` in your environment.

## Testing

Basic service-level tests live under `backend/tests/`. Run them with:

```bash
pytest backend/tests -q
```

## License

MIT
