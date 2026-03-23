"""Tests for the ContinuousImprover scheduler."""

import asyncio

import pytest

from app.api.store import store, _new_id, _now
from app.scheduler import ContinuousImprover


@pytest.fixture(autouse=True)
def clear_store():
    """Reset in-memory store before each test."""
    store.clear()
    yield
    store.clear()


def _seed_agent(agent_id: str = "test-agent") -> dict:
    """Insert a minimal agent into the store and return it."""
    now = _now()
    agent = {
        "id": agent_id,
        "name": "Test Agent",
        "description": "A test agent",
        "agent_type": "specialist",
        "config": {"system_prompt": "You are helpful.", "temperature": 0.7},
        "version": 1,
        "is_active": True,
        "created_at": now,
        "updated_at": now,
    }
    store.put("agents", agent_id, agent)
    return agent


def _seed_feedback(agent_id: str = "test-agent", count: int = 3) -> None:
    """Insert some feedback events into the store."""
    for i in range(count):
        fb = {
            "id": _new_id(),
            "agent_id": agent_id,
            "session_id": f"sess-{i}",
            "feedback_type": "human",
            "signal": "thumbs_up" if i % 2 == 0 else "thumbs_down",
            "score": 0.6 + i * 0.1,
            "dimensions": {},
            "input_text": f"Question {i}",
            "output_text": f"Answer {i}",
            "agent_config_snapshot": None,
            "metadata": {},
            "created_at": _now(),
        }
        store.put("feedback", fb["id"], fb)


def _seed_eval_cases(agent_id: str = "test-agent", count: int = 2) -> None:
    """Insert eval cases into the store."""
    for i in range(count):
        case = {
            "id": _new_id(),
            "agent_id": agent_id,
            "name": f"Eval case {i}",
            "description": f"Test case {i}",
            "input_data": {"query": f"Test input {i}"},
            "expected_output": {"contains": "test"},
            "difficulty": "easy",
            "category": "unit",
            "is_holdout": False,
            "created_at": _now(),
        }
        store.put("eval_cases", case["id"], case)


# ---------------------------------------------------------------------------
# Initialization
# ---------------------------------------------------------------------------


def test_init():
    improver = ContinuousImprover()
    assert improver.active_loops == {}
    assert improver.history == []


# ---------------------------------------------------------------------------
# Start / Stop
# ---------------------------------------------------------------------------


@pytest.mark.anyio
async def test_start_missing_agent():
    improver = ContinuousImprover()
    with pytest.raises(ValueError, match="not found"):
        await improver.start("nonexistent")


@pytest.mark.anyio
async def test_start_and_stop():
    _seed_agent()
    _seed_feedback()
    _seed_eval_cases()

    improver = ContinuousImprover()

    # Use a very long interval so the loop doesn't actually run a cycle
    status = await improver.start(
        "test-agent",
        config={"cycle_interval_seconds": 9999, "max_cycles": 1},
    )
    assert status["status"] == "running"
    assert status["agent_id"] == "test-agent"
    assert status["cycles_completed"] == 0

    # Verify store has an optimization_runs record
    runs = store.list("optimization_runs", agent_id="test-agent")
    assert len(runs) == 1
    assert runs[0]["status"] == "running"

    # Stop
    stop_status = await improver.stop("test-agent")
    assert stop_status["status"] == "stopped"

    # Store record should be completed
    runs = store.list("optimization_runs", agent_id="test-agent")
    assert runs[0]["status"] == "completed"


@pytest.mark.anyio
async def test_start_duplicate_raises():
    _seed_agent()
    improver = ContinuousImprover()

    await improver.start(
        "test-agent",
        config={"cycle_interval_seconds": 9999, "max_cycles": 1},
    )
    with pytest.raises(RuntimeError, match="already running"):
        await improver.start("test-agent")

    await improver.stop("test-agent")


# ---------------------------------------------------------------------------
# Status
# ---------------------------------------------------------------------------


@pytest.mark.anyio
async def test_get_status():
    _seed_agent()
    improver = ContinuousImprover()

    await improver.start(
        "test-agent",
        config={"cycle_interval_seconds": 9999, "max_cycles": 1},
    )

    status = improver.get_status("test-agent")
    assert status["agent_id"] == "test-agent"
    assert status["status"] == "running"
    assert "config" in status

    await improver.stop("test-agent")


def test_get_status_missing():
    improver = ContinuousImprover()
    with pytest.raises(KeyError, match="No active loop"):
        improver.get_status("nonexistent")


@pytest.mark.anyio
async def test_get_all_statuses():
    _seed_agent("agent-1")
    _seed_agent("agent-2")
    improver = ContinuousImprover()

    await improver.start(
        "agent-1", config={"cycle_interval_seconds": 9999, "max_cycles": 1}
    )
    await improver.start(
        "agent-2", config={"cycle_interval_seconds": 9999, "max_cycles": 1}
    )

    statuses = improver.get_all_statuses()
    assert len(statuses) == 2
    agent_ids = {s["agent_id"] for s in statuses}
    assert agent_ids == {"agent-1", "agent-2"}

    await improver.stop("agent-1")
    await improver.stop("agent-2")


# ---------------------------------------------------------------------------
# Stop errors
# ---------------------------------------------------------------------------


@pytest.mark.anyio
async def test_stop_missing():
    improver = ContinuousImprover()
    with pytest.raises(KeyError, match="No active loop"):
        await improver.stop("nonexistent")


# ---------------------------------------------------------------------------
# Single cycle
# ---------------------------------------------------------------------------


@pytest.mark.anyio
async def test_run_single_cycle_missing_agent():
    improver = ContinuousImprover()
    with pytest.raises(ValueError, match="not found"):
        await improver.run_single_cycle("nonexistent")


@pytest.mark.anyio
async def test_run_single_cycle():
    _seed_agent()
    _seed_feedback()
    _seed_eval_cases()

    improver = ContinuousImprover()
    result = await improver.run_single_cycle("test-agent")

    assert result["agent_id"] == "test-agent"
    assert "cycle_id" in result
    assert "summary" in result
    assert isinstance(result.get("elapsed_seconds"), (int, float))

    # Should be recorded in history
    assert len(improver.history) == 1
    assert improver.history[0]["cycle_id"] == result["cycle_id"]


@pytest.mark.anyio
async def test_run_single_cycle_no_feedback():
    """Cycle with no feedback should still complete gracefully."""
    _seed_agent()

    improver = ContinuousImprover()
    result = await improver.run_single_cycle("test-agent")

    assert result["agent_id"] == "test-agent"
    assert result["proposals_generated"] == 0


# ---------------------------------------------------------------------------
# Default config
# ---------------------------------------------------------------------------


@pytest.mark.anyio
async def test_default_config_values():
    _seed_agent()
    improver = ContinuousImprover()

    status = await improver.start("test-agent", config={"cycle_interval_seconds": 9999, "max_cycles": 1})
    cfg = status["config"]

    assert cfg["max_experiments_per_day"] == 50
    assert cfg["auto_deploy"] is False

    await improver.stop("test-agent")


@pytest.mark.anyio
async def test_config_override():
    _seed_agent()
    improver = ContinuousImprover()

    status = await improver.start(
        "test-agent",
        config={
            "cycle_interval_seconds": 9999,
            "max_cycles": 5,
            "max_experiments_per_day": 10,
            "auto_deploy": True,
        },
    )
    cfg = status["config"]

    assert cfg["max_cycles"] == 5
    assert cfg["max_experiments_per_day"] == 10
    assert cfg["auto_deploy"] is True

    await improver.stop("test-agent")


# ---------------------------------------------------------------------------
# Experiment persistence
# ---------------------------------------------------------------------------


@pytest.mark.anyio
async def test_cycle_persists_experiments():
    _seed_agent()
    _seed_feedback()
    _seed_eval_cases()

    improver = ContinuousImprover()
    result = await improver.run_single_cycle("test-agent")

    # Experiments should be stored
    experiments = store.list("experiments", agent_id="test-agent")
    if result["proposals_generated"] > 0:
        assert len(experiments) > 0
        assert experiments[0]["source"] == "continuous_improvement_loop"
