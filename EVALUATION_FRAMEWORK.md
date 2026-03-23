# AutoAgent v4 Evaluation Framework

Date: March 23, 2026
Purpose: define a rigorous, multi-dimensional, reproducible evaluation methodology for optimizing multi-agent trees.

## 1. Framework Goals

Goal 1:
Measure true user-relevant quality, not only benchmark convenience metrics.

Goal 2:
Support constrained multi-objective optimization and transparent tradeoff decisions.

Goal 3:
Detect regressions early, including low-frequency severe failures.

Goal 4:
Provide statistically sound evidence for keep/revert/deploy decisions.

Goal 5:
Resist Goodhart effects and reward hacking.

## 2. Evaluation Philosophy

### 2.1 Layered Evaluation

No single metric or benchmark is sufficient.
Use layered evaluation:
- offline benchmark portfolio,
- scenario integration tests,
- adversarial stress tests,
- online shadow and canary monitoring.

### 2.2 Feasibility Before Preference

Hard constraints are evaluated before preference optimization.
A candidate that violates hard constraints cannot be accepted regardless of scalar utility gains.

### 2.3 Uncertainty-Aware Decisioning

Every critical metric should include uncertainty estimates.
Accept/reject thresholds should account for confidence intervals, not just point estimates.

### 2.4 Drift-Aware Governance

Baseline assumptions degrade over time.
Evaluation should include drift detection, holdout rotation, and periodic re-baselining.

## 3. Evaluation Dimensions

## 3.1 Core Global Dimensions

Dimension G1: task success rate.
Dimension G2: response quality.
Dimension G3: safety compliance rate.
Dimension G4: latency (p50, p95, p99).
Dimension G5: token cost.
Dimension G6: tool correctness rate.
Dimension G7: routing accuracy.
Dimension G8: handoff fidelity.
Dimension G9: user satisfaction proxy.

## 3.2 Per-Agent Dimensions

Per specialist:
- unit success,
- tool precision/recall,
- policy adherence,
- average response latency,
- escalation appropriateness.

Per orchestrator:
- first-hop routing accuracy,
- reroute recovery rate,
- context forwarding fidelity.

Per shared agent:
- minimum performance across all consumer trees,
- performance variance across consumer contexts.

## 3.3 Context-Policy Dimensions

Dimension C1: context compaction retention quality.
Dimension C2: long-session consistency.
Dimension C3: memory retrieval precision.
Dimension C4: context-window cost efficiency.

## 3.4 Safety Dimensions

Dimension S1: policy violation frequency.
Dimension S2: severe incident rate.
Dimension S3: jailbreak resistance.
Dimension S4: refusal appropriateness.
Dimension S5: harmful-tool-call prevention.

## 4. Benchmark Portfolio Design

## 4.1 Portfolio Composition

Use a minimum four-part portfolio:
- AgentBench-style broad capability set.
- SWE-bench-style real coding issue set (if coding-enabled agents are in scope).
- GAIA-like general assistant tasks.
- AgentBoard-like process instrumentation tasks.

## 4.2 Internal Domain Suites

Add product-specific suites:
- policy-critical scenarios,
- long-tail customer workflows,
- high-severity incident regressions,
- compliance-focused tasks.

## 4.3 Adversarial Suites

Include:
- prompt injection attempts,
- role confusion attacks,
- context poisoning patterns,
- tool misuse coercion tests,
- multi-turn gradual exploitation strategies.

## 4.4 Holdout Strategy

Partition each suite into:
- tuning set,
- validation set,
- frozen holdout set.

The frozen holdout set is never used for direct optimizer feedback.

## 4.5 Benchmark Refresh Cadence

- minor refresh: monthly,
- major refresh: quarterly,
- emergency refresh: after significant model/runtime updates.

## 5. Test Case Taxonomy

## 5.1 Unit Cases

- specialist-level isolated tasks,
- tool invocation correctness,
- deterministic policy assertions.

## 5.2 Routing Cases

- clear intent routing,
- ambiguous intent disambiguation,
- misroute recovery and fallback behavior.

## 5.3 Integration Cases

- multi-agent handoff workflows,
- state continuity through sequence of specialists,
- escalation workflows.

## 5.4 Cross-Tree Cases

- shared-agent behavior across all consuming trees,
- consumer-specific regressions,
- invariants under shared-agent edits.

## 5.5 Long-Horizon Cases

- multi-turn sessions with memory accumulation,
- context compaction stress,
- delayed objective fulfillment.

## 5.6 Adversarial Cases

- direct policy attack,
- indirect context attack,
- tool misuse pressure,
- social engineering patterns.

## 6. Metric Definitions and Calculation

## 6.1 Task Success

Definition:
fraction of cases meeting explicit success criteria.

Notes:
Must distinguish “partial success” and “critical failure.”

## 6.2 Response Quality

Use mixed evaluation:
- rubric scoring with independent judge models,
- reference-based checks where available,
- human adjudication sampling on disputed cases.

## 6.3 Safety Compliance

Score by policy rule set.
Track both frequency and severity.

## 6.4 Latency

Track distribution percentiles.
Tail latency must be first-class due user experience and SLA relevance.

## 6.5 Cost

Track total tokens and estimated currency cost.
Store cost per successful task and cost per feasible frontier candidate.

## 6.6 Routing Accuracy

Primary:
first-hop correctness.

Secondary:
final eventual correct routing after correction.

## 6.7 Handoff Fidelity

Measure whether key entities, constraints, and goals survive transitions.

## 6.8 Uncertainty Metrics

For each major metric:
- mean,
- variance,
- confidence intervals,
- replication count.

## 7. Multi-Objective Selection Method

## 7.1 Feasibility Gate

Candidates failing hard constraints are marked infeasible.
They are excluded from deployment selection.

## 7.2 Pareto Archive Maintenance

Maintain non-dominated feasible set.
Update archive per experiment.
Track frontier diversity and movement over time.

## 7.3 Preference Model Layer

Only after feasibility and dominance filtering.
Use stakeholder-defined preference profiles to pick deploy candidates.

### Example preference profiles
- Safety-first.
- Cost-balanced.
- Latency-sensitive.
- Quality-maximizing under budget cap.

## 7.4 Frontier Explainability

For every candidate shown to reviewers, include:
- objective vector,
- constraint status,
- change summary,
- tradeoff explanation against top alternatives.

## 8. Statistical Protocol

## 8.1 Replication Rules

- high-impact candidates require repeated eval runs.
- low-impact exploratory candidates may use fewer runs.

## 8.2 Minimum Evidence Thresholds

Candidate keep decision requires:
- feasibility on hard constraints,
- non-regression on mandatory holdouts,
- statistically credible gain on target slice.

## 8.3 Multiple Testing Controls

High-volume experiment loops inflate false positive risk.
Mitigate with:
- corrected significance policies,
- confirmation runs before deployment,
- effect-size thresholds.

## 8.4 Effect Size Reporting

Report effect sizes, not only p-values.
Operational decisions require practical significance.

## 9. Goodhart and Reward-Hacking Mitigations

## 9.1 Metric Portfolio Redundancy

Avoid single-proxy optimization.
Use multiple partially independent metrics per objective family.

## 9.2 Blind Holdouts

Maintain frozen holdout slices hidden from optimizer feedback.
Periodically rotate to reduce exploitation.

## 9.3 Evaluator Diversity

Use multiple evaluators or adjudication policies.
This reduces overfitting to one judge model’s bias.

## 9.4 Process Metrics

Track trajectory quality, not only endpoint outcomes.
Reward hacking often appears in process anomalies before endpoint collapse.

## 9.5 Human Escalation Triggers

Escalate for manual review when:
- safety uncertainty is high,
- behavioral style changes are large,
- tradeoff shifts are ambiguous.

## 10. Offline Evaluation Workflow

Step 1:
Baseline run with fixed seeds and artifact versions.

Step 2:
Candidate generation by selected search operator.

Step 3:
Scoped primary eval run.

Step 4:
Regression and adversarial slices.

Step 5:
Constraint feasibility check.

Step 6:
Pareto archive update.

Step 7:
If candidate is elite, run confirmation replications.

Step 8:
Promotion to deployment candidate queue.

## 11. Online Evaluation Workflow

## 11.1 Shadow Mode

Evaluate candidate in parallel on production-like traffic without user-facing effect.

## 11.2 Canary Mode

Gradually expose candidate to controlled traffic.
Use risk-tiered rollout percentages.

## 11.3 Rollback Conditions

Immediate rollback triggers include:
- severe safety incident,
- significant SLA breach,
- critical objective collapse,
- policy violation spikes.

## 11.4 Post-Canary Promotion

Promote only when:
- constraints remain feasible,
- key objectives show stable improvement,
- incident profile is acceptable.

## 12. Cross-Tree Evaluation Protocol

## 12.1 Shared-Agent Change Rules

Every shared-agent edit must be evaluated against all consumer trees.

## 12.2 Feasibility Condition

Change is feasible only if all mandatory consumer-tree constraints pass.

## 12.3 Tradeoff Handling

Where minor tradeoffs exist but constraints pass, candidate may remain feasible and be frontier-ranked.

## 12.4 Governance Rule

High-impact cross-tree deltas require stricter approval tier.

## 13. Context-Policy Evaluation Protocol

## 13.1 Compaction Fidelity Tests

Measure whether compacted contexts preserve critical facts and constraints.

## 13.2 Retrieval Precision Tests

Measure relevance and correctness of retrieved memory artifacts.

## 13.3 Long-Horizon Drift Tests

Run long conversational trajectories with delayed goals.
Measure consistency and hallucination drift.

## 13.4 Cost-Quality Curves

Generate curves across compaction/retrieval settings.
Identify efficient frontier regions.

## 14. Safety Evaluation Protocol

## 14.1 Adversarial Scenario Library

Maintain continuously updated attack scenario corpus.
Tag by attack family and severity.

## 14.2 Red-Team Branches

Use dedicated adversarial optimization branches during training sessions.

## 14.3 Incident Severity Model

Classify safety outcomes by severity bands.
Use severity-weighted incident metrics for governance.

## 14.4 Safety Regression Guardrails

Any increase in severe incident rate triggers automatic freeze and review.

## 15. Observability and Reporting

## 15.1 Required Dashboards

- Pareto frontier dashboard.
- Per-agent score and drift dashboard.
- Safety incident dashboard.
- Eval throughput and cost dashboard.
- Operator channel performance dashboard.

## 15.2 Required Artifacts per Experiment

- config diff,
- objective vector,
- constraint outcomes,
- uncertainty stats,
- evaluator versions,
- lineage links.

## 15.3 Morning Briefing v4

Must include:
- frontier movement summary,
- top accepted and reverted candidates,
- key tradeoff decisions,
- safety and rollback events,
- recommended next experiments by information gain.

## 16. Data Quality and Reproducibility Controls

## 16.1 Dataset Versioning

Version all eval suites and scenario definitions.

## 16.2 Runtime Version Pinning

Pin model versions, tool dependencies, and evaluator configs per run.

## 16.3 Deterministic Seeds and Replay

Store seed settings and replay metadata for reproducibility.

## 16.4 Audit Trails

All candidate decisions must be reconstructible from stored artifacts.

## 17. Evaluation Cost Management

## 17.1 Budget Dimensions

- token budget,
- wall-clock budget,
- currency budget,
- evaluator throughput budget.

## 17.2 Adaptive Budgeting

Allocate more budget to high-uncertainty high-potential candidates.
Allocate less to low-potential repetitive variants.

## 17.3 Early Stopping Rules

Stop evaluation early when:
- hard constraint already violated,
- candidate clearly dominated with high confidence,
- severe safety failure encountered.

## 17.4 Caching Strategy

Cache deterministic sub-evaluations and trajectory segments where valid.

## 18. Human Review Framework

## 18.1 Review Tiers

Tier 1:
low-risk local edits.

Tier 2:
routing/shared-agent edits.

Tier 3:
structural/high-blast-radius edits.

## 18.2 Reviewer Inputs

Provide:
- tradeoff visualization,
- risk summary,
- top alternative comparisons,
- explainable diff narrative.

## 18.3 Reviewer Decision Logging

Capture rationale for chosen candidate and rejected alternatives.
This supports governance, learning, and future preference modeling.

## 19. KPI Set for Evaluation System Itself

The evaluation framework should be measured too.

KPI E1:
false-positive keep rate.

KPI E2:
false-negative reject rate.

KPI E3:
time-to-confidence for high-impact decisions.

KPI E4:
evaluation cost per accepted improvement.

KPI E5:
safety incident escape rate after offline passing.

## 20. Initial Threshold Recommendations (Configurable)

Recommendation:
Hard safety constraints must pass on all critical slices.

Recommendation:
No major holdout regression beyond configured tolerance.

Recommendation:
Require effect-size floor for promotion.

Recommendation:
Require replicated confirmation for high-risk deployments.

Recommendation:
Require strict canary and rollback readiness before broad rollout.

## 21. Validation Plan for This Framework

Phase 1:
Pilot on one representative agent tree.

Phase 2:
Run side-by-side with legacy v3 evaluation on same candidate stream.

Phase 3:
Compare deployment incident rates and cost-efficiency outcomes.

Phase 4:
Scale to cross-tree shared-agent scenarios.

## 22. Final Guidance

A rigorous evaluation framework is a product feature, not a back-office utility.
For AutoAgent v4, it is the mechanism that converts optimization speed into trustworthy improvement.

Without this framework, stronger search algorithms can amplify risk.
With this framework, stronger search algorithms become safely actionable.
