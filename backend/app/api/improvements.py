"""Improvement endpoints — deployed changes to agents."""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, HTTPException, Query

from .schemas import ImprovementResponse
from .store import store, _new_id, _now

router = APIRouter(prefix="/api/improvements", tags=["improvements"])


@router.get("", response_model=list[ImprovementResponse])
async def list_improvements(agent_id: Optional[str] = Query(None)) -> list[ImprovementResponse]:
    if agent_id:
        items = store.list("improvements", agent_id=agent_id)
    else:
        items = store.list("improvements")
    items.sort(key=lambda i: i["deployed_at"], reverse=True)
    return [ImprovementResponse(**i) for i in items]


@router.get("/{improvement_id}", response_model=ImprovementResponse)
async def get_improvement(improvement_id: str) -> ImprovementResponse:
    imp = store.get("improvements", improvement_id)
    if not imp:
        raise HTTPException(status_code=404, detail="Improvement not found")
    return ImprovementResponse(**imp)


@router.post("/{improvement_id}/rollback", response_model=ImprovementResponse)
async def rollback_improvement(improvement_id: str, reason: Optional[str] = Query(None)) -> ImprovementResponse:
    imp = store.get("improvements", improvement_id)
    if not imp:
        raise HTTPException(status_code=404, detail="Improvement not found")

    if imp["rolled_back"]:
        raise HTTPException(status_code=400, detail="Improvement already rolled back")

    imp["rolled_back"] = True
    imp["rollback_reason"] = reason or "manual rollback"
    store.put("improvements", improvement_id, imp)

    # Restore agent's previous config
    agent = store.get("agents", imp["agent_id"])
    if agent and imp.get("before_config"):
        agent["config"] = imp["before_config"]
        agent["version"] = agent.get("version", 1) + 1
        agent["updated_at"] = _now()
        store.put("agents", agent["id"], agent)

        history_entry = {
            "id": _new_id(),
            "agent_id": agent["id"],
            "version": agent["version"],
            "config": agent["config"],
            "changed_at": agent["updated_at"],
            "change_reason": f"rollback of improvement {improvement_id}",
        }
        store.put("config_history", history_entry["id"], history_entry)

    return ImprovementResponse(**imp)
