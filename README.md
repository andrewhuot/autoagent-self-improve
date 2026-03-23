# AutoAgent: Recursively Self-Improving Agents

A system that makes AI agents continuously better through automated evaluation and human feedback. Point it at an agent, define what "good" looks like, turn it on — and watch quality improve over time.

## The Core Idea

Two feedback signals drive improvement:

1. **LLM-as-Judge** — automated scoring of agent outputs (did it do the job?)
2. **Human Preference** — thumbs up/down from real users (did the human like it?)

These feed a continuous optimization loop:

```
Agent handles tasks → Gets scored (LLM judge + human thumbs up/down)
    → System analyzes patterns (what configs correlate with positive feedback?)
    → System proposes improvements (prompt rewrites, tool changes, parameter tuning)
    → System tests improvements against held-out eval set
    → If improvement passes safety + quality gates → deploy
    → Repeat forever
```

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Frontend (React)                      │
│  Dashboard │ Proposals │ Feedback │ Safety │ Setup       │
└──────────────────────┬──────────────────────────────────┘
                       │ REST API
┌──────────────────────┴──────────────────────────────────┐
│                   Backend (FastAPI)                       │
│                                                          │
│  ┌─────────────────────────────────────────────────┐    │
│  │            Optimization Engine                    │    │
│  │                                                   │    │
│  │  Feedback    Proposal     A/B      Safety  LLM    │    │
│  │  Analyzer → Generator → Tester → Gate  → Judge   │    │
│  │      ↑                                    │       │    │
│  │      └──── Improvement Memory ←───────────┘       │    │
│  └─────────────────────────────────────────────────┘    │
│                                                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │   Scheduler   │  │   REST API   │  │    Models     │  │
│  │  (continuous)  │  │  (FastAPI)   │  │ (SQLAlchemy)  │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
└─────────────────────────────────────────────────────────┘
```

## Quick Start

### Docker (recommended)

```bash
docker compose up --build
```

Backend at http://localhost:8000, frontend at http://localhost:5173.

### Local Development

```bash
# Backend
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Seed demo data
curl -X POST http://localhost:8000/api/seed

# Frontend (separate terminal)
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

## Key Features

### Optimization Engine
- **Feedback Analyzer** — statistical pattern analysis on human preferences and LLM scores. Computes trends, correlations, and actionable recommendations
- **Proposal Generator** — rule-based + LLM-powered improvement proposals. Analyzes what's working and what isn't, generates concrete config changes
- **A/B Tester** — bootstrap-based statistical testing of improvements against baselines. Ensures changes are genuinely better, not noise
- **Safety Gate** — 7-check safety system: quality floor, safety floor, no-regression, statistical significance, minimum eval cases, auto-deploy eligibility, per-case regression limits
- **LLM Judge** — 5-dimension scoring (quality, helpfulness, safety, accuracy, coherence) with heuristic fallback when no LLM API is configured
- **Improvement Memory** — tracks what was tried and what worked, preventing repeated failures and reinforcing successful patterns

### Dashboard
- **Overview** — all agents at a glance with quality scores and trends
- **Agent Dashboard** — quality-over-time chart, recent improvements, pending proposals, feedback summary, safety status
- **Feedback Explorer** — approval trends, dimension scores, pattern analysis, manual feedback submission
- **Proposal Review** — approve/reject queue with config diffs, predicted impact, risk assessment
- **Safety Config** — configurable floors, auto-deploy rules, rollback triggers
- **Setup Wizard** — 3-step agent onboarding (add agent → define evals → configure safety)

### Continuous Improvement
- **Scheduler** — runs optimization cycles automatically with configurable intervals
- **Daily experiment limits** — prevents runaway optimization
- **Auto-deploy** — optional automatic deployment for low-risk, high-confidence improvements
- **Rollback** — one-click rollback of any deployed improvement

## API Endpoints

| Endpoint | Description |
|----------|-------------|
| `POST /api/agents` | Register an agent for optimization |
| `POST /api/feedback` | Submit human preference or LLM judge score |
| `GET /api/dashboard/{id}` | Agent dashboard with quality history |
| `GET /api/experiments?agent_id=X` | List experiments for an agent |
| `POST /api/experiments/{id}/approve` | Approve a proposed improvement |
| `POST /api/optimization/start/{id}` | Start continuous optimization |
| `POST /api/optimization/cycle/{id}` | Run single optimization cycle |
| `GET /api/feedback/analysis/{id}` | Get feedback pattern analysis |
| `PUT /api/safety/{id}` | Configure safety constraints |
| `POST /api/seed` | Load demo data |

## Project Structure

```
backend/
  app/
    api/          # REST endpoints (FastAPI routers)
    engine/       # Core optimization engine
      feedback_analyzer.py    # Pattern analysis on feedback signals
      proposal_generator.py   # LLM-based improvement proposals
      ab_tester.py           # Statistical A/B testing
      safety_gate.py         # Safety constraint enforcement
      llm_judge.py           # Automated quality scoring
      optimization_loop.py   # The core observe→analyze→propose→test→deploy loop
      improvement_memory.py  # Knowledge of what worked
    models/       # SQLAlchemy database models
    scheduler/    # Continuous improvement scheduling
  tests/          # 88 tests covering engine + API

frontend/
  src/
    pages/        # Dashboard, Feedback, Experiments, Proposals, Safety, Setup
    components/   # QualityBadge, TrendArrow, StatusBadge, ConfigDiff
    hooks/        # useApi custom hook
    lib/          # API client, demo data
```

## Documentation

| Document | Description |
|----------|-------------|
| [ARCHITECTURE.md](ARCHITECTURE.md) | Master design document — agent tree model, L1-L5 optimization hierarchy |
| [SOTA_REVIEW.md](SOTA_REVIEW.md) | 2,000-line research synthesis of optimization approaches |
| [NOVEL_CONTRIBUTIONS.md](NOVEL_CONTRIBUTIONS.md) | Competitive positioning vs DSPy, TextGrad, ADAS, LATS, Reflexion |
| [STORYBOARD.md](STORYBOARD.md) | 5 critical user journeys with wireframes |
| [DEMO_GUIDE.md](DEMO_GUIDE.md) | Step-by-step demo walkthrough |
| [EVALUATION_FRAMEWORK.md](EVALUATION_FRAMEWORK.md) | Multi-layer eval stack design |
| [V4_PROPOSAL.md](V4_PROPOSAL.md) | Next-gen architecture proposal |
| [IMPLEMENTATION_ROADMAP.md](IMPLEMENTATION_ROADMAP.md) | Phased upgrade plan |

## Research Foundation

Built on 12,000+ lines of prior research analyzing state-of-the-art approaches:

- **DSPy** — programmatic prompt optimization
- **TextGrad** — textual backpropagation for non-differentiable systems
- **ADAS** — automated design of agentic systems
- **LATS/MCTS** — Monte Carlo tree search for agent optimization
- **Reflexion** — self-reflection and iterative refinement
- **OPRO** — LLMs as optimizers
- **NSGA-II/III** — multi-objective Pareto optimization
- **Thompson Sampling** — bandit-based experiment allocation

## Design Principles

1. **Simple to use** — point at an agent, define evals, turn on
2. **Profoundly impactful** — real measurable improvement in agent quality
3. **Safe** — never deploys a change that degrades safety metrics
4. **Observable** — every change is explainable with evidence
5. **Start simple** — v1 optimizes prompts and parameters; future versions add tools/routing/architecture

## Tests

```bash
cd backend
source .venv/bin/activate
python -m pytest tests/ -v
```

88 tests covering the full engine, API, and scheduler.
