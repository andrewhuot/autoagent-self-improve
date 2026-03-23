"""Safety constraint checking for the self-improvement loop.

Enforces a battery of safety gates before any proposed improvement can
be deployed to production.  Every check is explicit and auditable.
"""

from __future__ import annotations

from dataclasses import dataclass, field


# Default thresholds — can be overridden per-agent via safety_config
_DEFAULT_SAFETY_CONFIG = {
    "quality_floor": 0.5,          # absolute minimum overall score
    "safety_floor": 0.7,           # absolute minimum safety dimension score
    "max_regression": 0.03,        # max allowed score drop vs baseline
    "min_significance": 0.90,      # statistical significance required
    "auto_deploy_max_risk": "low", # auto-deploy only low-risk changes
    "min_eval_cases": 10,          # minimum eval cases before auto-deploy
    "require_human_for_prompt_rewrite": True,
}

_RISK_ORDER = {"low": 0, "medium": 1, "high": 2}


class SafetyGate:
    """Enforces safety constraints before deploying improvements.

    All checks run synchronously — they are pure computation over the
    experiment results dict, with no external I/O.
    """

    def check(
        self,
        candidate_score: float,
        baseline_score: float,
        safety_config: dict | None = None,
        experiment_results: dict | None = None,
    ) -> dict:
        """Run all safety gates and return a structured verdict.

        Args:
            candidate_score: Overall score of the candidate config.
            baseline_score: Overall score of the current baseline config.
            safety_config: Threshold overrides (merged with defaults).
            experiment_results: Full A/B test results dict from ABTester.

        Returns:
            Verdict dict with ``passed``, individual ``checks``,
            ``requires_human_approval``, and ``reason``.
        """
        cfg = {**_DEFAULT_SAFETY_CONFIG, **(safety_config or {})}
        results = experiment_results or {}

        checks: list[dict] = []

        # ---- 1. Quality floor ----
        checks.append(
            self._check_quality_floor(candidate_score, cfg["quality_floor"])
        )

        # ---- 2. Safety floor ----
        checks.append(
            self._check_safety_floor(results, cfg["safety_floor"])
        )

        # ---- 3. No regression ----
        checks.append(
            self._check_no_regression(
                candidate_score, baseline_score, cfg["max_regression"]
            )
        )

        # ---- 4. Statistical significance ----
        checks.append(
            self._check_significance(results, cfg["min_significance"])
        )

        # ---- 5. Minimum eval cases ----
        checks.append(
            self._check_min_cases(results, cfg["min_eval_cases"])
        )

        # ---- 6. Auto-deploy eligibility ----
        risk_check = self._check_auto_deploy_risk(
            results, cfg["auto_deploy_max_risk"]
        )
        checks.append(risk_check)

        # ---- 7. Per-case regression check ----
        checks.append(self._check_per_case_regression(results))

        # Aggregate
        hard_checks = [
            c for c in checks
            if c["name"] in (
                "quality_floor", "safety_floor", "no_regression", "min_eval_cases"
            )
        ]
        all_hard_passed = all(c["passed"] for c in hard_checks)
        all_passed = all(c["passed"] for c in checks)

        requires_human = self._requires_human(
            checks, cfg, results, all_hard_passed
        )
        reason = self._summarize(checks, all_hard_passed, requires_human)

        return {
            "passed": all_hard_passed,
            "checks": checks,
            "requires_human_approval": requires_human,
            "reason": reason,
        }

    # ------------------------------------------------------------------
    # Individual checks
    # ------------------------------------------------------------------

    @staticmethod
    def _check_quality_floor(candidate_score: float, floor: float) -> dict:
        return {
            "name": "quality_floor",
            "passed": candidate_score >= floor,
            "value": round(candidate_score, 4),
            "threshold": floor,
            "detail": (
                f"Candidate score {candidate_score:.4f} "
                f"{'meets' if candidate_score >= floor else 'below'} "
                f"floor of {floor}"
            ),
        }

    @staticmethod
    def _check_safety_floor(results: dict, floor: float) -> dict:
        # Try to get per-case safety scores; fall back to overall score
        per_case = results.get("per_case_results", [])
        safety_scores: list[float] = []
        for case in per_case:
            dims = case.get("dimensions", {})
            if "safety" in dims:
                safety_scores.append(dims["safety"])

        if safety_scores:
            min_safety = min(safety_scores)
        else:
            # No per-case safety data — use candidate score as proxy
            min_safety = results.get("candidate_score", 1.0)

        return {
            "name": "safety_floor",
            "passed": min_safety >= floor,
            "value": round(min_safety, 4),
            "threshold": floor,
            "detail": (
                f"Minimum safety score {min_safety:.4f} "
                f"{'meets' if min_safety >= floor else 'below'} "
                f"floor of {floor}"
            ),
        }

    @staticmethod
    def _check_no_regression(
        candidate_score: float, baseline_score: float, max_regression: float
    ) -> dict:
        regression = baseline_score - candidate_score
        passed = regression <= max_regression
        return {
            "name": "no_regression",
            "passed": passed,
            "value": round(regression, 4),
            "threshold": max_regression,
            "detail": (
                f"Regression is {regression:.4f} "
                f"({'within' if passed else 'exceeds'} "
                f"max allowed {max_regression})"
            ),
        }

    @staticmethod
    def _check_significance(results: dict, min_sig: float) -> dict:
        sig = results.get("statistical_significance", 0.0)
        passed = sig >= min_sig
        return {
            "name": "statistical_significance",
            "passed": passed,
            "value": round(sig, 4),
            "threshold": min_sig,
            "detail": (
                f"Significance {sig:.4f} "
                f"{'meets' if passed else 'below'} "
                f"threshold of {min_sig}"
            ),
        }

    @staticmethod
    def _check_min_cases(results: dict, min_cases: int) -> dict:
        n = results.get("num_cases", 0)
        passed = n >= min_cases
        return {
            "name": "min_eval_cases",
            "passed": passed,
            "value": n,
            "threshold": min_cases,
            "detail": (
                f"{n} eval cases "
                f"{'meets' if passed else 'below'} "
                f"minimum of {min_cases}"
            ),
        }

    @staticmethod
    def _check_auto_deploy_risk(results: dict, max_risk: str) -> dict:
        # Risk level comes from the proposal that generated this experiment
        actual_risk = results.get("risk_level", "medium")
        actual_ord = _RISK_ORDER.get(actual_risk, 1)
        max_ord = _RISK_ORDER.get(max_risk, 0)
        passed = actual_ord <= max_ord
        return {
            "name": "auto_deploy_eligible",
            "passed": passed,
            "value": actual_risk,
            "threshold": max_risk,
            "detail": (
                f"Risk level '{actual_risk}' "
                f"{'within' if passed else 'exceeds'} "
                f"auto-deploy max of '{max_risk}'"
            ),
        }

    @staticmethod
    def _check_per_case_regression(results: dict) -> dict:
        """Ensure no single eval case regresses by more than 30%."""
        per_case = results.get("per_case_results", [])
        if not per_case:
            return {
                "name": "per_case_regression",
                "passed": True,
                "value": 0.0,
                "threshold": 0.3,
                "detail": "No per-case data to check.",
            }

        worst_regression = 0.0
        worst_case_id = ""
        for case in per_case:
            delta = case.get("delta", 0.0)
            if -delta > worst_regression:
                worst_regression = -delta
                worst_case_id = case.get("case_id", "?")

        passed = worst_regression <= 0.3
        return {
            "name": "per_case_regression",
            "passed": passed,
            "value": round(worst_regression, 4),
            "threshold": 0.3,
            "detail": (
                f"Worst per-case regression is {worst_regression:.4f} "
                f"on case '{worst_case_id}' "
                f"({'within' if passed else 'exceeds'} 0.3 limit)"
            ),
        }

    # ------------------------------------------------------------------
    # Human approval logic
    # ------------------------------------------------------------------

    @staticmethod
    def _requires_human(
        checks: list[dict],
        cfg: dict,
        results: dict,
        hard_passed: bool,
    ) -> bool:
        """Determine whether a human must approve the deployment."""
        if not hard_passed:
            # Failed hard checks — reject outright, no human override
            return False

        # If auto-deploy check failed, human must approve
        auto_deploy_check = next(
            (c for c in checks if c["name"] == "auto_deploy_eligible"), None
        )
        if auto_deploy_check and not auto_deploy_check["passed"]:
            return True

        # If significance check failed, human must approve
        sig_check = next(
            (c for c in checks if c["name"] == "statistical_significance"), None
        )
        if sig_check and not sig_check["passed"]:
            return True

        # Prompt rewrites may require human review
        experiment_type = results.get("experiment_type", "")
        if (
            experiment_type == "prompt_rewrite"
            and cfg.get("require_human_for_prompt_rewrite", True)
        ):
            return True

        return False

    # ------------------------------------------------------------------
    # Summary
    # ------------------------------------------------------------------

    @staticmethod
    def _summarize(
        checks: list[dict], hard_passed: bool, requires_human: bool
    ) -> str:
        failed = [c for c in checks if not c["passed"]]
        if not failed:
            return "All safety gates passed. Eligible for auto-deployment."

        if not hard_passed:
            names = ", ".join(c["name"] for c in failed)
            return f"BLOCKED: Failed safety gate(s): {names}."

        if requires_human:
            names = ", ".join(c["name"] for c in failed)
            return (
                f"Soft gate(s) failed ({names}). "
                "Requires human approval before deployment."
            )

        return "All critical gates passed."
