"""Scheduler for continuous self-improvement loops.

Orchestrates the OptimizationLoop on a configurable schedule, managing
multiple agents' improvement loops, pausing/resuming, and enforcing
daily experiment limits.
"""

from __future__ import annotations

import asyncio
import copy
import logging
import time
import uuid
from datetime import datetime, timezone
from typing import Any

from ..api.store import store, _new_id, _now
from ..engine import (
    ABTester,
    FeedbackAnalyzer,
    LLMJudge,
    OptimizationLoop,
    ProposalGenerator,
    SafetyGate,
)

logger = logging.getLogger(__name__)

# Default configuration for improvement loops
_DEFAULTS: dict[str, Any] = {
    "cycle_interval_seconds": 300,
    "max_cycles": 100,
    "max_experiments_per_day": 50,
    "auto_deploy": False,
}


def _today() -> str:
    """Return today's date as YYYY-MM-DD in UTC."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


class ContinuousImprover:
    """Schedules and manages continuous self-improvement loops for agents.

    This is the orchestrator that runs the optimization loop on a schedule.
    It manages multiple agents' improvement loops, handles pausing/resuming,
    and enforces daily experiment limits.
    """

    def __init__(self) -> None:
        self.active_loops: dict[str, dict] = {}  # agent_id -> loop state
        self.history: list[dict] = []

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    async def start(self, agent_id: str, config: dict | None = None) -> dict:
        """Start continuous improvement for an agent.

        Config options:
        - cycle_interval_seconds: time between cycles (default 300)
        - max_cycles: max cycles per run (default 100)
        - max_experiments_per_day: daily experiment limit (default 50)
        - auto_deploy: whether to auto-deploy passing improvements (default False)

        Raises:
            ValueError: If the agent does not exist in the store.
            RuntimeError: If a loop is already running for this agent.
        """
        agent = store.get("agents", agent_id)
        if agent is None:
            raise ValueError(f"Agent '{agent_id}' not found in store")

        if agent_id in self.active_loops:
            state = self.active_loops[agent_id]
            if state["status"] == "running":
                raise RuntimeError(
                    f"Improvement loop already running for agent '{agent_id}'"
                )

        merged_config = {**_DEFAULTS, **(config or {})}

        loop_state: dict[str, Any] = {
            "agent_id": agent_id,
            "status": "running",
            "config": merged_config,
            "started_at": _now(),
            "stopped_at": None,
            "cycles_completed": 0,
            "experiments_today": 0,
            "experiments_today_date": _today(),
            "improvements_deployed": 0,
            "last_cycle_result": None,
            "task": None,
        }

        # Create the async background task
        task = asyncio.ensure_future(self._run_loop(agent_id, loop_state))
        loop_state["task"] = task
        self.active_loops[agent_id] = loop_state

        # Also record in the store so the API layer can query it
        run_record = {
            "id": _new_id(),
            "agent_id": agent_id,
            "status": "running",
            "started_at": loop_state["started_at"],
            "completed_at": None,
            "experiments_run": 0,
            "improvements_deployed": 0,
            "quality_start": self._current_quality(agent_id),
            "quality_current": self._current_quality(agent_id),
            "config": merged_config,
        }
        store.put("optimization_runs", run_record["id"], run_record)
        loop_state["run_id"] = run_record["id"]

        logger.info(
            "Started continuous improvement for agent %s (interval=%ds, max_cycles=%d)",
            agent_id,
            merged_config["cycle_interval_seconds"],
            merged_config["max_cycles"],
        )

        return self._public_status(loop_state)

    async def stop(self, agent_id: str) -> dict:
        """Stop improvement loop for an agent.

        Raises:
            KeyError: If no loop exists for this agent.
        """
        if agent_id not in self.active_loops:
            raise KeyError(f"No active loop for agent '{agent_id}'")

        state = self.active_loops[agent_id]

        # Cancel the background task if still running
        task: asyncio.Task | None = state.get("task")
        if task is not None and not task.done():
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass

        state["status"] = "stopped"
        state["stopped_at"] = _now()
        state["task"] = None

        # Update the store record
        run_id = state.get("run_id")
        if run_id:
            run_record = store.get("optimization_runs", run_id)
            if run_record:
                run_record["status"] = "completed"
                run_record["completed_at"] = state["stopped_at"]
                store.put("optimization_runs", run_id, run_record)

        logger.info(
            "Stopped continuous improvement for agent %s after %d cycles",
            agent_id,
            state["cycles_completed"],
        )

        return self._public_status(state)

    def get_status(self, agent_id: str) -> dict:
        """Get current status of an agent's improvement loop.

        Raises:
            KeyError: If no loop exists for this agent.
        """
        if agent_id not in self.active_loops:
            raise KeyError(f"No active loop for agent '{agent_id}'")

        return self._public_status(self.active_loops[agent_id])

    def get_all_statuses(self) -> list[dict]:
        """Get status of all active loops."""
        return [
            self._public_status(state) for state in self.active_loops.values()
        ]

    async def run_single_cycle(self, agent_id: str) -> dict:
        """Run a single optimization cycle for an agent.

        This is a one-shot cycle that does not require an active loop.
        Useful for manual triggering or testing.

        Raises:
            ValueError: If the agent does not exist in the store.
        """
        agent = store.get("agents", agent_id)
        if agent is None:
            raise ValueError(f"Agent '{agent_id}' not found in store")

        agent_config = agent.get("config") or {}
        auto_deploy = False

        # If there's an active loop, use its config
        if agent_id in self.active_loops:
            loop_config = self.active_loops[agent_id].get("config", {})
            auto_deploy = loop_config.get("auto_deploy", False)

        result = await self._execute_cycle(agent_id, agent_config, auto_deploy)

        # Record in history
        self.history.append(result)

        return result

    # ------------------------------------------------------------------
    # Internal loop runner
    # ------------------------------------------------------------------

    async def _run_loop(self, agent_id: str, state: dict) -> None:
        """Background coroutine that drives the continuous loop."""
        config = state["config"]
        max_cycles = config["max_cycles"]
        interval = config["cycle_interval_seconds"]

        try:
            for cycle_num in range(max_cycles):
                if state["status"] != "running":
                    break

                # Reset daily counter if the date has rolled over
                self._maybe_reset_daily_counter(state)

                # Check daily experiment limit
                if state["experiments_today"] >= config["max_experiments_per_day"]:
                    logger.info(
                        "Agent %s hit daily experiment limit (%d). "
                        "Waiting until tomorrow.",
                        agent_id,
                        config["max_experiments_per_day"],
                    )
                    # Sleep until midnight-ish, then re-check
                    await asyncio.sleep(min(interval, 3600))
                    continue

                agent = store.get("agents", agent_id)
                if agent is None:
                    logger.warning(
                        "Agent %s no longer exists. Stopping loop.", agent_id
                    )
                    state["status"] = "stopped"
                    state["stopped_at"] = _now()
                    break

                agent_config = agent.get("config") or {}
                auto_deploy = config.get("auto_deploy", False)

                logger.info(
                    "=== Continuous loop: cycle %d/%d for agent %s ===",
                    cycle_num + 1,
                    max_cycles,
                    agent_id,
                )

                try:
                    result = await self._execute_cycle(
                        agent_id, agent_config, auto_deploy
                    )
                except Exception:
                    logger.exception(
                        "Cycle %d failed for agent %s", cycle_num + 1, agent_id
                    )
                    result = {
                        "cycle_id": f"cycle_{uuid.uuid4().hex[:12]}",
                        "agent_id": agent_id,
                        "error": True,
                        "summary": "Cycle failed with an exception.",
                        "elapsed_seconds": 0,
                        "improvement_deployed": False,
                        "experiments_run": 0,
                    }

                # Update state
                state["cycles_completed"] += 1
                state["experiments_today"] += result.get("experiments_run", 0)
                if result.get("improvement_deployed"):
                    state["improvements_deployed"] += 1
                state["last_cycle_result"] = result

                # Update store record
                self._sync_run_record(state, result)

                # Record in history
                self.history.append(result)

                # Sleep between cycles (unless this is the last one)
                if cycle_num < max_cycles - 1 and state["status"] == "running":
                    await asyncio.sleep(interval)

        except asyncio.CancelledError:
            logger.info("Loop cancelled for agent %s", agent_id)
            raise
        finally:
            if state["status"] == "running":
                state["status"] = "completed"
                state["stopped_at"] = _now()
                run_id = state.get("run_id")
                if run_id:
                    run_record = store.get("optimization_runs", run_id)
                    if run_record:
                        run_record["status"] = "completed"
                        run_record["completed_at"] = state["stopped_at"]
                        store.put("optimization_runs", run_id, run_record)

    async def _execute_cycle(
        self, agent_id: str, agent_config: dict, auto_deploy: bool
    ) -> dict:
        """Run a single optimization cycle using the engine's OptimizationLoop."""
        # Gather feedback events from the store
        feedback_events = store.list("feedback", agent_id=agent_id)

        # Gather eval cases from the store.  The OptimizationLoop passes
        # expected_output to LLMJudge.score which expects a string, so we
        # serialize dict values.
        raw_eval_cases = store.list("eval_cases", agent_id=agent_id)
        eval_cases = []
        for case in raw_eval_cases:
            raw_input = case.get("input_data", {})
            input_text = (
                raw_input.get("query", "") if isinstance(raw_input, dict) else str(raw_input)
            )
            raw_expected = case.get("expected_output", "")
            expected_text = (
                str(raw_expected) if not isinstance(raw_expected, str) else raw_expected
            )
            eval_cases.append({"input": input_text, "expected_output": expected_text})

        # Gather safety config
        safety_configs = store.list("safety_configs", agent_id=agent_id)
        safety_config = safety_configs[0] if safety_configs else None

        # Build deploy callback
        on_deploy = self._make_deploy_callback(auto_deploy) if auto_deploy else None

        # Create a fresh OptimizationLoop for this cycle
        opt_loop = OptimizationLoop(
            feedback_analyzer=FeedbackAnalyzer(),
            proposal_generator=ProposalGenerator(),
            ab_tester=ABTester(),
            safety_gate=SafetyGate(),
            llm_judge=LLMJudge(),
            on_deploy=on_deploy,
        )

        result = await opt_loop.run_cycle(
            agent_id=agent_id,
            agent_config=agent_config,
            feedback_events=feedback_events,
            eval_cases=eval_cases,
            safety_config=safety_config,
        )

        # If auto_deploy is on and an improvement was deployed, persist
        # the new config back to the store
        if auto_deploy and result.get("improvement_deployed") and result.get("new_config"):
            self._persist_deployment(agent_id, result["new_config"])

        # Persist the experiment records to the store
        self._persist_experiment_records(agent_id, result)

        return result

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _current_quality(agent_id: str) -> float:
        """Compute current quality score from stored feedback."""
        feedback = store.list("feedback", agent_id=agent_id)
        scores = [f["score"] for f in feedback if f.get("score") is not None]
        if scores:
            return round(sum(scores) / len(scores), 4)
        return 0.5

    @staticmethod
    def _maybe_reset_daily_counter(state: dict) -> None:
        """Reset the daily experiment counter if the date has changed."""
        today = _today()
        if state["experiments_today_date"] != today:
            state["experiments_today"] = 0
            state["experiments_today_date"] = today

    @staticmethod
    def _sync_run_record(state: dict, cycle_result: dict) -> None:
        """Sync loop state back to the optimization_runs store record."""
        run_id = state.get("run_id")
        if not run_id:
            return
        run_record = store.get("optimization_runs", run_id)
        if not run_record:
            return

        run_record["experiments_run"] = (
            run_record.get("experiments_run", 0)
            + cycle_result.get("experiments_run", 0)
        )
        if cycle_result.get("improvement_deployed"):
            run_record["improvements_deployed"] = (
                run_record.get("improvements_deployed", 0) + 1
            )
        run_record["quality_current"] = cycle_result.get(
            "new_quality_score", run_record.get("quality_current", 0.5)
        )
        store.put("optimization_runs", run_id, run_record)

    @staticmethod
    def _persist_deployment(agent_id: str, new_config: dict) -> None:
        """Persist a deployed config change to the agent and config_history."""
        agent = store.get("agents", agent_id)
        if not agent:
            return

        now = _now()
        agent["config"] = new_config
        agent["version"] = agent.get("version", 1) + 1
        agent["updated_at"] = now
        store.put("agents", agent_id, agent)

        history_entry = {
            "id": _new_id(),
            "agent_id": agent_id,
            "version": agent["version"],
            "config": new_config,
            "changed_at": now,
            "change_reason": "auto-deployed by continuous improvement loop",
        }
        store.put("config_history", history_entry["id"], history_entry)

    @staticmethod
    def _persist_experiment_records(agent_id: str, cycle_result: dict) -> None:
        """Store experiment results from a cycle into the experiments store."""
        now = _now()
        proposals = cycle_result.get("proposals", [])
        best = cycle_result.get("best_experiment")
        deployed = cycle_result.get("improvement_deployed", False)

        for proposal in proposals:
            is_best = (
                best is not None
                and proposal.get("title") == best.get("title")
            )
            experiment = {
                "id": _new_id(),
                "agent_id": agent_id,
                "title": proposal.get("title", "Untitled"),
                "description": proposal.get("experiment_type", ""),
                "experiment_type": proposal.get("experiment_type", "unknown"),
                "status": "completed",
                "proposed_config": None,
                "baseline_config": None,
                "baseline_score": best.get("score_delta", 0) if is_best and best else 0,
                "candidate_score": 0,
                "score_delta": best.get("score_delta", 0) if is_best and best else 0,
                "eval_results": {},
                "safety_check_passed": True,
                "human_approved": None,
                "auto_deployed": deployed and is_best,
                "proposal_reasoning": proposal.get("predicted_impact", ""),
                "source": "continuous_improvement_loop",
                "created_at": now,
                "completed_at": now,
            }
            store.put("experiments", experiment["id"], experiment)

    @staticmethod
    def _make_deploy_callback(auto_deploy: bool):
        """Create a deploy callback for the OptimizationLoop."""
        if not auto_deploy:
            return None

        def _on_deploy(agent_id: str, new_config: dict) -> None:
            # The actual persistence is handled by _persist_deployment
            # after the cycle completes, so this is a no-op to avoid
            # double-writes.
            logger.info(
                "Deploy callback fired for agent %s (will persist after cycle)",
                agent_id,
            )

        return _on_deploy

    @staticmethod
    def _public_status(state: dict) -> dict:
        """Build a sanitized status dict (no internal asyncio Task)."""
        return {
            "agent_id": state["agent_id"],
            "status": state["status"],
            "config": state["config"],
            "started_at": state["started_at"],
            "stopped_at": state.get("stopped_at"),
            "cycles_completed": state["cycles_completed"],
            "experiments_today": state["experiments_today"],
            "improvements_deployed": state["improvements_deployed"],
            "last_cycle_result": state.get("last_cycle_result"),
        }
