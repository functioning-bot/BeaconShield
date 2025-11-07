from __future__ import annotations

from datetime import datetime

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .schemas import ScenarioRequest, ScenarioResponse
from .services.analysis import analyze_scenario
from .services.planning import build_action_plan
from .services.simulation import generate_scenario
from .services.volunteering import assign_volunteers

app = FastAPI(title="BeaconShield API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["system"])
def healthcheck() -> dict[str, str]:
    return {"status": "ok", "timestamp": datetime.utcnow().isoformat()}


@app.post("/api/scenario", response_model=ScenarioResponse, tags=["scenario"])
def run_scenario(payload: ScenarioRequest) -> ScenarioResponse:
    settings = get_settings()

    try:
        scenario = generate_scenario(payload, seed=settings.simulation_seed)
        risk_summary, resource_needs = analyze_scenario(scenario)
        action_plan, comms = build_action_plan(scenario, risk_summary, resource_needs)
        assignments = assign_volunteers(scenario, resource_needs, settings.volunteer_pool_size)
    except RuntimeError as exc:  # pragma: no cover - defensive guard
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return ScenarioResponse(
        hazard=scenario.request.hazard,
        location=scenario.request.location,
        severity=scenario.request.severity,
        timestamp=scenario.timestamp.isoformat(),
        risk_summary=risk_summary,
        resource_needs=resource_needs,
        action_plan=action_plan,
        communication=comms,
        volunteer_assignments=assignments,
    )
