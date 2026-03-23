# AutoAgent v4 Proposal

Date: March 23, 2026
Objective: evolve AutoAgent from architecture-forward prototype to SOTA-grade optimization platform for multi-agent trees.

## 1. Proposal Summary

v4 should preserve v3’s strongest ideas and replace weak algorithmic internals.

Preserve:
- Multi-agent native optimization framing.
- Scoped evaluation and cross-tree validation concepts.
- Rich observability and deployment control surfaces.

Upgrade:
- Search: BFS -> adaptive hybrid scheduler.
- Scoring: weighted aggregate -> constrained Pareto archive.
- Constraints: static floors -> dynamic governance policy engine.
- Dimensions: add context-policy optimization as first-class target.
- Safety: static checks -> continuous adversarial stress loop.

## 2. v4 Design Goals

Goal 1:
Maximize improvement per unit evaluation cost.

Goal 2:
Preserve safety/policy constraints under optimization pressure.

Goal 3:
Scale across large agent trees and shared-agent dependency graphs.

Goal 4:
Provide auditable, human-governable deployment choices.

Goal 5:
Integrate with dominant ecosystems (ADK first, then LangGraph/CrewAI/AutoGen adapters).

## 3. Core Architectural Upgrades

## 3.1 Hybrid Search Orchestrator (HSO)

### 3.1.1 Role

HSO becomes the central controller for “which experiment to run next.”
It replaces uniform branch expansion with adaptive allocation.

### 3.1.2 Inputs

- Current Pareto archive.
- Candidate pool metadata.
- Objective uncertainty estimates.
- Constraint violation history.
- Remaining budget.
- Risk tier and governance policies.

### 3.1.3 Outputs

- Next experiment plan:
`(target_node, level, operator_family, budget, eval_scope, risk_controls)`.

### 3.1.4 Internal Policy

HSO uses three operator families:
- `MCTS_OPERATOR` for combinatorial and structural exploration.
- `BO_OPERATOR` for local continuous parameter tuning.
- `EVO_OPERATOR` for diversity injection and stagnation escape.

Operator selection policy is contextual and adaptive.
It updates based on observed operator hit rates and risk-adjusted gains.

### 3.1.5 Pseudocode (high level)

```python
while budget.remaining() > 0:
    context = build_search_context(state)
    operator = scheduler.select_operator(context)
    proposal = operator.generate_candidate(context)

    if not feasibility.precheck(proposal):
        memory.log_rejected_precheck(proposal)
        continue

    result = evaluator.run_scoped(proposal)
    archive.update(result)
    scheduler.learn(context, operator, result)
    memory.log(result)
```

### 3.1.6 Why It Is Better than BFS

- Computes where next eval is most informative.
- Reduces waste on low-value uniform expansion.
- Supports deliberate exploration-exploitation balancing.

## 3.2 Constrained Pareto Archive (CPA)

### 3.2.1 Role

CPA stores feasible and infeasible candidate sets explicitly.
It is the primary ranking layer.

### 3.2.2 Objective Vector (minimum)

- Task quality.
- Safety compliance.
- Latency.
- Token cost.
- Routing accuracy.
- Handoff fidelity.

Optional domain-specific objectives can be appended.

### 3.2.3 Constraint Vector

- Hard policy constraints.
- Product-specific operational bounds.
- Shared-agent cross-tree non-regression constraints.

### 3.2.4 Selection Flow

Step 1:
Filter by hard feasibility.

Step 2:
Compute/update Pareto non-dominated set.

Step 3:
Maintain diversity via crowding or reference-direction policies.

Step 4:
Apply deployment preference model only when choosing from feasible frontier.

### 3.2.5 UI/UX Integration

Expose:
- frontier view,
- pairwise tradeoff planes,
- candidate justification traces,
- risk badges.

## 3.3 Context Policy Optimizer (CPO)

### 3.3.1 Why New Component

ADK production guidance indicates context engineering is a primary quality-cost bottleneck.
v4 must optimize it explicitly.

### 3.3.2 Optimized Artifacts

- Session-to-working-context transformation policy.
- Event compaction intervals and overlap windows.
- Retrieval gating thresholds.
- Handoff context payload schemas.

### 3.3.3 Evaluation Slices

- Long-session retention quality.
- Cost under growing history.
- Handoff fidelity under compressed context.
- Hallucination drift under compaction.

### 3.3.4 Interaction with L1-L5

CPO acts as cross-cutting dimension.
Any node/route optimization can co-optimize context policy where relevant.

## 3.4 Adaptive Constraint Manager (ACM)

### 3.4.1 Role

ACM manages dynamic policy and risk constraints.
Replaces static global floors with policy profiles.

### 3.4.2 Policy Profiles

Examples:
- `STRICT_SAFETY_ENTERPRISE`.
- `LOW_LATENCY_INTERNAL_ASSISTANT`.
- `BALANCED_EXPERIMENTATION`.

Each profile defines:
- hard bounds,
- soft targets,
- rollout risk tiers,
- required approval paths.

### 3.4.3 Constraint Learning Hooks

ACM can adjust thresholds within approved envelopes based on observed incident/quality patterns.
All changes are versioned and auditable.

## 3.5 Safety Co-Evolution Loop (SCEL)

### 3.5.1 Role

SCEL continuously runs adversarial branches against candidate and deployed policies.

### 3.5.2 Components

- red-team scenario generator,
- attack strategy memory,
- safety incident severity scoring,
- automatic canary rollback triggers.

### 3.5.3 Operating Mode

Runs in parallel with optimization.
Feeds safety deltas back into CPA and ACM.

## 3.6 Research Memory Graph v2 (RMG2)

### 3.6.1 Upgrade

Move from flat memory entries to graph-based memory:
- nodes = experiments, patterns, anti-patterns, environments,
- edges = transferability, contradiction, dependency, confidence decay.

### 3.6.2 Value

- Better retrieval quality.
- Better transfer learning across trees.
- Better avoidance of repeated failed patterns.

## 4. Updated Optimization Dimensions

## 4.1 Keep Existing Levels

- L1 prompt/instruction.
- L2 tool configuration.
- L3 routing/orchestration policy.
- L4 shared-agent cross-tree optimization.
- L5 structure/topology.

## 4.2 Add Cross-Cutting Dimensions

- D1 Context policy.
- D2 Governance policy.

This avoids renumbering while closing major SOTA gaps.

## 5. v4 Experiment Lifecycle

### 5.1 Stage A: Diagnose

- multi-slice baseline,
- failure taxonomy classification,
- uncertainty estimates per objective.

### 5.2 Stage B: Plan

HSO selects operator families and budgets per failure cluster.

### 5.3 Stage C: Propose

Proposal ensemble channels:
- OPRO-style generator,
- Reflexion memory-conditioned generator,
- TextGrad-guided mutator,
- ADAS-style structural proposer.

### 5.4 Stage D: Evaluate

- scoped primary eval,
- regression checks,
- adversarial checks,
- uncertainty logging.

### 5.5 Stage E: Rank and Archive

CPA updates feasible frontier.
Infeasible candidates are retained for learning diagnostics.

### 5.6 Stage F: Deploy

- risk-tiered candidate promotion,
- canary rollout,
- rollback automation.

### 5.7 Stage G: Learn Online

- telemetry drift checks,
- scheduler adaptation,
- memory graph updates,
- benchmark refresh proposals.

## 6. Integration Strategy

## 6.1 ADK-First Adapter

### 6.1.1 Import

- parse orchestrators, specialists, workflows,
- parse session/context hooks,
- map tool interfaces and policies.

### 6.1.2 Emit

- emit optimized config patches,
- emit context policy deltas,
- emit deployment-safe rollout manifests.

### 6.1.3 ADK-Specific Guards

- single-parent constraints,
- session/event integrity checks,
- context compaction regression tests.

## 6.2 LangGraph Adapter (Phase 2)

- map state graph nodes/edges to internal IR,
- preserve durable checkpoint semantics,
- integrate interrupts and HITL nodes.

## 6.3 CrewAI/AutoGen Adapter (Phase 3)

- map crew/role abstractions,
- normalize tool and routing semantics,
- expose partial optimization where full semantic mapping is unavailable.

## 7. Data Model Changes

## 7.1 New Tables

### 7.1.1 `objective_profiles`

Stores per-product objective sets, weights (if needed for selection views), and hard constraints.

### 7.1.2 `pareto_archives`

Stores frontier candidates with objective vectors, dominance metadata, and feasibility status.

### 7.1.3 `operator_stats`

Stores performance of each operator family by context cluster.

### 7.1.4 `context_policy_configs`

Stores context assembly/compaction/retrieval policies and versions.

### 7.1.5 `safety_incidents`

Stores adversarial findings, severity, triggering configs, and remediation lineage.

## 7.2 Existing Table Extensions

- `experiments`: add uncertainty intervals, operator_family, risk_tier.
- `research_memory`: migrate to graph schema (or add link table).
- `deployments`: add automated rollback trigger records.

## 8. Algorithmic Detail by Layer

## 8.1 HSO Operator Selector (Bandit-Style)

Context features:
- failure cluster embedding,
- tree topology stats,
- recent operator gains,
- risk profile,
- budget state.

Reward target:
risk-adjusted feasible hypervolume gain per cost unit.

Policy:
Thompson/UCB-style contextual policy with periodic exploration floor.

## 8.2 MCTS Node Value

Proposed value:
`V = E[feasible_hypervolume_delta] - lambda * risk_penalty`.

Backprop signal includes:
- mean and variance,
- safety incident indicators,
- regression flags.

## 8.3 BO Local Tuner

Use when:
- local parameter space is mostly continuous,
- objective eval is expensive,
- topology fixed for local loop horizon.

Acquisition examples:
- knowledge-gradient,
- expected improvement under constraints.

## 8.4 Evolutionary Diversity Injection

Trigger when:
- MCTS branch entropy collapses,
- frontier stagnates,
- repeated local minima detected.

Operators:
- structure-preserving mutation,
- controlled crossover for compatible subtrees,
- semantic validity checks before eval.

## 9. Evaluation Framework Upgrades (Preview)

v4 should institutionalize a multi-layer evaluation stack:
- capability slices,
- process metrics,
- adversarial slices,
- long-session context slices,
- production shadow metrics.

Each candidate receives:
- primary scoped score vector,
- regression deltas,
- safety stress score,
- uncertainty estimates.

## 10. Novel Contributions to Emphasize

Contribution 1:
Cross-tree constrained optimization as first-class problem.

Contribution 2:
Hybrid scheduler for agent-tree optimization under budget and risk constraints.

Contribution 3:
Context-policy co-optimization integrated with tree-level optimization.

Contribution 4:
Governance-aware Pareto deployment selection with auditable traces.

Contribution 5:
Failure-aware research memory graph for transfer-efficient optimization.

## 11. Implementation Phasing

## 11.1 Phase 1 (0-6 weeks)

- MCTS backbone,
- constrained Pareto archive,
- minimal risk-tier policy engine,
- ADK adapter hardening.

## 11.2 Phase 2 (6-12 weeks)

- context policy optimizer,
- adversarial safety loop,
- operator channel calibration,
- frontier UX.

## 11.3 Phase 3 (12-18 weeks)

- BO local tuner,
- evolutionary diversity injector,
- online scheduler adaptation,
- expanded framework adapters.

## 12. Success Metrics for v4

Metric A:
Feasible Pareto hypervolume gain vs v3 baseline under equal budget.

Metric B:
Safety incident rate under adversarial test suites.

Metric C:
Eval-cost efficiency (gain per $ / per token / per minute).

Metric D:
Cross-tree regression rate after shared-agent updates.

Metric E:
Time-to-deploy for approved candidates with rollback readiness.

## 13. Key Risks and Mitigations

Risk:
Hybrid architecture complexity slows delivery.

Mitigation:
strict phased rollout, feature flags, baseline fallback paths.

Risk:
Frontier overload confuses users.

Mitigation:
preference-guided views, guided decision workflows, explainability layers.

Risk:
Adversarial loop increases compute burden.

Mitigation:
risk-tiered adversarial intensity and targeted red-team scheduling.

Risk:
Model drift invalidates evaluator calibration.

Mitigation:
continuous evaluator calibration jobs + drift alarms.

## 14. Final Recommendation

Adopt v4 as a focused modernization, not a complete rewrite.

Keep v3’s platform architecture and governance intent.
Upgrade the optimizer core to SOTA hybrid search and constrained Pareto selection.
Add context-policy optimization and continuous safety co-evolution.

This combination has the highest chance of producing both measurable performance gains and defensible product differentiation.
