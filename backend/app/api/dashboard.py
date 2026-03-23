"""Dashboard endpoints — aggregated views of agent quality and activity."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from .schemas import (
    AgentOverview,
    AgentResponse,
    DashboardResponse,
    ExperimentResponse,
    ExperimentsSummary,
    FeedbackSummary,
    ImprovementResponse,
    ImprovementsSummary,
    OverviewResponse,
    QualityHistoryPoint,
    SafetyConfigResponse,
)
from .store import store

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


def _compute_quality_score(agent_id: str) -> float:
    """Compute current quality score from feedback data."""
    feedback = store.list("feedback", agent_id=agent_id)
    if not feedback:
        return 0.5  # default neutral score

    llm_scores = [f["score"] for f in feedback if f.get("score") is not None]
    thumbs_up = sum(1 for f in feedback if f.get("signal") == "thumbs_up")
    thumbs_down = sum(1 for f in feedback if f.get("signal") == "thumbs_down")
    total_human = thumbs_up + thumbs_down

    scores = []
    if llm_scores:
        scores.append(sum(llm_scores) / len(llm_scores))
    if total_human > 0:
        scores.append(thumbs_up / total_human)

    return round(sum(scores) / len(scores), 4) if scores else 0.5


def _build_quality_history(agent_id: str) -> list[QualityHistoryPoint]:
    """Build quality score over time from feedback."""
    feedback = store.list("feedback", agent_id=agent_id)
    feedback.sort(key=lambda f: f["created_at"])

    points = []
    running_scores: list[float] = []

    for f in feedback:
        if f.get("score") is not None:
            running_scores.append(f["score"])
        elif f.get("signal") == "thumbs_up":
            running_scores.append(1.0)
        elif f.get("signal") == "thumbs_down":
            running_scores.append(0.0)
        else:
            continue

        avg = sum(running_scores) / len(running_scores)
        points.append(QualityHistoryPoint(
            timestamp=f["created_at"],
            score=round(avg, 4),
        ))

    return points


# NOTE: /overview MUST be registered before /{agent_id} to avoid route conflict
@router.get("/overview", response_model=OverviewResponse)
async def get_overview() -> OverviewResponse:
    agents = store.list("agents")
    all_improvements = store.list("improvements")
    all_experiments = store.list("experiments")

    overviews = []
    for agent in agents:
        aid = agent["id"]
        fb_count = store.count("feedback", agent_id=aid)
        imp_count = store.count("improvements", agent_id=aid)
        active_exp = len([e for e in all_experiments if e["agent_id"] == aid and e["status"] in ("proposed", "running")])

        overviews.append(AgentOverview(
            agent=AgentResponse(**agent),
            quality_score=_compute_quality_score(aid),
            feedback_count=fb_count,
            improvement_count=imp_count,
            active_experiments=active_exp,
        ))

    return OverviewResponse(
        agents=overviews,
        total_agents=len(agents),
        total_improvements=len(all_improvements),
        total_experiments=len(all_experiments),
    )


@router.get("/{agent_id}", response_model=DashboardResponse)
async def get_dashboard(agent_id: str) -> DashboardResponse:
    agent = store.get("agents", agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    # Feedback summary
    feedback = store.list("feedback", agent_id=agent_id)
    thumbs_up = sum(1 for f in feedback if f.get("signal") == "thumbs_up")
    thumbs_down = sum(1 for f in feedback if f.get("signal") == "thumbs_down")
    total_human = thumbs_up + thumbs_down

    # Experiments summary
    experiments = store.list("experiments", agent_id=agent_id)
    completed = [e for e in experiments if e["status"] == "completed"]
    pending = [e for e in experiments if e["status"] in ("proposed", "running")]
    successful = [e for e in completed if (e.get("score_delta") or 0) > 0]

    # Improvements summary
    improvements = store.list("improvements", agent_id=agent_id)
    deployed = [i for i in improvements if not i.get("rolled_back")]
    rolled_back = [i for i in improvements if i.get("rolled_back")]

    # Recent improvements (last 10)
    sorted_improvements = sorted(improvements, key=lambda i: i["deployed_at"], reverse=True)[:10]

    # Pending proposals
    pending_proposals = sorted(
        [e for e in experiments if e["status"] == "proposed"],
        key=lambda e: e["created_at"],
        reverse=True,
    )[:10]

    # Safety config
    safety_configs = store.list("safety_configs", agent_id=agent_id)
    safety = SafetyConfigResponse(**safety_configs[0]) if safety_configs else None

    return DashboardResponse(
        agent=AgentResponse(**agent),
        quality_score=_compute_quality_score(agent_id),
        quality_history=_build_quality_history(agent_id),
        feedback_summary=FeedbackSummary(
            total=len(feedback),
            thumbs_up=thumbs_up,
            thumbs_down=thumbs_down,
            approval_rate=round(thumbs_up / total_human, 4) if total_human > 0 else 0.0,
        ),
        experiments_summary=ExperimentsSummary(
            total=len(experiments),
            completed=len(completed),
            pending=len(pending),
            success_rate=round(len(successful) / len(completed), 4) if completed else 0.0,
        ),
        improvements_summary=ImprovementsSummary(
            total=len(improvements),
            deployed=len(deployed),
            rolled_back=len(rolled_back),
        ),
        recent_improvements=[ImprovementResponse(**i) for i in sorted_improvements],
        pending_proposals=[ExperimentResponse(**e) for e in pending_proposals],
        safety_config=safety,
    )
