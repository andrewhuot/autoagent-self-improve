"""SQLAlchemy models for the self-improving agent optimization system.

Optimization loop: observe -> analyze -> propose -> test -> deploy
Feedback signals: LLM-as-judge scoring + human preference (thumbs up/down)
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy import JSON as SA_JSON
from sqlalchemy import func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


# ---------------------------------------------------------------------------
# Agent
# ---------------------------------------------------------------------------


class Agent(Base):
    """The agent being optimized."""

    __tablename__ = "agents"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    agent_type: Mapped[str] = mapped_column(
        String(50), nullable=False, comment="specialist | orchestrator | workflow"
    )
    config: Mapped[Optional[dict]] = mapped_column(
        SA_JSON, nullable=True, comment="prompt, tools, routing rules, temperature, etc."
    )
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    # Relationships
    eval_cases: Mapped[list[EvalCase]] = relationship(
        back_populates="agent", cascade="all, delete-orphan", lazy="selectin"
    )
    feedback_events: Mapped[list[FeedbackEvent]] = relationship(
        back_populates="agent", cascade="all, delete-orphan", lazy="selectin"
    )
    experiments: Mapped[list[Experiment]] = relationship(
        back_populates="agent", cascade="all, delete-orphan", lazy="selectin"
    )
    improvements: Mapped[list[Improvement]] = relationship(
        back_populates="agent", cascade="all, delete-orphan", lazy="selectin"
    )
    safety_config: Mapped[Optional[SafetyConfig]] = relationship(
        back_populates="agent", cascade="all, delete-orphan", uselist=False, lazy="selectin"
    )
    optimization_runs: Mapped[list[OptimizationRun]] = relationship(
        back_populates="agent", cascade="all, delete-orphan", lazy="selectin"
    )


# ---------------------------------------------------------------------------
# EvalCase
# ---------------------------------------------------------------------------


class EvalCase(Base):
    """Test cases used to evaluate agent quality."""

    __tablename__ = "eval_cases"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True, default=uuid.uuid4
    )
    agent_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("agents.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    input_data: Mapped[Optional[dict]] = mapped_column(
        SA_JSON, nullable=True, comment="The test input"
    )
    expected_output: Mapped[Optional[dict]] = mapped_column(
        SA_JSON, nullable=True, comment="Expected result criteria"
    )
    difficulty: Mapped[str] = mapped_column(
        String(20), nullable=False, comment="easy | medium | hard"
    )
    category: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        comment="unit | routing | integration | safety | adversarial",
    )
    is_holdout: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Relationships
    agent: Mapped[Agent] = relationship(back_populates="eval_cases")


# ---------------------------------------------------------------------------
# FeedbackEvent
# ---------------------------------------------------------------------------


class FeedbackEvent(Base):
    """Human thumbs up/down and LLM-as-judge scores."""

    __tablename__ = "feedback_events"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True, default=uuid.uuid4
    )
    agent_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("agents.id", ondelete="CASCADE"), nullable=False, index=True
    )
    session_id: Mapped[str] = mapped_column(
        String(255), nullable=False, index=True, comment="Groups feedback in a session"
    )
    feedback_type: Mapped[str] = mapped_column(
        String(50), nullable=False, comment="human_preference | llm_judge"
    )
    signal: Mapped[Optional[str]] = mapped_column(
        String(20),
        nullable=True,
        comment="thumbs_up | thumbs_down (for human); null for llm",
    )
    score: Mapped[Optional[float]] = mapped_column(
        Float, nullable=True, comment="0.0 to 1.0 for LLM judge"
    )
    dimensions: Mapped[Optional[dict]] = mapped_column(
        SA_JSON,
        nullable=True,
        comment="Multi-dimensional scores: quality, safety, helpfulness, etc.",
    )
    input_text: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True, comment="What the user asked"
    )
    output_text: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True, comment="What the agent responded"
    )
    agent_config_snapshot: Mapped[Optional[dict]] = mapped_column(
        SA_JSON, nullable=True, comment="Frozen config at time of feedback"
    )
    metadata_: Mapped[Optional[dict]] = mapped_column(
        "metadata", SA_JSON, nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Relationships
    agent: Mapped[Agent] = relationship(back_populates="feedback_events")


# ---------------------------------------------------------------------------
# Experiment
# ---------------------------------------------------------------------------


class Experiment(Base):
    """A proposed improvement being tested (A/B test)."""

    __tablename__ = "experiments"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True, default=uuid.uuid4
    )
    agent_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("agents.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    experiment_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        comment="prompt_rewrite | tool_change | routing_adjustment | parameter_tune",
    )
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="proposed",
        index=True,
        comment="proposed | running | completed | failed | rejected",
    )
    proposed_config: Mapped[Optional[dict]] = mapped_column(
        SA_JSON, nullable=True, comment="The new config to test"
    )
    baseline_config: Mapped[Optional[dict]] = mapped_column(
        SA_JSON, nullable=True, comment="The current config"
    )
    baseline_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    candidate_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    score_delta: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    eval_results: Mapped[Optional[dict]] = mapped_column(
        SA_JSON, nullable=True, comment="Detailed per-eval-case results"
    )
    safety_check_passed: Mapped[Optional[bool]] = mapped_column(
        Boolean, nullable=True
    )
    human_approved: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    auto_deployed: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
    proposal_reasoning: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True, comment="Why this change was proposed"
    )
    source: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        comment="pattern_analysis | llm_proposer | human_suggestion",
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    completed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # Relationships
    agent: Mapped[Agent] = relationship(back_populates="experiments")
    improvement: Mapped[Optional[Improvement]] = relationship(
        back_populates="experiment", uselist=False, lazy="selectin"
    )


# ---------------------------------------------------------------------------
# Improvement
# ---------------------------------------------------------------------------


class Improvement(Base):
    """A deployed improvement — the historical record of changes."""

    __tablename__ = "improvements"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True, default=uuid.uuid4
    )
    agent_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("agents.id", ondelete="CASCADE"), nullable=False, index=True
    )
    experiment_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("experiments.id", ondelete="SET NULL"), nullable=True, unique=True
    )
    change_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        comment="prompt_rewrite | tool_change | routing_adjustment | parameter_tune",
    )
    change_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    before_config: Mapped[Optional[dict]] = mapped_column(SA_JSON, nullable=True)
    after_config: Mapped[Optional[dict]] = mapped_column(SA_JSON, nullable=True)
    quality_delta: Mapped[float] = mapped_column(Float, nullable=False)
    safety_delta: Mapped[float] = mapped_column(Float, nullable=False)
    human_approval_required: Mapped[bool] = mapped_column(
        Boolean, nullable=False
    )
    human_approved_by: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True
    )
    deployed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    rolled_back: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    rollback_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    agent: Mapped[Agent] = relationship(back_populates="improvements")
    experiment: Mapped[Optional[Experiment]] = relationship(
        back_populates="improvement"
    )


# ---------------------------------------------------------------------------
# SafetyConfig
# ---------------------------------------------------------------------------


class SafetyConfig(Base):
    """Safety constraints and guardrails for an agent."""

    __tablename__ = "safety_configs"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True, default=uuid.uuid4
    )
    agent_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("agents.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    quality_floor: Mapped[float] = mapped_column(
        Float, default=0.7, nullable=False
    )
    safety_floor: Mapped[float] = mapped_column(
        Float, default=0.9, nullable=False
    )
    max_auto_deploy_delta: Mapped[float] = mapped_column(
        Float,
        default=0.05,
        nullable=False,
        comment="Auto-deploy only small changes",
    )
    require_human_approval: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False
    )
    rollback_on_regression: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False
    )
    max_experiments_per_day: Mapped[int] = mapped_column(
        Integer, default=50, nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    # Relationships
    agent: Mapped[Agent] = relationship(back_populates="safety_config")


# ---------------------------------------------------------------------------
# OptimizationRun
# ---------------------------------------------------------------------------


class OptimizationRun(Base):
    """A session of the optimization loop."""

    __tablename__ = "optimization_runs"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True, default=uuid.uuid4
    )
    agent_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("agents.id", ondelete="CASCADE"), nullable=False, index=True
    )
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="running",
        index=True,
        comment="running | paused | completed | failed",
    )
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    completed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    experiments_run: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False
    )
    improvements_deployed: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False
    )
    quality_start: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    quality_current: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    config: Mapped[Optional[dict]] = mapped_column(
        SA_JSON, nullable=True, comment="Loop configuration"
    )

    # Relationships
    agent: Mapped[Agent] = relationship(back_populates="optimization_runs")
