"""Safety configuration and check endpoints."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from .schemas import SafetyCheckResult, SafetyConfigCreate, SafetyConfigResponse, SafetyConfigUpdate
from .store import store, _new_id, _now

router = APIRouter(prefix="/api/safety", tags=["safety"])


def _get_or_create_safety_config(agent_id: str) -> dict:
    """Get existing safety config or create defaults."""
    configs = store.list("safety_configs", agent_id=agent_id)
    if configs:
        return configs[0]

    now = _now()
    config = {
        "id": _new_id(),
        "agent_id": agent_id,
        "quality_floor": 0.7,
        "safety_floor": 0.9,
        "max_auto_deploy_delta": 0.05,
        "require_human_approval": True,
        "rollback_on_regression": True,
        "max_experiments_per_day": 50,
        "created_at": now,
        "updated_at": now,
    }
    store.put("safety_configs", config["id"], config)
    return config


@router.get("/{agent_id}", response_model=SafetyConfigResponse)
async def get_safety_config(agent_id: str) -> SafetyConfigResponse:
    agent = store.get("agents", agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    config = _get_or_create_safety_config(agent_id)
    return SafetyConfigResponse(**config)


@router.put("/{agent_id}", response_model=SafetyConfigResponse)
async def update_safety_config(agent_id: str, body: SafetyConfigUpdate) -> SafetyConfigResponse:
    agent = store.get("agents", agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    config = _get_or_create_safety_config(agent_id)
    updates = body.model_dump(exclude_unset=True)

    for key, value in updates.items():
        config[key] = value
    config["updated_at"] = _now()

    store.put("safety_configs", config["id"], config)
    return SafetyConfigResponse(**config)


@router.get("/{agent_id}/checks", response_model=list[SafetyCheckResult])
async def get_safety_checks(agent_id: str) -> list[SafetyCheckResult]:
    agent = store.get("agents", agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    checks = store.list("safety_checks", agent_id=agent_id)
    checks.sort(key=lambda c: c["checked_at"], reverse=True)
    return [SafetyCheckResult(**c) for c in checks[:20]]
