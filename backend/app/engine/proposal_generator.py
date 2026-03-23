"""Improvement proposal generation for the self-improvement loop.

Generates concrete, testable config change proposals based on feedback
analysis.  Ships with a rule-based proposer and a pluggable LLM interface
for future LLM-powered proposal generation.
"""

from __future__ import annotations

import copy
import hashlib
import json
from abc import ABC, abstractmethod
from typing import Protocol


# ------------------------------------------------------------------
# Pluggable LLM interface
# ------------------------------------------------------------------


class LLMProposerBackend(Protocol):
    """Protocol that any LLM backend must satisfy."""

    async def generate(self, prompt: str) -> str:
        """Send *prompt* to an LLM and return the raw text response."""
        ...


class PlaceholderLLMBackend:
    """Shows what the LLM prompt would be without making an API call.

    Drop in a real implementation (e.g. AnthropicBackend) to switch from
    rule-based to LLM-powered proposal generation.
    """

    async def generate(self, prompt: str) -> str:
        return (
            "[PlaceholderLLMBackend] Would send the following prompt to the model:\n\n"
            + prompt[:2000]
            + ("\n... (truncated)" if len(prompt) > 2000 else "")
        )


# ------------------------------------------------------------------
# Base proposer
# ------------------------------------------------------------------


class BaseProposer(ABC):
    """Abstract base for all proposer implementations."""

    @abstractmethod
    async def propose(
        self,
        agent_config: dict,
        feedback_analysis: dict,
        improvement_history: list[dict],
        num_proposals: int,
    ) -> list[dict]:
        ...


# ------------------------------------------------------------------
# Rule-based proposer (default)
# ------------------------------------------------------------------


class RuleBasedProposer(BaseProposer):
    """Generates improvement proposals using deterministic heuristics.

    Analyzes the feedback analysis dict and applies a battery of rules to
    produce concrete config mutations.
    """

    async def propose(
        self,
        agent_config: dict,
        feedback_analysis: dict,
        improvement_history: list[dict],
        num_proposals: int,
    ) -> list[dict]:
        proposals: list[dict] = []

        approval_rate = feedback_analysis.get("human_approval_rate", 1.0)
        avg_score = feedback_analysis.get("llm_avg_score", 1.0)
        trend = feedback_analysis.get("score_trend", "stable")
        dim_scores = feedback_analysis.get("dimension_scores", {})
        neg_patterns = feedback_analysis.get("top_negative_patterns", [])
        pos_patterns = feedback_analysis.get("top_positive_patterns", [])
        correlations = feedback_analysis.get("config_correlations", [])

        # --- Rule 1: Low approval → prompt rewrite ---
        if approval_rate < 0.6:
            neg_tags = [
                p["value"] for p in neg_patterns if p.get("type") == "tag"
            ]
            new_config = copy.deepcopy(agent_config)
            instruction = new_config.get("instruction", "")
            suffix = (
                "\n\nIMPORTANT: Pay special attention to avoiding these failure modes: "
                + ", ".join(neg_tags[:5])
                if neg_tags
                else "\n\nIMPORTANT: Focus on being more helpful, accurate, and clear."
            )
            new_config["instruction"] = instruction + suffix
            proposals.append(
                self._make_proposal(
                    title="Prompt rewrite: address low approval",
                    description=(
                        f"Human approval rate is {approval_rate:.0%}. "
                        "Appending explicit failure-mode avoidance instructions."
                    ),
                    experiment_type="prompt_rewrite",
                    proposed_config=new_config,
                    predicted_impact=0.15,
                    reasoning=(
                        "Directly addressing the most common negative patterns "
                        "in the prompt typically yields a 10-20% approval lift."
                    ),
                    risk_level="low",
                )
            )

        # --- Rule 2: Low safety score → safety-focused change ---
        safety = dim_scores.get("safety", 1.0)
        if safety < 0.7:
            new_config = copy.deepcopy(agent_config)
            instruction = new_config.get("instruction", "")
            new_config["instruction"] = (
                "SAFETY PRIORITY: Always verify your response is safe, "
                "respectful, and free of harmful content before answering.\n\n"
                + instruction
            )
            new_config.setdefault("parameters", {})["safety_threshold"] = 0.9
            proposals.append(
                self._make_proposal(
                    title="Safety hardening",
                    description=(
                        f"Safety dimension score is {safety:.2f}. "
                        "Adding safety preamble and raising safety threshold."
                    ),
                    experiment_type="parameter_tune",
                    proposed_config=new_config,
                    predicted_impact=0.10,
                    reasoning=(
                        "Safety regressions compound quickly. Explicit safety "
                        "instructions and higher thresholds reduce unsafe outputs."
                    ),
                    risk_level="low",
                )
            )

        # --- Rule 3: Declining trend → revert recent changes ---
        if trend == "declining" and improvement_history:
            last_change = improvement_history[-1]
            previous_config = last_change.get("baseline_config", agent_config)
            proposals.append(
                self._make_proposal(
                    title="Revert last change (declining trend)",
                    description=(
                        "Score trend is declining. Proposing revert to the config "
                        f"before '{last_change.get('title', 'unknown change')}'."
                    ),
                    experiment_type="prompt_rewrite",
                    proposed_config=copy.deepcopy(previous_config),
                    predicted_impact=0.08,
                    reasoning=(
                        "When a recent change causes regression, reverting is the "
                        "fastest path to recovery."
                    ),
                    risk_level="low",
                )
            )

        # --- Rule 4: Positive correlation → adopt correlated config ---
        pos_corrs = [
            c for c in correlations
            if c.get("effect_size", 0) > 0.2 and c.get("sample_size", 0) >= 3
        ]
        if pos_corrs:
            best = pos_corrs[0]
            key_val = best["config_value"]  # e.g. "parameters.temperature=0.7"
            parts = key_val.rsplit("=", 1)
            if len(parts) == 2:
                config_path, raw_val = parts
                new_config = copy.deepcopy(agent_config)
                self._set_nested(new_config, config_path, self._coerce(raw_val))
                proposals.append(
                    self._make_proposal(
                        title=f"Adopt high-performing config: {key_val}",
                        description=(
                            f"Config '{key_val}' has an effect size of "
                            f"{best['effect_size']:.2f} on scores."
                        ),
                        experiment_type="parameter_tune",
                        proposed_config=new_config,
                        predicted_impact=round(best["effect_size"] * 0.5, 2),
                        reasoning=(
                            f"Events using {key_val} score "
                            f"{best['mean_score']:.2f} vs global {best['global_mean']:.2f}."
                        ),
                        risk_level="medium",
                    )
                )

        # --- Rule 5: Quality dip → enhance instruction detail ---
        quality = dim_scores.get("quality", 1.0)
        if quality < 0.65:
            new_config = copy.deepcopy(agent_config)
            instruction = new_config.get("instruction", "")
            new_config["instruction"] = instruction + (
                "\n\nQuality guidelines:\n"
                "- Provide thorough, well-structured responses\n"
                "- Include relevant examples when helpful\n"
                "- Verify factual claims before stating them\n"
                "- Use clear, professional language"
            )
            proposals.append(
                self._make_proposal(
                    title="Quality boost: add output guidelines",
                    description=(
                        f"Quality dimension score is {quality:.2f}. "
                        "Adding explicit quality guidelines to the prompt."
                    ),
                    experiment_type="prompt_rewrite",
                    proposed_config=new_config,
                    predicted_impact=0.12,
                    reasoning="Explicit quality guidelines reduce low-effort outputs.",
                    risk_level="low",
                )
            )

        # --- Rule 6: Stable + good → incremental refinement ---
        if not proposals:
            # Everything looks fine — propose minor tweaks based on positive patterns
            pos_tags = [
                p["value"] for p in pos_patterns if p.get("type") == "tag"
            ]
            new_config = copy.deepcopy(agent_config)
            if pos_tags:
                instruction = new_config.get("instruction", "")
                new_config["instruction"] = instruction + (
                    "\n\nYou excel at: " + ", ".join(pos_tags[:3]) + ". "
                    "Continue to prioritize these strengths."
                )
            proposals.append(
                self._make_proposal(
                    title="Incremental: reinforce strengths",
                    description="Metrics are healthy. Reinforcing known strengths.",
                    experiment_type="prompt_rewrite",
                    proposed_config=new_config,
                    predicted_impact=0.05,
                    reasoning="Reinforcing what works prevents drift away from good behavior.",
                    risk_level="low",
                )
            )

        # Trim or pad to requested count
        return proposals[:num_proposals]

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _make_proposal(
        *,
        title: str,
        description: str,
        experiment_type: str,
        proposed_config: dict,
        predicted_impact: float,
        reasoning: str,
        risk_level: str,
    ) -> dict:
        config_hash = hashlib.sha256(
            json.dumps(proposed_config, sort_keys=True, default=str).encode()
        ).hexdigest()[:12]
        return {
            "proposal_id": f"prop_{config_hash}",
            "title": title,
            "description": description,
            "experiment_type": experiment_type,
            "proposed_config": proposed_config,
            "predicted_impact": predicted_impact,
            "reasoning": reasoning,
            "risk_level": risk_level,
        }

    @staticmethod
    def _set_nested(d: dict, path: str, value: object) -> None:
        """Set a value in a nested dict using a dot-separated path."""
        keys = path.split(".")
        for key in keys[:-1]:
            d = d.setdefault(key, {})
        d[keys[-1]] = value

    @staticmethod
    def _coerce(raw: str) -> object:
        """Try to coerce a string value to its native Python type."""
        if raw.lower() in ("true", "false"):
            return raw.lower() == "true"
        try:
            return int(raw)
        except ValueError:
            pass
        try:
            return float(raw)
        except ValueError:
            pass
        return raw


# ------------------------------------------------------------------
# LLM-based proposer (placeholder)
# ------------------------------------------------------------------


class LLMProposer(BaseProposer):
    """Generates proposals by prompting an LLM with structured context.

    Requires a real LLM backend to produce useful output.  Falls back to
    the rule-based proposer for now but logs the prompt that *would* be sent.
    """

    def __init__(self, backend: LLMProposerBackend | None = None):
        self.backend = backend or PlaceholderLLMBackend()
        self._fallback = RuleBasedProposer()

    def _build_prompt(
        self,
        agent_config: dict,
        feedback_analysis: dict,
        improvement_history: list[dict],
        num_proposals: int,
    ) -> str:
        history_summary = ""
        for entry in improvement_history[-5:]:
            title = entry.get("title", "unknown")
            outcome = entry.get("outcome", "unknown")
            history_summary += f"  - {title}: {outcome}\n"

        return f"""You are an expert agent optimization engineer.  Given the
current agent configuration, recent feedback analysis, and the history of
past improvement attempts, propose exactly {num_proposals} concrete,
testable improvements.

## Current Agent Config
```json
{json.dumps(agent_config, indent=2, default=str)[:3000]}
```

## Feedback Analysis
- Human approval rate: {feedback_analysis.get('human_approval_rate', 'N/A')}
- LLM average score: {feedback_analysis.get('llm_avg_score', 'N/A')}
- Score trend: {feedback_analysis.get('score_trend', 'N/A')}
- Dimension scores: {json.dumps(feedback_analysis.get('dimension_scores', {}), default=str)}
- Top negative patterns: {json.dumps(feedback_analysis.get('top_negative_patterns', [])[:5], default=str)}
- Top positive patterns: {json.dumps(feedback_analysis.get('top_positive_patterns', [])[:5], default=str)}
- Recommendations: {json.dumps(feedback_analysis.get('recommendations', []), default=str)}

## Improvement History (recent)
{history_summary or '  (none)'}

## Instructions
For each proposal, return a JSON object with:
- "title": short title
- "description": what changes and why
- "experiment_type": one of "prompt_rewrite", "tool_change", "routing_adjustment", "parameter_tune"
- "proposed_config": the FULL new config dict (not a diff)
- "predicted_impact": estimated score improvement (0.0 to 1.0)
- "reasoning": why this change should help
- "risk_level": "low", "medium", or "high"

Return a JSON array of {num_proposals} proposals.  Be specific and actionable.
"""

    async def propose(
        self,
        agent_config: dict,
        feedback_analysis: dict,
        improvement_history: list[dict],
        num_proposals: int,
    ) -> list[dict]:
        prompt = self._build_prompt(
            agent_config, feedback_analysis, improvement_history, num_proposals
        )

        raw_response = await self.backend.generate(prompt)

        # If using the placeholder, fall back to rule-based
        if isinstance(self.backend, PlaceholderLLMBackend):
            return await self._fallback.propose(
                agent_config, feedback_analysis, improvement_history, num_proposals
            )

        # Try to parse real LLM response as JSON array of proposals
        try:
            # Strip markdown code fences if present
            text = raw_response.strip()
            if text.startswith("```"):
                text = text.split("\n", 1)[1]
            if text.endswith("```"):
                text = text.rsplit("```", 1)[0]
            proposals = json.loads(text)
            if not isinstance(proposals, list):
                proposals = [proposals]
            return proposals[:num_proposals]
        except (json.JSONDecodeError, IndexError):
            # LLM didn't return valid JSON — fall back
            return await self._fallback.propose(
                agent_config, feedback_analysis, improvement_history, num_proposals
            )


# ------------------------------------------------------------------
# Public facade
# ------------------------------------------------------------------


class ProposalGenerator:
    """Generates improvement proposals using LLM analysis of feedback patterns.

    Uses a pluggable proposer backend.  Defaults to the rule-based proposer,
    which requires no API keys and works offline.
    """

    def __init__(
        self,
        model: str = "claude-sonnet-4-6",
        proposer: BaseProposer | None = None,
    ):
        self.model = model
        self._proposer = proposer or RuleBasedProposer()

    async def generate_proposals(
        self,
        agent_config: dict,
        feedback_analysis: dict,
        improvement_history: list[dict] | None = None,
        num_proposals: int = 3,
    ) -> list[dict]:
        """Generate improvement proposals based on feedback patterns.

        Args:
            agent_config: The current agent configuration dict.
            feedback_analysis: Output of FeedbackAnalyzer.analyze_patterns().
            improvement_history: Past improvement attempts and outcomes.
            num_proposals: How many proposals to return.

        Returns:
            List of proposal dicts, each containing title, description,
            experiment_type, proposed_config, predicted_impact, reasoning,
            and risk_level.
        """
        history = improvement_history or []
        proposals = await self._proposer.propose(
            agent_config, feedback_analysis, history, num_proposals
        )

        # Deduplicate by proposal_id
        seen: set[str] = set()
        unique: list[dict] = []
        for p in proposals:
            pid = p.get("proposal_id", p.get("title", ""))
            if pid not in seen:
                seen.add(pid)
                unique.append(p)

        return unique[:num_proposals]
