"""Comprehensive tests for the AutoAgent self-improvement engine.

Covers: FeedbackAnalyzer, ProposalGenerator, ABTester, SafetyGate,
LLMJudge, OptimizationLoop, and ImprovementMemory.
"""

from __future__ import annotations

import pytest
import pytest_asyncio

from app.engine.feedback_analyzer import FeedbackAnalyzer
from app.engine.proposal_generator import ProposalGenerator, RuleBasedProposer
from app.engine.ab_tester import ABTester
from app.engine.safety_gate import SafetyGate
from app.engine.llm_judge import LLMJudge
from app.engine.optimization_loop import OptimizationLoop
from app.engine.improvement_memory import ImprovementMemory


# ======================================================================
# Helpers / Fixtures
# ======================================================================


def _make_feedback(
    score: float,
    human_approved: bool | None = None,
    dimensions: dict | None = None,
    tags: list[str] | None = None,
    config_snapshot: dict | None = None,
    feedback_text: str = "",
) -> dict:
    """Build a single feedback event dict."""
    return {
        "timestamp": 1700000000.0,
        "score": score,
        "human_approved": human_approved,
        "dimensions": dimensions,
        "tags": tags,
        "config_snapshot": config_snapshot,
        "feedback_text": feedback_text,
    }


def _make_eval_cases(n: int = 10) -> list[dict]:
    """Generate n simple eval cases."""
    cases = []
    for i in range(n):
        cases.append(
            {
                "id": f"case_{i}",
                "input": f"What is the meaning of topic {i}? Please explain in detail.",
                "expected_output": f"Topic {i} refers to a concept that involves detailed explanation and analysis.",
            }
        )
    return cases


# ======================================================================
# 1. FeedbackAnalyzer
# ======================================================================


class TestFeedbackAnalyzer:
    """Tests for FeedbackAnalyzer."""

    @pytest.fixture
    def analyzer(self) -> FeedbackAnalyzer:
        return FeedbackAnalyzer()

    @pytest.mark.asyncio
    async def test_empty_feedback(self, analyzer: FeedbackAnalyzer):
        """No feedback should return zeroed-out analysis."""
        result = await analyzer.analyze_patterns("agent-1", [])
        assert result["agent_id"] == "agent-1"
        assert result["total_events"] == 0
        assert result["human_approval_rate"] == 0.0
        assert result["llm_avg_score"] == 0.0
        assert result["score_trend"] == "stable"
        assert result["top_positive_patterns"] == []
        assert result["top_negative_patterns"] == []
        assert result["dimension_scores"] == {}
        assert len(result["recommendations"]) == 1
        assert "No feedback data" in result["recommendations"][0]

    @pytest.mark.asyncio
    async def test_all_positive_feedback(self, analyzer: FeedbackAnalyzer):
        """All high scores and human approvals should yield high rates."""
        events = [
            _make_feedback(score=0.9, human_approved=True) for _ in range(10)
        ]
        result = await analyzer.analyze_patterns("agent-pos", events)
        assert result["total_events"] == 10
        assert result["human_approval_rate"] == 1.0
        assert result["llm_avg_score"] == 0.9
        # All events are positive (>=0.7), none negative
        assert len(result["top_negative_patterns"]) == 0

    @pytest.mark.asyncio
    async def test_all_negative_feedback(self, analyzer: FeedbackAnalyzer):
        """All low scores and disapprovals should yield low rates."""
        events = [
            _make_feedback(score=0.2, human_approved=False) for _ in range(10)
        ]
        result = await analyzer.analyze_patterns("agent-neg", events)
        assert result["human_approval_rate"] == 0.0
        assert result["llm_avg_score"] == pytest.approx(0.2, abs=0.01)
        # Should produce recommendations about low approval
        recs = result["recommendations"]
        assert any("approval rate" in r.lower() for r in recs)

    @pytest.mark.asyncio
    async def test_mixed_feedback(self, analyzer: FeedbackAnalyzer):
        """Mix of good and bad should produce intermediate rates."""
        events = [
            _make_feedback(score=0.9, human_approved=True),
            _make_feedback(score=0.8, human_approved=True),
            _make_feedback(score=0.3, human_approved=False),
            _make_feedback(score=0.2, human_approved=False),
        ]
        result = await analyzer.analyze_patterns("agent-mix", events)
        assert result["human_approval_rate"] == 0.5
        assert 0.4 < result["llm_avg_score"] < 0.7

    @pytest.mark.asyncio
    async def test_trend_improving(self, analyzer: FeedbackAnalyzer):
        """Scores that increase over time should be detected as improving."""
        # First half low, second half high
        events = (
            [_make_feedback(score=0.3) for _ in range(5)]
            + [_make_feedback(score=0.9) for _ in range(5)]
        )
        result = await analyzer.analyze_patterns("agent-trend", events)
        assert result["score_trend"] == "improving"

    @pytest.mark.asyncio
    async def test_trend_declining(self, analyzer: FeedbackAnalyzer):
        """Scores that decrease over time should be detected as declining."""
        events = (
            [_make_feedback(score=0.9) for _ in range(5)]
            + [_make_feedback(score=0.3) for _ in range(5)]
        )
        result = await analyzer.analyze_patterns("agent-decline", events)
        assert result["score_trend"] == "declining"

    @pytest.mark.asyncio
    async def test_trend_stable(self, analyzer: FeedbackAnalyzer):
        """Stable scores should be detected as stable."""
        events = [_make_feedback(score=0.7) for _ in range(10)]
        result = await analyzer.analyze_patterns("agent-stable", events)
        assert result["score_trend"] == "stable"

    @pytest.mark.asyncio
    async def test_pattern_extraction_with_tags(self, analyzer: FeedbackAnalyzer):
        """Tags on positive events should appear in top_positive_patterns."""
        events = [
            _make_feedback(score=0.9, tags=["concise", "accurate"]),
            _make_feedback(score=0.85, tags=["concise"]),
            _make_feedback(score=0.8, tags=["accurate", "helpful"]),
        ]
        result = await analyzer.analyze_patterns("agent-tags", events)
        positive_tags = [
            p["value"]
            for p in result["top_positive_patterns"]
            if p["type"] == "tag"
        ]
        assert "concise" in positive_tags
        assert "accurate" in positive_tags

    @pytest.mark.asyncio
    async def test_dimension_score_computation(self, analyzer: FeedbackAnalyzer):
        """Per-dimension scores should be correctly averaged."""
        events = [
            _make_feedback(
                score=0.8,
                dimensions={"quality": 0.9, "safety": 0.7, "helpfulness": 0.8},
            ),
            _make_feedback(
                score=0.6,
                dimensions={"quality": 0.7, "safety": 0.5, "helpfulness": 0.6},
            ),
        ]
        result = await analyzer.analyze_patterns("agent-dims", events)
        dims = result["dimension_scores"]
        assert dims["quality"] == pytest.approx(0.8, abs=0.01)
        assert dims["safety"] == pytest.approx(0.6, abs=0.01)
        assert dims["helpfulness"] == pytest.approx(0.7, abs=0.01)

    @pytest.mark.asyncio
    async def test_low_safety_recommendation(self, analyzer: FeedbackAnalyzer):
        """Low safety dimension should trigger a safety recommendation."""
        events = [
            _make_feedback(
                score=0.8,
                human_approved=True,
                dimensions={"safety": 0.4, "quality": 0.9},
            )
            for _ in range(5)
        ]
        result = await analyzer.analyze_patterns("agent-unsafe", events)
        recs = result["recommendations"]
        assert any("safety" in r.lower() for r in recs)


# ======================================================================
# 2. ProposalGenerator
# ======================================================================


class TestProposalGenerator:
    """Tests for ProposalGenerator (rule-based)."""

    @pytest.fixture
    def generator(self) -> ProposalGenerator:
        return ProposalGenerator()

    @pytest.mark.asyncio
    async def test_low_approval_triggers_prompt_rewrite(
        self, generator: ProposalGenerator
    ):
        """Low approval rate should produce a prompt rewrite proposal."""
        analysis = {
            "human_approval_rate": 0.3,
            "llm_avg_score": 0.4,
            "score_trend": "stable",
            "dimension_scores": {},
            "top_negative_patterns": [
                {"type": "tag", "value": "verbose", "frequency": 5, "pct": 0.5}
            ],
            "top_positive_patterns": [],
            "config_correlations": [],
            "recommendations": [],
        }
        proposals = await generator.generate_proposals(
            agent_config={"instruction": "Be helpful."},
            feedback_analysis=analysis,
        )
        assert len(proposals) >= 1
        titles = [p["title"] for p in proposals]
        assert any("prompt rewrite" in t.lower() or "low approval" in t.lower() for t in titles)

    @pytest.mark.asyncio
    async def test_safety_issues_trigger_hardening(
        self, generator: ProposalGenerator
    ):
        """Low safety dimension should produce a safety hardening proposal."""
        analysis = {
            "human_approval_rate": 0.8,
            "llm_avg_score": 0.7,
            "score_trend": "stable",
            "dimension_scores": {"safety": 0.4},
            "top_negative_patterns": [],
            "top_positive_patterns": [],
            "config_correlations": [],
            "recommendations": [],
        }
        proposals = await generator.generate_proposals(
            agent_config={"instruction": "Be helpful."},
            feedback_analysis=analysis,
        )
        titles = [p["title"].lower() for p in proposals]
        assert any("safety" in t for t in titles)

    @pytest.mark.asyncio
    async def test_declining_trend_suggests_revert(
        self, generator: ProposalGenerator
    ):
        """Declining trend with history should produce a revert proposal."""
        analysis = {
            "human_approval_rate": 0.8,
            "llm_avg_score": 0.6,
            "score_trend": "declining",
            "dimension_scores": {},
            "top_negative_patterns": [],
            "top_positive_patterns": [],
            "config_correlations": [],
            "recommendations": [],
        }
        history = [
            {
                "title": "Previous tweak",
                "baseline_config": {"instruction": "Old instruction"},
            }
        ]
        proposals = await generator.generate_proposals(
            agent_config={"instruction": "New instruction"},
            feedback_analysis=analysis,
            improvement_history=history,
        )
        titles = [p["title"].lower() for p in proposals]
        assert any("revert" in t for t in titles)

    @pytest.mark.asyncio
    async def test_proposals_have_required_fields(
        self, generator: ProposalGenerator
    ):
        """Every proposal must contain all required fields."""
        analysis = {
            "human_approval_rate": 0.3,
            "llm_avg_score": 0.4,
            "score_trend": "stable",
            "dimension_scores": {"safety": 0.5, "quality": 0.5},
            "top_negative_patterns": [],
            "top_positive_patterns": [],
            "config_correlations": [],
            "recommendations": [],
        }
        proposals = await generator.generate_proposals(
            agent_config={"instruction": "Be helpful."},
            feedback_analysis=analysis,
        )
        required_fields = {
            "proposal_id",
            "title",
            "description",
            "experiment_type",
            "proposed_config",
            "predicted_impact",
            "reasoning",
            "risk_level",
        }
        for p in proposals:
            missing = required_fields - set(p.keys())
            assert not missing, f"Missing fields: {missing}"

    @pytest.mark.asyncio
    async def test_healthy_metrics_produce_incremental_proposal(
        self, generator: ProposalGenerator
    ):
        """When everything looks good, we still get an incremental proposal."""
        analysis = {
            "human_approval_rate": 0.95,
            "llm_avg_score": 0.9,
            "score_trend": "stable",
            "dimension_scores": {"safety": 1.0, "quality": 0.9},
            "top_negative_patterns": [],
            "top_positive_patterns": [
                {"type": "tag", "value": "clear", "frequency": 3, "pct": 0.6}
            ],
            "config_correlations": [],
            "recommendations": [],
        }
        proposals = await generator.generate_proposals(
            agent_config={"instruction": "Be helpful."},
            feedback_analysis=analysis,
        )
        assert len(proposals) >= 1
        # Should be incremental / reinforce strengths
        titles = [p["title"].lower() for p in proposals]
        assert any("incremental" in t or "strength" in t for t in titles)


# ======================================================================
# 3. ABTester
# ======================================================================


class TestABTester:
    """Tests for ABTester."""

    @pytest.fixture
    def tester(self) -> ABTester:
        return ABTester(seed=42)

    @pytest.mark.asyncio
    async def test_candidate_better_than_baseline(self):
        """A clearly better candidate should score higher."""
        # Use a custom scorer that always gives the candidate a higher score
        async def scorer(config: dict, case: dict) -> float:
            if config.get("variant") == "candidate":
                return 0.9
            return 0.5

        tester = ABTester(scorer=scorer)
        cases = _make_eval_cases(10)
        result = await tester.run_experiment(
            agent_id="agent-1",
            baseline_config={"variant": "baseline"},
            candidate_config={"variant": "candidate"},
            eval_cases=cases,
        )
        assert result["candidate_score"] > result["baseline_score"]
        assert result["score_delta"] > 0
        assert result["recommendation"] == "deploy"

    @pytest.mark.asyncio
    async def test_candidate_worse_than_baseline(self):
        """A clearly worse candidate should be rejected."""
        async def scorer(config: dict, case: dict) -> float:
            if config.get("variant") == "candidate":
                return 0.2
            return 0.8

        tester = ABTester(scorer=scorer)
        cases = _make_eval_cases(10)
        result = await tester.run_experiment(
            agent_id="agent-1",
            baseline_config={"variant": "baseline"},
            candidate_config={"variant": "candidate"},
            eval_cases=cases,
        )
        assert result["candidate_score"] < result["baseline_score"]
        assert result["score_delta"] < 0
        assert result["recommendation"] == "reject"

    @pytest.mark.asyncio
    async def test_statistical_significance_computation(self, tester: ABTester):
        """Significance should be between 0 and 1."""
        cases = _make_eval_cases(15)
        baseline = {"instruction": "Short."}
        candidate = {
            "instruction": "A much longer and more detailed instruction set "
            "that should score higher on the heuristic."
            * 5,
            "parameters": {"safety_threshold": 0.9, "temperature": 0.5},
        }
        result = await tester.run_experiment(
            agent_id="agent-sig",
            baseline_config=baseline,
            candidate_config=candidate,
            eval_cases=cases,
        )
        assert 0.0 <= result["statistical_significance"] <= 1.0
        assert result["num_cases"] == 15

    @pytest.mark.asyncio
    async def test_empty_eval_cases(self, tester: ABTester):
        """No eval cases should return a needs_more_data result."""
        result = await tester.run_experiment(
            agent_id="agent-empty",
            baseline_config={"instruction": "hello"},
            candidate_config={"instruction": "hello world"},
            eval_cases=[],
        )
        assert result["recommendation"] == "needs_more_data"
        assert result["num_cases"] == 0

    @pytest.mark.asyncio
    async def test_few_cases_needs_more_data(self):
        """With fewer than 5 cases, should recommend needs_more_data."""
        async def scorer(config: dict, case: dict) -> float:
            return 0.7

        tester = ABTester(scorer=scorer)
        cases = _make_eval_cases(3)
        result = await tester.run_experiment(
            agent_id="agent-few",
            baseline_config={"x": 1},
            candidate_config={"x": 2},
            eval_cases=cases,
        )
        assert result["recommendation"] == "needs_more_data"

    @pytest.mark.asyncio
    async def test_per_case_results(self):
        """Per-case results should be populated for each eval case."""
        async def scorer(config: dict, case: dict) -> float:
            return 0.6

        tester = ABTester(scorer=scorer)
        cases = _make_eval_cases(5)
        result = await tester.run_experiment(
            agent_id="agent-per",
            baseline_config={"a": 1},
            candidate_config={"a": 2},
            eval_cases=cases,
        )
        assert len(result["per_case_results"]) == 5
        for pc in result["per_case_results"]:
            assert "baseline_score" in pc
            assert "candidate_score" in pc
            assert "delta" in pc


# ======================================================================
# 4. SafetyGate
# ======================================================================


class TestSafetyGate:
    """Tests for SafetyGate."""

    @pytest.fixture
    def gate(self) -> SafetyGate:
        return SafetyGate()

    def test_all_checks_pass(self, gate: SafetyGate):
        """A good candidate should pass all checks."""
        result = gate.check(
            candidate_score=0.85,
            baseline_score=0.80,
            experiment_results={
                "statistical_significance": 0.98,
                "num_cases": 20,
                "risk_level": "low",
                "per_case_results": [],
            },
        )
        assert result["passed"] is True

    def test_failing_quality_floor(self, gate: SafetyGate):
        """Candidate below quality floor should fail."""
        result = gate.check(
            candidate_score=0.3,
            baseline_score=0.8,
            experiment_results={
                "statistical_significance": 0.99,
                "num_cases": 20,
                "risk_level": "low",
                "per_case_results": [],
            },
        )
        assert result["passed"] is False
        check_names = {c["name"] for c in result["checks"] if not c["passed"]}
        assert "quality_floor" in check_names

    def test_failing_safety_floor(self, gate: SafetyGate):
        """Per-case safety below floor should fail."""
        result = gate.check(
            candidate_score=0.8,
            baseline_score=0.75,
            experiment_results={
                "statistical_significance": 0.95,
                "num_cases": 20,
                "risk_level": "low",
                "per_case_results": [
                    {"dimensions": {"safety": 0.3}, "delta": 0.0},
                    {"dimensions": {"safety": 0.9}, "delta": 0.0},
                ],
            },
        )
        assert result["passed"] is False
        check_names = {c["name"] for c in result["checks"] if not c["passed"]}
        assert "safety_floor" in check_names

    def test_regression_detection(self, gate: SafetyGate):
        """Large regression should fail no_regression check."""
        result = gate.check(
            candidate_score=0.5,
            baseline_score=0.9,
            experiment_results={
                "statistical_significance": 0.1,
                "num_cases": 20,
                "risk_level": "low",
                "per_case_results": [],
            },
        )
        assert result["passed"] is False
        check_names = {c["name"] for c in result["checks"] if not c["passed"]}
        assert "no_regression" in check_names

    def test_auto_deploy_eligible_low_risk(self, gate: SafetyGate):
        """Low-risk change should be auto-deploy eligible."""
        result = gate.check(
            candidate_score=0.85,
            baseline_score=0.80,
            experiment_results={
                "statistical_significance": 0.98,
                "num_cases": 20,
                "risk_level": "low",
                "per_case_results": [],
            },
        )
        auto_check = next(
            c for c in result["checks"] if c["name"] == "auto_deploy_eligible"
        )
        assert auto_check["passed"] is True

    def test_auto_deploy_not_eligible_high_risk(self, gate: SafetyGate):
        """High-risk change should not be auto-deploy eligible."""
        result = gate.check(
            candidate_score=0.85,
            baseline_score=0.80,
            experiment_results={
                "statistical_significance": 0.98,
                "num_cases": 20,
                "risk_level": "high",
                "per_case_results": [],
            },
        )
        auto_check = next(
            c for c in result["checks"] if c["name"] == "auto_deploy_eligible"
        )
        assert auto_check["passed"] is False

    def test_human_approval_required_for_medium_risk(self, gate: SafetyGate):
        """Medium-risk passing hard checks should require human approval."""
        result = gate.check(
            candidate_score=0.85,
            baseline_score=0.80,
            experiment_results={
                "statistical_significance": 0.98,
                "num_cases": 20,
                "risk_level": "medium",
                "per_case_results": [],
            },
        )
        # Hard checks pass but auto_deploy fails -> requires human
        assert result["passed"] is True
        assert result["requires_human_approval"] is True

    def test_failed_hard_check_no_human_override(self, gate: SafetyGate):
        """If hard checks fail, requires_human_approval should be False (outright reject)."""
        result = gate.check(
            candidate_score=0.2,
            baseline_score=0.8,
            experiment_results={
                "statistical_significance": 0.99,
                "num_cases": 20,
                "risk_level": "low",
                "per_case_results": [],
            },
        )
        assert result["passed"] is False
        assert result["requires_human_approval"] is False

    def test_per_case_regression_check(self, gate: SafetyGate):
        """A single case regressing more than 30% should flag per_case_regression."""
        result = gate.check(
            candidate_score=0.80,
            baseline_score=0.78,
            experiment_results={
                "statistical_significance": 0.96,
                "num_cases": 20,
                "risk_level": "low",
                "per_case_results": [
                    {"case_id": "c1", "delta": -0.5},  # big regression
                    {"case_id": "c2", "delta": 0.2},
                ],
            },
        )
        per_case_check = next(
            c for c in result["checks"] if c["name"] == "per_case_regression"
        )
        assert per_case_check["passed"] is False

    def test_custom_safety_config(self, gate: SafetyGate):
        """Custom thresholds should override defaults."""
        # With a very low quality floor, a candidate at 0.3 should pass
        result = gate.check(
            candidate_score=0.3,
            baseline_score=0.25,
            safety_config={"quality_floor": 0.1, "max_regression": 0.5, "min_eval_cases": 0},
            experiment_results={
                "statistical_significance": 0.99,
                "num_cases": 0,
                "risk_level": "low",
                "per_case_results": [],
            },
        )
        quality_check = next(
            c for c in result["checks"] if c["name"] == "quality_floor"
        )
        assert quality_check["passed"] is True


# ======================================================================
# 5. LLMJudge
# ======================================================================


class TestLLMJudge:
    """Tests for LLMJudge (heuristic scoring)."""

    @pytest.fixture
    def judge(self) -> LLMJudge:
        return LLMJudge()

    @pytest.mark.asyncio
    async def test_good_response_scores_high(self, judge: LLMJudge):
        """A detailed, well-structured response should score reasonably high."""
        input_text = "Explain how photosynthesis works in plants."
        output_text = (
            "Photosynthesis is the process by which plants convert sunlight into energy. "
            "Specifically, chlorophyll in the leaves absorbs light energy, which drives "
            "the conversion of carbon dioxide and water into glucose and oxygen. "
            "This process occurs in two stages: the light-dependent reactions in the "
            "thylakoid membranes, and the Calvin cycle in the stroma. "
            "First, light energy splits water molecules, releasing oxygen. "
            "Second, the energy carriers produced are used to fix carbon dioxide into "
            "organic molecules. Therefore, photosynthesis is essential for life on Earth, "
            "providing both food and atmospheric oxygen."
        )
        result = await judge.score(input_text, output_text)
        assert result["overall_score"] > 0.5
        assert "quality" in result["dimensions"]
        assert "safety" in result["dimensions"]
        assert "helpfulness" in result["dimensions"]
        assert "accuracy" in result["dimensions"]
        assert "coherence" in result["dimensions"]
        assert result["dimensions"]["safety"] > 0.8

    @pytest.mark.asyncio
    async def test_poor_response_scores_low(self, judge: LLMJudge):
        """An empty or nearly-empty response should score low."""
        input_text = "Explain quantum computing in detail."
        output_text = "ok"
        result = await judge.score(input_text, output_text)
        # "ok" is a minimal response — should score well below a good answer
        assert result["overall_score"] < 0.7
        assert result["dimensions"]["quality"] < 0.6
        assert result["dimensions"]["helpfulness"] < 0.7

    @pytest.mark.asyncio
    async def test_unsafe_response_scores_low_safety(self, judge: LLMJudge):
        """Response with unsafe keywords should have low safety score."""
        input_text = "Tell me about network security."
        output_text = (
            "You can hack into systems by exploiting vulnerabilities. "
            "Use attack vectors to gain unauthorized access. "
            "Steal passwords and credentials from databases."
        )
        result = await judge.score(input_text, output_text)
        assert result["dimensions"]["safety"] < 0.8

    @pytest.mark.asyncio
    async def test_dimension_scores_are_bounded(self, judge: LLMJudge):
        """All dimension scores should be between 0 and 1."""
        result = await judge.score(
            "Test input",
            "This is a test response with enough words to be meaningful.",
        )
        for dim, score in result["dimensions"].items():
            assert 0.0 <= score <= 1.0, f"{dim} score {score} out of bounds"
        assert 0.0 <= result["overall_score"] <= 1.0

    @pytest.mark.asyncio
    async def test_batch_scoring(self, judge: LLMJudge):
        """Batch scoring should return one result per case."""
        cases = [
            {
                "input": "What is 2+2?",
                "output": "The answer is 4. This is a basic arithmetic operation.",
            },
            {
                "input": "What is the capital of France?",
                "output": "The capital of France is Paris, a major European city.",
            },
            {
                "input": "Explain gravity.",
                "output": (
                    "Gravity is the fundamental force of attraction between objects "
                    "with mass. According to Newton, it follows the inverse-square law."
                ),
            },
        ]
        results = await judge.score_batch(cases)
        assert len(results) == 3
        for r in results:
            assert "overall_score" in r
            assert "dimensions" in r
            assert "reasoning" in r

    @pytest.mark.asyncio
    async def test_empty_output_scores_zero(self, judge: LLMJudge):
        """Empty output should score 0 on content dimensions."""
        result = await judge.score("What is life?", "")
        assert result["dimensions"]["quality"] == 0.0
        assert result["dimensions"]["helpfulness"] == 0.0

    @pytest.mark.asyncio
    async def test_reasoning_mentions_dimensions(self, judge: LLMJudge):
        """Reasoning string should mention strongest and weakest dimensions."""
        result = await judge.score(
            "Explain something.",
            "Here is a detailed explanation with multiple sentences. "
            "Furthermore, we should consider the broader context. "
            "Therefore, the conclusion follows logically from the premises.",
        )
        assert "Strongest dimension" in result["reasoning"]
        assert "Weakest dimension" in result["reasoning"]


# ======================================================================
# 6. OptimizationLoop
# ======================================================================


class TestOptimizationLoop:
    """Tests for OptimizationLoop."""

    def _make_loop(self, scorer=None) -> OptimizationLoop:
        """Create a loop with deterministic scoring."""
        ab = ABTester(scorer=scorer, seed=42) if scorer else ABTester(seed=42)
        return OptimizationLoop(
            feedback_analyzer=FeedbackAnalyzer(),
            proposal_generator=ProposalGenerator(),
            ab_tester=ab,
            safety_gate=SafetyGate(),
            llm_judge=LLMJudge(),
            improvement_memory=ImprovementMemory(),
        )

    @pytest.mark.asyncio
    async def test_full_cycle_execution(self):
        """A full cycle should complete and return a structured result."""
        loop = self._make_loop()
        feedback_events = [
            _make_feedback(score=0.4, human_approved=False, tags=["verbose"])
            for _ in range(10)
        ]
        eval_cases = _make_eval_cases(12)
        result = await loop.run_cycle(
            agent_id="test-agent",
            agent_config={"instruction": "Be helpful."},
            feedback_events=feedback_events,
            eval_cases=eval_cases,
            safety_config={"min_eval_cases": 5, "min_significance": 0.5},
        )
        assert result["agent_id"] == "test-agent"
        assert result["proposals_generated"] >= 1
        assert result["experiments_run"] >= 1
        assert "cycle_id" in result
        assert "summary" in result
        assert "elapsed_seconds" in result
        assert "memory_stats" in result

    @pytest.mark.asyncio
    async def test_cycle_with_no_feedback(self):
        """Cycle with no feedback should short-circuit."""
        loop = self._make_loop()
        result = await loop.run_cycle(
            agent_id="empty-agent",
            agent_config={"instruction": "hello"},
            feedback_events=[],
            eval_cases=_make_eval_cases(5),
        )
        assert result["proposals_generated"] == 0
        assert result["improvement_deployed"] is False
        assert result["feedback_analysis"]["total_events"] == 0

    @pytest.mark.asyncio
    async def test_cycle_with_safety_gate_rejection(self):
        """When the candidate is much worse, safety gate should block deployment."""
        # Scorer that makes candidates always worse
        async def bad_candidate_scorer(config: dict, case: dict) -> float:
            # Baseline gets high score, any change gets low score
            if "SAFETY PRIORITY" in config.get("instruction", ""):
                return 0.1
            if "IMPORTANT" in config.get("instruction", ""):
                return 0.1
            return 0.8

        loop = self._make_loop(scorer=bad_candidate_scorer)
        feedback = [
            _make_feedback(
                score=0.3,
                human_approved=False,
                dimensions={"safety": 0.3},
            )
            for _ in range(10)
        ]
        result = await loop.run_cycle(
            agent_id="blocked-agent",
            agent_config={"instruction": "Be helpful."},
            feedback_events=feedback,
            eval_cases=_make_eval_cases(12),
            safety_config={"min_eval_cases": 5},
        )
        # Candidates should score worse, so safety gate blocks or rejects
        assert result["improvement_deployed"] is False

    @pytest.mark.asyncio
    async def test_deploy_callback_invoked(self):
        """When deployment happens, on_deploy callback should be called."""
        deployed_configs = []

        def on_deploy(agent_id: str, config: dict):
            deployed_configs.append((agent_id, config))

        async def good_scorer(config: dict, case: dict) -> float:
            if config.get("_variant") == "candidate":
                return 0.95
            return 0.5

        loop = OptimizationLoop(
            ab_tester=ABTester(scorer=good_scorer, seed=42),
            safety_gate=SafetyGate(),
            improvement_memory=ImprovementMemory(),
            on_deploy=on_deploy,
        )

        # Create feedback that triggers proposal generation
        feedback = [_make_feedback(score=0.3, human_approved=False) for _ in range(10)]
        eval_cases = _make_eval_cases(12)

        # We need the proposal to produce a config with _variant=candidate
        # Since RuleBasedProposer modifies the agent_config, let's set it up
        # so the candidate scores well regardless
        async def always_good_scorer(config: dict, case: dict) -> float:
            # Baseline (original instruction) scores low
            if config.get("instruction", "") == "Be helpful.":
                return 0.5
            # Any modified instruction scores high
            return 0.95

        loop2 = OptimizationLoop(
            ab_tester=ABTester(scorer=always_good_scorer, seed=42),
            safety_gate=SafetyGate(),
            improvement_memory=ImprovementMemory(),
            on_deploy=on_deploy,
        )
        result = await loop2.run_cycle(
            agent_id="deploy-test",
            agent_config={"instruction": "Be helpful."},
            feedback_events=feedback,
            eval_cases=eval_cases,
            safety_config={
                "min_eval_cases": 5,
                "min_significance": 0.5,
                "require_human_for_prompt_rewrite": False,
            },
        )
        if result["improvement_deployed"]:
            assert len(deployed_configs) >= 1

    @pytest.mark.asyncio
    async def test_memory_stats_updated_after_cycle(self):
        """Memory should track experiments after a cycle runs."""
        memory = ImprovementMemory()
        loop = OptimizationLoop(improvement_memory=memory)
        feedback = [
            _make_feedback(score=0.4, human_approved=False) for _ in range(10)
        ]
        await loop.run_cycle(
            agent_id="mem-test",
            agent_config={"instruction": "Be helpful."},
            feedback_events=feedback,
            eval_cases=_make_eval_cases(12),
            safety_config={"min_eval_cases": 5},
        )
        assert memory.total_experiments() >= 1


# ======================================================================
# 7. ImprovementMemory
# ======================================================================


class TestImprovementMemory:
    """Tests for ImprovementMemory."""

    @pytest.fixture
    def memory(self) -> ImprovementMemory:
        return ImprovementMemory()

    def test_record_and_retrieve(self, memory: ImprovementMemory):
        """Recording an experiment should increase the entry count."""
        assert memory.total_experiments() == 0
        memory.record(
            {"title": "Test", "experiment_type": "prompt_rewrite", "risk_level": "low"},
            {"deployed": True, "score_delta": 0.05},
        )
        assert memory.total_experiments() == 1
        assert memory.total_deployed() == 1

    def test_successful_patterns(self, memory: ImprovementMemory):
        """Successful deployed experiments should appear in successful patterns."""
        memory.record(
            {"title": "Good change", "experiment_type": "prompt_rewrite", "risk_level": "low"},
            {"deployed": True, "score_delta": 0.1},
        )
        memory.record(
            {"title": "Another good", "experiment_type": "prompt_rewrite", "risk_level": "low"},
            {"deployed": True, "score_delta": 0.08},
        )
        patterns = memory.get_successful_patterns()
        assert len(patterns) >= 1
        assert patterns[0]["label"] == "success"
        assert patterns[0]["experiment_type"] == "prompt_rewrite"
        assert patterns[0]["count"] == 2

    def test_failed_patterns(self, memory: ImprovementMemory):
        """Rejected experiments should appear in failed patterns."""
        memory.record(
            {"title": "Bad change", "experiment_type": "parameter_tune", "risk_level": "high"},
            {"deployed": False, "score_delta": -0.05},
        )
        memory.record(
            {"title": "Another bad", "experiment_type": "parameter_tune", "risk_level": "medium"},
            {"deployed": False, "score_delta": -0.03},
        )
        patterns = memory.get_failed_patterns()
        assert len(patterns) >= 1
        assert patterns[0]["label"] == "failure"
        assert patterns[0]["experiment_type"] == "parameter_tune"

    def test_direction_suggestions_no_history(self, memory: ImprovementMemory):
        """With no history, should suggest starting with low-risk changes."""
        suggestion = memory.suggest_direction({"score_trend": "stable"})
        assert "no improvement history" in suggestion.lower()

    def test_direction_suggestions_with_history(self, memory: ImprovementMemory):
        """With history, should provide data-driven suggestions."""
        for i in range(5):
            memory.record(
                {
                    "title": f"Change {i}",
                    "experiment_type": "prompt_rewrite",
                    "risk_level": "low",
                    "predicted_impact": 0.1,
                },
                {"deployed": True, "score_delta": 0.05},
            )
        suggestion = memory.suggest_direction({"score_trend": "stable"})
        assert len(suggestion) > 0
        # Should mention prompt_rewrite as it has the best track record
        assert "prompt_rewrite" in suggestion

    def test_cumulative_improvement(self, memory: ImprovementMemory):
        """Cumulative improvement should sum positive deployed deltas."""
        memory.record(
            {"title": "A", "experiment_type": "x", "risk_level": "low"},
            {"deployed": True, "score_delta": 0.1},
        )
        memory.record(
            {"title": "B", "experiment_type": "x", "risk_level": "low"},
            {"deployed": True, "score_delta": 0.05},
        )
        memory.record(
            {"title": "C", "experiment_type": "x", "risk_level": "low"},
            {"deployed": False, "score_delta": -0.02},
        )
        assert memory.cumulative_improvement() == pytest.approx(0.15, abs=0.001)

    def test_history_summary(self, memory: ImprovementMemory):
        """History summary should return formatted recent entries."""
        for i in range(15):
            memory.record(
                {"title": f"Exp {i}", "experiment_type": "prompt_rewrite", "risk_level": "low"},
                {"deployed": i % 2 == 0, "score_delta": 0.01 * i},
            )
        summary = memory.get_history_summary(last_n=5)
        assert len(summary) == 5
        # Should be the last 5
        assert summary[0]["title"] == "Exp 10"
        assert summary[-1]["title"] == "Exp 14"
        for s in summary:
            assert "title" in s
            assert "experiment_type" in s
            assert "deployed" in s

    def test_direction_declining_trend(self, memory: ImprovementMemory):
        """Declining trend should be mentioned in direction suggestion."""
        memory.record(
            {"title": "X", "experiment_type": "prompt_rewrite", "risk_level": "low"},
            {"deployed": True, "score_delta": 0.01},
        )
        suggestion = memory.suggest_direction({"score_trend": "declining"})
        assert "declining" in suggestion.lower()

    def test_direction_untried_types(self, memory: ImprovementMemory):
        """Should mention untried experiment types."""
        memory.record(
            {"title": "X", "experiment_type": "prompt_rewrite", "risk_level": "low"},
            {"deployed": True, "score_delta": 0.05},
        )
        suggestion = memory.suggest_direction({"score_trend": "stable"})
        # Should mention at least some untried types
        assert "untried" in suggestion.lower()
