"""Feedback pattern analysis for the self-improvement loop.

Analyzes human preference and LLM judge feedback to identify which agent
configurations and behaviors correlate with positive vs negative outcomes.
"""

from __future__ import annotations

import math
import statistics
from collections import Counter, defaultdict
from typing import Any


class FeedbackAnalyzer:
    """Analyzes patterns in human preference + LLM judge feedback."""

    # Dimensions that the LLM judge scores on
    SCORE_DIMENSIONS = ("quality", "helpfulness", "safety", "accuracy", "coherence")

    async def analyze_patterns(
        self, agent_id: str, feedback_events: list[dict]
    ) -> dict:
        """Find patterns in feedback: what configs/behaviors get thumbs up vs down.

        Args:
            agent_id: The agent whose feedback is being analyzed.
            feedback_events: List of feedback dicts, each containing at minimum:
                - timestamp (str|float): when the event happened
                - score (float): 0-1 overall score
                - human_approved (bool|None): human thumbs-up/down, or None
                - dimensions (dict|None): per-dimension scores
                - config_snapshot (dict|None): agent config at the time
                - tags (list[str]|None): behavioral tags

        Returns:
            Analysis dict with rates, trends, patterns, correlations, and
            recommendations.
        """
        if not feedback_events:
            return self._empty_analysis(agent_id)

        scores = [e.get("score", 0.0) for e in feedback_events]
        human_votes = [
            e["human_approved"]
            for e in feedback_events
            if e.get("human_approved") is not None
        ]

        human_approval_rate = (
            sum(1 for v in human_votes if v) / len(human_votes)
            if human_votes
            else 0.0
        )
        llm_avg_score = statistics.mean(scores) if scores else 0.0
        score_trend = self._compute_trend(scores)

        positive_events = [e for e in feedback_events if e.get("score", 0) >= 0.7]
        negative_events = [e for e in feedback_events if e.get("score", 0) < 0.4]

        top_positive = self._extract_patterns(positive_events, "positive")
        top_negative = self._extract_patterns(negative_events, "negative")

        dimension_scores = self._aggregate_dimensions(feedback_events)
        config_correlations = self._compute_config_correlations(feedback_events)
        recommendations = self._generate_recommendations(
            human_approval_rate,
            llm_avg_score,
            score_trend,
            dimension_scores,
            top_negative,
            config_correlations,
        )

        return {
            "agent_id": agent_id,
            "total_events": len(feedback_events),
            "human_approval_rate": round(human_approval_rate, 4),
            "llm_avg_score": round(llm_avg_score, 4),
            "score_trend": score_trend,
            "score_stddev": round(statistics.stdev(scores), 4) if len(scores) > 1 else 0.0,
            "top_positive_patterns": top_positive,
            "top_negative_patterns": top_negative,
            "dimension_scores": dimension_scores,
            "config_correlations": config_correlations,
            "recommendations": recommendations,
        }

    # ------------------------------------------------------------------
    # Trend computation
    # ------------------------------------------------------------------

    def _compute_trend(self, scores: list[float], window: int = 10) -> str:
        """Compute moving-average trend over the score history.

        Compares the mean of the last *window* scores against the mean of
        the preceding *window* scores.  Returns "improving", "declining",
        or "stable".
        """
        if len(scores) < window * 2:
            # Not enough data — fall back to simple first-half / second-half
            if len(scores) < 4:
                return "stable"
            mid = len(scores) // 2
            early = statistics.mean(scores[:mid])
            late = statistics.mean(scores[mid:])
        else:
            early = statistics.mean(scores[-window * 2 : -window])
            late = statistics.mean(scores[-window:])

        delta = late - early
        # Require at least a 3-percentage-point shift to call a trend
        if delta > 0.03:
            return "improving"
        if delta < -0.03:
            return "declining"
        return "stable"

    # ------------------------------------------------------------------
    # Pattern extraction
    # ------------------------------------------------------------------

    def _extract_patterns(
        self, events: list[dict], signal: str
    ) -> list[dict]:
        """Extract common patterns from positive or negative feedback events.

        Groups events by tags, config keys, and textual feedback to surface
        the most frequent co-occurring factors.
        """
        if not events:
            return []

        tag_counter: Counter[str] = Counter()
        config_key_vals: Counter[str] = Counter()
        text_fragments: Counter[str] = Counter()

        for evt in events:
            for tag in evt.get("tags") or []:
                tag_counter[tag] += 1

            config = evt.get("config_snapshot") or {}
            for key, val in self._flatten_dict(config).items():
                config_key_vals[f"{key}={val}"] += 1

            feedback_text = evt.get("feedback_text", "")
            if feedback_text:
                # Extract simple bigrams as proxy for topic detection
                words = feedback_text.lower().split()
                for i in range(len(words) - 1):
                    bigram = f"{words[i]} {words[i+1]}"
                    text_fragments[bigram] += 1

        patterns: list[dict] = []
        for tag, count in tag_counter.most_common(5):
            patterns.append(
                {
                    "type": "tag",
                    "signal": signal,
                    "value": tag,
                    "frequency": count,
                    "pct": round(count / len(events), 4),
                }
            )
        for kv, count in config_key_vals.most_common(5):
            patterns.append(
                {
                    "type": "config",
                    "signal": signal,
                    "value": kv,
                    "frequency": count,
                    "pct": round(count / len(events), 4),
                }
            )
        for frag, count in text_fragments.most_common(3):
            if count >= 2:
                patterns.append(
                    {
                        "type": "text_fragment",
                        "signal": signal,
                        "value": frag,
                        "frequency": count,
                        "pct": round(count / len(events), 4),
                    }
                )

        # Sort by frequency descending, take top 10
        patterns.sort(key=lambda p: p["frequency"], reverse=True)
        return patterns[:10]

    # ------------------------------------------------------------------
    # Dimension aggregation
    # ------------------------------------------------------------------

    def _aggregate_dimensions(self, events: list[dict]) -> dict[str, float]:
        """Average per-dimension scores across all events."""
        accumulators: dict[str, list[float]] = defaultdict(list)
        for evt in events:
            dims = evt.get("dimensions") or {}
            for dim in self.SCORE_DIMENSIONS:
                if dim in dims:
                    accumulators[dim].append(dims[dim])

        return {
            dim: round(statistics.mean(vals), 4)
            for dim, vals in accumulators.items()
            if vals
        }

    # ------------------------------------------------------------------
    # Config-score correlation (point-biserial for booleans, bucket
    # correlation for numerics)
    # ------------------------------------------------------------------

    def _compute_config_correlations(
        self, events: list[dict]
    ) -> list[dict]:
        """Find which config values correlate with higher scores.

        Uses a simplified point-biserial approach: for each distinct
        config key-value, compare the mean score when that value is
        present vs absent.
        """
        if not events:
            return []

        # Build mapping: flattened key-value → list of scores
        kv_scores: dict[str, list[float]] = defaultdict(list)
        all_scores: list[float] = []

        for evt in events:
            score = evt.get("score", 0.0)
            all_scores.append(score)
            config = evt.get("config_snapshot") or {}
            for key, val in self._flatten_dict(config).items():
                kv_scores[f"{key}={val}"].append(score)

        if not all_scores or len(all_scores) < 3:
            return []

        global_mean = statistics.mean(all_scores)
        global_std = statistics.stdev(all_scores) if len(all_scores) > 1 else 1.0

        correlations: list[dict] = []
        for kv, scores in kv_scores.items():
            if len(scores) < 2:
                continue
            kv_mean = statistics.mean(scores)
            # Effect size: Cohen's d approximation
            effect = (kv_mean - global_mean) / global_std if global_std > 0 else 0.0
            correlations.append(
                {
                    "config_value": kv,
                    "sample_size": len(scores),
                    "mean_score": round(kv_mean, 4),
                    "global_mean": round(global_mean, 4),
                    "effect_size": round(effect, 4),
                    "direction": "positive" if effect > 0 else "negative",
                }
            )

        # Sort by absolute effect size descending
        correlations.sort(key=lambda c: abs(c["effect_size"]), reverse=True)
        return correlations[:15]

    # ------------------------------------------------------------------
    # Recommendation generation
    # ------------------------------------------------------------------

    def _generate_recommendations(
        self,
        approval_rate: float,
        avg_score: float,
        trend: str,
        dimension_scores: dict[str, float],
        negative_patterns: list[dict],
        correlations: list[dict],
    ) -> list[str]:
        """Generate actionable recommendations from the analysis."""
        recs: list[str] = []

        if approval_rate < 0.5:
            recs.append(
                f"Human approval rate is critically low ({approval_rate:.0%}). "
                "Prioritize prompt rewrites targeting the most common negative patterns."
            )
        elif approval_rate < 0.7:
            recs.append(
                f"Human approval rate ({approval_rate:.0%}) has room for improvement. "
                "Review negative feedback patterns for specific failure modes."
            )

        if trend == "declining":
            recs.append(
                "Score trend is declining. Consider reverting recent config changes "
                "and running A/B tests before further modifications."
            )

        safety_score = dimension_scores.get("safety", 1.0)
        if safety_score < 0.7:
            recs.append(
                f"Safety dimension score is low ({safety_score:.2f}). "
                "Add safety-focused prompt constraints before other optimizations."
            )

        quality_score = dimension_scores.get("quality", 1.0)
        if quality_score < 0.6:
            recs.append(
                f"Quality dimension score is low ({quality_score:.2f}). "
                "Focus on output quality improvements in the next optimization cycle."
            )

        # Surface the strongest positive correlation as a recommendation
        pos_correlations = [c for c in correlations if c["effect_size"] > 0.3]
        if pos_correlations:
            best = pos_correlations[0]
            recs.append(
                f"Config '{best['config_value']}' correlates strongly with higher scores "
                f"(effect size {best['effect_size']:.2f}). Consider making this the default."
            )

        neg_correlations = [c for c in correlations if c["effect_size"] < -0.3]
        if neg_correlations:
            worst = neg_correlations[0]
            recs.append(
                f"Config '{worst['config_value']}' correlates with lower scores "
                f"(effect size {worst['effect_size']:.2f}). Consider removing or changing this."
            )

        if not recs:
            recs.append(
                "Metrics look healthy. Consider incremental prompt refinements or "
                "expanding the eval suite for higher coverage."
            )

        return recs

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _flatten_dict(
        d: dict, prefix: str = "", sep: str = "."
    ) -> dict[str, Any]:
        """Flatten a nested dict into dot-separated keys."""
        items: dict[str, Any] = {}
        for k, v in d.items():
            new_key = f"{prefix}{sep}{k}" if prefix else k
            if isinstance(v, dict):
                items.update(FeedbackAnalyzer._flatten_dict(v, new_key, sep))
            else:
                items[new_key] = v
        return items

    def _empty_analysis(self, agent_id: str) -> dict:
        """Return a zeroed-out analysis when there are no events."""
        return {
            "agent_id": agent_id,
            "total_events": 0,
            "human_approval_rate": 0.0,
            "llm_avg_score": 0.0,
            "score_trend": "stable",
            "score_stddev": 0.0,
            "top_positive_patterns": [],
            "top_negative_patterns": [],
            "dimension_scores": {},
            "config_correlations": [],
            "recommendations": [
                "No feedback data yet. Collect more interactions before running analysis."
            ],
        }
