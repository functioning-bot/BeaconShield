from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Tuple

import numpy as np

from ..schemas import HazardType, ScenarioRequest


@dataclass
class ScenarioData:
    request: ScenarioRequest
    timestamp: datetime
    metrics: Dict[str, float]
    descriptors: Dict[str, str]


def _base_rng(request: ScenarioRequest, seed: int) -> np.random.Generator:
    """Build a reproducible random generator per scenario."""

    hash_component = abs(hash((request.location.lower(), request.hazard.value))) % 10_000
    combined_seed = seed + hash_component
    return np.random.default_rng(combined_seed)


def _wildfire_metrics(request: ScenarioRequest, rng: np.random.Generator) -> Tuple[Dict[str, float], Dict[str, str]]:
    severity = request.severity
    area_burning = rng.normal(loc=severity * 600, scale=45)
    wind_speed = rng.normal(loc=25 * severity + 5, scale=4)
    humidity = max(5.0, rng.normal(loc=30 - severity * 20, scale=5))
    containment = max(0.0, 35 - severity * 25 + rng.normal(0, 5))

    metrics = {
        "area_burning_hectares": max(0.0, area_burning),
        "wind_speed_mph": max(0.0, wind_speed),
        "relative_humidity": humidity,
        "containment_percent": min(100.0, containment),
        "smoke_aqi": min(500.0, rng.normal(loc=150 + severity * 200, scale=30)),
    }
    descriptors = {
        "threat_focus": "Perimeter expansion toward residential zones",
        "primary_concern": "Wind-driven spotting",
    }
    return metrics, descriptors


def _flood_metrics(request: ScenarioRequest, rng: np.random.Generator) -> Tuple[Dict[str, float], Dict[str, str]]:
    severity = request.severity
    river_level = rng.normal(loc=12 * severity + 5, scale=1.2)
    rainfall = rng.normal(loc=severity * 180, scale=12)
    levee_stress = min(100.0, rng.normal(loc=severity * 80 + 20, scale=6))
    road_closure_pct = min(100.0, severity * 60 + rng.normal(0, 5))

    metrics = {
        "river_level_ft": max(0.0, river_level),
        "rainfall_mm_24h": max(0.0, rainfall),
        "levee_stress_percent": max(0.0, levee_stress),
        "road_closure_percent": max(0.0, road_closure_pct),
        "evacuation_orders": max(0.0, rng.poisson(lam=severity * 4 + 1)),
    }
    descriptors = {
        "threat_focus": "River cresting and flash-flood risk",
        "primary_concern": "Levee saturation",
    }
    return metrics, descriptors


def _heat_metrics(request: ScenarioRequest, rng: np.random.Generator) -> Tuple[Dict[str, float], Dict[str, str]]:
    severity = request.severity
    temp_anomaly = rng.normal(loc=severity * 18 + 6, scale=1.5)
    humidity = rng.normal(loc=50 - severity * 20, scale=4)
    power_load = rng.normal(loc=severity * 75 + 40, scale=6)
    heat_index = 90 + temp_anomaly * 1.5 + (100 - humidity) * 0.2

    metrics = {
        "temp_anomaly_c": max(0.0, temp_anomaly),
        "humidity_percent": max(5.0, humidity),
        "grid_load_percent": min(120.0, max(0.0, power_load)),
        "heat_index_f": heat_index,
        "medical_calls_per_hr": max(0.0, rng.normal(loc=severity * 18 + 4, scale=2)),
    }
    descriptors = {
        "threat_focus": "Prolonged high wet-bulb temperatures",
        "primary_concern": "Medical surge for vulnerable residents",
    }
    return metrics, descriptors


def generate_scenario(request: ScenarioRequest, seed: int) -> ScenarioData:
    """Produce deterministic synthetic measurements for a hazard scenario."""

    rng = _base_rng(request, seed)

    if request.hazard is HazardType.WILDFIRE:
        metrics, descriptors = _wildfire_metrics(request, rng)
    elif request.hazard is HazardType.FLOOD:
        metrics, descriptors = _flood_metrics(request, rng)
    else:
        metrics, descriptors = _heat_metrics(request, rng)

    return ScenarioData(
        request=request,
        timestamp=datetime.utcnow(),
        metrics=metrics,
        descriptors=descriptors,
    )
