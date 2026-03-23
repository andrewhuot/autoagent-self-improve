"""Pydantic models for request / response schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Agent
# ---------------------------------------------------------------------------


class AgentCreate(BaseModel):
    name: str
    description: Optional[str] = None
    agent_type: str = Field(..., description="specialist | orchestrator | workflow")
    config: Optional[dict[str, Any]] = None


class AgentUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    agent_type: Optional[str] = None
    config: Optional[dict[str, Any]] = None
    is_active: Optional[bool] = None


class AgentResponse(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    agent_type: str
    config: Optional[dict[str, Any]] = None
    version: int = 1
    is_active: bool = True
    created_at: str
    updated_at: str


# ---------------------------------------------------------------------------
# EvalCase
# ---------------------------------------------------------------------------


class EvalCaseCreate(BaseModel):
    agent_id: str
    name: str
    description: Optional[str] = None
    input_data: Optional[dict[str, Any]] = None
    expected_output: Optional[dict[str, Any]] = None
    difficulty: str = Field("medium", description="easy | medium | hard")
    category: str = Field("unit", description="unit | routing | integration | safety | adversarial")
    is_holdout: bool = False


class EvalCaseUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    input_data: Optional[dict[str, Any]] = None
    expected_output: Optional[dict[str, Any]] = None
    difficulty: Optional[str] = None
    category: Optional[str] = None
    is_holdout: Optional[bool] = None


class EvalCaseResponse(BaseModel):
    id: str
    agent_id: str
    name: str
    description: Optional[str] = None
    input_data: Optional[dict[str, Any]] = None
    expected_output: Optional[dict[str, Any]] = None
    difficulty: str
    category: str
    is_holdout: bool
    created_at: str


# ---------------------------------------------------------------------------
# Feedback
# ---------------------------------------------------------------------------


class FeedbackCreate(BaseModel):
    agent_id: str
    session_id: str
    feedback_type: str = Field(..., description="human_preference | llm_judge")
    signal: Optional[str] = Field(None, description="thumbs_up | thumbs_down")
    score: Optional[float] = Field(None, ge=0.0, le=1.0, description="LLM judge score 0-1")
    dimensions: Optional[dict[str, float]] = None
    input_text: Optional[str] = None
    output_text: Optional[str] = None
    agent_config_snapshot: Optional[dict[str, Any]] = None
    metadata: Optional[dict[str, Any]] = None


class FeedbackResponse(BaseModel):
    id: str
    agent_id: str
    session_id: str
    feedback_type: str
    signal: Optional[str] = None
    score: Optional[float] = None
    dimensions: Optional[dict[str, float]] = None
    input_text: Optional[str] = None
    output_text: Optional[str] = None
    agent_config_snapshot: Optional[dict[str, Any]] = None
    metadata: Optional[dict[str, Any]] = None
    created_at: str


class FeedbackAnalysis(BaseModel):
    agent_id: str
    total_feedback: int
    thumbs_up: int
    thumbs_down: int
    approval_rate: float
    avg_llm_score: Optional[float] = None
    dimension_averages: dict[str, float]
    common_issues: list[str]


class FeedbackTrend(BaseModel):
    timestamp: str
    approval_rate: float
    avg_score: Optional[float] = None
    count: int


# ---------------------------------------------------------------------------
# Experiment
# ---------------------------------------------------------------------------


class ExperimentResponse(BaseModel):
    id: str
    agent_id: str
    title: str
    description: Optional[str] = None
    experiment_type: str
    status: str
    proposed_config: Optional[dict[str, Any]] = None
    baseline_config: Optional[dict[str, Any]] = None
    baseline_score: Optional[float] = None
    candidate_score: Optional[float] = None
    score_delta: Optional[float] = None
    eval_results: Optional[dict[str, Any]] = None
    safety_check_passed: Optional[bool] = None
    human_approved: Optional[bool] = None
    auto_deployed: bool = False
    proposal_reasoning: Optional[str] = None
    source: str
    created_at: str
    completed_at: Optional[str] = None


class ExperimentListResponse(BaseModel):
    experiments: list[ExperimentResponse]
    total: int


# ---------------------------------------------------------------------------
# Improvement
# ---------------------------------------------------------------------------


class ImprovementResponse(BaseModel):
    id: str
    agent_id: str
    experiment_id: Optional[str] = None
    change_type: str
    change_summary: Optional[str] = None
    before_config: Optional[dict[str, Any]] = None
    after_config: Optional[dict[str, Any]] = None
    quality_delta: float
    safety_delta: float
    human_approval_required: bool
    human_approved_by: Optional[str] = None
    deployed_at: str
    rolled_back: bool = False
    rollback_reason: Optional[str] = None


# ---------------------------------------------------------------------------
# Safety
# ---------------------------------------------------------------------------


class SafetyConfigCreate(BaseModel):
    quality_floor: float = 0.7
    safety_floor: float = 0.9
    max_auto_deploy_delta: float = 0.05
    require_human_approval: bool = True
    rollback_on_regression: bool = True
    max_experiments_per_day: int = 50


class SafetyConfigUpdate(BaseModel):
    quality_floor: Optional[float] = None
    safety_floor: Optional[float] = None
    max_auto_deploy_delta: Optional[float] = None
    require_human_approval: Optional[bool] = None
    rollback_on_regression: Optional[bool] = None
    max_experiments_per_day: Optional[int] = None


class SafetyConfigResponse(BaseModel):
    id: str
    agent_id: str
    quality_floor: float
    safety_floor: float
    max_auto_deploy_delta: float
    require_human_approval: bool
    rollback_on_regression: bool
    max_experiments_per_day: int
    created_at: str
    updated_at: str


class SafetyCheckResult(BaseModel):
    id: str
    agent_id: str
    check_type: str
    passed: bool
    details: Optional[dict[str, Any]] = None
    checked_at: str


# ---------------------------------------------------------------------------
# Optimization
# ---------------------------------------------------------------------------


class OptimizationRunCreate(BaseModel):
    config: Optional[dict[str, Any]] = None


class OptimizationRunResponse(BaseModel):
    id: str
    agent_id: str
    status: str
    started_at: str
    completed_at: Optional[str] = None
    experiments_run: int = 0
    improvements_deployed: int = 0
    quality_start: Optional[float] = None
    quality_current: Optional[float] = None
    config: Optional[dict[str, Any]] = None


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------


class QualityHistoryPoint(BaseModel):
    timestamp: str
    score: float


class FeedbackSummary(BaseModel):
    total: int
    thumbs_up: int
    thumbs_down: int
    approval_rate: float


class ExperimentsSummary(BaseModel):
    total: int
    completed: int
    pending: int
    success_rate: float


class ImprovementsSummary(BaseModel):
    total: int
    deployed: int
    rolled_back: int


class DashboardResponse(BaseModel):
    agent: AgentResponse
    quality_score: float
    quality_history: list[QualityHistoryPoint]
    feedback_summary: FeedbackSummary
    experiments_summary: ExperimentsSummary
    improvements_summary: ImprovementsSummary
    recent_improvements: list[ImprovementResponse]
    pending_proposals: list[ExperimentResponse]
    safety_config: Optional[SafetyConfigResponse] = None


class AgentOverview(BaseModel):
    agent: AgentResponse
    quality_score: float
    feedback_count: int
    improvement_count: int
    active_experiments: int


class OverviewResponse(BaseModel):
    agents: list[AgentOverview]
    total_agents: int
    total_improvements: int
    total_experiments: int
