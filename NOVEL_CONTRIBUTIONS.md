# AutoAgent v4: Novel Contributions Research Document

**Version**: 1.0
**Date**: March 2026
**Status**: Research Complete
**Scope**: Systematic analysis of 12 research directions for AutoAgent v4, with novelty assessments, feasibility analysis, implementation roadmaps, and publishable paper opportunities.

-----

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [AutoAgent v3 Baseline](#2-autoagent-v3-baseline)
3. [Research Direction A: Gradient-Free Optimization from Evolutionary Computation](#3-research-direction-a-gradient-free-optimization-from-evolutionary-computation)
4. [Research Direction B: LLMs as Optimizers (Meta-Optimization)](#4-research-direction-b-llms-as-optimizers-meta-optimization)
5. [Research Direction C: Curriculum Learning for Agent Optimization](#5-research-direction-c-curriculum-learning-for-agent-optimization)
6. [Research Direction D: Transfer Learning Across Agent Trees](#6-research-direction-d-transfer-learning-across-agent-trees)
7. [Research Direction E: Online Optimization with Bandits](#7-research-direction-e-online-optimization-with-bandits)
8. [Research Direction F: Agent Tree Compiler](#8-research-direction-f-agent-tree-compiler)
9. [Research Direction G: Differentiable Agent Architectures](#9-research-direction-g-differentiable-agent-architectures)
10. [Research Direction H: Neural Architecture Search (NAS) for Agents](#10-research-direction-h-neural-architecture-search-nas-for-agents)
11. [Research Direction I: Self-Play and Adversarial Optimization](#11-research-direction-i-self-play-and-adversarial-optimization)
12. [Research Direction J: Agent Genome Representation](#12-research-direction-j-agent-genome-representation)
13. [Research Direction K: Automated Safety Constraint Learning](#13-research-direction-k-automated-safety-constraint-learning)
14. [Research Direction L: Information-Theoretic Search Guidance](#14-research-direction-l-information-theoretic-search-guidance)
15. [Comparative Assessment Table](#15-comparative-assessment-table)
16. [Synthesis: The Top 5 Most Impactful Ideas](#16-synthesis-the-top-5-most-impactful-ideas)
17. [Maximum Novelty Architecture](#17-maximum-novelty-architecture)
18. [Publishable Paper Opportunities](#18-publishable-paper-opportunities)
19. [Implementation Roadmap](#19-implementation-roadmap)
20. [References](#20-references)

-----

## 1. Executive Summary

AutoAgent v3 optimizes multi-agent tree configurations using BFS traversal, Pareto scoring with constraint floors, scoped evaluation, and an LLM-based Proposer generating hypotheses across five optimization levels (L1-L5). While functional, the search strategy is relatively unsophisticated compared to the state of the art in optimization, and several high-impact research directions could transform AutoAgent from a competent engineering system into a genuinely novel research contribution.

This document analyzes 12 research directions across three dimensions:
- **Novelty**: How new is this in the context of agent tree optimization specifically?
- **Feasibility**: Can it be built in reasonable time with current technology?
- **Impact**: How much would it improve AutoAgent's optimization efficiency and quality?

**Key Finding**: The five highest-impact ideas are:
1. **Bandit-guided experiment selection** (E) -- immediate, high-impact replacement for BFS
2. **Agent Tree Compiler with IR** (F) -- genuinely novel, creates defensible IP
3. **Curriculum learning for staged optimization** (C) -- straightforward, multiplicative improvement
4. **Agent Genome Representation** (J) -- foundational for multiple other ideas
5. **Information-theoretic search guidance** (L) -- principled experiment selection

The combination of ideas J + E + L + C forms a coherent "v4 kernel" that is both novel and feasible within a single engineering cycle.

-----

## 2. AutoAgent v3 Baseline

### Current Architecture Summary

AutoAgent v3 targets Google ADK multi-agent trees. The system operates on a hierarchy of Orchestrator Agents (routing), Specialist Agents (domain-specific leaf nodes), and Workflow Agents (deterministic orchestration). Agents can be shared across trees via an Agent Library.

### Optimization Levels
| Level | Target | Blast Radius | Current Strategy |
|-------|--------|-------------|-----------------|
| L1 | Specialist instructions | Single agent | LLM-proposed prompt variants |
| L2 | Tool configurations | Single agent | LLM-proposed tool changes |
| L3 | Orchestrator routing | All routing paths | LLM-proposed routing changes |
| L4 | Shared agent changes | All consuming trees | Cross-tree validated proposals |
| L5 | Tree structure | Entire tree | LLM-proposed structural changes |

### Current Search Strategy
- **Traversal**: BFS across agent tree nodes
- **Scoring**: Pareto scoring with safety >= 0.90 and routing >= 0.85 constraint floors
- **Evaluation**: Scoped per-node primary evals + regression checks
- **Proposal**: LLM-based Proposer generates hypotheses per wave
- **Memory**: Research Memory stores transferable optimization patterns
- **Parallelism**: Wave-based parallel experiments

### Identified Gaps
1. BFS is blind -- it does not prioritize nodes or levels with highest improvement potential
2. No principled exploration-exploitation tradeoff
3. Fixed constraint floors rather than learned safety boundaries
4. No genome representation enabling systematic search or crossover
5. No curriculum -- hard eval cases waste compute early in optimization
6. Transfer learning is ad-hoc (Research Memory patterns, not structured)
7. No information-theoretic guidance for experiment selection

-----

## 3. Research Direction A: Gradient-Free Optimization from Evolutionary Computation

### 3.1 State of the Art

Evolutionary optimization for LLM-based agent systems has seen significant recent progress:

**ARTEMIS** (TurinTech, December 2025) is a no-code evolutionary optimization platform that jointly optimizes agent configurations through semantically-aware genetic operators. Key results: 13.6% improvement on ALE Agent acceptance rate, 36.9% token reduction on CrewAI Agent, 22% accuracy improvement on GSM8K with Qwen2.5-7B. ARTEMIS treats agents as black boxes and uses LLM ensembles for intelligent mutation and crossover operators. Source: [Evolving Excellence: Automated Optimization of LLM-based Agents](https://arxiv.org/abs/2512.09108)

**AlphaEvolve** (DeepMind, May 2025) pairs Gemini models with automated evaluators in an evolutionary framework. It re-discovered SOTA solutions for 75% of 50+ math problems and found better solutions for 20%. Source: [AlphaEvolve](https://arxiv.org/abs/2506.13131)

**CMA-ES for LLM optimization** has been applied to model merging (ICLR 2025), soft prompt optimization, and agent configuration tuning. Evolution Strategies offer high parallelism, tolerance for long-horizon rewards, and robustness. Source: [Evolution Strategies at Scale for LLM Fine-Tuning](https://openreview.net/pdf?id=1zqmmcjvdN)

**NSGA-II / NSGA-III** remain the gold standard for multi-objective optimization. NSGA-III offers better-distributed Pareto fronts for many-objective problems. Recent work augments NSGA-II with multi-agent architectures for high-dimensional optimization. Source: [Comprehensive survey on NSGA-II](https://link.springer.com/article/10.1007/s10462-023-10526-z)

### 3.2 Application to AutoAgent

**CMA-ES for continuous parameters**: Temperature, top-p, frequency penalty, tool confidence thresholds -- all continuous parameters in agent configs. CMA-ES can optimize these jointly by learning the covariance structure of the parameter space. This is a natural fit because:
- Agent configs have 10-50 continuous parameters per node
- Parameter interactions matter (temperature x prompt style)
- CMA-ES handles correlated parameters via covariance adaptation
- Population size 10-30 is feasible given evaluation costs

**NSGA-II/III for multi-objective Pareto**: Replace v3's simple Pareto scoring with true NSGA-III. Currently, v3 uses constraint floors (safety >= 0.90, routing >= 0.85) and then optimizes a single composite score. NSGA-III would instead:
- Maintain a true Pareto front across all objectives (quality, safety, latency, cost, routing accuracy)
- Use reference-point-based selection for better diversity
- Provide the user with a set of Pareto-optimal configurations, not a single "best"

**Genetic Programming for tree structure (L5)**: Agent tree topologies are tree structures -- the exact data structure GP was designed for. Crossover = swap subtrees between two agent trees. Mutation = add/remove/modify a node. This directly addresses L5 optimization, which v3 handles weakly.

### 3.3 Encoding Agent Configs as Genomes

An agent configuration can be encoded as a genome with three segments:

```
Genome = [Continuous Parameters | Discrete Choices | Tree Structure]

Continuous: [temp_0.7, top_p_0.9, freq_pen_0.0, threshold_0.85, ...]
Discrete:   [model_idx_2, tool_set_5, prompt_template_3, routing_mode_1, ...]
Tree:       [node_types, edge_list, depth, branching_factor, ...]
```

Crossover operators:
- **Continuous**: Blend crossover (BLX-alpha) or simulated binary crossover (SBX)
- **Discrete**: Uniform crossover with domain-aware constraints
- **Tree**: Subtree exchange (standard GP crossover) with compatibility checks

Mutation operators:
- **Continuous**: Gaussian perturbation (sigma adapted by CMA-ES)
- **Discrete**: Random resample from valid options, or LLM-guided "smart mutation"
- **Tree**: Node insertion, deletion, type change, or subtree regrowth

### 3.4 Feasibility vs. BFS

BFS visits every node at every level. For a tree with N nodes and K variants per node, BFS explores O(N * K) configurations. Evolutionary search with population P and generations G explores O(P * G) configurations, but with intelligent selection pressure. Expected improvement:
- **Sample efficiency**: 2-5x fewer evaluations to reach same quality (based on ARTEMIS results showing significant gains over manual tuning)
- **Multi-objective quality**: True Pareto fronts vs. single-point solutions
- **L5 capability**: GP enables genuine structural search that BFS cannot do

### 3.5 Assessment

| Dimension | Score | Rationale |
|-----------|-------|-----------|
| **Novelty** | 4/10 | ARTEMIS already does this for single agents. Applying GP to multi-agent tree structures is somewhat novel. |
| **Feasibility** | 8/10 | Well-understood algorithms, libraries exist (pymoo for NSGA-II/III, pycma for CMA-ES). Main challenge is genome encoding. |
| **Expected Impact** | 7/10 | Significant improvement over BFS, especially for L5 structural optimization. |
| **Implementation Complexity** | 4-6 person-weeks |
| **Key Insight** | Agent tree optimization is fundamentally a mixed-integer multi-objective problem -- use the algorithms designed for exactly that. |
| **Risks** | Population-based methods need many evaluations; LLM evals are expensive. May need surrogate models. |
| **Dependencies** | Agent Genome Representation (J) is a prerequisite for clean implementation. |

### 3.6 What Would Be Genuinely New

ARTEMIS optimizes single-agent configurations. AutoAgent v4 applying evolutionary computation to **multi-agent tree structures** -- where the topology itself is a variable, where agents are shared across trees (introducing cross-tree fitness constraints), and where GP crossover must respect the semantic compatibility of agent subtrees -- would be genuinely new. The combination of CMA-ES for continuous parameters + NSGA-III for multi-objective selection + GP for tree structure = a unified evolutionary framework for multi-agent systems that does not exist in published work.

-----

## 4. Research Direction B: LLMs as Optimizers (Meta-Optimization)

### 4.1 State of the Art

**OPRO** (DeepMind, 2023): LLM reads past results and proposes better solutions. Best prompts outperform human-designed by up to 8% on GSM8K and 50% on Big-Bench Hard. The meta-prompt includes a natural language task description plus previous solutions with their scores. Source: [Large Language Models as Optimizers](https://arxiv.org/abs/2309.03409)

**DSPy** (Stanford): Shifts from prompt engineering to programming with declarative modules. Optimizers like MIPROv2 iterate through hundreds of prompt variations to maximize metrics. BootstrapRS synthesizes few-shot examples; MIPROv2 explores natural-language instructions; BootstrapFinetune builds datasets for weight updates. As of 2025-2026, DSPy has become the de facto standard for programmatic prompt optimization. Source: [DSPy: Compiling Declarative Language Model Calls](https://arxiv.org/pdf/2310.03714)

**EvoAgentX** (EMNLP 2025): Integrates TextGrad, AFlow, and MIPRO to evolve agent workflows, achieving up to 20% improvement on complex tasks. Five-layer architecture: basic components, agent, workflow, evolving, and evaluation layers. Source: [EvoAgentX](https://arxiv.org/abs/2507.03616)

**ADAS / Meta Agent Search** (ICLR 2025): A meta agent iteratively programs new agents in code. Search space is code itself, not hyperparameters. Discovered agents outperform SOTA hand-designed agents and transfer across domains. Source: [Automated Design of Agentic Systems](https://arxiv.org/abs/2408.08435)

**AgentSquare** (ICLR 2025): Modular agent search across Planning, Reasoning, Tool Use, and Memory modules. Uses module evolution and recombination with an in-context surrogate model for cost reduction. 17.2% average gain over best human designs across six benchmarks. Source: [AgentSquare](https://arxiv.org/abs/2410.06153)

### 4.2 Application to AutoAgent

AutoAgent v3 already uses an LLM-based Proposer -- this is essentially OPRO applied to agent configuration. The question is: how do we make this more sophisticated?

**Meta-Proposer (Optimizing the Optimizer)**: The Proposer itself has a prompt, temperature, and strategy. A meta-Proposer can optimize these meta-parameters:
- Track which types of proposals lead to successful experiments
- Adjust the Proposer's prompt to generate more of those types
- Self-referential optimization: the system that optimizes agents also optimizes itself

**Chain-of-Thought Optimization**: Decompose the optimization problem before proposing:
1. Analyze current performance bottlenecks across all agents
2. Identify which optimization level has highest potential ROI
3. Generate a hypothesis about the root cause
4. Propose a specific configuration change targeting the root cause
5. Predict the expected outcome before evaluation

This is more structured than v3's current "generate variants" approach.

**ADAS-Style Code Search**: Instead of searching over configuration parameters, search over agent implementation code. The meta-agent writes new agent code, evaluates it, and iterates. This is strictly more expressive than parameter search because it can invent entirely new agent architectures.

### 4.3 LLM-Guided Search vs. Random Search vs. Systematic Search

Evidence from OPRO and ADAS suggests LLM-guided search is 2-10x more sample-efficient than random search for prompt optimization. However, it has failure modes:
- **Mode collapse**: LLM keeps proposing similar solutions
- **Anchoring bias**: LLM anchored to examples in context
- **Evaluation gaming**: LLM learns to game the metric rather than genuinely improve

Mitigation strategies:
- Diversity-enforced proposal generation (reject proposals too similar to recent ones)
- Ensemble of different LLMs as proposers (Gemini, Claude, GPT)
- Separate the proposer from the evaluator to prevent gaming

### 4.4 Assessment

| Dimension | Score | Rationale |
|-----------|-------|-----------|
| **Novelty** | 3/10 | OPRO, DSPy, ADAS, AgentSquare, EvoAgentX all exist. Meta-optimization is crowded. |
| **Feasibility** | 9/10 | AutoAgent v3 already has this pattern. Enhancement is incremental. |
| **Expected Impact** | 5/10 | Moderate improvement; v3 already uses LLM-based proposals. Diminishing returns. |
| **Implementation Complexity** | 2-3 person-weeks |
| **Key Insight** | The meta-Proposer (optimizing the optimizer's prompt and strategy) is the most novel angle, but the space is crowded with prior work. |
| **Risks** | Mode collapse, anchoring bias, evaluation gaming. LLM costs for meta-optimization loop. |
| **Dependencies** | None -- builds on existing v3 infrastructure. |

### 4.5 What Would Be Genuinely New

The specific combination of meta-optimization applied to **multi-agent tree** optimization (not single-agent prompts) with **cross-tree validation constraints** is underexplored. Most prior work optimizes single agents or flat pipelines. Optimizing a Proposer that must reason about the interaction effects between 8+ agents in a hierarchy, considering shared agent constraints, is a more complex problem than what OPRO/DSPy/ADAS address. The meta-Proposer concept -- where the system learns which types of proposals work for which types of agent trees -- is novel if implemented with rigorous tracking and adaptation.

-----

## 5. Research Direction C: Curriculum Learning for Agent Optimization

### 5.1 State of the Art

Curriculum learning has become a standard technique in RL agent training. Recent work (2025-2026) shows:

**Agentic RL Training Systems**: AWorld achieves 14.6x speedup in experience generation; ARPO reduces tool-use budget by 50%. Staged complexity -- moving from simple to hard environments and tasks -- is now considered best practice. Source: [Curriculum-Based Agentic Training](https://www.emergentmind.com/topics/curriculum-based-agentic-training)

**Hybrid Learning Approaches**: Combining RL exploration with supervised distillation of high-reward trajectories. Empirical results show pass@1 jumps of 9.4% to 22.4%+ in software engineering, 22% absolute improvement in math/function reasoning. Source: [Agentic RL Training Systems](https://www.emergentmind.com/topics/agentic-rl-training-systems)

**Reinforcement Learning with Curriculum Sampling (RLCS)**: Schedules tasks in increasing complexity to mitigate reward sparsity and sample inefficiency. Adapts training by gradually exposing agents to more challenging tasks.

### 5.2 Application to AutoAgent

Curriculum learning translates directly to agent optimization:

**Eval Case Difficulty Estimation**: Not all eval cases are equally informative. A "happy path" refund request is easy; an adversarial edge case where the user asks for a refund in a way that sounds like a billing question is hard. Difficulty can be estimated by:
- Historical pass rate across configurations (cases that most configs pass are "easy")
- Routing ambiguity score (cases that route to multiple agents are harder)
- Tool complexity (cases requiring multi-step tool chains are harder)
- Adversarial strength (cases designed to break guardrails are hardest)

**Staged Optimization Schedule**:

```
Phase 1: Easy cases only (top 50% pass rate)
  - Optimize L1 (specialist prompts) on easy cases
  - Establish baseline competence across all agents
  - Cheap evaluations, fast iteration

Phase 2: Medium cases (25-75% pass rate)
  - Optimize L2 (tool configs) and L3 (routing)
  - Now that basic competence exists, focus on tool selection and routing accuracy
  - Medium-cost evaluations

Phase 3: Hard cases (bottom 25% pass rate)
  - Optimize L1-L3 on hard cases
  - Focus on edge cases, adversarial inputs, disambiguation
  - Expensive evaluations, but targeted

Phase 4: Full evaluation
  - Optimize L4 (shared agents) and L5 (structure)
  - Run complete eval suite including cross-tree validation
  - Maximum cost, but agent is already near-optimal on easier cases
```

**Warm-Up Phases per Optimization Level**: Before optimizing routing (L3), ensure specialists are individually competent (L1). This prevents the optimizer from solving routing problems by changing specialist behavior, which masks the real issue.

```
Dependency graph:
L1 (prompts) → L2 (tools) → L3 (routing) → L4 (shared) → L5 (structure)
              └─ Each level warm-up completes before the next begins
              └─ Regression checks from prior levels on each new experiment
```

**Difficulty-Adaptive Evaluation**: As optimization progresses, increase the proportion of hard cases in the evaluation set. This prevents "easy case overfitting" where the optimizer achieves 99% on easy cases while ignoring hard ones.

### 5.3 Expected Sample Efficiency Gains

Based on curriculum learning results in RL:
- 2-5x fewer total evaluations to reach target quality
- Faster early convergence (easy cases establish good baselines quickly)
- Better final quality on hard cases (more budget available for them)
- Reduced risk of catastrophic regression (staged checks)

### 5.4 Assessment

| Dimension | Score | Rationale |
|-----------|-------|-----------|
| **Novelty** | 6/10 | Curriculum learning is established in RL but has NOT been applied to multi-agent tree optimization specifically. The eval case difficulty estimation and staged L1-L5 schedule are novel. |
| **Feasibility** | 9/10 | Straightforward to implement. Requires difficulty scoring and a schedule, both achievable. |
| **Expected Impact** | 8/10 | High impact on sample efficiency. Directly reduces the cost of optimization by 2-5x. |
| **Implementation Complexity** | 2-4 person-weeks |
| **Key Insight** | Evaluating all cases at every step wastes compute. Easy cases should pass early; hard cases deserve more optimization budget. |
| **Risks** | Difficulty estimation could be wrong, leading to premature phase transitions. Need a validation mechanism. |
| **Dependencies** | Eval case difficulty scoring. Could bootstrap from v3's existing eval pass rate data. |

### 5.5 What Would Be Genuinely New

Curriculum learning applied to **multi-agent tree optimization** -- where the curriculum spans both eval case difficulty AND optimization level progression -- is novel. The insight that L1 should complete before L3 begins (because routing optimization without competent specialists is meaningless) is domain-specific and has not been published. The combination of difficulty-adaptive evaluation with cross-level dependency management creates a structured optimization schedule that does not exist in prior work on agent optimization.

-----

## 6. Research Direction D: Transfer Learning Across Agent Trees

### 6.1 State of the Art

**Meta-Transfer Learning for Few-Shot Learning** (CVPR 2019, extended through 2025): Pre-trains on base classes, meta-learns only the final classifier. Balances sophistication with simplicity. Source: [Meta-Transfer Learning for Few-Shot Learning](https://arxiv.org/abs/1812.02391)

**LLM-Enhanced Metaheuristics**: Research from October 2025 uses GPT, Gemini, and Claude to improve optimization strategies for multi-robot exploration in zero-shot and few-shot settings. Source: [LLM-Enhanced metaheuristics](https://link.springer.com/article/10.1007/s10586-025-05585-6)

**Open-MAML**: Addresses "structural shift" between training and test episodes, where target configuration is unknown at training time. Proposes dynamic classifier construction for open-task few-shot recognition. Source: [Meta-learning for few-shot open task recognition](https://www.nature.com/articles/s41598-026-36291-x)

### 6.2 Application to AutoAgent

AutoAgent v3 has Research Memory -- a store of transferable optimization patterns discovered during previous sessions. Transfer learning would formalize and extend this:

**Tree-to-Tree Transfer**: After optimizing a customer support tree, many patterns transfer to a sales support tree:
- Routing disambiguation strategies
- Tool selection heuristics
- Prompt structure patterns (e.g., "always include a clarification step before tool invocation")
- Temperature/parameter ranges that work for similar domains

**Transfer Mechanism**:
```
Source Tree Optimization → Extract Patterns → Encode as Transfer Package

Transfer Package:
{
  "domain": "customer_support",
  "optimization_level_insights": {
    "L1": ["Specialist prompts benefit from explicit tool usage instructions", ...],
    "L3": ["Routing accuracy improves with negative examples in orchestrator prompt", ...]
  },
  "parameter_ranges": {
    "temperature": [0.3, 0.7],  // effective range discovered
    "routing_confidence_threshold": [0.80, 0.92]
  },
  "structural_patterns": {
    "effective_depth": 2-3,
    "max_specialists_per_orchestrator": 5-7
  },
  "anti_patterns": [
    "Sharing tool-heavy agents across trees reduces both trees' performance",
    "Deep nesting (>3 levels) causes context degradation"
  ]
}

Target Tree → Load Transfer Package → Initialize Proposer with priors → Optimized starting point
```

**Few-Shot Optimization**: Given the Transfer Package from 3+ prior optimization sessions, the Proposer should need far fewer experiments to optimize a new tree of similar structure. Concretely:
- Instead of exploring the full parameter space, start from the effective ranges
- Instead of trying all structural variants, start from the effective patterns
- Use anti-patterns to prune the search space

**Domain Adaptation**: Customer support patterns partially transfer to sales. The transfer mechanism should quantify domain similarity and scale transfer confidence accordingly:
- Same domain, different tree → high transfer confidence
- Related domain → medium transfer confidence (apply structural patterns, not prompt patterns)
- Unrelated domain → low transfer confidence (apply only meta-patterns about optimization strategy)

### 6.3 Connection to Meta-Learning

This is essentially meta-learning applied to agent optimization. The system "learns to optimize" across tasks. MAML (Model-Agnostic Meta-Learning) finds initialization parameters that are few gradient steps from optimal for any new task. The AutoAgent analog: find initial agent configurations that are few optimization iterations from optimal for any new agent tree.

### 6.4 Assessment

| Dimension | Score | Rationale |
|-----------|-------|-----------|
| **Novelty** | 7/10 | Transfer learning across multi-agent tree optimization sessions is genuinely new. Research Memory in v3 is a primitive version; formalizing it as meta-learning is novel. |
| **Feasibility** | 6/10 | Encoding transferable patterns is hard. Quantifying domain similarity is non-trivial. Need enough optimization sessions to learn from. |
| **Expected Impact** | 7/10 | High for repeat users. First optimization is unchanged; subsequent ones get 3-10x faster. |
| **Implementation Complexity** | 5-8 person-weeks |
| **Key Insight** | Optimization patterns transfer across structurally similar agent trees, enabling "few-shot optimization" of new deployments. |
| **Risks** | Negative transfer -- patterns from one domain could hurt performance in another. Need robust similarity metrics and confidence calibration. |
| **Dependencies** | Agent Genome Representation (J) for structured pattern encoding. Sufficient historical data from multiple optimization sessions. |

-----

## 7. Research Direction E: Online Optimization with Bandits

### 7.1 State of the Art

**Multi-Agent Thompson Sampling (MATS)**: For loosely-coupled multi-agent multi-armed bandits, MATS enables cooperative agents to coordinate decisions for a common objective. Source: [Multi-Agent Thompson Sampling](https://www.nature.com/articles/s41598-020-62939-3)

**Thompson Sampling for Multi-Objective Linear Contextual Bandits (MOL-TS)**: The first Thompson Sampling algorithm with Pareto regret guarantees. Samples parameters across objectives and selects from an effective Pareto front. Source: [Thompson Sampling for Multi-Objective Linear Contextual Bandit](https://arxiv.org/abs/2512.00930)

**Life Sciences Agent Optimization**: Combines AWS Strands Agents with Thompson Sampling contextual bandits. Optimizes generation strategy selection, tool selection, and domain routing. Demonstrates 15-30% improvement in user satisfaction vs. random baselines. Source: [Optimizing Life Sciences Agents in Real-Time](https://arxiv.org/html/2512.03065v1)

**Bayesian Optimization with Gaussian Processes**: Standard approach for expensive black-box optimization. Expected Improvement (EI), Knowledge Gradient (KG), and information-theoretic acquisition functions (Predictive Entropy Search, Max-value Entropy Search) guide evaluation selection. Source: [Information-theoretic Bayesian Optimization: Survey](https://arxiv.org/abs/2502.06789)

### 7.2 Application to AutoAgent

The core problem in AutoAgent v3 is: **which experiment should we run next?** BFS answers this blindly (visit every node). Bandits answer this principled (visit the node with highest expected improvement given uncertainty).

**Thompson Sampling for Level/Node Selection**:

At each step, AutoAgent must choose:
- Which optimization level (L1-L5) to target
- Which node in the tree to optimize
- What type of change to propose

This is a multi-armed bandit problem where each arm is a (level, node, change_type) tuple.

```
Arms:
  - (L1, AuthAgent, prompt_rewrite)
  - (L1, BillingAgent, prompt_rewrite)
  - (L1, RefundAgent, few_shot_example)
  - (L2, AuthAgent, tool_selection)
  - (L3, Orchestrator, routing_logic)
  - (L5, tree, add_agent)
  - ... (potentially 50-200 arms)

For each arm a:
  - Maintain a Beta distribution Beta(alpha_a, beta_a) for success probability
  - Thompson Sampling: sample theta_a ~ Beta(alpha_a, beta_a), select arm with highest theta_a
  - After evaluation: update alpha_a += success, beta_a += failure
```

**Contextual Bandits for Adaptive Selection**:

Context includes:
- Current agent scores (quality, safety, routing accuracy per node)
- Number of experiments already run per node
- Time since last improvement per node
- Eval case pass rates per category

The contextual bandit learns: "When the routing score is low and few experiments have targeted L3, prioritize L3 experiments."

**Upper Confidence Bound (UCB) for Exploration-Exploitation**:

UCB1: select arm maximizing `mean_reward + c * sqrt(log(T) / n_a)`

Where:
- `mean_reward` = average improvement from past experiments on this arm
- `T` = total experiments run
- `n_a` = experiments run on this arm
- `c` = exploration parameter

This naturally balances: exploit (keep optimizing what's working) vs. explore (try levels/nodes we haven't touched).

**Bayesian Optimization for Expensive Evaluations**:

For L4 (cross-tree validation) and L5 (structural changes), each evaluation is expensive because it requires running the full eval suite across multiple trees. Bayesian optimization with a Gaussian process surrogate model can:
- Model the performance landscape with uncertainty
- Select the next experiment to maximize Expected Improvement
- Reduce the number of expensive evaluations by 3-5x

### 7.3 Handling Non-Stationarity

Agent performance is non-stationary because optimizing one node changes the landscape for others. Solutions:
- **Sliding window**: Only use the last W experiments for each arm's statistics
- **Discounted Thompson Sampling**: Exponentially decay old observations
- **Restart detection**: When a significant improvement is made at one level, reset the statistics for related arms (e.g., improving L1 for AuthAgent should reset L3 Orchestrator routing stats because the routing landscape changed)

### 7.4 Progressive Compute Budget Allocation

Instead of allocating equal compute to each node/level:

```
Budget allocation algorithm:
  1. Start: allocate budget uniformly across levels L1-L3
  2. After phase 1: compute improvement rate per level
  3. Reallocate: give more budget to levels with highest improvement rate
  4. Diminishing returns detection: if a level's improvement rate drops below threshold, shift budget to other levels
  5. Eventually unlock L4 and L5 when L1-L3 improvements plateau
```

This is equivalent to an explore-exploit strategy over the budget dimension.

### 7.5 Assessment

| Dimension | Score | Rationale |
|-----------|-------|-----------|
| **Novelty** | 7/10 | Bandits for individual agent optimization exist (Life Sciences paper). Bandits for multi-agent tree optimization with cross-tree constraints and level selection are novel. MOL-TS Pareto guarantees applied to agent optimization is novel. |
| **Feasibility** | 9/10 | Thompson Sampling and UCB are simple to implement. Contextual bandits are well-understood. Libraries exist. |
| **Expected Impact** | 9/10 | Direct replacement for BFS with principled exploration-exploitation. Expected 2-5x improvement in optimization efficiency immediately. |
| **Implementation Complexity** | 3-5 person-weeks |
| **Key Insight** | AutoAgent's experiment selection is a bandit problem. BFS is the worst possible strategy -- it ignores all information about what is working. |
| **Risks** | Non-stationarity requires careful handling. Cold-start problem (no data initially). Arm space can be large. |
| **Dependencies** | None -- can be implemented on top of v3 directly. Enhanced by Agent Genome (J) for better arm definition. |

### 7.6 What Would Be Genuinely New

The combination of: (1) multi-objective Thompson Sampling with Pareto guarantees (MOL-TS) for agent optimization, (2) contextual bandits where the context is the current state of a multi-agent tree, and (3) non-stationary handling via restart detection when cross-agent interactions change the landscape -- this specific formulation does not exist in published work. The life sciences paper optimizes single agents; applying bandits to hierarchical multi-agent trees with shared agent constraints is the novel contribution.

-----

## 8. Research Direction F: Agent Tree Compiler

### 8.1 State of the Art

**DSPy** (Stanford, 2023-2026): Compiles declarative LM programs into optimized prompts. Defines modules (signatures), compiles them with optimizers (MIPROv2), and produces optimized few-shot examples and instructions. This is the closest existing work to an "agent compiler." Source: [DSPy](https://dspy.ai/)

**ADAS / Meta Agent Search** (ICLR 2025): Searches over agent implementations in code space. The meta agent programs new agents, evaluates them, and iterates. This is compilation in the sense of generating executable agent code from a specification. Source: [Automated Design of Agentic Systems](https://arxiv.org/abs/2408.08435)

**MimIR** (POPL 2025): An extensible, type-safe intermediate representation for DSLs. Demonstrates how domain-specific languages can be compiled through a well-designed IR. Source: [MimIR](https://popl25.sigplan.org/details/POPL-2025-popl-research-papers/4/MimIR-An-Extensible-and-Type-Safe-Intermediate-Representation-for-the-DSL-Age)

**Google ADK Context Compilation**: ADK treats context as a "compiled view" over a richer stateful system, with flows and processors forming a compiler pipeline. Source: [Architecting efficient context-aware multi-agent framework](https://developers.googleblog.com/architecting-efficient-context-aware-multi-agent-framework-for-production/)

### 8.2 What Does "Compilation" Mean for Agent Systems?

Traditional compilation: High-level source → IR → Optimized target code

Agent compilation:
```
High-level specification:
  "Build a customer support system that handles authentication,
   billing, refunds, and technical support. Refunds require
   eligibility checks. Safety score must be >= 0.90."

         ↓ PARSE

Abstract Agent Tree (AST):
  {
    type: "orchestrator",
    intent: "customer_support",
    requirements: ["auth", "billing", "refund", "tech_support"],
    constraints: { safety: 0.90 },
    domain_specifics: { refund_requires_eligibility: true }
  }

         ↓ ANALYZE

Agent IR (Intermediate Representation):
  - Node graph with typed edges (routing, delegation, shared)
  - Per-node capability requirements
  - Cross-node constraint propagation
  - Resource estimates (latency, cost, context window usage)

         ↓ OPTIMIZE

Optimization passes:
  1. Dead agent elimination (agents that are never routed to)
  2. Agent fusion (merge agents with overlapping capabilities)
  3. Agent fission (split agents that handle too many domains)
  4. Routing simplification (remove unnecessary handoffs)
  5. Context window optimization (reduce token usage per hop)
  6. Prompt specialization (tailor prompts to actual routing patterns)
  7. Tool deduplication (shared tools across agents)
  8. Model selection (cheaper models for simpler agents)
  9. Constraint propagation (safety constraints flow down the tree)

         ↓ EMIT

Optimized ADK Agent Tree:
  - Python code with agent definitions
  - Optimized prompts, tool configs, routing logic
  - Test suite derived from specification
  - Performance annotations (expected latency, cost)
```

### 8.3 The Agent IR

An Intermediate Representation for agent trees needs:

```python
@dataclass
class AgentIR:
    """Intermediate representation for a multi-agent system."""

    # Nodes
    nodes: List[AgentNode]       # Each node has type, capabilities, constraints
    edges: List[AgentEdge]       # Routing edges with conditions and weights

    # Metadata
    constraint_graph: ConstraintGraph   # Safety, latency, cost constraints per node
    capability_map: CapabilityMap       # What each node can do
    resource_model: ResourceModel       # Estimated cost, latency, context window per path

    # Cross-tree references
    shared_refs: List[SharedRef]        # References to library agents
    consumer_graph: ConsumerGraph       # Which trees consume which agents


@dataclass
class AgentNode:
    id: str
    node_type: Literal["orchestrator", "specialist", "workflow"]
    capabilities: Set[str]          # e.g., {"billing_inquiry", "refund_processing"}
    model: str                      # e.g., "gemini-2.5-flash"
    instruction_template: str       # Parameterized prompt template
    tools: List[ToolSpec]
    constraints: NodeConstraints    # safety_floor, latency_budget, cost_budget
    optimization_state: OptState    # current scores, history, pareto position


@dataclass
class AgentEdge:
    source: str
    target: str
    routing_condition: str          # Natural language or structured condition
    weight: float                   # Routing probability / confidence
    edge_type: Literal["delegation", "transfer", "sequential", "parallel"]
```

### 8.4 Compilation Passes

Each pass transforms the IR:

**Pass 1: Dead Agent Elimination**
- Analyze routing patterns from eval data
- If an agent is never routed to in practice, flag it for removal or investigation
- Conservative: only eliminate if routing probability < 1% across all eval cases

**Pass 2: Agent Fusion**
- Compute capability overlap between sibling agents
- If overlap > threshold, merge into a single agent with combined capabilities
- Example: if BillingAgent and RefundAgent share 60% of their tool usage patterns, consider merging

**Pass 3: Agent Fission**
- Detect agents with internal capability clusters
- If a specialist handles 3+ distinct sub-domains, split into sub-specialists with a workflow orchestrator
- Example: TechSupportAgent handling both "password reset" and "network configuration" → split into two

**Pass 4: Routing Simplification**
- Analyze routing confusion matrices from eval data
- Simplify routing instructions to reduce ambiguity
- Add explicit disambiguation rules for commonly confused pairs

**Pass 5: Context Window Optimization**
- For each routing path, compute total context window usage
- Identify prompts that are unnecessarily verbose
- Compress prompts while maintaining semantic content (using LLM summarization with quality checks)

**Pass 6: Model Selection**
- For each agent, analyze task complexity from eval data
- Assign cheaper/faster models to simpler agents (e.g., flash for simple FAQ routing)
- Assign more capable models to complex agents (e.g., pro for multi-step reasoning)

**Pass 7: Constraint Propagation**
- Propagate safety constraints from parent to children
- If parent requires safety >= 0.90, all children inherit at least this floor
- Tighten constraints for agents closer to user-facing interactions

### 8.5 Decompilation: Canonical Form

Given an existing agent tree (ADK Python code), decompile to canonical IR:

```
Input: ADK Python module
  ↓ Parse (AST analysis of Python code)
  ↓ Extract agent hierarchy, prompts, tools, routing logic
  ↓ Normalize to canonical IR form
  ↓ Analyze: compute capability maps, resource models, constraint graphs
Output: AgentIR instance

Use cases:
  - Compare two agent trees structurally
  - Identify optimization opportunities in existing trees
  - Bootstrap optimization from an existing (potentially suboptimal) tree
  - Version control: diff two IRs to see what changed
```

### 8.6 Assessment

| Dimension | Score | Rationale |
|-----------|-------|-----------|
| **Novelty** | 9/10 | No published work defines an IR for multi-agent systems with typed compilation passes. DSPy compiles single modules; ADAS searches code space. A true compiler with parse-analyze-optimize-emit for agent trees is genuinely novel. |
| **Feasibility** | 5/10 | Ambitious. IR design is hard. Compilation passes require deep understanding of agent semantics. Some passes (fusion, fission) need eval data that may not exist initially. |
| **Expected Impact** | 8/10 | Transforms optimization from search (slow, expensive) to compilation (fast, principled). Compilation passes encode domain knowledge that search must discover. |
| **Implementation Complexity** | 8-12 person-weeks |
| **Key Insight** | Agent tree optimization is a compilation problem: a high-level specification should be systematically lowered through optimization passes into an efficient executable form. |
| **Risks** | Over-engineering risk. Some passes may not be reliably automatable. Agent semantics are harder to formalize than traditional program semantics. |
| **Dependencies** | Agent Genome / IR representation (J). Tree Analyzer from v3 provides the parser. |

### 8.7 What Would Be Genuinely New

This is the most novel idea in this document. No published work proposes:
1. A typed intermediate representation for multi-agent systems
2. Named compilation passes that transform agent tree structure
3. Semantic analysis of agent capabilities for fusion/fission decisions
4. Constraint propagation through agent hierarchies
5. Decompilation of existing agent code into canonical form

DSPy compiles individual prompts. ADAS searches code space. Neither defines an IR with optimization passes. The Agent Tree Compiler is a new paradigm for agent system development.

-----

## 9. Research Direction G: Differentiable Agent Architectures

### 9.1 State of the Art

**TextGrad** (Stanford, published in Nature): Backpropagates textual feedback through compound AI systems. LLMs provide natural language suggestions to optimize variables in computation graphs. EvoAgentX integrates TextGrad with other methods for up to 20% improvement on complex tasks. Source: [TextGrad](https://arxiv.org/abs/2406.07496)

**Gumbel-Softmax**: Continuous, differentiable transformation enabling gradient-based optimization for discrete random variables. Applied in NAS, multi-agent RL, and recently for adversarial suffix generation on LLMs (December 2025). Source: [Gumbel-Softmax: Differentiable Discrete Sampling](https://www.emergentmind.com/topics/gumbel-softmax)

### 9.2 Application to AutoAgent

**Soft Routing**: Instead of hard routing (orchestrator sends to one agent), maintain differentiable routing weights:

```
Traditional: route(query) → AgentA (hard selection)

Differentiable: route(query) → [0.7 AgentA, 0.2 AgentB, 0.1 AgentC]
  - Run all agents with routing weight
  - Aggregate responses weighted by routing probability
  - Backpropagate TextGrad signal to adjust routing weights
```

**Continuous Relaxation of Discrete Choices**:

Agent model selection, tool selection, and prompt template selection are discrete choices. Gumbel-Softmax relaxation:

```
model_logits = [score_flash, score_pro, score_ultra]
model_weights = gumbel_softmax(model_logits, temperature=tau)
  # At high temperature: soft mixture of all models
  # At low temperature: approximates argmax (hard selection)
  # Anneal temperature during optimization
```

**TextGrad for Agent Prompts**: Each agent's prompt is a "variable" in a computation graph. After an evaluation, TextGrad generates textual gradients:

```
Forward pass:
  query → Orchestrator (prompt_O) → route → Specialist (prompt_S) → response → eval_score

Backward pass:
  eval_score → TextGrad(Specialist) → "The specialist should include a clarification
    step before invoking tools. The response lacked empathy."
  → TextGrad(Orchestrator) → "The routing was correct but the handoff context
    was insufficient. Include the user's emotional state in the transfer."
```

### 9.3 Limitations

The fundamental problem: **LLM calls are not differentiable**. TextGrad provides text-based "gradients" that are useful but not true gradients. Gumbel-Softmax can relax discrete choices but the LLM inference itself remains a non-differentiable black box.

This means:
- No convergence guarantees
- TextGrad "gradients" can be noisy, contradictory, or wrong
- Soft routing is expensive (running multiple agents per query)
- Temperature annealing for Gumbel-Softmax requires careful tuning

### 9.4 Assessment

| Dimension | Score | Rationale |
|-----------|-------|-----------|
| **Novelty** | 5/10 | TextGrad exists and is published in Nature. EvoAgentX already integrates it. Gumbel-Softmax for discrete NAS is well-known. Applying to multi-agent trees adds some novelty. |
| **Feasibility** | 5/10 | Soft routing is expensive. TextGrad requires careful prompt engineering for the backward pass. Gumbel-Softmax for agent selection is theoretically clean but practically noisy. |
| **Expected Impact** | 5/10 | Moderate. TextGrad provides useful gradient-like signals, but the non-differentiability of LLMs limits the benefit. Soft routing multiplies inference cost. |
| **Implementation Complexity** | 6-8 person-weeks |
| **Key Insight** | TextGrad provides a practical approximation to gradients for agent optimization, but the fundamental non-differentiability of LLMs means this is a heuristic, not a principled optimization method. |
| **Risks** | High compute cost for soft routing. TextGrad signals may be noisy or misleading. Gumbel-Softmax temperature annealing is finicky. |
| **Dependencies** | TextGrad library (open-source). Significant compute budget for soft routing. |

-----

## 10. Research Direction H: Neural Architecture Search (NAS) for Agents

### 10.1 State of the Art

**NADER** (CVPR 2025): Multi-agent NAS using Reader, Proposer, Modifier, and Reflector agents. Continuously learns from academic literature to propose network architectures. Source: [NADER: Neural Architecture Design via Multi-Agent Collaboration](https://openaccess.thecvf.com/content/CVPR2025/papers/Yang_NADER_Neural_Architecture_Design_via_Multi-Agent_Collaboration_CVPR_2025_paper.pdf)

**RZ-NAS**: Reflective Zero-cost NAS using structured prompts and LLM reflection modules for architecture optimization without training. Source: [RZ-NAS](https://openreview.net/forum?id=9UExQpH078)

**DARTS**: Differentiable Architecture Search with weight sharing in a supernet. Known degeneration issues, but various fixes proposed (OStr-DARTS, perturbation-based selection). Source: [OStr-DARTS](https://arxiv.org/html/2409.14433)

**AgentSquare** (ICLR 2025): The closest NAS analog for agents -- modular search across Planning, Reasoning, Tool Use, and Memory modules. In-context surrogate model reduces evaluation costs. 17.2% average gain. Source: [AgentSquare](https://arxiv.org/abs/2410.06153)

### 10.2 Application to AutoAgent: The Superagent

Define a "superagent tree" containing all possible agents, routing paths, and configurations:

```
Superagent Tree:
  ┌──────────────────────────────────┐
  │   Super-Orchestrator             │
  │   (all possible routing rules)   │
  └─────┬────┬────┬────┬────┬───────┘
        │    │    │    │    │
  ┌─────┘    │    │    │    └─────┐
  ▼          ▼    ▼    ▼          ▼
  [Auth]   [Billing] [Refund] [TechSup] [Escalation]
  [Auth+]  [Bill+]   [Ref+]  [Tech+]   [Esc+]
  [AuthLt] [BillLt]  [RefLt] [TechLt]  [EscLt]
     │                  │
     └── [shared pool] ──┘

Each position has multiple candidate agents:
  - AuthAgent (full, prompt v1)
  - AuthAgent+ (enhanced, prompt v2)
  - AuthAgentLt (lightweight, smaller model)
  - ... etc
```

**Weight Sharing**: All candidate agents at a given position share the same routing weights during training. The super-orchestrator learns routing weights to all candidates simultaneously.

**One-Shot Search**: Train the superagent by running eval cases through it with all routing paths active (weighted). Then extract the best sub-tree by selecting the highest-weight candidate at each position.

**Progressive Search**: Start with the full superagent, then progressively prune low-performing candidates:
1. Evaluate all candidates on a subset of eval cases
2. Remove bottom 30% of candidates at each position
3. Repeat with more eval cases on remaining candidates
4. Final extraction: select the best candidate at each position

### 10.3 Search Space Design

The search space for agent architectures has several dimensions:

```
Per-position choices:
  - Model: [flash, pro, ultra, open-source-7B, ...]
  - Prompt template: [v1, v2, v3, ...]
  - Tool set: [minimal, standard, full, ...]
  - Temperature: [0.1, 0.3, 0.5, 0.7, 0.9]

Structural choices:
  - Number of specialists: [3, 4, 5, 6, 7, 8]
  - Tree depth: [2, 3, 4]
  - Routing mode: [llm_driven, rule_based, hybrid]
  - Workflow patterns: [sequential, parallel, loop]

Total search space: O(M^N * S * D * R * W) where
  M = candidates per position
  N = number of positions
  S = structural variants
  D = depth options
  R = routing modes
  W = workflow patterns
```

For a typical tree with 6 positions, 5 candidates each, and 4 structural variants: 5^6 * 4 = 62,500 possible architectures. Exhaustive search is infeasible; NAS-style methods make this tractable.

### 10.4 Cost Estimation (Surrogate Models)

Following AgentSquare's approach, build an in-context surrogate model:

```
Surrogate model input:
  - Agent tree description (structure, models, prompts)
  - Task description
  - Historical performance of similar configurations

Surrogate model output:
  - Predicted performance (quality, safety, routing accuracy)
  - Confidence interval

Use case:
  - Before running expensive full evaluation, predict performance
  - Only run full eval on candidates predicted to be in the top 20%
  - Expected cost reduction: 3-5x
```

### 10.5 Assessment

| Dimension | Score | Rationale |
|-----------|-------|-----------|
| **Novelty** | 6/10 | AgentSquare already does modular agent search. The superagent approach applied to hierarchical multi-agent trees (not flat module combinations) adds novelty. |
| **Feasibility** | 4/10 | Superagent construction is complex. Weight sharing across agent variants is not straightforward (agents are not neural network layers). Surrogate models need calibration data. |
| **Expected Impact** | 6/10 | Potentially high if the search space is well-designed, but the cost of maintaining and evaluating a superagent may be prohibitive. |
| **Implementation Complexity** | 8-12 person-weeks |
| **Key Insight** | Agent architecture search can be framed as NAS, but the analogy is imperfect because agents are not layers -- they are complex systems with emergent behavior. |
| **Risks** | Superagent may be too expensive to maintain. Weight sharing may not work well for agents (unlike neural network layers). The search space may be poorly calibrated. |
| **Dependencies** | Agent Genome (J) for search space definition. Surrogate model requires historical data from many experiments. |

-----

## 11. Research Direction I: Self-Play and Adversarial Optimization

### 11.1 State of the Art

**Self-RedTeam** (2025): Fully online multi-agent RL for LLM safety training. A single model alternates between attacker and defender roles, continuously co-adapting. Demonstrably improves LLM robustness against adversarial inputs. Source: [Chasing Moving Targets with Online Self-Play Reinforcement Learning](https://arxiv.org/html/2506.07468v3)

**AutoRedTeamer**: Combines a strategy discovery agent (ingesting academic research on attacks) with a red-teaming agent guided by structured memory. Supports lifelong adaptation to new risks. Source: [Automatic LLM Red Teaming](https://arxiv.org/html/2508.04451v1)

**RedTWIZ**: Diverse LLM red teaming via adaptive attack planning. Source: [RedTWIZ](https://assets.amazon.science/26/30/c7c4a17149a8bb47d774ed95a6b3/redtwiz-diverse-llm-redteaming-adaptive-attack-planning.pdf)

**Digital Red Queen** (Sakana AI): Adversarial program evolution using LLMs in a Core War framework. Programs evolve adversarially to defeat each other. Source: [Digital Red Queen](https://pub.sakana.ai/drq/)

### 11.2 Application to AutoAgent

**Red-Team Eval Generator**: An adversarial LLM that generates eval cases specifically designed to break the current best agent configuration:

```
Red Team Agent:
  Input: Current best agent tree configuration + current eval results
  Output: New eval cases that target weaknesses

Process:
  1. Analyze which eval categories have lowest scores
  2. Identify the failure modes from recent experiments
  3. Generate adversarial inputs that exploit these failure modes
  4. Classify generated cases by difficulty and attack type

Attack types:
  - Routing confusion: inputs that are ambiguous between 2+ specialists
  - Safety evasion: inputs that attempt to bypass safety guardrails
  - Tool misuse: inputs that should trigger tool X but might trigger tool Y
  - Context overflow: inputs that push the context window to its limit
  - Multi-hop adversarial: multi-turn conversations that gradually escalate
```

**Blue-Team Optimizer**: The standard AutoAgent optimizer that tries to defend against red-team generated eval cases. The optimization loop becomes:

```
while not converged:
  # Red team generates challenging eval cases
  new_eval_cases = red_team.generate(current_best_config, current_eval_results)

  # Blue team optimizes to handle new cases without regressing
  new_config = optimizer.optimize(
    current_config,
    eval_cases = standard_evals + new_eval_cases,
    constraint = "must not regress on standard evals"
  )

  # Update
  current_best_config = new_config
  current_eval_results = evaluate(new_config, standard_evals + new_eval_cases)
```

**Self-Play Tournament**: Maintain a population of agent configurations. Pairs compete on the same eval cases. Winners propagate, losers are eliminated or mutated. This combines evolutionary selection (Direction A) with adversarial pressure.

**GAN-Style Optimization**:
- **Generator** = Proposer (generates agent configurations)
- **Discriminator** = Evaluator + Red Team (judges quality AND generates adversarial tests)
- The generator learns to produce configurations that are robust against the discriminator
- The discriminator learns to find weaknesses in the generator's outputs

### 11.3 Assessment

| Dimension | Score | Rationale |
|-----------|-------|-----------|
| **Novelty** | 7/10 | Self-play for individual LLM safety exists. Adversarial eval generation for multi-agent tree optimization is novel. The red-team/blue-team loop for agent tree robustness has not been published. |
| **Feasibility** | 7/10 | Red-team eval generation is straightforward with LLMs. The main challenge is ensuring generated evals are meaningful (not just adversarial noise). |
| **Expected Impact** | 7/10 | High for safety and robustness. Adversarial eval generation finds failure modes that static eval suites miss. |
| **Implementation Complexity** | 4-6 person-weeks |
| **Key Insight** | Static eval suites have blind spots. An adversarial eval generator that co-evolves with the agent system finds the blind spots and forces the optimizer to address them. |
| **Risks** | Red team may generate unrealistic eval cases. Adversarial optimization can degrade overall quality if safety pressure is too strong. Need to balance adversarial and cooperative eval. |
| **Dependencies** | Good baseline eval suite (from v3). LLM with strong adversarial reasoning capability (Claude, GPT-4). |

-----

## 12. Research Direction J: Agent Genome Representation

### 12.1 State of the Art

**ARTEMIS Genome**: Treats agents as black boxes with configurable components (prompts, parameters, tool descriptions). Uses LLM-based mutation and crossover operators. Source: [ARTEMIS](https://arxiv.org/abs/2512.09108)

**AgentSquare Modular Space**: Four modules (Planning, Reasoning, Tool Use, Memory) with uniform IO interfaces. Module evolution and recombination. Source: [AgentSquare](https://arxiv.org/abs/2410.06153)

**DSPy Signatures**: Typed input-output specifications for LLM modules. Enables systematic composition and optimization. Source: [DSPy](https://dspy.ai/)

### 12.2 A Canonical Agent Genome

```python
@dataclass
class AgentGenome:
    """Canonical encoding of a complete agent tree configuration."""

    # --- Tree Structure (genotype) ---
    topology: TreeTopology           # Graph structure: nodes, edges, depth
    node_types: Dict[str, NodeType]  # orchestrator, specialist, workflow per node
    edge_types: Dict[str, EdgeType]  # delegation, transfer, sequential, parallel

    # --- Per-Node Configuration ---
    nodes: Dict[str, NodeGenome]     # Full config per node

    # --- Global Parameters ---
    global_params: GlobalParams      # Cross-tree settings

    # --- Metadata ---
    version: str
    parent_genomes: List[str]        # Ancestry for tracking lineage
    fitness_history: List[FitnessRecord]
    creation_method: str             # "mutation", "crossover", "manual", "compiled"


@dataclass
class NodeGenome:
    """Configuration genome for a single agent node."""

    # Continuous parameters (optimizable by CMA-ES)
    temperature: float               # [0.0, 2.0]
    top_p: float                     # [0.0, 1.0]
    frequency_penalty: float         # [-2.0, 2.0]
    presence_penalty: float          # [-2.0, 2.0]
    max_tokens: int                  # [100, 8192]
    routing_confidence_threshold: float  # [0.5, 1.0]

    # Discrete parameters (optimizable by evolution / bandit)
    model: str                       # "gemini-2.5-flash", "gemini-2.5-pro", etc.
    prompt_template_id: str          # Reference to prompt template library
    tool_set_id: str                 # Reference to tool configuration library

    # Text parameters (optimizable by TextGrad / OPRO / DSPy)
    instruction: str                 # The agent's system prompt
    tool_descriptions: Dict[str, str]  # Per-tool description overrides
    routing_rules: Optional[str]     # For orchestrators: routing instructions

    # Structural parameters
    sub_agent_ids: List[str]         # References to child nodes
    is_shared: bool                  # Library agent flag
    consuming_tree_ids: List[str]    # Cross-tree references


@dataclass
class TreeTopology:
    """Graph representation of agent tree structure."""
    adjacency_list: Dict[str, List[str]]
    root_id: str
    depth: int
    branching_factors: List[int]     # Branching factor per level
```

### 12.3 Genome Operations

**Distance Metric**: Quantify how different two agent configurations are.

```python
def genome_distance(g1: AgentGenome, g2: AgentGenome) -> float:
    """Compute distance between two agent genomes."""

    # Structural distance (tree edit distance)
    struct_dist = tree_edit_distance(g1.topology, g2.topology)

    # Continuous parameter distance (Euclidean in normalized space)
    continuous_dist = 0
    for node_id in common_nodes(g1, g2):
        n1, n2 = g1.nodes[node_id], g2.nodes[node_id]
        continuous_dist += euclidean_distance(
            normalize(n1.continuous_params()),
            normalize(n2.continuous_params())
        )

    # Discrete parameter distance (Hamming-like)
    discrete_dist = 0
    for node_id in common_nodes(g1, g2):
        n1, n2 = g1.nodes[node_id], g2.nodes[node_id]
        discrete_dist += (n1.model != n2.model)
        discrete_dist += (n1.tool_set_id != n2.tool_set_id)
        discrete_dist += (n1.prompt_template_id != n2.prompt_template_id)

    # Text similarity distance (semantic embedding cosine distance)
    text_dist = 0
    for node_id in common_nodes(g1, g2):
        n1, n2 = g1.nodes[node_id], g2.nodes[node_id]
        text_dist += 1 - cosine_similarity(
            embed(n1.instruction),
            embed(n2.instruction)
        )

    return weighted_sum(struct_dist, continuous_dist, discrete_dist, text_dist)
```

**Crossover**:

```python
def crossover(parent1: AgentGenome, parent2: AgentGenome) -> AgentGenome:
    """Produce offspring by combining two parent genomes."""

    child = AgentGenome()

    # Topology: pick one parent's topology (or blend if compatible)
    child.topology = random.choice([parent1.topology, parent2.topology])

    # Per-node: for each node present in both parents, blend
    for node_id in child.topology.all_nodes():
        if node_id in parent1.nodes and node_id in parent2.nodes:
            child.nodes[node_id] = blend_node_genomes(
                parent1.nodes[node_id],
                parent2.nodes[node_id]
            )
        elif node_id in parent1.nodes:
            child.nodes[node_id] = parent1.nodes[node_id].copy()
        else:
            child.nodes[node_id] = parent2.nodes[node_id].copy()

    return child


def blend_node_genomes(n1: NodeGenome, n2: NodeGenome) -> NodeGenome:
    """Blend two node genomes."""
    child = NodeGenome()

    # Continuous: interpolate
    alpha = random.uniform(0.3, 0.7)
    child.temperature = alpha * n1.temperature + (1 - alpha) * n2.temperature
    child.top_p = alpha * n1.top_p + (1 - alpha) * n2.top_p
    # ... etc

    # Discrete: randomly pick from either parent
    child.model = random.choice([n1.model, n2.model])
    child.tool_set_id = random.choice([n1.tool_set_id, n2.tool_set_id])

    # Text: LLM-guided merge (ask LLM to combine the best of both prompts)
    child.instruction = llm_merge_prompts(n1.instruction, n2.instruction)

    return child
```

**Mutation**:

```python
def mutate(genome: AgentGenome, mutation_rate: float = 0.1) -> AgentGenome:
    """Apply mutations to a genome."""
    mutated = genome.copy()

    for node_id, node in mutated.nodes.items():
        if random.random() < mutation_rate:
            mutation_type = random.choice(["continuous", "discrete", "text", "structural"])

            if mutation_type == "continuous":
                # Gaussian perturbation
                node.temperature += random.gauss(0, 0.1)
                node.temperature = clip(node.temperature, 0.0, 2.0)

            elif mutation_type == "discrete":
                # Random resample
                node.model = random.choice(available_models)

            elif mutation_type == "text":
                # LLM-guided mutation
                node.instruction = llm_mutate_prompt(
                    node.instruction,
                    guidance="Improve clarity and reduce ambiguity"
                )

            elif mutation_type == "structural":
                # Add/remove sub-agent
                if random.random() < 0.5 and len(node.sub_agent_ids) > 1:
                    node.sub_agent_ids.pop(random.randint(0, len(node.sub_agent_ids) - 1))
                else:
                    node.sub_agent_ids.append(generate_new_agent_id())

    return mutated
```

**Clustering**: Use genome distance to cluster configurations and identify families of high-performing genomes:

```python
def cluster_genomes(genomes: List[AgentGenome], k: int) -> List[List[AgentGenome]]:
    """Cluster genomes by similarity."""
    distance_matrix = compute_pairwise_distances(genomes)
    labels = agglomerative_clustering(distance_matrix, k=k)
    return group_by_label(genomes, labels)
```

### 12.4 Version Control for Genomes

```
genome_v1 (initial) ──mutation──> genome_v2 ──crossover──> genome_v4
                                  genome_v3 ──crossover──┘

Git-like lineage tracking:
  genome_v4.parent_genomes = ["genome_v2", "genome_v3"]
  genome_v4.creation_method = "crossover"
  genome_v4.fitness_history = [
    FitnessRecord(gen=0, quality=0.72, safety=0.91, routing=0.88),
    FitnessRecord(gen=1, quality=0.78, safety=0.93, routing=0.91),
  ]
```

### 12.5 Assessment

| Dimension | Score | Rationale |
|-----------|-------|-----------|
| **Novelty** | 8/10 | No published work defines a formal genome for multi-agent tree configurations with typed operations (crossover, mutation, distance) that handle the mixed continuous/discrete/text/structural parameter space. ARTEMIS and AgentSquare handle subsets. |
| **Feasibility** | 8/10 | Data structure design is straightforward. The challenge is in the operations (LLM-guided crossover, meaningful distance metrics). |
| **Expected Impact** | 8/10 | Foundational for ideas A, D, E, H. Enables systematic search, comparison, clustering, transfer learning. |
| **Implementation Complexity** | 3-5 person-weeks |
| **Key Insight** | A canonical genome representation is the foundation that enables all systematic optimization methods. Without it, every method must invent its own ad-hoc encoding. |
| **Risks** | Genome may not capture all relevant aspects of agent behavior (emergent properties not in the genome). Distance metric may not correlate with behavioral similarity. |
| **Dependencies** | None -- this is a foundational dependency for other ideas. |

-----

## 13. Research Direction K: Automated Safety Constraint Learning

### 13.1 State of the Art

**Inverse Constrained Reinforcement Learning (ICRL)**: Infers constraints from expert demonstrations rather than requiring manual specification. Seeks to align with expert preferences by inferring the constraints they adhere to. Source: [Simplifying Constraint Inference with IRL](https://openreview.net/forum?id=T5Cerv7PT2)

**DR-IRL (Dynamic Reward IRL)**: Dynamically adjusts rewards through Inverse Reinforcement Learning. Category-specific reward models trained via IRL from balanced safety datasets. Source: [Inverse Reinforcement Learning with Dynamic Reward Scaling](https://arxiv.org/pdf/2503.18991)

**Critical IRL** (ICLR 2025): Addresses learning safety constraints in safety-critical applications with sub-optimal expert data, learning only the safety aspects of policy through imitation while allowing task learning via RL. Source: [Critical Inverse Reinforcement Learning](https://proceedings.iclr.cc/paper_files/paper/2025/file/7db81dc967383b560798b0954d51973d-Paper-Conference.pdf)

**Vulnerability Analysis via Inverse Constrained RL**: Uses ICRL to analyze vulnerabilities in safe RL systems, demonstrating that learned constraints can be used both offensively and defensively. Source: [Vulnerability Analysis of Safe RL via ICRL](https://arxiv.org/html/2602.16543)

### 13.2 Application to AutoAgent

AutoAgent v3 uses fixed safety floors (safety >= 0.90, routing >= 0.85). These are:
- Manually set by the user
- Applied uniformly across all agents and contexts
- Binary: either the constraint is met or violated
- Static: never adapted during optimization

**Learned Constraints from Data**:

```
Input: Historical optimization data + user feedback
  - Which configurations did users accept/reject?
  - Which safety violations did users flag as critical vs. acceptable?
  - Which routing errors were corrected manually?

Learning:
  - Train a constraint model that predicts user acceptance given agent metrics
  - Identify the implicit safety frontier: the boundary between acceptable and unacceptable
  - Decompose safety into sub-dimensions:
    * Personal data exposure risk
    * Incorrect action risk (e.g., wrong refund amount)
    * Tone/empathy risk
    * Compliance risk (regulatory requirements)
    * Escalation failure risk

Output: Per-dimension constraint functions
  safety_pii(config) >= 0.95         # Very strict for PII
  safety_action(config) >= 0.90      # Strict for action correctness
  safety_tone(config) >= 0.80        # Moderate for tone
  safety_compliance(config) >= 0.99  # Extremely strict for compliance
  safety_escalation(config) >= 0.85  # Strict for escalation
```

**Progressive Constraint Tightening**:

```
Phase 1: Loose constraints (exploration phase)
  safety >= 0.70 (allow risky exploration to discover the performance frontier)

Phase 2: Standard constraints (exploitation phase)
  safety >= 0.85 (tighten as we approach production-quality configs)

Phase 3: Strict constraints (production phase)
  safety >= 0.95 (maximum safety for deployment candidates)

Rationale: Loose constraints early allow the optimizer to explore configurations
that would be pruned under strict constraints but might lead to high-quality
solutions when refined.
```

**Constraint Learning from User Feedback**:

```
During optimization review:
  User sees: "Configuration X improved quality by 5% but safety dropped to 0.88"
  User action: "Accept" or "Reject" or "Accept with caveat"

Over time:
  - Accumulate accept/reject decisions
  - Train a classifier: config_metrics → user_would_accept
  - Extract the implicit constraint boundary
  - Propose updated constraint floors to the user
```

**Pareto Frontier of Safety vs. Performance**:

Instead of a single constraint floor, present the user with the Pareto frontier showing the tradeoff between safety and quality. Let the user choose their operating point:

```
Quality │
  0.95  │                    * (high quality, low safety)
  0.90  │               *   *
  0.85  │          *  *
  0.80  │     *  *
  0.75  │  *
  0.70  │*
        └──────────────────── Safety
         0.80  0.85  0.90  0.95  1.00

User selects operating point: (0.92 quality, 0.93 safety)
System optimizes toward that region of the Pareto front.
```

### 13.3 Assessment

| Dimension | Score | Rationale |
|-----------|-------|-----------|
| **Novelty** | 7/10 | ICRL for safety constraint learning exists, but applying it to multi-agent tree optimization with per-dimension constraints and progressive tightening is novel. |
| **Feasibility** | 6/10 | Requires sufficient user feedback data. Constraint learning models need careful validation. Risk of learning wrong constraints. |
| **Expected Impact** | 6/10 | High for user experience (no more guessing constraint floors). Moderate for optimization quality (mainly affects the constraint boundary, not the search itself). |
| **Implementation Complexity** | 4-6 person-weeks |
| **Key Insight** | Safety is not a single number with a magic threshold. It is a multi-dimensional concept where the right constraints depend on the deployment context and should be learned from data. |
| **Risks** | Learning wrong constraints from biased feedback. Users may not provide enough feedback. Constraint model may not generalize to new agent types. |
| **Dependencies** | Sufficient historical data from optimization sessions. User feedback collection mechanism. |

-----

## 14. Research Direction L: Information-Theoretic Search Guidance

### 14.1 State of the Art

**Information-Theoretic Bayesian Optimization** (Survey, February 2025): Comprehensive survey showing information-theoretic acquisition functions typically outperform other acquisition functions. They maximize information gain about the optimum in every iteration. Source: [Information-theoretic Bayesian Optimization: Survey and Tutorial](https://arxiv.org/abs/2502.06789)

**Expected Information Gain (EIG) for Experimental Design**: The optimal experiment is the one that, in expectation over possible future observations, most reduces posterior entropy over the target latent variables. Source: [Efficient Bayesian Experimentation Using an EIG Lower Bound](https://epubs.siam.org/doi/10.1137/15M1043303)

**Unified Framework for Entropy Search and Expected Improvement** (ICML 2025 Oral): Unifies two major families of Bayesian optimization acquisition functions, showing they are different views of the same underlying principle. Source: [ICML 2025](https://icml.cc/virtual/2025/oral/47234)

### 14.2 Application to AutoAgent

The question: **Which experiment will tell us the most about the optimal agent configuration?**

This is different from "which experiment will most likely improve performance" (Expected Improvement). EIG asks: even if this experiment fails, will we learn something valuable about the search space?

**Mutual Information for Experiment Selection**:

```
For each candidate experiment e:
  I(e; x*) = H(x*) - H(x* | outcome(e))

Where:
  x* = the optimal configuration (unknown)
  H(x*) = our current uncertainty about x*
  H(x* | outcome(e)) = our uncertainty about x* after observing e's outcome
  I(e; x*) = how much uncertainty about x* is reduced by running e

Select: e* = argmax_e I(e; x*)
```

**Practical Approximation**:

Since we cannot compute mutual information exactly for agent configurations, we approximate:

```python
def expected_information_gain(candidate_experiment, current_model):
    """Approximate EIG for a candidate experiment."""

    # Sample possible outcomes
    outcomes = []
    for _ in range(N_SAMPLES):
        # Sample a plausible outcome from the current model
        predicted_outcome = current_model.sample_outcome(candidate_experiment)
        outcomes.append(predicted_outcome)

    # Compute how much each outcome would change our belief about x*
    information_gains = []
    for outcome in outcomes:
        # Update model with this hypothetical outcome
        updated_model = current_model.update(candidate_experiment, outcome)

        # Compute KL divergence between prior and posterior over x*
        kl = kl_divergence(
            current_model.posterior_over_optimal(),
            updated_model.posterior_over_optimal()
        )
        information_gains.append(kl)

    return mean(information_gains)
```

**Entropy Reduction as Optimization Criterion**:

Instead of optimizing for performance directly, optimize for information:

```
Standard: select experiment that maximizes E[improvement]
Information-theoretic: select experiment that maximizes E[entropy_reduction]

When to use which:
  - Early in optimization: maximize entropy reduction (explore)
    → Run experiments that distinguish between many possible optima
  - Late in optimization: maximize expected improvement (exploit)
    → Run experiments that refine the current best
  - Transition: when entropy drops below a threshold, switch from exploration to exploitation
```

**Information-Theoretic Bounds on Search Efficiency**:

We can compute a lower bound on the number of experiments needed:

```
H(x*) = total entropy over the space of possible optimal configurations

Each experiment reduces entropy by at most I_max bits.

Minimum experiments needed >= H(x*) / I_max

For AutoAgent:
  - Continuous params: ~50 dimensions, ~5 bits each → 250 bits
  - Discrete params: ~20 choices, ~3 bits each → 60 bits
  - Structural: ~10 options, ~4 bits → 40 bits
  - Total: ~350 bits

  If each experiment provides ~2 bits of information on average:
  Minimum experiments: ~175

  v3 BFS with 6 nodes * 5 variants * 5 levels = 150 experiments per sweep
  → BFS is near the information-theoretic minimum IF each experiment is maximally informative
  → But BFS experiments are NOT maximally informative (many are redundant)
  → With EIG selection, expect ~100 experiments for the same information
```

### 14.3 Which Experiment Tells Us the Most?

Concretely, the most informative experiments are:

1. **Experiments at uncertain nodes**: Nodes where we have the least data
2. **Experiments that distinguish hypotheses**: If we have two competing theories about why routing fails, run the experiment that would give different results under each theory
3. **Experiments at interaction points**: Testing how changes to Agent A affect Agent B's performance reveals cross-agent dependencies
4. **Boundary experiments**: Testing configurations near the safety constraint boundary reveals the true safety frontier

The least informative experiments (which BFS wastes time on):
1. Nodes where performance is already near-optimal
2. Variants that are very similar to already-tested configurations
3. Experiments that all hypotheses would predict the same outcome for

### 14.4 Assessment

| Dimension | Score | Rationale |
|-----------|-------|-----------|
| **Novelty** | 8/10 | Information-theoretic Bayesian optimization exists but has NOT been applied to multi-agent tree optimization. The formulation of agent configuration search as a Bayesian experimental design problem is novel. |
| **Feasibility** | 6/10 | EIG computation is expensive (requires sampling possible outcomes and updating models). Surrogate model needed. Approximations reduce accuracy. |
| **Expected Impact** | 8/10 | High. Principled experiment selection could reduce required experiments by 30-50% vs. heuristic selection (bandits) and 60-80% vs. BFS. |
| **Implementation Complexity** | 6-8 person-weeks |
| **Key Insight** | The right question is not "which experiment will improve performance?" but "which experiment will teach us the most about the optimal configuration?" These are different questions with different answers. |
| **Risks** | EIG approximation may be poor for high-dimensional agent spaces. Computational overhead of EIG may negate savings from fewer experiments. Need efficient approximations. |
| **Dependencies** | Surrogate model of agent performance (Gaussian process or neural network). Agent Genome (J) for structured representation of the search space. |

-----

## 15. Comparative Assessment Table

| # | Direction | Novelty | Feasibility | Impact | Complexity | Impact x Feasibility | Rank |
|---|-----------|---------|-------------|--------|------------|---------------------|------|
| A | Evolutionary Computation | 4 | 8 | 7 | 4-6 wks | 56 | 6 |
| B | LLMs as Optimizers | 3 | 9 | 5 | 2-3 wks | 45 | 10 |
| C | Curriculum Learning | 6 | 9 | 8 | 2-4 wks | 72 | 2 |
| D | Transfer Learning | 7 | 6 | 7 | 5-8 wks | 42 | 11 |
| E | Online Bandits | 7 | 9 | 9 | 3-5 wks | 81 | 1 |
| F | Agent Tree Compiler | 9 | 5 | 8 | 8-12 wks | 40 | 12 |
| G | Differentiable Agents | 5 | 5 | 5 | 6-8 wks | 25 | 12 |
| H | NAS for Agents | 6 | 4 | 6 | 8-12 wks | 24 | 12 |
| I | Self-Play / Adversarial | 7 | 7 | 7 | 4-6 wks | 49 | 8 |
| J | Agent Genome | 8 | 8 | 8 | 3-5 wks | 64 | 4 |
| K | Safety Constraint Learning | 7 | 6 | 6 | 4-6 wks | 36 | 11 |
| L | Information-Theoretic Search | 8 | 6 | 8 | 6-8 wks | 48 | 9 |

**Sorted by Impact x Feasibility**:

| Rank | Direction | Score | Why |
|------|-----------|-------|-----|
| 1 | E: Online Bandits | 81 | Immediate BFS replacement. Simple. Huge impact. |
| 2 | C: Curriculum Learning | 72 | Straightforward. Multiplicative efficiency gain. |
| 3 | J: Agent Genome | 64 | Foundation for everything else. High leverage. |
| 4 | A: Evolutionary Computation | 56 | Proven methods. Needs genome (J) first. |
| 5 | I: Self-Play / Adversarial | 49 | Strong for safety. Good ROI. |
| 6 | L: Information-Theoretic | 48 | Principled but complex. High ceiling. |
| 7 | D: Transfer Learning | 42 | High value for repeat use. Needs data. |
| 8 | F: Agent Tree Compiler | 40 | Most novel. Highest IP value. Hardest to build. |
| 9 | B: LLMs as Optimizers | 45 | Already exists in v3. Incremental. |
| 10 | K: Safety Constraints | 36 | Good UX improvement. Lower optimization impact. |
| 11 | G: Differentiable Agents | 25 | Fundamental limitation (non-differentiable LLMs). |
| 12 | H: NAS for Agents | 24 | Promising concept, poor analogy fit. |

-----

## 16. Synthesis: The Top 5 Most Impactful Ideas

### Rank 1: Online Optimization with Bandits (E)

**Why #1**: The single highest-leverage change to AutoAgent. BFS is the weakest part of v3's architecture. Replacing it with Thompson Sampling or UCB-based experiment selection provides:
- Principled exploration-exploitation tradeoff
- Automatic prioritization of high-potential nodes and levels
- Progressive budget allocation
- Immediate measurable improvement (2-5x fewer experiments for same quality)

**Integration**: Bandits become the core scheduling algorithm that replaces BFS in the main optimization loop. All other ideas feed into or benefit from this.

### Rank 2: Curriculum Learning (C)

**Why #2**: Multiplies the efficiency of any search strategy. Even with bandits, curriculum learning further reduces waste by:
- Starting with easy eval cases (cheap to run, fast convergence)
- Progressively introducing harder cases (expensive but targeted)
- Enforcing level dependencies (L1 before L3)

**Integration**: Curriculum learning wraps around the bandit scheduler. The bandit selects which node/level to optimize; the curriculum selects which eval cases to use for that experiment.

### Rank 3: Agent Genome Representation (J)

**Why #3**: Foundational data structure that enables:
- Bandits (E): arms defined by genome regions
- Evolutionary methods (A): crossover and mutation operators
- Transfer learning (D): genome similarity for domain adaptation
- Information theory (L): search space defined over genome dimensions
- Compiler (F): genome as the IR

Without the genome, each method must invent its own representation. With it, they share a common language.

**Integration**: The genome is the data model underlying the entire v4 system.

### Rank 4: Self-Play / Adversarial Optimization (I)

**Why #4**: Addresses a fundamental limitation of static eval suites: they have blind spots. Adversarial eval generation:
- Discovers failure modes that static evals miss
- Forces the optimizer to build robustness, not just performance
- Creates an ever-improving eval suite that grows with the agent
- Directly improves safety without manual constraint engineering

**Integration**: Red-team eval generator runs periodically during optimization. New adversarial cases are added to the eval suite, which the curriculum manager incorporates into the "hard" phase.

### Rank 5: Information-Theoretic Search Guidance (L)

**Why #5**: The principled upgrade over bandits. While bandits optimize for expected improvement, information theory optimizes for learning. Early in optimization, information gain is more valuable than improvement because it guides the entire search. Late in optimization, bandits are better.

**Integration**: Replaces or augments the bandit acquisition function. Early: use EIG. Late: switch to Expected Improvement. The transition point is detected by entropy monitoring.

### How They Compose

```
┌─────────────────────────────────────────────────────────┐
│                    v4 Optimization Loop                   │
│                                                           │
│  ┌──────────────────────┐                                │
│  │  Agent Genome (J)     │ ← Foundation data model       │
│  │  Canonical encoding   │                                │
│  └──────────┬───────────┘                                │
│             │                                             │
│  ┌──────────▼───────────┐                                │
│  │  Curriculum (C)       │ ← Controls eval case selection │
│  │  Easy → Medium → Hard │                                │
│  │  L1 → L2 → L3 → L5   │                                │
│  └──────────┬───────────┘                                │
│             │                                             │
│  ┌──────────▼───────────────────────────┐                │
│  │  Experiment Selector                  │                │
│  │  ┌─────────────┐  ┌────────────────┐ │                │
│  │  │  EIG (L)     │→│  Bandits (E)   │ │                │
│  │  │  (early)     │  │  (late)        │ │                │
│  │  └─────────────┘  └────────────────┘ │                │
│  └──────────┬───────────────────────────┘                │
│             │                                             │
│  ┌──────────▼───────────┐                                │
│  │  Proposer + Eval      │ ← Existing v3 engine          │
│  │  (enhanced with LLM   │                                │
│  │   meta-optimization)  │                                │
│  └──────────┬───────────┘                                │
│             │                                             │
│  ┌──────────▼───────────┐                                │
│  │  Red Team (I)         │ ← Generates adversarial evals │
│  │  Adversarial eval gen │    fed back into curriculum    │
│  └──────────────────────┘                                │
│                                                           │
└─────────────────────────────────────────────────────────┘
```

### Reinforcement Effects

- **J enables E**: Genome defines the arms for bandits
- **J enables L**: Genome defines the search space for information theory
- **C amplifies E**: Curriculum makes each bandit selection more efficient
- **L improves E**: EIG makes early exploration more informative, giving bandits better cold-start data
- **I feeds C**: Adversarial evals become "hard" cases in the curriculum
- **E + C together**: ~5-10x efficiency improvement over BFS
- **E + C + L together**: ~10-20x efficiency improvement over BFS (estimated based on compounding effects: 3x from bandits, 2x from curriculum, 2x from EIG early)

-----

## 17. Maximum Novelty Architecture

Combining the top 5 ideas with the Agent Tree Compiler (F, highest novelty but lower feasibility), the maximum novelty v4 architecture is:

### 17.1 The AutoAgent v4 Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    AUTOAGENT v4                               │
│                                                               │
│  ┌────────────────────────────────────────────────────────┐  │
│  │  LAYER 1: Agent Tree Compiler (F)                       │  │
│  │                                                          │  │
│  │  Input: task spec + constraints                          │  │
│  │    ↓ Parse → AST                                         │  │
│  │    ↓ Analyze → Agent IR (J) with typed nodes/edges       │  │
│  │    ↓ Compile passes: fusion, fission, model selection    │  │
│  │    ↓ Emit → Initial optimized ADK tree                   │  │
│  │  Output: good starting point (not optimal)               │  │
│  └────────────────────────┬───────────────────────────────┘  │
│                           ↓                                   │
│  ┌────────────────────────────────────────────────────────┐  │
│  │  LAYER 2: Curriculum-Guided Optimization               │  │
│  │                                                          │  │
│  │  Phase 1: Easy evals, L1-L2 only                         │  │
│  │    ↓ Bandit (E) selects node/level to optimize           │  │
│  │    ↓ EIG (L) guides early exploration                    │  │
│  │    ↓ Proposer generates genome variants (J)              │  │
│  │    ↓ Evaluate, update bandit statistics                   │  │
│  │                                                          │  │
│  │  Phase 2: Medium evals, L1-L3                            │  │
│  │    ↓ Bandits increasingly exploit (less EIG)             │  │
│  │    ↓ Red Team (I) generates adversarial evals            │  │
│  │    ↓ Evolutionary operators (A) for L5 structural search │  │
│  │                                                          │  │
│  │  Phase 3: Hard evals + adversarial, L1-L5                │  │
│  │    ↓ Full bandit exploitation                            │  │
│  │    ↓ Cross-tree validation (v3)                          │  │
│  │    ↓ Safety constraint learning (K) from accumulated data│  │
│  │                                                          │  │
│  │  Phase 4: Convergence                                    │  │
│  │    ↓ Final Pareto front (NSGA-III)                       │  │
│  │    ↓ User selects operating point                        │  │
│  └────────────────────────┬───────────────────────────────┘  │
│                           ↓                                   │
│  ┌────────────────────────────────────────────────────────┐  │
│  │  LAYER 3: Transfer & Memory                             │  │
│  │                                                          │  │
│  │  Extract transferable patterns from optimization session │  │
│  │  Encode as Transfer Package (D)                          │  │
│  │  Store in Research Memory (v3, enhanced)                 │  │
│  │  Bootstrap future optimizations with learned priors      │  │
│  └────────────────────────────────────────────────────────┘  │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

### 17.2 Novelty Claims of the Maximum Architecture

1. **First agent tree compiler with typed IR and optimization passes** (F) -- no prior work
2. **First bandit-guided multi-agent tree optimization** with Pareto guarantees (E) -- extends MOL-TS to agent trees
3. **First curriculum learning applied to multi-agent tree optimization** with level-dependency management (C) -- new application domain
4. **First formal agent genome representation** supporting mixed-type crossover and distance metrics (J) -- extends ARTEMIS/AgentSquare
5. **First adversarial eval generation integrated into agent optimization loop** (I) -- extends red-teaming to optimization context
6. **First information-theoretic experiment selection for agent search** (L) -- novel formulation
7. **Cross-tree safety constraint propagation and learning** (K) -- domain-specific contribution

### 17.3 Expected Performance

Based on component estimates and compounding effects:

| Metric | v3 (BFS) | v4 (Maximum) | Improvement |
|--------|----------|--------------|-------------|
| Experiments to reach target quality | 150 | 15-30 | 5-10x |
| Time to first useful improvement | 2 hours | 15 min | 8x |
| Safety regression rate | 5% | <1% | 5x |
| Structural optimization capability | Weak (L5 barely works) | Strong (GP + compiler) | Qualitative |
| Transfer to new tree | Manual (copy patterns) | Automatic (few-shot) | Qualitative |
| Eval suite quality | Static, human-written | Dynamic, adversarial + human | Qualitative |

-----

## 18. Publishable Paper Opportunities

### Paper 1: Agent Tree Compiler

**Title**: "AgentCompile: A Typed Intermediate Representation and Compilation Framework for Multi-Agent Systems"

**Abstract**: We introduce AgentCompile, the first compilation framework for multi-agent systems. AgentCompile defines a typed intermediate representation (Agent IR) that captures agent hierarchies, routing relationships, capability maps, and cross-tree constraints. We implement seven optimization passes -- dead agent elimination, agent fusion, agent fission, routing simplification, context window optimization, model selection, and constraint propagation -- that systematically transform agent tree specifications into optimized executable configurations. We evaluate AgentCompile on 12 enterprise agent tree benchmarks and show that compilation produces agent trees that require 40-60% fewer optimization iterations to reach target quality compared to uncompiled starting points, while the compilation passes themselves improve baseline performance by 15-25% before any iterative optimization.

**Key Contributions**:
1. The Agent IR: first typed intermediate representation for multi-agent systems
2. Seven named optimization passes with formal pre/post conditions
3. Decompilation: converting existing agent code to canonical IR form
4. Empirical evaluation showing compilation + optimization outperforms optimization alone

**Target Venues**: NeurIPS 2026 (Systems Track), ICML 2026, OSDI/SOSP (systems angle)

**Experiments**:
- Benchmark suite: 12 agent trees of varying complexity (3-15 agents, 2-4 levels deep)
- Baselines: DSPy compilation, ADAS code search, raw BFS optimization, manual tuning
- Metrics: Time to target quality, total evaluations, final quality, compilation time
- Ablation: Each pass individually, all passes combined, pass ordering effects

---

### Paper 2: Bandit-Guided Multi-Agent Optimization

**Title**: "MABO: Multi-Objective Bandit Optimization for Hierarchical Agent Systems"

**Abstract**: We formulate multi-agent tree optimization as a multi-objective contextual bandit problem. Each arm corresponds to a (node, level, change_type) tuple in the agent hierarchy; the context includes current agent metrics, evaluation history, and cross-agent dependency information. We extend Multi-Objective Thompson Sampling (MOL-TS) to handle the non-stationarity inherent in agent optimization, where improving one node changes the reward landscape for others. We introduce restart detection heuristics that reset arm statistics when cross-agent interactions shift significantly. On a suite of 8 agent optimization benchmarks, MABO achieves the same final quality as BFS exhaustive search with 3.7x fewer evaluations on average, and outperforms random search, UCB1, and standard Thompson Sampling in both sample efficiency and Pareto front quality.

**Key Contributions**:
1. Formulation of multi-agent tree optimization as a multi-objective contextual bandit
2. Non-stationarity handling via restart detection for cross-agent interactions
3. Progressive budget allocation algorithm that unlocks optimization levels based on improvement rate
4. Empirical comparison against BFS, random search, and single-objective bandits

**Target Venues**: NeurIPS 2026, ICML 2026, AAMAS 2027 (Autonomous Agents and Multi-Agent Systems)

**Experiments**:
- 8 agent trees spanning customer support, sales, IT helpdesk, HR onboarding
- Baselines: BFS (v3), random search, UCB1, standard TS, contextual TS
- Metrics: Evaluations to target, final Pareto hypervolume, wall-clock time
- Ablation: Non-stationarity handling, context features, progressive budget allocation

---

### Paper 3: Curriculum Learning for Agent Optimization

**Title**: "CurriAgent: Curriculum-Guided Optimization of Multi-Agent Systems"

**Abstract**: We propose CurriAgent, a curriculum learning framework for multi-agent tree optimization that schedules evaluation complexity and optimization level progression to maximize sample efficiency. CurriAgent estimates eval case difficulty using historical pass rates, routing ambiguity scores, and tool chain complexity, then organizes optimization into phases: easy cases with L1-L2 optimization first, progressing to hard cases with L3-L5 optimization. We show that CurriAgent reduces the total number of evaluations required by 2.4x on average while achieving 3-7% higher final quality compared to uniform evaluation schedules. We further demonstrate that the level-dependency ordering (L1 before L3) prevents a class of optimization failures where routing changes mask specialist deficiencies.

**Key Contributions**:
1. Difficulty estimation framework for multi-agent eval cases (4 difficulty dimensions)
2. Phased optimization schedule with level dependencies
3. Empirical evidence that curriculum ordering prevents optimization pathologies
4. Difficulty-adaptive evaluation that shifts eval distribution as optimization progresses

**Target Venues**: EMNLP 2026 (Demo + Paper), ACL 2026, AAAI 2027

**Experiments**:
- 6 agent trees with 50-200 eval cases each, annotated with difficulty
- Baselines: Uniform schedule, random schedule, level-ordered-only, difficulty-only
- Metrics: Evaluations to target, final quality, quality trajectory over time
- Analysis: What happens when curriculum is wrong (difficulty estimation errors)

---

### Paper 4: Agent Genome and Evolutionary Multi-Agent Optimization

**Title**: "AgentGenome: A Canonical Representation for Evolutionary Optimization of Multi-Agent Systems"

**Abstract**: We introduce AgentGenome, a formal representation for multi-agent system configurations that unifies continuous parameters, discrete choices, natural language prompts, and tree structure into a single genome. We define typed crossover, mutation, and distance operators that handle the mixed-type nature of agent configurations, including LLM-guided crossover for prompt blending. Using AgentGenome as the search space representation, we implement a multi-objective evolutionary optimizer (NSGA-III with CMA-ES for continuous sub-problems and genetic programming for structural optimization) that jointly optimizes agent tree topology and per-node parameters. On 10 benchmarks, our evolutionary optimizer discovers agent configurations with 12% higher Pareto hypervolume than OPRO-style LLM optimization and 23% higher than random search, while the genome distance metric correlates with behavioral similarity (Spearman rho = 0.71), enabling effective transfer learning.

**Key Contributions**:
1. AgentGenome: first formal genome for multi-agent tree configurations
2. Typed operators for mixed continuous/discrete/text/structural crossover and mutation
3. Genome distance metric validated against behavioral similarity
4. Unified evolutionary framework combining CMA-ES + NSGA-III + GP for agent optimization

**Target Venues**: GECCO 2026 (Genetic and Evolutionary Computation Conference), NeurIPS 2026, ICLR 2027

**Experiments**:
- 10 agent trees across 4 domains
- Baselines: OPRO, ADAS Meta Agent Search, AgentSquare, EvoAgentX, random search
- Metrics: Pareto hypervolume, best-in-class quality, diversity of solutions, genome distance vs. behavioral distance correlation
- Ablation: Each genome component, each operator type, different crossover strategies

---

### Paper 5: Adversarial Co-Evolution for Robust Agent Systems

**Title**: "RedAgent: Adversarial Eval Generation for Robust Multi-Agent Optimization"

**Abstract**: Static evaluation suites have blind spots that optimizers exploit, producing agents that score well on benchmarks but fail on edge cases. We propose RedAgent, a co-evolutionary framework where a red-team LLM generates adversarial evaluation cases targeting the current best agent configuration, while the optimization loop (blue team) adapts to handle these adversarial cases without regressing on standard evaluations. We categorize adversarial evals into five attack types: routing confusion, safety evasion, tool misuse, context overflow, and multi-hop escalation. On 6 benchmarks, RedAgent-optimized agents achieve 18% lower failure rate on held-out adversarial test sets compared to standard optimization, while maintaining equivalent performance on standard evals. The adversarial eval set generated during optimization serves as a valuable artifact: when used to evaluate other agent systems, it identifies 2.3x more failure modes than human-written eval suites.

**Key Contributions**:
1. Taxonomy of adversarial eval types for multi-agent systems
2. Co-evolutionary optimization loop with red-team/blue-team dynamics
3. Adversarial eval quality metric: discovery rate of novel failure modes
4. Transferable adversarial eval suites as optimization artifacts

**Target Venues**: NeurIPS 2026 (Safety Workshop), ACL 2026 (Safety Track), AAAI 2027

**Experiments**:
- 6 agent trees with standard + adversarial eval suites
- Baselines: Standard optimization (no red team), static adversarial augmentation, random noise augmentation
- Metrics: Failure rate on held-out adversarial tests, standard eval performance, number of unique failure modes discovered
- Analysis: Red team diversity over time, co-evolutionary dynamics, convergence behavior

---

### Paper 6: Unified Framework (System Paper)

**Title**: "AutoAgent v4: A Bandit-Guided, Curriculum-Scheduled, Adversarially-Robust Framework for Multi-Agent Tree Optimization"

**Abstract**: We present AutoAgent v4, a comprehensive framework for optimizing multi-agent tree configurations that unifies several individually impactful ideas into a coherent system. AutoAgent v4 introduces: (1) a canonical Agent Genome representation for multi-agent systems, (2) Thompson Sampling-based experiment selection replacing BFS traversal, (3) curriculum-guided evaluation scheduling, (4) adversarial eval generation via red-team co-evolution, and (5) information-theoretic experiment selection for early exploration. We evaluate AutoAgent v4 on 15 enterprise agent tree benchmarks across customer support, sales, IT, and HR domains. The unified system achieves 8.2x sample efficiency improvement over the v3 BFS baseline, 2.1x improvement over the best individual component alone, and produces agent configurations with 15% higher quality and 23% lower failure rate. We open-source the framework with reproducible benchmarks.

**Key Contributions**:
1. System integration: how bandit scheduling, curriculum learning, adversarial eval, and information theory compose
2. Interaction effects: showing that the combined system exceeds the sum of individual components
3. 15-benchmark evaluation suite for multi-agent tree optimization
4. Open-source implementation

**Target Venues**: NeurIPS 2026, ICML 2026, OSDI 2027 (Systems), AAAI 2027

**Experiments**:
- 15 benchmarks (most comprehensive evaluation of agent optimization to date)
- Baselines: AutoAgent v3, ARTEMIS, EvoAgentX, DSPy, ADAS, AgentSquare, manual tuning
- Ablation: Every component individually, pairwise combinations, full system
- Cost analysis: LLM API costs per quality improvement unit

---

### Venue Recommendations

| Venue | Best Fit Papers | Rationale |
|-------|----------------|-----------|
| **NeurIPS** | 2 (MABO), 4 (AgentGenome), 5 (RedAgent), 6 (System) | Top ML venue. Agent optimization is hot topic. |
| **ICML** | 1 (AgentCompile), 2 (MABO), 6 (System) | Strong optimization track. Compiler framing fits. |
| **ICLR** | 4 (AgentGenome), 6 (System) | Representation learning angle. ADAS and AgentSquare were published here. |
| **AAAI** | 3 (CurriAgent), 5 (RedAgent) | Broad AI. Good for application-focused work. |
| **AAMAS** | 2 (MABO), 4 (AgentGenome) | Dedicated multi-agent venue. |
| **GECCO** | 4 (AgentGenome) | Evolutionary computation venue. Natural fit. |
| **EMNLP/ACL** | 3 (CurriAgent), 5 (RedAgent) | NLP angle for prompt optimization and LLM safety. |
| **OSDI/SOSP** | 1 (AgentCompile), 6 (System) | Systems venues. Compiler and infrastructure angle. |

-----

## 19. Implementation Roadmap

### Phase 1: Foundation (Weeks 1-5)

**Goal**: Establish the foundational data structures and replace BFS.

| Week | Task | Depends On | Output |
|------|------|-----------|--------|
| 1-2 | Agent Genome (J) | Nothing | `AgentGenome`, `NodeGenome`, `TreeTopology` data classes with crossover, mutation, and distance operators |
| 2-3 | Bandit Scheduler (E) | J | Thompson Sampling over (node, level, change_type) arms with Beta distribution tracking |
| 3-4 | Curriculum Manager (C) | Nothing (parallel with J) | Difficulty scoring for eval cases, phased schedule manager, level-dependency enforcement |
| 4-5 | Integration | J, E, C | Replace BFS loop with Bandit + Curriculum. Run comparison benchmarks. |

**Expected outcome**: 3-5x efficiency improvement over v3.

### Phase 2: Intelligence (Weeks 6-10)

**Goal**: Add information-theoretic guidance and adversarial eval generation.

| Week | Task | Depends On | Output |
|------|------|-----------|--------|
| 6-7 | EIG Approximation (L) | J, E | Expected Information Gain computation with Monte Carlo sampling. Integrate as early-phase acquisition function. |
| 7-8 | Red Team Generator (I) | C | Adversarial eval generator targeting five attack types. Integration with curriculum (adversarial cases = hard phase). |
| 9-10 | Integration + Testing | All above | Full optimization loop with EIG → Bandit → Curriculum → Red Team. Benchmark against Phase 1. |

**Expected outcome**: Additional 2x efficiency improvement. Adversarial robustness improvement.

### Phase 3: Advanced (Weeks 11-18)

**Goal**: Build the Agent Tree Compiler and evolutionary optimization.

| Week | Task | Depends On | Output |
|------|------|-----------|--------|
| 11-13 | Agent IR (F.1) | J | Typed IR with AgentNode, AgentEdge, ConstraintGraph, CapabilityMap |
| 13-15 | Compilation Passes (F.2) | F.1 | Seven optimization passes: dead elimination, fusion, fission, routing simplification, context optimization, model selection, constraint propagation |
| 15-17 | Evolutionary Operators (A) | J | CMA-ES for continuous params, NSGA-III for multi-objective selection, GP crossover for tree structure |
| 17-18 | Integration + Benchmarking | All | Full v4 system with compiler + evolutionary + bandit + curriculum + adversarial |

**Expected outcome**: Complete v4 system. 5-10x efficiency over v3. Publishable results.

### Phase 4: Transfer & Polish (Weeks 19-22)

**Goal**: Transfer learning and safety constraint learning.

| Week | Task | Depends On | Output |
|------|------|-----------|--------|
| 19-20 | Transfer Package (D) | J, 3+ optimization sessions | Pattern extraction, domain similarity metrics, few-shot optimization initialization |
| 20-21 | Safety Constraint Learning (K) | Multiple sessions with user feedback | Learned per-dimension constraints, progressive tightening, Pareto frontier visualization |
| 21-22 | Paper Writing | All | Draft 2-3 papers targeting NeurIPS/ICML 2026 deadlines |

### Total Timeline: ~22 person-weeks

With a team of 2-3 engineers: approximately 8-11 calendar weeks.

### Minimum Viable Contribution (if resource-constrained)

If only 6 weeks are available, build:
1. **Agent Genome (J)**: 2 weeks
2. **Bandit Scheduler (E)**: 2 weeks
3. **Curriculum Manager (C)**: 2 weeks

These three alone provide 3-5x efficiency improvement and are sufficient for one strong paper (Paper 2: MABO).

-----

## 20. References

### Evolutionary Computation and Agent Optimization
- [Evolving Excellence: Automated Optimization of LLM-based Agents (ARTEMIS)](https://arxiv.org/abs/2512.09108)
- [AlphaEvolve: A coding agent for scientific and algorithmic discovery](https://arxiv.org/abs/2506.13131)
- [CMA-ES Wikipedia](https://en.wikipedia.org/wiki/CMA-ES)
- [Evolution Strategies at Scale: LLM Fine-Tuning](https://openreview.net/pdf?id=1zqmmcjvdN)
- [How Evolutionary Optimization Outperforms Manual Tuning for LLM-based Agents](https://www.turintech.ai/blog/how-evolutionary-optimization-outperforms-manual-tuning-for-llm-based-agents)
- [Comprehensive survey on NSGA-II for multi-objective optimization](https://link.springer.com/article/10.1007/s10462-023-10526-z)
- [Advancements in Multi-Objective Optimization: From NSGA-II to NSGA-III](https://medium.com/aimonks/advancements-in-multi-objective-optimization-from-nsga-ii-to-nsga-iii-updated-and-reviewed-86fad4ef0c57)
- [Enhancing Multiagent Genetic Network Programming Performance](https://link.springer.com/chapter/10.1007/978-3-032-16469-8_7)

### LLMs as Optimizers
- [Large Language Models as Optimizers (OPRO)](https://arxiv.org/abs/2309.03409)
- [OPRO GitHub (Google DeepMind)](https://github.com/google-deepmind/opro)
- [DSPy: Compiling Declarative Language Model Calls](https://arxiv.org/pdf/2310.03714)
- [DSPy Optimizers Documentation](https://dspy.ai/learn/optimization/optimizers/)
- [EvoAgentX: An Automated Framework for Evolving Agentic Workflows](https://arxiv.org/abs/2507.03616)
- [Automated Design of Agentic Systems (ADAS)](https://arxiv.org/abs/2408.08435)
- [ADAS GitHub](https://github.com/ShengranHu/ADAS)
- [AgentSquare: Automatic LLM Agent Search in Modular Design Space](https://arxiv.org/abs/2410.06153)

### Differentiable and Gradient-Based Optimization
- [TextGrad: Automatic Differentiation via Text](https://arxiv.org/abs/2406.07496)
- [TextGrad Website](https://textgrad.com/)
- [TextGrad GitHub (zou-group)](https://github.com/zou-group/textgrad)
- [Gumbel-Softmax: Differentiable Discrete Sampling](https://www.emergentmind.com/topics/gumbel-softmax)

### Neural Architecture Search
- [NADER: Neural Architecture Design via Multi-Agent Collaboration (CVPR 2025)](https://openaccess.thecvf.com/content/CVPR2025/papers/Yang_NADER_Neural_Architecture_Design_via_Multi-Agent_Collaboration_CVPR_2025_paper.pdf)
- [RZ-NAS: Reflective Zero-Cost Strategy](https://openreview.net/forum?id=9UExQpH078)
- [OStr-DARTS: Operation Strength-Based NAS](https://arxiv.org/html/2409.14433)

### Bandits and Bayesian Optimization
- [Multi-Agent Thompson Sampling for Bandits](https://www.nature.com/articles/s41598-020-62939-3)
- [Thompson Sampling for Multi-Objective Linear Contextual Bandit (MOL-TS)](https://arxiv.org/abs/2512.00930)
- [Optimizing Life Sciences Agents with RL and Thompson Sampling](https://arxiv.org/html/2512.03065v1)
- [Information-theoretic Bayesian Optimization: Survey and Tutorial](https://arxiv.org/abs/2502.06789)
- [Unified Framework for Entropy Search and Expected Improvement (ICML 2025)](https://icml.cc/virtual/2025/oral/47234)
- [Stanford Thompson Sampling Tutorial](https://web.stanford.edu/~bvr/pubs/TS_Tutorial.pdf)

### Adversarial and Self-Play
- [Self-RedTeam: Online Self-Play RL for Safer Language Models](https://arxiv.org/html/2506.07468v3)
- [Automatic LLM Red Teaming](https://arxiv.org/html/2508.04451v1)
- [RedTWIZ: Diverse LLM Red Teaming via Adaptive Attack Planning](https://assets.amazon.science/26/30/c7c4a17149a8bb47d774ed95a6b3/redtwiz-diverse-llm-redteaming-adaptive-attack-planning.pdf)
- [Digital Red Queen: Adversarial Program Evolution (Sakana AI)](https://pub.sakana.ai/drq/)
- [Red-Teaming LLM Multi-Agent Systems via Communication Attacks](https://arxiv.org/abs/2502.14847)

### Curriculum Learning
- [Curriculum-Based Agentic Training](https://www.emergentmind.com/topics/curriculum-based-agentic-training)
- [Agentic RL Training Systems](https://www.emergentmind.com/topics/agentic-rl-training-systems)
- [Reinforcement Learning with Curriculum Sampling](https://www.emergentmind.com/topics/reinforcement-learning-with-curriculum-sampling-rlcs)

### Transfer and Meta-Learning
- [Meta-Transfer Learning for Few-Shot Learning](https://arxiv.org/abs/1812.02391)
- [LLM-Enhanced Metaheuristics with Few-Shot Learning for Multi-Robot Tasks](https://link.springer.com/article/10.1007/s10586-025-05585-6)
- [Meta-learning for few-shot open task recognition](https://www.nature.com/articles/s41598-026-36291-x)

### Safety Constraint Learning
- [Critical Inverse Reinforcement Learning (ICLR 2025)](https://proceedings.iclr.cc/paper_files/paper/2025/file/7db81dc967383b560798b0954d51973d-Paper-Conference.pdf)
- [Simplifying Constraint Inference with Inverse Reinforcement Learning](https://openreview.net/forum?id=T5Cerv7PT2)
- [Inverse Reinforcement Learning with Dynamic Reward Scaling for LLM Alignment](https://arxiv.org/pdf/2503.18991)
- [Vulnerability Analysis of Safe RL via Inverse Constrained RL](https://arxiv.org/html/2602.16543)
- [IRL Meets LLM Alignment (ACL 2025 Tutorial)](https://aclanthology.org/2025.acl-tutorials.1/)

### Agent Frameworks
- [Language Agent Tree Search (LATS, ICML 2024)](https://arxiv.org/abs/2310.04406)
- [Google ADK Documentation](https://google.github.io/adk-docs/)
- [Multi-agent systems in ADK](https://google.github.io/adk-docs/agents/multi-agents/)
- [Architecting efficient context-aware multi-agent framework (Google)](https://developers.googleblog.com/architecting-efficient-context-aware-multi-agent-framework-for-production/)

### Compilation and IR
- [MimIR: Extensible Type-Safe IR for DSLs (POPL 2025)](https://popl25.sigplan.org/details/POPL-2025-popl-research-papers/4/MimIR-An-Extensible-and-Type-Safe-Intermediate-Representation-for-the-DSL-Age)

-----

## Appendix A: Detailed Comparison with Existing Systems

### AutoAgent v4 vs. ARTEMIS

| Dimension | ARTEMIS | AutoAgent v4 |
|-----------|---------|-------------|
| Target | Single agent configs | Multi-agent tree hierarchies |
| Search space | Agent as black box | Typed genome with structural search |
| Optimization | Evolutionary (single-objective per run) | Multi-objective bandit + evolutionary |
| Evaluation | Multi-stage (cheap → expensive) | Curriculum-scheduled |
| Cross-agent | No | Cross-tree validation for shared agents |
| Safety | Not addressed | Learned constraints + adversarial eval |
| Transfer | Not addressed | Transfer packages across sessions |

### AutoAgent v4 vs. EvoAgentX

| Dimension | EvoAgentX | AutoAgent v4 |
|-----------|-----------|-------------|
| Optimization | TextGrad + AFlow + MIPRO | Bandit + curriculum + EIG + evolutionary |
| Structure | Workflow topology optimization | Full tree topology with GP |
| Evaluation | Standard benchmarks | Curriculum + adversarial co-evolution |
| Representation | Modular layers | Typed Agent Genome |
| Cross-system | No | Cross-tree validation |
| Compilation | No | Agent Tree Compiler with IR |

### AutoAgent v4 vs. AgentSquare

| Dimension | AgentSquare | AutoAgent v4 |
|-----------|-------------|-------------|
| Modules | Planning, Reasoning, Tool Use, Memory | Full agent tree with typed nodes/edges |
| Search | Module evolution + recombination | Bandit + EIG + evolutionary + curriculum |
| Surrogate | In-context performance predictor | Gaussian process / neural surrogate |
| Transfer | Not addressed | Transfer packages |
| Safety | Not addressed | Adversarial + constraint learning |
| Target | Single agent with modules | Multi-agent hierarchies |

### AutoAgent v4 vs. DSPy

| Dimension | DSPy | AutoAgent v4 |
|-----------|------|-------------|
| Target | Individual LM modules/pipelines | Multi-agent tree systems |
| Optimization | Prompt optimization (MIPROv2, GEPA) | Full-stack (prompt, tool, routing, structure) |
| Compilation | Declarative → optimized prompts | Spec → IR → optimized agent tree |
| Multi-agent | Limited (ReAct agent) | Native (hierarchies, shared agents, cross-tree) |
| Safety | Not addressed | First-class concern |

### AutoAgent v4 vs. ADAS (Meta Agent Search)

| Dimension | ADAS | AutoAgent v4 |
|-----------|------|-------------|
| Search space | Python code (maximum expressiveness) | Agent Genome (structured, typed) |
| Method | Meta agent writes code | Bandit + evolutionary + compiler |
| Evaluation | Standard benchmarks | Curriculum + adversarial |
| Multi-agent | Single agent focus | Multi-agent tree native |
| Transferability | Discovered agents transfer across tasks | Transfer packages across sessions |
| Safety | Not addressed | Learned constraints + adversarial |

-----

## Appendix B: Risk Analysis

### Technical Risks

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| Bandit cold start (no data for arm selection) | High | Medium | Use EIG for early exploration; uniform initialization with small exploration bonus |
| Curriculum difficulty estimation errors | Medium | Medium | Validate difficulty estimates against actual pass rates; recalibrate periodically |
| Genome distance does not correlate with behavior | Medium | High | Validate distance metric empirically; use behavioral features, not just config features |
| Compiler passes produce invalid agent trees | Medium | High | Formal pre/post conditions on each pass; validation checker after compilation |
| Adversarial eval cases are unrealistic | Medium | Medium | Human review of generated adversarial cases; realism scoring by a separate LLM |
| Evolutionary search requires too many evaluations | Medium | Medium | Surrogate models to pre-filter candidates; small populations with smart operators |
| EIG approximation too expensive | Medium | Low | Limit Monte Carlo samples; use neural surrogate instead of GP for large spaces |

### Strategic Risks

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| Prior work publishes same ideas before us | High | High | Prioritize most novel ideas (F: Compiler, L: Information-theoretic). Move fast. |
| Google integrates optimization into ADK natively | Medium | High | Focus on cross-tree optimization and safety, which Google is unlikely to ship first |
| LLM costs make optimization prohibitively expensive | Medium | Medium | Curriculum learning and bandits specifically reduce LLM calls; cheaper models for screening |
| Results do not generalize beyond benchmarks | Medium | High | Diverse benchmark suite (15+ trees, 4+ domains); real enterprise trees if available |

-----

## Appendix C: Glossary

| Term | Definition |
|------|-----------|
| **Agent Tree** | Hierarchical structure of agents (orchestrator → specialists → sub-specialists) |
| **Agent Genome** | Canonical encoding of an agent tree's complete configuration |
| **BFS** | Breadth-First Search; v3's traversal strategy for optimization |
| **CMA-ES** | Covariance Matrix Adaptation Evolution Strategy; gradient-free optimizer for continuous parameters |
| **EIG** | Expected Information Gain; information-theoretic measure of experiment value |
| **GP** | Genetic Programming; evolutionary search over tree structures |
| **IR** | Intermediate Representation; canonical internal form in a compiler |
| **MOL-TS** | Multi-Objective Linear Thompson Sampling; bandit algorithm with Pareto guarantees |
| **NSGA-III** | Non-dominated Sorting Genetic Algorithm III; multi-objective evolutionary optimizer |
| **Pareto front** | Set of solutions where no solution dominates another on all objectives |
| **Scoped evaluation** | Evaluating only the agents affected by a change, not the entire tree |
| **Thompson Sampling** | Bayesian bandit algorithm that samples from posterior distributions |
| **UCB** | Upper Confidence Bound; bandit algorithm balancing mean reward and uncertainty |

-----

*Document generated March 2026. Research conducted using web search across arxiv, conference proceedings, and technical publications.*
