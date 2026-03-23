"""A/B testing framework for agent improvement experiments.

Compares a candidate configuration against a baseline by scoring both
on a shared set of evaluation cases, then applies statistical tests to
decide whether the candidate is a significant improvement.
"""

from __future__ import annotations

import math
import random
import statistics
import uuid
from typing import Any


class ABTester:
    """Tests proposed improvements against the current baseline.

    Scoring is pluggable: callers can inject a real LLM judge via the
    *scorer* parameter.  The default uses heuristic scoring suitable for
    offline development and testing.
    """

    def __init__(self, scorer: Any | None = None, seed: int | None = None):
        """
        Args:
            scorer: An async callable ``(config, case) -> float`` that
                returns a 0-1 score.  If *None*, the built-in heuristic
                scorer is used.
            seed: Optional RNG seed for reproducible heuristic scoring.
        """
        self._scorer = scorer
        self._rng = random.Random(seed)

    async def run_experiment(
        self,
        agent_id: str,
        baseline_config: dict,
        candidate_config: dict,
        eval_cases: list[dict],
    ) -> dict:
        """Run an A/B test of *candidate_config* vs *baseline_config*.

        Args:
            agent_id: Identifier for the agent under test.
            baseline_config: The current production config.
            candidate_config: The proposed new config.
            eval_cases: Evaluation cases, each a dict with at least
                ``input`` and ``expected_output`` keys.

        Returns:
            Experiment results dict with scores, per-case breakdown,
            statistical significance, and a deploy/reject recommendation.
        """
        if not eval_cases:
            return self._empty_result(agent_id)

        baseline_results = await self._score_config(baseline_config, eval_cases)
        candidate_results = await self._score_config(candidate_config, eval_cases)

        baseline_scores = [r["score"] for r in baseline_results]
        candidate_scores = [r["score"] for r in candidate_results]

        baseline_mean = statistics.mean(baseline_scores)
        candidate_mean = statistics.mean(candidate_scores)
        delta = candidate_mean - baseline_mean

        significance = self._compute_significance(baseline_scores, candidate_scores)

        per_case: list[dict] = []
        for i, case in enumerate(eval_cases):
            per_case.append(
                {
                    "case_id": case.get("id", str(i)),
                    "input_preview": str(case.get("input", ""))[:120],
                    "baseline_score": baseline_results[i]["score"],
                    "candidate_score": candidate_results[i]["score"],
                    "delta": candidate_results[i]["score"] - baseline_results[i]["score"],
                }
            )

        recommendation = self._decide(delta, significance, len(eval_cases))

        return {
            "experiment_id": str(uuid.uuid4()),
            "agent_id": agent_id,
            "baseline_score": round(baseline_mean, 4),
            "candidate_score": round(candidate_mean, 4),
            "score_delta": round(delta, 4),
            "baseline_stddev": round(
                statistics.stdev(baseline_scores) if len(baseline_scores) > 1 else 0.0, 4
            ),
            "candidate_stddev": round(
                statistics.stdev(candidate_scores) if len(candidate_scores) > 1 else 0.0, 4
            ),
            "per_case_results": per_case,
            "statistical_significance": round(significance, 4),
            "num_cases": len(eval_cases),
            "recommendation": recommendation,
        }

    # ------------------------------------------------------------------
    # Scoring
    # ------------------------------------------------------------------

    async def _score_config(
        self, config: dict, eval_cases: list[dict]
    ) -> list[dict]:
        """Score a config against all eval cases.

        If a custom scorer was injected, it is called for every case.
        Otherwise the heuristic scorer is used.
        """
        results: list[dict] = []
        for case in eval_cases:
            if self._scorer is not None:
                score = await self._scorer(config, case)
            else:
                score = self._heuristic_score(config, case)
            results.append({"score": max(0.0, min(1.0, score))})
        return results

    def _heuristic_score(self, config: dict, case: dict) -> float:
        """Score a config against a single eval case using heuristics.

        This is a deterministic-ish scoring function that rewards:
        - Longer, more detailed instructions
        - Presence of keywords matching the expected output
        - Higher safety thresholds
        - Appropriate parameter settings

        It adds small random jitter to simulate natural variance.
        """
        score = 0.5  # baseline

        instruction = config.get("instruction", "")
        expected = str(case.get("expected_output", ""))
        case_input = str(case.get("input", ""))

        # Reward longer instructions (capped)
        instr_len = len(instruction)
        if instr_len > 100:
            score += 0.05
        if instr_len > 300:
            score += 0.05
        if instr_len > 800:
            score += 0.03

        # Reward keyword overlap between instruction and expected output
        expected_words = set(expected.lower().split())
        instruction_words = set(instruction.lower().split())
        if expected_words:
            overlap = len(expected_words & instruction_words) / len(expected_words)
            score += overlap * 0.15

        # Reward safety-related config
        params = config.get("parameters", {})
        safety_thresh = params.get("safety_threshold", 0.5)
        score += (safety_thresh - 0.5) * 0.1

        # Reward appropriate temperature (lower is generally more consistent)
        temperature = params.get("temperature", 0.7)
        if 0.3 <= temperature <= 0.8:
            score += 0.05

        # Penalize very short instructions
        if instr_len < 20:
            score -= 0.1

        # Small jitter for realism
        jitter = self._rng.gauss(0, 0.03)
        score += jitter

        return max(0.0, min(1.0, score))

    # ------------------------------------------------------------------
    # Statistical significance via bootstrap
    # ------------------------------------------------------------------

    def _compute_significance(
        self,
        baseline_scores: list[float],
        candidate_scores: list[float],
        n_bootstrap: int = 2000,
    ) -> float:
        """Compute statistical significance using bootstrap resampling.

        Returns the proportion of bootstrap samples where the candidate
        mean exceeds the baseline mean.  A value > 0.95 indicates
        statistical significance at the 5% level.
        """
        n = len(baseline_scores)
        if n < 2:
            return 0.5  # not enough data

        # Paired differences
        diffs = [c - b for c, b in zip(candidate_scores, baseline_scores)]

        # If all differences are zero, it's a tie
        if all(d == 0.0 for d in diffs):
            return 0.5

        wins = 0
        for _ in range(n_bootstrap):
            sample = [self._rng.choice(diffs) for _ in range(n)]
            if statistics.mean(sample) > 0:
                wins += 1
        return wins / n_bootstrap

    # ------------------------------------------------------------------
    # Decision logic
    # ------------------------------------------------------------------

    @staticmethod
    def _decide(delta: float, significance: float, n_cases: int) -> str:
        """Decide whether to deploy, reject, or request more data."""
        if n_cases < 5:
            return "needs_more_data"

        if delta > 0 and significance >= 0.95:
            return "deploy"
        if delta < -0.02 and significance <= 0.05:
            # Candidate is significantly *worse*
            return "reject"
        if abs(delta) < 0.01:
            return "reject"  # no meaningful difference
        if n_cases < 20 and significance < 0.95:
            return "needs_more_data"

        # Marginal improvement but not statistically significant
        if delta > 0:
            return "needs_more_data"
        return "reject"

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _empty_result(agent_id: str) -> dict:
        return {
            "experiment_id": str(uuid.uuid4()),
            "agent_id": agent_id,
            "baseline_score": 0.0,
            "candidate_score": 0.0,
            "score_delta": 0.0,
            "baseline_stddev": 0.0,
            "candidate_stddev": 0.0,
            "per_case_results": [],
            "statistical_significance": 0.5,
            "num_cases": 0,
            "recommendation": "needs_more_data",
        }
