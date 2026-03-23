"""Agent CRUD endpoints."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from .schemas import AgentCreate, AgentResponse, AgentUpdate
from .store import store, _new_id, _now

router = APIRouter(prefix="/api/agents", tags=["agents"])


@router.post("", response_model=AgentResponse, status_code=201)
async def create_agent(body: AgentCreate) -> AgentResponse:
    # Ensure unique name
    existing = store.list("agents", name=body.name)
    if existing:
        raise HTTPException(status_code=409, detail=f"Agent with name '{body.name}' already exists")

    now = _now()
    agent = {
        "id": _new_id(),
        "name": body.name,
        "description": body.description,
        "agent_type": body.agent_type,
        "config": body.config,
        "version": 1,
        "is_active": True,
        "created_at": now,
        "updated_at": now,
    }
    store.put("agents", agent["id"], agent)

    # Also store initial config in history
    history_entry = {
        "id": _new_id(),
        "agent_id": agent["id"],
        "version": 1,
        "config": body.config,
        "changed_at": now,
        "change_reason": "initial creation",
    }
    store.put("config_history", history_entry["id"], history_entry)

    return AgentResponse(**agent)


@router.get("", response_model=list[AgentResponse])
async def list_agents() -> list[AgentResponse]:
    agents = store.list("agents")
    agents.sort(key=lambda a: a["created_at"], reverse=True)
    return [AgentResponse(**a) for a in agents]


@router.get("/{agent_id}", response_model=AgentResponse)
async def get_agent(agent_id: str) -> AgentResponse:
    agent = store.get("agents", agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return AgentResponse(**agent)


@router.put("/{agent_id}", response_model=AgentResponse)
async def update_agent(agent_id: str, body: AgentUpdate) -> AgentResponse:
    agent = store.get("agents", agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    updates = body.model_dump(exclude_unset=True)
    config_changed = "config" in updates and updates["config"] != agent.get("config")

    for key, value in updates.items():
        agent[key] = value

    agent["updated_at"] = _now()

    if config_changed:
        agent["version"] = agent.get("version", 1) + 1
        history_entry = {
            "id": _new_id(),
            "agent_id": agent_id,
            "version": agent["version"],
            "config": agent["config"],
            "changed_at": agent["updated_at"],
            "change_reason": "manual update",
        }
        store.put("config_history", history_entry["id"], history_entry)

    store.put("agents", agent_id, agent)
    return AgentResponse(**agent)


@router.delete("/{agent_id}", status_code=204)
async def delete_agent(agent_id: str) -> None:
    agent = store.get("agents", agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    store.delete("agents", agent_id)

    # Cascade delete related entities
    for entity_type in ["feedback", "experiments", "improvements", "eval_cases", "safety_configs", "optimization_runs", "config_history"]:
        related = store.list(entity_type, agent_id=agent_id)
        for item in related:
            store.delete(entity_type, item["id"])


@router.get("/{agent_id}/config-history")
async def get_config_history(agent_id: str) -> list[dict]:
    agent = store.get("agents", agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    history = store.list("config_history", agent_id=agent_id)
    history.sort(key=lambda h: h["version"])
    return history
