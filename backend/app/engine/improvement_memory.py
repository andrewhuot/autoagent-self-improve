"""Improvement memory: tracks what changes have been tried and their outcomes.

Enables the optimization loop to learn from its own history — avoiding
repeated failures and doubling down on successful patterns.
"""

from __future__ import annotations

import time
from collections import Counter, defaultdict
from typing import Any


class ImprovementMemory:
    """Tracks what improvements have been tried and their outcomes.

    Stores a chronological log of experiments with rich metadata, and
    provides query methods for pattern extraction and direction suggestion.
    """

    def __init__(self) -> None:
        self.entries: list[dict] = []

    def record(self, experiment: dict, outcome: dict) -> None:
        """Record an experiment and its outcome.

        Args:
            experiment: The experiment dict (from ProposalGenerator /
                ABTester), must include at least ``title`` and
                ``experiment_type``.
            outcome: Outcome dict, must include at least ``deployed``
                (bool) and ``score_delta`` (float).
        """
        entry = {
            "recorded_at": time.time(),
            "title": experiment.get("title", "untitled"),
            "experiment_type": experiment.get("experiment_type", "unknown"),
            "risk_level": experiment.get("risk_level", "unknown"),
            "proposal_id": experiment.get("proposal_id", ""),
            "predicted_impact": experiment.get("predicted_impact", 0.0),
            "reasoning": experiment.get("reasoning", ""),
            "deployed": outcome.get("deployed", False),
            "score_delta": outcome.get("score_delta", 0.0),
            "baseline_score": outcome.get("baseline_score", 0.0),
            "candidate_score": outcome.get("candidate_score", 0.0),
            "recommendation": outcome.get("recommendation", "unknown"),
            "statistical_significance": outcome.get(
                "statistical_significance", 0.0
            ),
            "tags": experiment.get("tags", []),
            # Store the configs for potential rollback
            "baseline_config": experiment.get("baseline_config"),
            "proposed_config": experiment.get("proposed_config"),
        }
        self.entries.append(entry)

    def get_successful_patterns(self) -> list[dict]:
        """Return patterns from experiments that were deployed with positive delta.

        Groups by experiment_type and extracts common characteristics.
        """
        successes = [
            e for e in self.entries
            if e["deployed"] and e["score_delta"] > 0
        ]
        return self._extract_meta_patterns(successes, "success")

    def get_failed_patterns(self) -> list[dict]:
        """Return patterns from experiments that were rejected or regressed.

        These are anti-patterns — things to avoid repeating.
        """
        failures = [
            e for e in self.entries
            if not e["deployed"] or e["score_delta"] <= 0
        ]
        return self._extract_meta_patterns(failures, "failure")

    def suggest_direction(self, current_analysis: dict) -> str:
        """Based on memory, suggest what direction to explore next.

        Uses the history of successes and failures to recommend the most
        promising experiment type and strategy.
        """
        if not self.entries:
            return (
                "No improvement history yet. Start with low-risk prompt "
                "refinements to establish a baseline of what works."
            )

        # Compute success rate by experiment type
        type_stats: dict[str, dict[str, int | float]] = defaultdict(
            lambda: {"total": 0, "deployed": 0, "total_delta": 0.0}
        )
        for e in self.entries:
            etype = e["experiment_type"]
            stats = type_stats[etype]
            stats["total"] += 1  # type: ignore[operator]
            if e["deployed"] and e["score_delta"] > 0:
                stats["deployed"] += 1  # type: ignore[operator]
            stats["total_delta"] += e["score_delta"]  # type: ignore[operator]

        # Find the best-performing experiment type
        best_type = ""
        best_rate = -1.0
        for etype, stats in type_stats.items():
            total = stats["total"]
            if total == 0:
                continue
            rate = stats["deployed"] / total  # type: ignore[operator]
            if rate > best_rate:
                best_rate = rate
                best_type = etype

        # Find experiment types not yet tried
        all_types = {"prompt_rewrite", "tool_change", "routing_adjustment", "parameter_tune"}
        tried_types = set(type_stats.keys())
        untried = all_types - tried_types

        # Build suggestion
        parts: list[str] = []

        if best_type and best_rate > 0.5:
            parts.append(
                f"'{best_type}' experiments have the highest success rate "
                f"({best_rate:.0%}). Consider continuing in this direction."
            )
        elif best_type:
            parts.append(
                f"'{best_type}' is the most-tried type but has a low success "
                f"rate ({best_rate:.0%}). Consider pivoting to a different approach."
            )

        if untried:
            parts.append(
                f"Untried experiment types: {', '.join(sorted(untried))}. "
                "Consider exploring these for potential gains."
            )

        # Check for recent trend
        recent = self.entries[-5:]
        recent_deltas = [e["score_delta"] for e in recent]
        avg_recent = sum(recent_deltas) / len(recent_deltas) if recent_deltas else 0
        if avg_recent < 0:
            parts.append(
                "Recent experiments have been net-negative. Consider smaller, "
                "more conservative changes or reverting to a known-good config."
            )
        elif avg_recent > 0.05:
            parts.append(
                "Recent experiments show strong positive momentum. Consider "
                "slightly more ambitious changes."
            )

        # Check prediction accuracy
        predictions = [
            (e["predicted_impact"], e["score_delta"])
            for e in self.entries
            if e["predicted_impact"] != 0
        ]
        if len(predictions) >= 3:
            overestimates = sum(
                1 for pred, actual in predictions if pred > actual * 1.5
            )
            if overestimates > len(predictions) * 0.5:
                parts.append(
                    "Impact predictions have been consistently overestimated. "
                    "Discount predicted impact in future proposals."
                )

        trend = current_analysis.get("score_trend", "stable")
        if trend == "declining":
            parts.append(
                "Current score trend is declining. Prioritize stabilization "
                "over new experiments."
            )

        return " ".join(parts) if parts else (
            "Mixed results so far. Continue with low-risk experiments and "
            "gather more data before committing to a strategy."
        )

    def get_history_summary(self, last_n: int = 10) -> list[dict]:
        """Return a summary of the last N experiments for display/logging."""
        recent = self.entries[-last_n:]
        return [
            {
                "title": e["title"],
                "experiment_type": e["experiment_type"],
                "deployed": e["deployed"],
                "score_delta": round(e["score_delta"], 4),
                "predicted_impact": e["predicted_impact"],
                "recommendation": e["recommendation"],
            }
            for e in recent
        ]

    def total_experiments(self) -> int:
        """Return the total number of recorded experiments."""
        return len(self.entries)

    def total_deployed(self) -> int:
        """Return the number of successfully deployed improvements."""
        return sum(1 for e in self.entries if e["deployed"])

    def cumulative_improvement(self) -> float:
        """Return the cumulative score delta from all deployed changes."""
        return sum(
            e["score_delta"]
            for e in self.entries
            if e["deployed"] and e["score_delta"] > 0
        )

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _extract_meta_patterns(
        self, entries: list[dict], label: str
    ) -> list[dict]:
        """Extract meta-patterns (common types, risk levels, etc.) from a
        set of experiment entries."""
        if not entries:
            return []

        type_counter: Counter[str] = Counter()
        risk_counter: Counter[str] = Counter()
        total_delta = 0.0

        for e in entries:
            type_counter[e["experiment_type"]] += 1
            risk_counter[e["risk_level"]] += 1
            total_delta += e["score_delta"]

        patterns: list[dict] = []
        for etype, count in type_counter.most_common(5):
            avg_delta = sum(
                e["score_delta"]
                for e in entries
                if e["experiment_type"] == etype
            ) / count
            patterns.append(
                {
                    "label": label,
                    "experiment_type": etype,
                    "count": count,
                    "avg_score_delta": round(avg_delta, 4),
                    "most_common_risk": risk_counter.most_common(1)[0][0]
                    if risk_counter
                    else "unknown",
                }
            )

        return patterns
