from __future__ import annotations

from typing import List, Tuple

from ..schemas import HazardType, ResourceNeed, RiskSignal
from .simulation import ScenarioData


def analyze_scenario(scenario: ScenarioData) -> Tuple[List[RiskSignal], List[ResourceNeed]]:
    """Translate raw simulation metrics into risk narratives and resource asks."""

    request = scenario.request
    metrics = scenario.metrics
    risk_signals: List[RiskSignal] = []
    resource_needs: List[ResourceNeed] = []

    if request.hazard is HazardType.WILDFIRE:
        risk_signals.extend(_wildfire_risks(metrics))
        resource_needs.extend(_wildfire_resources(metrics, request.population))
    elif request.hazard is HazardType.FLOOD:
        risk_signals.extend(_flood_risks(metrics))
        resource_needs.extend(_flood_resources(metrics, request.population))
    else:
        risk_signals.extend(_heat_risks(metrics))
        resource_needs.extend(_heat_resources(metrics, request.population))

    return risk_signals, resource_needs


def _wildfire_risks(metrics: dict[str, float]) -> List[RiskSignal]:
    containment_gap = max(0.0, 60 - metrics["containment_percent"])
    spread_score = min(1.0, metrics["wind_speed_mph"] / 45 + metrics["area_burning_hectares"] / 800)

    return [
        RiskSignal(
            name="Perimeter expansion",
            level=_score_to_level(spread_score),
            score=spread_score,
            detail=f"Containment gap at {containment_gap:.1f}% with strong winds",
        ),
        RiskSignal(
            name="Air quality",
            level=_score_to_level(metrics["smoke_aqi"] / 400),
            score=min(1.0, metrics["smoke_aqi"] / 400),
            detail=f"AQI estimated at {metrics['smoke_aqi']:.0f}",
        ),
    ]


def _wildfire_resources(metrics: dict[str, float], population: int) -> List[ResourceNeed]:
    shelters = int(round(population * 0.02))
    med = int(round(population * 0.003))
    return [
        ResourceNeed(category="Fire crews", quantity=6 if metrics["area_burning_hectares"] > 200 else 3),
        ResourceNeed(category="Evacuation shelters", quantity=max(1, shelters // 500), notes="500 cap per shelter"),
        ResourceNeed(category="Medical staff", quantity=max(2, med // 10), notes="Focus on respiratory support"),
    ]


def _flood_risks(metrics: dict[str, float]) -> List[RiskSignal]:
    crest_score = min(1.0, metrics["river_level_ft"] / 15)
    levee_score = metrics["levee_stress_percent"] / 100
    return [
        RiskSignal(
            name="River crest",
            level=_score_to_level(crest_score),
            score=crest_score,
            detail=f"River level at {metrics['river_level_ft']:.1f} ft",
        ),
        RiskSignal(
            name="Levee fatigue",
            level=_score_to_level(levee_score),
            score=levee_score,
            detail=f"Levee stress at {metrics['levee_stress_percent']:.0f}%",
        ),
    ]


def _flood_resources(metrics: dict[str, float], population: int) -> List[ResourceNeed]:
    evac = int(metrics["evacuation_orders"]) * 120
    return [
        ResourceNeed(category="Sandbag pallets", quantity=12 + int(metrics["levee_stress_percent"] // 10)),
        ResourceNeed(category="Shelter capacity", quantity=max(2, evac // 80), notes="80 residents per shelter"),
        ResourceNeed(category="Swift-water teams", quantity=4 if metrics["road_closure_percent"] > 40 else 2),
    ]


def _heat_risks(metrics: dict[str, float]) -> List[RiskSignal]:
    heat_index_score = min(1.0, metrics["heat_index_f"] / 120)
    grid_score = min(1.0, metrics["grid_load_percent"] / 110)
    return [
        RiskSignal(
            name="Heat exhaustion",
            level=_score_to_level(heat_index_score),
            score=heat_index_score,
            detail=f"Heat index at {metrics['heat_index_f']:.0f}°F",
        ),
        RiskSignal(
            name="Grid strain",
            level=_score_to_level(grid_score),
            score=grid_score,
            detail=f"Grid load at {metrics['grid_load_percent']:.0f}%",
        ),
    ]


def _heat_resources(metrics: dict[str, float], population: int) -> List[ResourceNeed]:
    cooling = max(2, int(population * 0.015) // 80)
    return [
        ResourceNeed(category="Cooling centers", quantity=cooling, notes="80 residents per center"),
        ResourceNeed(category="Medical teams", quantity=3 if metrics["medical_calls_per_hr"] > 12 else 1),
        ResourceNeed(category="Hydration kits", quantity=int(population * 0.1)),
    ]


def _score_to_level(score: float) -> str:
    if score >= 0.75:
        return "critical"
    if score >= 0.5:
        return "high"
    if score >= 0.25:
        return "moderate"
    return "low"
