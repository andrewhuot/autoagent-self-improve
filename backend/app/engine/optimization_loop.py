"""The core self-improvement loop: observe -> analyze -> propose -> test -> deploy.

Wires together the FeedbackAnalyzer, ProposalGenerator, ABTester,
SafetyGate, LLMJudge, and ImprovementMemory into a single coherent
optimization cycle.
"""

from __future__ import annotations

import asyncio
import copy
import logging
import time
import uuid
from typing import Any, Callable

from .ab_tester import ABTester
from .feedback_analyzer import FeedbackAnalyzer
from .improvement_memory import ImprovementMemory
from .llm_judge import LLMJudge
from .proposal_generator import ProposalGenerator
from .safety_gate import SafetyGate

logger = logging.getLogger(__name__)


class OptimizationLoop:
    """The core self-improvement loop.

    Orchestrates the full observe -> analyze -> propose -> test -> deploy
    pipeline.  Each cycle is idempotent and produces an audit-friendly
    result dict.
    """

    def __init__(
        self,
        feedback_analyzer: FeedbackAnalyzer | None = None,
        proposal_generator: ProposalGenerator | None = None,
        ab_tester: ABTester | None = None,
        safety_gate: SafetyGate | None = None,
        llm_judge: LLMJudge | None = None,
        improvement_memory: ImprovementMemory | None = None,
        on_deploy: Callable[[str, dict], Any] | None = None,
    ):
        """
        Args:
            feedback_analyzer: Analyzes feedback patterns.
            proposal_generator: Generates improvement proposals.
            ab_tester: Runs A/B experiments.
            safety_gate: Enforces safety constraints.
            llm_judge: Scores agent outputs.
            improvement_memory: Tracks experiment history.
            on_deploy: Optional callback invoked when a new config is
                deployed.  Receives ``(agent_id, new_config)``.
        """
        self.feedback_analyzer = feedback_analyzer or FeedbackAnalyzer()
        self.proposal_generator = proposal_generator or ProposalGenerator()
        self.ab_tester = ab_tester or ABTester()
        self.safety_gate = safety_gate or SafetyGate()
        self.llm_judge = llm_judge or LLMJudge()
        self.memory = improvement_memory or ImprovementMemory()
        self._on_deploy = on_deploy

    async def run_cycle(
        self,
        agent_id: str,
        agent_config: dict,
        feedback_events: list[dict],
        eval_cases: list[dict],
        safety_config: dict | None = None,
        improvement_history: list[dict] | None = None,
    ) -> dict:
        """Run one full optimization cycle.

        Steps:
            1. OBSERVE  — Analyze feedback patterns
            2. ANALYZE  — Identify improvement opportunities
            3. PROPOSE  — Generate candidate improvements
            4. TEST     — A/B test candidates against baseline
            5. DEPLOY   — Apply the best improvement if it passes safety gates

        Args:
            agent_id: The agent to optimize.
            agent_config: Current agent configuration.
            feedback_events: Raw feedback events for analysis.
            eval_cases: Evaluation cases for A/B testing.
            safety_config: Safety threshold overrides.
            improvement_history: Explicit history override (otherwise uses
                the internal ImprovementMemory).

        Returns:
            Cycle result dict with full audit trail.
        """
        cycle_id = f"cycle_{uuid.uuid4().hex[:12]}"
        start_time = time.time()
        logger.info("Starting optimization cycle %s for agent %s", cycle_id, agent_id)

        history = improvement_history or self.memory.get_history_summary()

        # ------------------------------------------------------------------
        # Step 1: OBSERVE — analyze feedback patterns
        # ------------------------------------------------------------------
        logger.info("[%s] Step 1: Analyzing feedback patterns", cycle_id)
        feedback_analysis = await self.feedback_analyzer.analyze_patterns(
            agent_id, feedback_events
        )

        if feedback_analysis["total_events"] == 0:
            return self._no_data_result(cycle_id, agent_id, start_time)

        # ------------------------------------------------------------------
        # Step 2: ANALYZE — score current quality with LLM judge
        # ------------------------------------------------------------------
        logger.info("[%s] Step 2: Scoring current quality", cycle_id)
        baseline_scores: list[dict] = []
        for case in eval_cases[:20]:  # cap to avoid runaway scoring
            judge_result = await self.llm_judge.score(
                case.get("input", ""),
                case.get("expected_output", ""),
            )
            baseline_scores.append(judge_result)

        current_quality = (
            sum(s["overall_score"] for s in baseline_scores) / len(baseline_scores)
            if baseline_scores
            else 0.5
        )

        # ------------------------------------------------------------------
        # Step 3: PROPOSE — generate candidate improvements
        # ------------------------------------------------------------------
        logger.info("[%s] Step 3: Generating proposals", cycle_id)
        direction = self.memory.suggest_direction(feedback_analysis)
        logger.info("[%s] Memory suggests: %s", cycle_id, direction)

        proposals = await self.proposal_generator.generate_proposals(
            agent_config=agent_config,
            feedback_analysis=feedback_analysis,
            improvement_history=history,
            num_proposals=3,
        )
        logger.info("[%s] Generated %d proposals", cycle_id, len(proposals))

        if not proposals:
            return self._no_proposals_result(
                cycle_id, agent_id, feedback_analysis, current_quality, start_time
            )

        # ------------------------------------------------------------------
        # Step 4: TEST — A/B test each proposal against baseline
        # ------------------------------------------------------------------
        logger.info("[%s] Step 4: Running A/B tests", cycle_id)
        experiments: list[dict] = []
        for proposal in proposals:
            experiment = await self.ab_tester.run_experiment(
                agent_id=agent_id,
                baseline_config=agent_config,
                candidate_config=proposal["proposed_config"],
                eval_cases=eval_cases,
            )
            # Enrich experiment with proposal metadata
            experiment["proposal"] = proposal
            experiment["risk_level"] = proposal.get("risk_level", "medium")
            experiment["experiment_type"] = proposal.get("experiment_type", "unknown")
            experiments.append(experiment)

        # ------------------------------------------------------------------
        # Step 5: DEPLOY — find the best candidate and check safety gates
        # ------------------------------------------------------------------
        logger.info("[%s] Step 5: Evaluating experiments for deployment", cycle_id)
        best_experiment = None
        best_safety = None
        deployed = False
        new_config = agent_config

        # Sort by score delta descending
        experiments.sort(key=lambda e: e.get("score_delta", 0), reverse=True)

        for experiment in experiments:
            if experiment.get("recommendation") == "reject":
                # Record rejection
                self.memory.record(
                    experiment.get("proposal", {}),
                    {
                        "deployed": False,
                        "score_delta": experiment.get("score_delta", 0),
                        "baseline_score": experiment.get("baseline_score", 0),
                        "candidate_score": experiment.get("candidate_score", 0),
                        "recommendation": "reject",
                        "statistical_significance": experiment.get(
                            "statistical_significance", 0
                        ),
                    },
                )
                continue

            safety_result = self.safety_gate.check(
                candidate_score=experiment.get("candidate_score", 0),
                baseline_score=experiment.get("baseline_score", 0),
                safety_config=safety_config,
                experiment_results=experiment,
            )

            if safety_result["passed"] and not safety_result["requires_human_approval"]:
                best_experiment = experiment
                best_safety = safety_result
                deployed = True
                new_config = experiment["proposal"]["proposed_config"]

                # Record success
                self.memory.record(
                    experiment["proposal"],
                    {
                        "deployed": True,
                        "score_delta": experiment.get("score_delta", 0),
                        "baseline_score": experiment.get("baseline_score", 0),
                        "candidate_score": experiment.get("candidate_score", 0),
                        "recommendation": experiment.get("recommendation", "deploy"),
                        "statistical_significance": experiment.get(
                            "statistical_significance", 0
                        ),
                    },
                )

                # Invoke deploy callback
                if self._on_deploy is not None:
                    try:
                        result = self._on_deploy(agent_id, new_config)
                        if asyncio.iscoroutine(result):
                            await result
                    except Exception:
                        logger.exception(
                            "[%s] Deploy callback failed", cycle_id
                        )

                break  # deploy the first passing candidate
            elif safety_result["passed"] and safety_result["requires_human_approval"]:
                # Record as pending
                self.memory.record(
                    experiment["proposal"],
                    {
                        "deployed": False,
                        "score_delta": experiment.get("score_delta", 0),
                        "baseline_score": experiment.get("baseline_score", 0),
                        "candidate_score": experiment.get("candidate_score", 0),
                        "recommendation": "pending_human_approval",
                        "statistical_significance": experiment.get(
                            "statistical_significance", 0
                        ),
                    },
                )
                if best_experiment is None:
                    best_experiment = experiment
                    best_safety = safety_result
            else:
                # Failed safety gates
                self.memory.record(
                    experiment.get("proposal", {}),
                    {
                        "deployed": False,
                        "score_delta": experiment.get("score_delta", 0),
                        "baseline_score": experiment.get("baseline_score", 0),
                        "candidate_score": experiment.get("candidate_score", 0),
                        "recommendation": "blocked_by_safety",
                        "statistical_significance": experiment.get(
                            "statistical_significance", 0
                        ),
                    },
                )

        elapsed = time.time() - start_time
        new_quality = (
            best_experiment.get("candidate_score", current_quality)
            if best_experiment
            else current_quality
        )

        summary = self._build_summary(
            cycle_id=cycle_id,
            proposals_count=len(proposals),
            experiments_count=len(experiments),
            deployed=deployed,
            best_experiment=best_experiment,
            best_safety=best_safety,
            elapsed=elapsed,
        )

        logger.info("[%s] Cycle complete: %s", cycle_id, summary)

        return {
            "cycle_id": cycle_id,
            "agent_id": agent_id,
            "feedback_analysis": feedback_analysis,
            "current_quality_score": round(current_quality, 4),
            "proposals_generated": len(proposals),
            "proposals": [
                {
                    "title": p.get("title"),
                    "experiment_type": p.get("experiment_type"),
                    "risk_level": p.get("risk_level"),
                    "predicted_impact": p.get("predicted_impact"),
                }
                for p in proposals
            ],
            "experiments_run": len(experiments),
            "best_experiment": (
                {
                    "title": best_experiment["proposal"]["title"],
                    "score_delta": best_experiment.get("score_delta", 0),
                    "recommendation": best_experiment.get("recommendation"),
                    "statistical_significance": best_experiment.get(
                        "statistical_significance", 0
                    ),
                }
                if best_experiment
                else None
            ),
            "safety_result": best_safety,
            "improvement_deployed": deployed,
            "new_config": new_config if deployed else None,
            "new_quality_score": round(new_quality, 4),
            "elapsed_seconds": round(elapsed, 2),
            "memory_stats": {
                "total_experiments": self.memory.total_experiments(),
                "total_deployed": self.memory.total_deployed(),
                "cumulative_improvement": round(
                    self.memory.cumulative_improvement(), 4
                ),
            },
            "summary": summary,
        }

    async def run_continuous(
        self,
        agent_id: str,
        agent_config: dict,
        feedback_events_fn: Callable[[], list[dict]],
        eval_cases_fn: Callable[[], list[dict]],
        safety_config: dict | None = None,
        max_cycles: int = 10,
        pause_between_cycles: float = 60.0,
        on_cycle_complete: Callable[[dict], Any] | None = None,
    ) -> list[dict]:
        """Run the optimization loop continuously.

        Args:
            agent_id: The agent to optimize.
            agent_config: Starting config (mutated in place on deploy).
            feedback_events_fn: Callable that returns the latest feedback
                events each cycle.
            eval_cases_fn: Callable that returns the current eval cases.
            safety_config: Safety threshold overrides.
            max_cycles: Maximum number of cycles to run.
            pause_between_cycles: Seconds to wait between cycles.
            on_cycle_complete: Optional callback after each cycle.

        Returns:
            List of all cycle result dicts.
        """
        results: list[dict] = []
        current_config = copy.deepcopy(agent_config)

        for i in range(max_cycles):
            logger.info(
                "=== Continuous loop: cycle %d/%d for agent %s ===",
                i + 1,
                max_cycles,
                agent_id,
            )

            feedback_events = feedback_events_fn()
            eval_cases = eval_cases_fn()

            cycle_result = await self.run_cycle(
                agent_id=agent_id,
                agent_config=current_config,
                feedback_events=feedback_events,
                eval_cases=eval_cases,
                safety_config=safety_config,
            )
            results.append(cycle_result)

            # Update config if deployed
            if cycle_result["improvement_deployed"] and cycle_result.get("new_config"):
                current_config = copy.deepcopy(cycle_result["new_config"])

            if on_cycle_complete is not None:
                try:
                    cb_result = on_cycle_complete(cycle_result)
                    if asyncio.iscoroutine(cb_result):
                        await cb_result
                except Exception:
                    logger.exception("on_cycle_complete callback failed")

            # Don't pause after the last cycle
            if i < max_cycles - 1:
                logger.info(
                    "Pausing %.1f seconds before next cycle", pause_between_cycles
                )
                await asyncio.sleep(pause_between_cycles)

        return results

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _build_summary(
        cycle_id: str,
        proposals_count: int,
        experiments_count: int,
        deployed: bool,
        best_experiment: dict | None,
        best_safety: dict | None,
        elapsed: float,
    ) -> str:
        parts = [f"Cycle {cycle_id}:"]
        parts.append(f"generated {proposals_count} proposals,")
        parts.append(f"ran {experiments_count} experiments.")

        if deployed and best_experiment:
            title = best_experiment.get("proposal", {}).get("title", "?")
            delta = best_experiment.get("score_delta", 0)
            parts.append(
                f"Deployed '{title}' with score delta {delta:+.4f}."
            )
        elif best_experiment:
            rec = best_experiment.get("recommendation", "?")
            parts.append(f"Best candidate status: {rec}. Not deployed.")
        else:
            parts.append("No viable candidates found.")

        parts.append(f"Completed in {elapsed:.1f}s.")
        return " ".join(parts)

    @staticmethod
    def _no_data_result(
        cycle_id: str, agent_id: str, start_time: float
    ) -> dict:
        elapsed = time.time() - start_time
        return {
            "cycle_id": cycle_id,
            "agent_id": agent_id,
            "feedback_analysis": {"total_events": 0},
            "current_quality_score": 0.0,
            "proposals_generated": 0,
            "proposals": [],
            "experiments_run": 0,
            "best_experiment": None,
            "safety_result": None,
            "improvement_deployed": False,
            "new_config": None,
            "new_quality_score": 0.0,
            "elapsed_seconds": round(elapsed, 2),
            "memory_stats": {
                "total_experiments": 0,
                "total_deployed": 0,
                "cumulative_improvement": 0.0,
            },
            "summary": (
                f"Cycle {cycle_id}: no feedback data available. "
                "Skipping optimization."
            ),
        }

    @staticmethod
    def _no_proposals_result(
        cycle_id: str,
        agent_id: str,
        feedback_analysis: dict,
        current_quality: float,
        start_time: float,
    ) -> dict:
        elapsed = time.time() - start_time
        return {
            "cycle_id": cycle_id,
            "agent_id": agent_id,
            "feedback_analysis": feedback_analysis,
            "current_quality_score": round(current_quality, 4),
            "proposals_generated": 0,
            "proposals": [],
            "experiments_run": 0,
            "best_experiment": None,
            "safety_result": None,
            "improvement_deployed": False,
            "new_config": None,
            "new_quality_score": round(current_quality, 4),
            "elapsed_seconds": round(elapsed, 2),
            "memory_stats": {
                "total_experiments": 0,
                "total_deployed": 0,
                "cumulative_improvement": 0.0,
            },
            "summary": (
                f"Cycle {cycle_id}: analyzed {feedback_analysis['total_events']} "
                "events but generated no proposals."
            ),
        }
