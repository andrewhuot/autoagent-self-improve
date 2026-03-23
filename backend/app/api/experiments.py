"""Experiment endpoints — proposed improvements being tested."""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, HTTPException, Query

from .schemas import ExperimentListResponse, ExperimentResponse, ImprovementResponse
from .store import store, _new_id, _now

router = APIRouter(prefix="/api/experiments", tags=["experiments"])


@router.get("", response_model=ExperimentListResponse)
async def list_experiments(agent_id: Optional[str] = Query(None)) -> ExperimentListResponse:
    if agent_id:
        items = store.list("experiments", agent_id=agent_id)
    else:
        items = store.list("experiments")
    items.sort(key=lambda e: e["created_at"], reverse=True)
    experiments = [ExperimentResponse(**e) for e in items]
    return ExperimentListResponse(experiments=experiments, total=len(experiments))


@router.get("/{experiment_id}", response_model=ExperimentResponse)
async def get_experiment(experiment_id: str) -> ExperimentResponse:
    exp = store.get("experiments", experiment_id)
    if not exp:
        raise HTTPException(status_code=404, detail="Experiment not found")
    return ExperimentResponse(**exp)


@router.post("/{experiment_id}/approve", response_model=ExperimentResponse)
async def approve_experiment(experiment_id: str) -> ExperimentResponse:
    exp = store.get("experiments", experiment_id)
    if not exp:
        raise HTTPException(status_code=404, detail="Experiment not found")

    if exp["status"] not in ("proposed", "completed"):
        raise HTTPException(status_code=400, detail=f"Cannot approve experiment in status '{exp['status']}'")

    exp["human_approved"] = True
    exp["status"] = "completed"
    exp["completed_at"] = _now()
    store.put("experiments", experiment_id, exp)

    # Deploy as improvement
    agent = store.get("agents", exp["agent_id"])
    now = _now()
    improvement = {
        "id": _new_id(),
        "agent_id": exp["agent_id"],
        "experiment_id": experiment_id,
        "change_type": exp.get("experiment_type", "prompt_rewrite"),
        "change_summary": exp.get("description", exp.get("title", "")),
        "before_config": exp.get("baseline_config"),
        "after_config": exp.get("proposed_config"),
        "quality_delta": exp.get("score_delta", 0.0) or 0.0,
        "safety_delta": 0.0,
        "human_approval_required": True,
        "human_approved_by": "user",
        "deployed_at": now,
        "rolled_back": False,
        "rollback_reason": None,
    }
    store.put("improvements", improvement["id"], improvement)

    # Apply new config to agent
    if agent and exp.get("proposed_config"):
        agent["config"] = exp["proposed_config"]
        agent["version"] = agent.get("version", 1) + 1
        agent["updated_at"] = now
        store.put("agents", agent["id"], agent)

        # Record in config history
        history_entry = {
            "id": _new_id(),
            "agent_id": agent["id"],
            "version": agent["version"],
            "config": agent["config"],
            "changed_at": now,
            "change_reason": f"experiment {experiment_id} approved",
        }
        store.put("config_history", history_entry["id"], history_entry)

    return ExperimentResponse(**exp)


@router.post("/{experiment_id}/reject", response_model=ExperimentResponse)
async def reject_experiment(experiment_id: str) -> ExperimentResponse:
    exp = store.get("experiments", experiment_id)
    if not exp:
        raise HTTPException(status_code=404, detail="Experiment not found")

    if exp["status"] not in ("proposed", "completed"):
        raise HTTPException(status_code=400, detail=f"Cannot reject experiment in status '{exp['status']}'")

    exp["status"] = "rejected"
    exp["human_approved"] = False
    exp["completed_at"] = _now()
    store.put("experiments", experiment_id, exp)
    return ExperimentResponse(**exp)
