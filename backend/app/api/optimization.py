"""Optimization loop endpoints — start/stop/status/cycle."""

from __future__ import annotations

import random
from typing import Optional

from fastapi import APIRouter, HTTPException

from .schemas import ExperimentResponse, OptimizationRunCreate, OptimizationRunResponse
from .store import store, _new_id, _now

router = APIRouter(prefix="/api/optimization", tags=["optimization"])


@router.post("/start/{agent_id}", response_model=OptimizationRunResponse, status_code=201)
async def start_optimization(agent_id: str, body: Optional[OptimizationRunCreate] = None) -> OptimizationRunResponse:
    agent = store.get("agents", agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    # Check if already running
    existing = store.list("optimization_runs", agent_id=agent_id, status="running")
    if existing:
        raise HTTPException(status_code=409, detail="Optimization already running for this agent")

    # Compute starting quality
    feedback = store.list("feedback", agent_id=agent_id)
    scores = [f["score"] for f in feedback if f.get("score") is not None]
    quality_start = round(sum(scores) / len(scores), 4) if scores else 0.5

    run = {
        "id": _new_id(),
        "agent_id": agent_id,
        "status": "running",
        "started_at": _now(),
        "completed_at": None,
        "experiments_run": 0,
        "improvements_deployed": 0,
        "quality_start": quality_start,
        "quality_current": quality_start,
        "config": body.config if body else None,
    }
    store.put("optimization_runs", run["id"], run)
    return OptimizationRunResponse(**run)


@router.post("/stop/{agent_id}", response_model=OptimizationRunResponse)
async def stop_optimization(agent_id: str) -> OptimizationRunResponse:
    agent = store.get("agents", agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    running = store.list("optimization_runs", agent_id=agent_id, status="running")
    if not running:
        raise HTTPException(status_code=404, detail="No running optimization found")

    run = running[0]
    run["status"] = "completed"
    run["completed_at"] = _now()
    store.put("optimization_runs", run["id"], run)
    return OptimizationRunResponse(**run)


@router.get("/status/{agent_id}", response_model=OptimizationRunResponse)
async def get_optimization_status(agent_id: str) -> OptimizationRunResponse:
    agent = store.get("agents", agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    # Return the most recent run
    runs = store.list("optimization_runs", agent_id=agent_id)
    if not runs:
        raise HTTPException(status_code=404, detail="No optimization runs found")

    runs.sort(key=lambda r: r["started_at"], reverse=True)
    return OptimizationRunResponse(**runs[0])


@router.post("/cycle/{agent_id}", response_model=ExperimentResponse)
async def run_single_cycle(agent_id: str) -> ExperimentResponse:
    """Run a single optimization cycle: observe -> analyze -> propose -> test.

    This simulates one iteration of the optimization loop. In production,
    this would call LLM services for analysis and proposal generation.
    """
    agent = store.get("agents", agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    now = _now()

    # 1. OBSERVE: gather recent feedback
    feedback = store.list("feedback", agent_id=agent_id)
    negative = [f for f in feedback if f.get("signal") == "thumbs_down" or (f.get("score") is not None and f["score"] < 0.5)]

    # 2. ANALYZE: identify patterns (simplified)
    if negative:
        issue = "Detected negative feedback patterns suggesting room for improvement"
    else:
        issue = "Proactive optimization — exploring parameter space for quality gains"

    # 3. PROPOSE: generate experiment
    experiment_types = ["prompt_rewrite", "parameter_tune", "tool_change", "routing_adjustment"]
    chosen_type = random.choice(experiment_types)

    current_config = agent.get("config") or {}
    proposed_config = dict(current_config)

    # Simulate a proposed change
    if chosen_type == "parameter_tune":
        current_temp = current_config.get("temperature", 0.7)
        proposed_config["temperature"] = round(current_temp + random.uniform(-0.1, 0.1), 2)
    elif chosen_type == "prompt_rewrite":
        current_prompt = current_config.get("system_prompt", "You are a helpful assistant.")
        proposed_config["system_prompt"] = current_prompt + " Be concise and precise."
    else:
        proposed_config["_optimization_note"] = f"Proposed {chosen_type} change"

    # 4. TEST: simulate eval run
    baseline_score = round(random.uniform(0.5, 0.8), 4)
    candidate_score = round(baseline_score + random.uniform(-0.05, 0.15), 4)
    score_delta = round(candidate_score - baseline_score, 4)

    # Safety check
    safety_configs = store.list("safety_configs", agent_id=agent_id)
    safety_config = safety_configs[0] if safety_configs else None
    safety_passed = True
    if safety_config:
        safety_passed = candidate_score >= safety_config.get("quality_floor", 0.7)

    experiment = {
        "id": _new_id(),
        "agent_id": agent_id,
        "title": f"Auto-optimization: {chosen_type}",
        "description": issue,
        "experiment_type": chosen_type,
        "status": "completed" if safety_passed else "failed",
        "proposed_config": proposed_config,
        "baseline_config": current_config,
        "baseline_score": baseline_score,
        "candidate_score": candidate_score,
        "score_delta": score_delta,
        "eval_results": {
            "total_cases": 5,
            "passed": random.randint(3, 5),
            "failed": random.randint(0, 2),
        },
        "safety_check_passed": safety_passed,
        "human_approved": None,
        "auto_deployed": False,
        "proposal_reasoning": issue,
        "source": "pattern_analysis",
        "created_at": now,
        "completed_at": now,
    }
    store.put("experiments", experiment["id"], experiment)

    # Record safety check
    safety_check = {
        "id": _new_id(),
        "agent_id": agent_id,
        "check_type": "quality_floor",
        "passed": safety_passed,
        "details": {
            "candidate_score": candidate_score,
            "threshold": safety_config.get("quality_floor", 0.7) if safety_config else 0.7,
        },
        "checked_at": now,
    }
    store.put("safety_checks", safety_check["id"], safety_check)

    # Auto-deploy if delta is small and positive and human approval not required
    auto_deploy = False
    if safety_config and not safety_config.get("require_human_approval", True):
        max_delta = safety_config.get("max_auto_deploy_delta", 0.05)
        if 0 < score_delta <= max_delta and safety_passed:
            auto_deploy = True

    if auto_deploy:
        experiment["auto_deployed"] = True
        experiment["human_approved"] = True

        improvement = {
            "id": _new_id(),
            "agent_id": agent_id,
            "experiment_id": experiment["id"],
            "change_type": chosen_type,
            "change_summary": f"Auto-deployed {chosen_type} with +{score_delta:.4f} quality delta",
            "before_config": current_config,
            "after_config": proposed_config,
            "quality_delta": score_delta,
            "safety_delta": 0.0,
            "human_approval_required": False,
            "human_approved_by": None,
            "deployed_at": now,
            "rolled_back": False,
            "rollback_reason": None,
        }
        store.put("improvements", improvement["id"], improvement)

        # Update agent config
        agent["config"] = proposed_config
        agent["version"] = agent.get("version", 1) + 1
        agent["updated_at"] = now
        store.put("agents", agent["id"], agent)

    store.put("experiments", experiment["id"], experiment)

    # Update optimization run if active
    running = store.list("optimization_runs", agent_id=agent_id, status="running")
    if running:
        run = running[0]
        run["experiments_run"] = run.get("experiments_run", 0) + 1
        if auto_deploy:
            run["improvements_deployed"] = run.get("improvements_deployed", 0) + 1
        run["quality_current"] = candidate_score
        store.put("optimization_runs", run["id"], run)

    return ExperimentResponse(**experiment)
