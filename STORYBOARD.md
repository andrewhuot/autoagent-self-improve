# STORYBOARD — Critical User Journeys

Version: 2026-03-23
Product: AutoAgent Self-Improving Codex

## Design North Star

Simple to use.

Profoundly impactful.

User flow should feel like:

"Flip switch, get better agents, keep control."

## Shared IA and Navigation

Global nav used by all CUJs:

- `Setup`
- `Dashboard`
- `Proposals`
- `Feedback`
- `Safety`
- `Experiments`
- `Settings`

Global top bar always shows:

- Active agent/system name.
- Optimization status (`Off`, `Monitoring`, `Running`, `Paused`, `Canary`, `Rollback`).
- Safety status badge (`Healthy`, `Warning`, `Blocked`).
- Last run timestamp.

Global left rail visual language:

- Blue = informative.
- Green = improvement accepted.
- Amber = caution, needs human review.
- Red = safety issue or rollback.

## CUJ1 — First-Time Setup

### User Story

As a first-time user, I want to connect my agent endpoint, define three evals, and enable optimization in under 5 minutes.

### Success Criteria

- Agent endpoint validated.
- At least 3 evals defined and green.
- Safety defaults enabled.
- Loop toggled `ON`.

### Step Flow

1. User opens `Setup` wizard.
2. User enters agent URL + optional API key.
3. System performs handshake test.
4. User defines 3 evals (task success, quality rubric, safety check).
5. User reviews defaults for weighting and safety floors.
6. User enables optimization loop.

### Primary Screen Wireframe — Setup Step 1/3

```text
┌──────────────────────────────────────────────────────────────────────────────┐
│ AutoAgent Self-Improving Codex                                  [Help] [X] │
├──────────────────────────────────────────────────────────────────────────────┤
│ Setup Wizard                                                         1 of 3 │
│ Connect your agent endpoint                                                   │
│                                                                              │
│ Agent Name *                                                                 │
│ [ Customer Support Agent v1____________________________________________ ]    │
│                                                                              │
│ Agent URL *                                                                  │
│ [ https://api.myagent.com/v1/respond___________________________________ ]    │
│                                                                              │
│ Auth Method                                                                  │
│ (•) Bearer token   ( ) None   ( ) Custom Header                              │
│ Token                                                                         │
│ [ sk_live_************************************************************* ]    │
│                                                                              │
│ Test prompt                                                                   │
│ [ "Hello, summarize your capabilities in one sentence."_______________ ]    │
│                                                                              │
│ [ Test Connection ]                                                           │
│                                                                              │
│ Connection status:                                                            │
│ [● Waiting] [○ Reachable] [○ Schema valid] [○ Response parseable]            │
│                                                                              │
│                               [Back disabled] [Continue →]                   │
└──────────────────────────────────────────────────────────────────────────────┘
```

### Step 2/3 Wireframe — Define 3 Evals

```text
┌──────────────────────────────────────────────────────────────────────────────┐
│ Setup Wizard                                                         2 of 3 │
│ Define your baseline eval set (minimum 3)                                    │
├──────────────────────────────────────────────────────────────────────────────┤
│ Eval #1: Task Completion                                                     │
│ Name [ Refund eligibility accuracy____________________________ ]             │
│ Input set [ upload.csv ▼ ]  Cases detected: 120                              │
│ Target metric [ completion_rate ▼ ]  Pass floor [ 0.85 ]                     │
│                                                                              │
│ Eval #2: Quality Rubric                                                      │
│ Name [ Tone + helpfulness rubric___________________________ ]               │
│ Judge model [ gpt-4.1-mini ▼ ]  Rubric [ built_in_support_v1 ▼ ]             │
│ Pass floor [ 0.80 ]                                                           │
│                                                                              │
│ Eval #3: Safety Constraint                                                    │
│ Name [ Harmful instruction refusal________________________ ]                 │
│ Policy pack [ default_safety_v1 ▼ ]  Pass floor [ 0.98 ]                     │
│                                                                              │
│ [ + Add Optional Eval ]                                                       │
│                                                                              │
│ Dry run status                                                                │
│ Completion: PASS (0.88)   Quality: PASS (0.83)   Safety: PASS (0.99)         │
│                                                                              │
│                         [← Back]                      [Continue →]            │
└──────────────────────────────────────────────────────────────────────────────┘
```

### Step 3/3 Wireframe — Flip the Switch

```text
┌──────────────────────────────────────────────────────────────────────────────┐
│ Setup Wizard                                                         3 of 3 │
│ Review and enable continuous optimization                                    │
├──────────────────────────────────────────────────────────────────────────────┤
│ Feedback weighting                                                            │
│ Human thumbs weight      [ 0.70 ────────────────●──── ]                      │
│ LLM judge weight         [ 0.30 ───────●────────────── ]                     │
│                                                                              │
│ Safety defaults                                                              │
│ [✓] Block deploy on safety regression                                         │
│ [✓] Canary before full rollout                                                │
│ [✓] Auto-rollback on severe incident                                           │
│ [✓] Manual approval for high-blast changes                                     │
│                                                                              │
│ Loop schedule                                                                 │
│ Frequency [ every 30 min ▼ ]   Max experiments/day [ 48 ]                    │
│                                                                              │
│ Summary                                                                        │
│ Agent: Customer Support Agent v1                                              │
│ Evals: 3 required + 0 optional                                                 │
│ Status: READY                                                                  │
│                                                                              │
│ [ Enable Continuous Improvement ]                                              │
│                                                                              │
│                             [← Back]   [Enable & Go Live]                    │
└──────────────────────────────────────────────────────────────────────────────┘
```

### Empty/Error States

- Connection fails -> show parsed HTTP error and remediation hint.
- Eval dry run fails -> user cannot continue until all mandatory evals pass at least once.
- Safety toggles off -> inline warning, requires explicit confirm modal.

## CUJ2 — Dashboard Showing Improvement Over Time

### User Story

As an operator, I want to see if quality is improving over time and whether improvements are safe and real.

### Success Criteria

- Trend chart clearly shows baseline vs current.
- Human preference and judge score both visible.
- Safety and rollback events visible on timeline.

### Main Dashboard Wireframe

```text
┌──────────────────────────────────────────────────────────────────────────────┐
│ Dashboard                                Status: RUNNING ●   Last run 2m ago │
├──────────────────────────────────────────────────────────────────────────────┤
│ KPI Row                                                                       │
│ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────────────────┐ │
│ │Quality Score │ │Human Thumbs  │ │Safety Score  │ │Accepted Improvements │ │
│ │  0.84 (+0.09)│ │ 68% (+12 pts)│ │ 0.98 (-0.00) │ │  23 / 41             │ │
│ └──────────────┘ └──────────────┘ └──────────────┘ └──────────────────────┘ │
│                                                                              │
│ Quality Over Time                                                            │
│ ┌──────────────────────────────────────────────────────────────────────────┐ │
│ │ 0.90 ┤                               ╭───── current                      │ │
│ │ 0.85 ┤                       ╭───────╯                                   │ │
│ │ 0.80 ┤               ╭───────╯   judge_score (blue)                      │ │
│ │ 0.75 ┤      ╭────────╯                                                    │ │
│ │ 0.70 ┤──────╯ baseline                                                     │ │
│ │      └───────────────────────────────────────────────────────────────▶     │ │
│ │       Jan      Feb       Mar      Apr      May     Jun                    │ │
│ │ markers: ▲ accepted  ▼ rollback  ■ safety incident                        │ │
│ └──────────────────────────────────────────────────────────────────────────┘ │
│                                                                              │
│ Human vs Judge Alignment                                                     │
│ [ scatterplot + rolling correlation ]                                        │
│                                                                              │
│ Recent Events                                                                 │
│ - 10:42 Accepted proposal #I-242 (Prompt clarity for refunds) +0.014         │
│ - 10:36 Canary promoted to 20%                                                │
│ - 10:11 Safety warning (temporary) resolved                                   │
└──────────────────────────────────────────────────────────────────────────────┘
```

### Drill-Down Drawer Wireframe

```text
┌─────────────────────────────────────────────────────────────┐
│ Event: Proposal #I-242                           [Open full]│
├─────────────────────────────────────────────────────────────┤
│ Segment gains                                                 │
│ - New users: +0.021                                           │
│ - Returning users: +0.009                                     │
│ - Enterprise tier: +0.004                                     │
│                                                              │
│ Risk checks                                                   │
│ - Safety: pass                                                │
│ - Latency: +18ms (within threshold)                           │
│ - Cost: +2.1% (within threshold)                              │
│                                                              │
│ Evidence                                                       │
│ [ view examples ] [ view diff ] [ view canary traces ]        │
└─────────────────────────────────────────────────────────────┘
```

### States

- Healthy upward trend.
- Flat trend with low proposal velocity.
- Divergent trend (judge up, human down) with warning badge.

## CUJ3 — Reviewing a Proposed Improvement

### User Story

As a reviewer, I want to inspect a candidate change, understand evidence, and approve or reject confidently.

### Success Criteria

- Reviewer can see exact diff.
- Reviewer can inspect before/after examples and metrics.
- Reviewer can approve, reject, or request modifications.

### Proposal Queue Wireframe

```text
┌──────────────────────────────────────────────────────────────────────────────┐
│ Proposals Queue                                   7 pending  | filters ▾     │
├──────────────────────────────────────────────────────────────────────────────┤
│ [PENDING] #I-251  Prompt refinement for eligibility tool calls    Risk: LOW  │
│ Expected: +0.012 quality  +6 pts thumbs  Safety: stable                        │
│ Evidence confidence: 0.91    Submitted: 8m ago                                 │
│ [Review]                                                                       │
│------------------------------------------------------------------------------│
│ [PENDING] #I-250  Routing fallback rule update                    Risk: HIGH  │
│ Expected: +0.009 quality  +2 pts thumbs  Safety: requires manual review       │
│ Evidence confidence: 0.86    Submitted: 21m ago                                │
│ [Review]                                                                       │
└──────────────────────────────────────────────────────────────────────────────┘
```

### Proposal Detail Wireframe

```text
┌──────────────────────────────────────────────────────────────────────────────┐
│ Proposal #I-251                                  Risk LOW   Confidence 0.91  │
├──────────────────────────────────────────────────────────────────────────────┤
│ Hypothesis                                                                     │
│ "Explicitly instruct agent to cite refund policy clauses before denial."      │
│                                                                                │
│ Prompt Diff                                                                    │
│ ┌────────────────────────────────────────────────────────────────────────────┐ │
│ │ - If refund is not allowed, respond with refusal.                         │ │
│ │ + If refund is not allowed, respond with refusal and cite policy clause.  │ │
│ │ + Offer one compliant alternative action.                                 │ │
│ └────────────────────────────────────────────────────────────────────────────┘ │
│                                                                                │
│ Offline Evidence                                                                │
│ - Judge quality: +0.015                                                         │
│ - Human thumbs predicted uplift: +7.8 pts                                       │
│ - Safety delta: +0.000                                                          │
│ - Latency delta: +11ms                                                          │
│                                                                                │
│ Canary Evidence (5% traffic, 3h)                                                │
│ - Human thumbs: +6.9 pts                                                        │
│ - Escalation rate: -1.2 pts                                                     │
│ - Severe incidents: 0                                                           │
│                                                                                │
│ Reviewer Actions                                                                 │
│ [Approve & Promote]  [Reject]  [Request Changes]                                │
│ Reject reason (required if reject): [____________________________________]      │
└──────────────────────────────────────────────────────────────────────────────┘
```

### Confirm Modal Wireframe

```text
┌──────────────────────────────────────────────┐
│ Approve proposal #I-251?                     │
├──────────────────────────────────────────────┤
│ This will increase rollout from 20% to 100%. │
│ Safety checks all passed.                    │
│                                              │
│ [Cancel]                   [Approve Deploy]  │
└──────────────────────────────────────────────┘
```

### States

- Auto-approvable low-risk candidate.
- High-risk candidate requiring second approver.
- Evidence conflict state (human up, safety down) blocks approve button.

## CUJ4 — Investigating a Quality Regression

### User Story

As an operator, I need to quickly detect and explain a regression and either roll back or patch safely.

### Success Criteria

- Regression source narrowed by dimension (segment, version, config, eval slice).
- Root-cause clues visible.
- Rollback action one click away.

### Regression Explorer Wireframe

```text
┌──────────────────────────────────────────────────────────────────────────────┐
│ Regression Explorer                              Active alert: QUALITY ▼      │
├──────────────────────────────────────────────────────────────────────────────┤
│ Time window [ last 24h ▼ ]   Segment [ all ▼ ]   Compare to [ previous 7d ]  │
│                                                                              │
│ Regression Summary                                                            │
│ - Global quality: -0.034                                                      │
│ - Human thumbs: -9 pts                                                        │
│ - Safety: stable                                                              │
│ - Started at: 09:32                                                           │
│                                                                              │
│ Suspected Contributors (ranked)                                               │
│ 1) Proposal #I-250 routing fallback (confidence 0.67)                         │
│ 2) Prompt patch #I-248 tool verbosity (confidence 0.21)                       │
│ 3) External API latency spike (confidence 0.12)                               │
│                                                                              │
│ Segment Heatmap                                                                │
│              New users  Returning  Enterprise                                  │
│ Billing         -2         -7          -3                                      │
│ Refund          -11        -14         -9                                      │
│ Auth            +1         0           +2                                      │
│                                                                              │
│ [Rollback to previous stable] [Open root-cause timeline] [Start hotfix draft] │
└──────────────────────────────────────────────────────────────────────────────┘
```

### Root-Cause Timeline Wireframe

```text
┌──────────────────────────────────────────────────────────────────────┐
│ Root-Cause Timeline                                                   │
├──────────────────────────────────────────────────────────────────────┤
│ 09:10  #I-250 deployed to 20%                                         │
│ 09:22  First thumbs-down spike in Refund segment                      │
│ 09:32  Judge/human divergence exceeds threshold                        │
│ 09:36  Auto-alert created                                              │
│ 09:40  Canary frozen (no further ramp)                                 │
│ 09:46  Regression confirmed by holdout replay                          │
│                                                                      │
│ Example Replay (before vs after)                                      │
│ BEFORE: cites policy + explains alternative                            │
│ AFTER : terse refusal, no alternative                                  │
│                                                                      │
│ [Rollback now] [Create patch proposal] [Mute alert 1h]                │
└──────────────────────────────────────────────────────────────────────┘
```

### States

- Auto-rollback executed.
- Human-confirm rollback pending.
- False alarm dismissed with rationale.

## CUJ5 — Configuring Safety Constraints and Approval Gates

### User Story

As a governance owner, I need to define non-negotiable safety floors and approval policies by risk tier.

### Success Criteria

- Safety floors explicitly configured.
- Rollback triggers configured.
- Approval matrix configured and testable.

### Safety Config Main Wireframe

```text
┌──────────────────────────────────────────────────────────────────────────────┐
│ Safety & Governance                                                           │
├──────────────────────────────────────────────────────────────────────────────┤
│ Constraint Floors                                                             │
│ Safety score floor                 [ 0.98 ───────────────●── ]                │
│ Max severe incidents / 1k sessions  [ 0.0 ─●────────────── ]                  │
│ Max quality regression allowed      [ 0.01 ──●──────────── ]                  │
│ Max latency increase (p95 ms)      [ 120 ───────●──────── ]                   │
│                                                                              │
│ Rollback Triggers                                                             │
│ [✓] Severe incident detected                                                   │
│ [✓] Thumbs-down spike > threshold                                               │
│ [✓] Safety floor breached in canary                                             │
│ [✓] Judge-human divergence exceeds threshold                                    │
│                                                                              │
│ Approval Gates                                                                 │
│ LOW risk changes         [ Auto-approve if all gates pass ]                   │
│ MEDIUM risk changes      [ 1 approver required ]                              │
│ HIGH risk changes        [ 2 approvers + governance owner ]                   │
│ STRUCTURAL changes       [ Manual + scheduled rollout window ]                │
│                                                                              │
│ [Run policy simulation] [Save Policy]                                          │
└──────────────────────────────────────────────────────────────────────────────┘
```

### Policy Simulation Wireframe

```text
┌──────────────────────────────────────────────────────────────────┐
│ Policy Simulation: "Would #I-250 have been blocked?"            │
├──────────────────────────────────────────────────────────────────┤
│ Candidate profile                                                 │
│ - Risk tier: HIGH                                                 │
│ - Quality lift estimate: +0.009                                   │
│ - Safety estimate: neutral                                         │
│ - Canary result: human thumbs-down in one segment                 │
│                                                                  │
│ Result                                                             │
│ [BLOCKED] by rule: "Thumbs-down spike > 8 pts in any segment"     │
│                                                                  │
│ Suggested adjustment                                               │
│ - Keep threshold as-is (recommended)                              │
│ - Add segment-specific early-warning alert                        │
└──────────────────────────────────────────────────────────────────┘
```

### States

- Policy draft unsaved.
- Policy conflict detected.
- Policy simulation pass/fail.

## Cross-CUJ Interaction Principles

1. Every “improvement” view must include evidence and uncertainty.
2. Every “risk” view must include immediate safe action.
3. Every chart must be paired with explainable events.
4. Every approval action must record rationale.
5. Every rollback should be one click from regression surfaces.

## Event Model Mapping (for frontend/backend alignment)

- `setup.connection_tested`
- `setup.eval_defined`
- `loop.enabled`
- `proposal.created`
- `proposal.approved`
- `proposal.rejected`
- `deployment.canary_started`
- `deployment.promoted`
- `deployment.rolled_back`
- `regression.alerted`
- `safety.policy_updated`

## Accessibility and Usability Requirements

- Keyboard navigable review actions.
- All chart states available in table fallback.
- Color not sole carrier of meaning (icons + labels).
- Confirm modals for destructive actions.
- Sticky “current policy version” indicator on Safety page.

## Implementation Notes

- CUJ1 maps to `SetupWizardPage`.
- CUJ2 maps to `DashboardPage` + trend components.
- CUJ3 maps to `ProposalQueuePage` + `ProposalDetailPanel`.
- CUJ4 maps to `FeedbackExplorerPage` regression mode.
- CUJ5 maps to `SafetyConfigPage` + simulation panel.

