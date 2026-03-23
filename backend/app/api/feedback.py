"""Feedback endpoints — human preference + LLM-as-judge scoring."""

from __future__ import annotations

from collections import defaultdict
from typing import Optional

from fastapi import APIRouter, HTTPException, Query

from .schemas import FeedbackAnalysis, FeedbackCreate, FeedbackResponse, FeedbackTrend
from .store import store, _new_id, _now

router = APIRouter(prefix="/api/feedback", tags=["feedback"])


@router.post("", response_model=FeedbackResponse, status_code=201)
async def submit_feedback(body: FeedbackCreate) -> FeedbackResponse:
    agent = store.get("agents", body.agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    feedback = {
        "id": _new_id(),
        "agent_id": body.agent_id,
        "session_id": body.session_id,
        "feedback_type": body.feedback_type,
        "signal": body.signal,
        "score": body.score,
        "dimensions": body.dimensions,
        "input_text": body.input_text,
        "output_text": body.output_text,
        "agent_config_snapshot": body.agent_config_snapshot,
        "metadata": body.metadata,
        "created_at": _now(),
    }
    store.put("feedback", feedback["id"], feedback)
    return FeedbackResponse(**feedback)


@router.get("", response_model=list[FeedbackResponse])
async def list_feedback(agent_id: Optional[str] = Query(None)) -> list[FeedbackResponse]:
    if agent_id:
        items = store.list("feedback", agent_id=agent_id)
    else:
        items = store.list("feedback")
    items.sort(key=lambda f: f["created_at"], reverse=True)
    return [FeedbackResponse(**f) for f in items]


@router.get("/analysis/{agent_id}", response_model=FeedbackAnalysis)
async def get_feedback_analysis(agent_id: str) -> FeedbackAnalysis:
    agent = store.get("agents", agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    items = store.list("feedback", agent_id=agent_id)

    thumbs_up = sum(1 for f in items if f.get("signal") == "thumbs_up")
    thumbs_down = sum(1 for f in items if f.get("signal") == "thumbs_down")
    total_human = thumbs_up + thumbs_down
    approval_rate = thumbs_up / total_human if total_human > 0 else 0.0

    llm_scores = [f["score"] for f in items if f.get("score") is not None]
    avg_llm = sum(llm_scores) / len(llm_scores) if llm_scores else None

    # Aggregate dimension averages
    dim_sums: dict[str, float] = defaultdict(float)
    dim_counts: dict[str, int] = defaultdict(int)
    for f in items:
        dims = f.get("dimensions") or {}
        for k, v in dims.items():
            dim_sums[k] += v
            dim_counts[k] += 1
    dim_avgs = {k: dim_sums[k] / dim_counts[k] for k in dim_sums}

    # Common issues: look at negative feedback input patterns
    negative = [f.get("input_text", "") for f in items if f.get("signal") == "thumbs_down" and f.get("input_text")]
    # Simple: return up to 5 truncated negative inputs as "issues"
    common_issues = [text[:100] for text in negative[:5]]

    return FeedbackAnalysis(
        agent_id=agent_id,
        total_feedback=len(items),
        thumbs_up=thumbs_up,
        thumbs_down=thumbs_down,
        approval_rate=round(approval_rate, 4),
        avg_llm_score=round(avg_llm, 4) if avg_llm is not None else None,
        dimension_averages={k: round(v, 4) for k, v in dim_avgs.items()},
        common_issues=common_issues,
    )


@router.get("/trends/{agent_id}", response_model=list[FeedbackTrend])
async def get_feedback_trends(agent_id: str) -> list[FeedbackTrend]:
    agent = store.get("agents", agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    items = store.list("feedback", agent_id=agent_id)
    items.sort(key=lambda f: f["created_at"])

    # Group by date (day granularity)
    by_day: dict[str, list[dict]] = defaultdict(list)
    for f in items:
        day = f["created_at"][:10]  # YYYY-MM-DD
        by_day[day].append(f)

    trends = []
    for day, group in sorted(by_day.items()):
        up = sum(1 for f in group if f.get("signal") == "thumbs_up")
        down = sum(1 for f in group if f.get("signal") == "thumbs_down")
        total_human = up + down
        rate = up / total_human if total_human > 0 else 0.0

        scores = [f["score"] for f in group if f.get("score") is not None]
        avg = sum(scores) / len(scores) if scores else None

        trends.append(FeedbackTrend(
            timestamp=day,
            approval_rate=round(rate, 4),
            avg_score=round(avg, 4) if avg is not None else None,
            count=len(group),
        ))

    return trends
