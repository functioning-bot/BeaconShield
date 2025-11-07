from __future__ import annotations

from dataclasses import dataclass
from typing import List

import numpy as np

from ..schemas import ResourceNeed, VolunteerAssignment
from .simulation import ScenarioData


@dataclass
class Volunteer:
    ident: str
    skills: List[str]
    location: tuple[float, float]


_SKILL_MAP = {
    "Fire crews": ["fire_response", "evacuation"],
    "Evacuation shelters": ["shelter_ops", "logistics"],
    "Medical staff": ["medical"],
    "Shelter capacity": ["shelter_ops"],
    "Swift-water teams": ["water_rescue"],
    "Cooling centers": ["shelter_ops", "logistics"],
    "Hydration kits": ["logistics"],
}


def _generate_pool(pool_size: int, seed: int) -> List[Volunteer]:
    rng = np.random.default_rng(seed)
    skills_catalog = [
        "fire_response",
        "evacuation",
        "shelter_ops",
        "logistics",
        "medical",
        "water_rescue",
        "communications",
    ]
    volunteers: List[Volunteer] = []
    for idx in range(pool_size):
        skills = rng.choice(skills_catalog, size=rng.integers(1, 4), replace=False)
        loc = (float(rng.normal(0, 3)), float(rng.normal(0, 3)))
        volunteers.append(Volunteer(ident=f"VOL-{idx:03d}", skills=list(skills), location=loc))
    return volunteers


def assign_volunteers(
    scenario: ScenarioData,
    resource_needs: List[ResourceNeed],
    pool_size: int,
) -> List[VolunteerAssignment]:
    rng = np.random.default_rng(abs(hash((scenario.request.location, scenario.timestamp.isoformat()))) % 10_000)
    volunteers = _generate_pool(pool_size, seed=rng.integers(1, 10_000))

    assignments: List[VolunteerAssignment] = []
    for need in resource_needs:
        required_skills = _SKILL_MAP.get(need.category, ["logistics"])
        matches = [
            vol for vol in volunteers if any(skill in vol.skills for skill in required_skills)
        ]
        rng.shuffle(matches)
        for match in matches[: max(1, need.quantity // 2)]:
            eta = int(abs(match.location[0]) * 5 + abs(match.location[1]) * 5 + rng.integers(5, 25))
            assignments.append(
                VolunteerAssignment(
                    volunteer_id=match.ident,
                    skills=match.skills,
                    task=f"Support {need.category.lower()}",
                    eta_minutes=eta,
                )
            )

    # Deduplicate by volunteer id keeping earliest assignment
    deduped: dict[str, VolunteerAssignment] = {}
    for assignment in assignments:
        existing = deduped.get(assignment.volunteer_id)
        if not existing or assignment.eta_minutes < existing.eta_minutes:
            deduped[assignment.volunteer_id] = assignment

    return list(deduped.values())[:15]
