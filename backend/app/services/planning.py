from __future__ import annotations

from typing import List, Tuple

import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

from ..config import get_settings
from ..schemas import ActionItem, MessageDraft, ResourceNeed, RiskSignal
from .simulation import ScenarioData


_tokenizer = None
_model = None


def _load_model():
    global _tokenizer, _model
    if _tokenizer is None or _model is None:
        settings = get_settings()
        _tokenizer = AutoTokenizer.from_pretrained(settings.planner_model)
        _model = AutoModelForSeq2SeqLM.from_pretrained(settings.planner_model)
        _model.to(settings.torch_device)
        _model.eval()
    return _tokenizer, _model


def build_action_plan(
    scenario: ScenarioData,
    risk_summary: List[RiskSignal],
    resources: List[ResourceNeed],
) -> Tuple[List[ActionItem], List[MessageDraft]]:
    """Generate response checklists and communication drafts via local model."""

    tokenizer, model = _load_model()
    prompt = _compose_prompt(scenario, risk_summary, resources)
    inputs = tokenizer(prompt, return_tensors="pt", truncation=True).to(model.device)
    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_length=256,
            num_beams=4,
            early_stopping=True,
        )
    text = tokenizer.decode(outputs[0], skip_special_tokens=True)
    return _parse_generation(text)


def _compose_prompt(scenario: ScenarioData, risks: List[RiskSignal], resources: List[ResourceNeed]) -> str:
    risk_lines = "\n".join(
        f"- {r.name}: level={r.level}, detail={r.detail}" for r in risks
    )
    resource_lines = "\n".join(
        f"- {res.category}: quantity={res.quantity}, notes={res.notes or 'n/a'}"
        for res in resources
    )
    return (
        "You are an incident commander assistant. Produce structured JSON with two keys: "
        "action_items (list) and communications (list). Each action item needs role, summary, and checklist array. "
        "Each communication needs audience, channel, body. Make checklist concise.\n"
        f"Hazard: {scenario.request.hazard.value}\n"
        f"Location: {scenario.request.location}\n"
        f"Population: {scenario.request.population}\n"
        "Current risks:\n"
        f"{risk_lines}\n"
        "Resource needs:\n"
        f"{resource_lines}\n"
        "Respond in 150 words or fewer."
    )


def _parse_generation(text: str) -> Tuple[List[ActionItem], List[MessageDraft]]:
    import json

    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        data = {"action_items": [], "communications": []}

    action_items: List[ActionItem] = []
    for item in data.get("action_items", [])[:5]:
        action_items.append(
            ActionItem(
                role=item.get("role", "Operations"),
                summary=item.get("summary", "Coordinate response"),
                checklist=list(item.get("checklist", [])),
            )
        )

    comms: List[MessageDraft] = []
    for msg in data.get("communications", [])[:5]:
        comms.append(
            MessageDraft(
                audience=msg.get("audience", "Residents"),
                channel=msg.get("channel", "SMS"),
                body=msg.get("body", "Stay safe."),
            )
        )

    if not action_items:
        action_items.append(
            ActionItem(
                role="Incident Commander",
                summary="No structured plan generated",
                checklist=["Review inputs", "Draft manual plan"],
            )
        )

    if not comms:
        comms.append(
            MessageDraft(
                audience="General public",
                channel="SMS",
                body="Monitor official channels for updates."
            )
        )

    return action_items, comms
