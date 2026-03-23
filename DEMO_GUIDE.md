# Demo Guide: AutoAgent Self-Improving Codex

This guide walks through a complete end-to-end demo showing:

1. Agent onboarding
2. Feedback ingestion
3. Optimization cycle execution
4. Proposal review and approval
5. Regression/safety visibility

Estimated time: `10-15 minutes`

## Prerequisites

- Python 3.11+
- Node.js 18+
- npm

## Step 1: Start Backend

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload --port 8000
```

Verify health:

```bash
curl http://localhost:8000/health
```

Expected:

```json
{"status":"ok"}
```

## Step 2: Start Frontend

Open a new terminal:

```bash
cd frontend
npm install
npm run dev
```

Open:

- `http://localhost:5173`

## Step 3: Run CUJ1 (Setup Wizard)

In the UI:

1. Go to `Setup`.
2. Enter agent name and endpoint URL.
3. Continue to eval definition.
4. Continue to safety defaults.
5. Click `Enable & Go Live`.

What happens behind the scenes:

- `POST /api/agents` creates the agent.
- Initial judge + human feedback are ingested.
- One optimization cycle is executed.
- Dashboard data is refreshed.

## Step 4: Run CUJ2 (Dashboard Improvement View)

Navigate to `Dashboard`.

Verify:

- Quality score card displays a value.
- Human thumbs rate is present.
- Safety rate is present.
- Accepted/total improvements is visible.
- Trend chart shows a quality progression line.

## Step 5: Seed Additional Feedback

Use API to simulate live traffic feedback.

Replace `<agent_id>` with the created agent id.

Judge samples:

```bash
curl -X POST http://localhost:8000/api/feedback/judge \
  -H "Content-Type: application/json" \
  -d '{"agent_id":"<agent_id>","judge_score":0.81,"config_version":"v1","task_type":"refund"}'

curl -X POST http://localhost:8000/api/feedback/judge \
  -H "Content-Type: application/json" \
  -d '{"agent_id":"<agent_id>","judge_score":0.78,"config_version":"v1","task_type":"policy"}'
```

Human samples:

```bash
curl -X POST http://localhost:8000/api/feedback/human \
  -H "Content-Type: application/json" \
  -d '{"agent_id":"<agent_id>","human_thumb":1,"config_version":"v1","task_type":"refund"}'

curl -X POST http://localhost:8000/api/feedback/human \
  -H "Content-Type: application/json" \
  -d '{"agent_id":"<agent_id>","human_thumb":-1,"config_version":"v1","task_type":"policy"}'
```

## Step 6: Execute Optimization Cycle

```bash
curl -X POST http://localhost:8000/api/experiments/run/<agent_id>
```

Expected response shape:

```json
{
  "agent_id": "...",
  "analysis_summary": {...},
  "proposal_id": "...",
  "decision": "hold|approve|deploy|rejected",
  "notes": "..."
}
```

## Step 7: Run CUJ3 (Proposal Review Queue)

In UI, open `Proposals`.

You should see proposal cards with:

- title
- hypothesis
- risk tier
- status
- `Approve` and `Reject` actions

Click `Approve` on one proposal.

Optional API confirmation:

```bash
curl http://localhost:8000/api/improvements/queue?agent_id=<agent_id>
```

## Step 8: Run CUJ4 (Regression Investigation)

In UI, open:

- `Feedback Explorer`
- `Experiments`

You can also query regressions directly:

```bash
curl http://localhost:8000/api/dashboard/regressions/<agent_id>
```

Check:

- quality deltas sorted from worst to best
- which experiment and stage caused the dip

## Step 9: Run CUJ5 (Safety Constraints/Gates)

In UI, open `Safety`.

Adjust:

- safety floor slider
- max regression slider

Then inspect safety telemetry:

```bash
curl http://localhost:8000/api/dashboard/safety/<agent_id>
```

Look for:

- overall pass rate
- individual checks with severity and thresholds

## Step 10: Verify Timeline and Trends

Run one more cycle:

```bash
curl -X POST http://localhost:8000/api/experiments/run/<agent_id>
```

Refresh UI and confirm:

- Dashboard trend points updated
- Experiment timeline includes the latest run
- Proposal queue reflects latest state

## Optional: Continuous Scheduler Demo

Run the recurring scheduler:

```bash
source .venv/bin/activate
SCHEDULER_INTERVAL_SECONDS=60 python -m app.scheduler
```

With the scheduler running, continue posting feedback and watch experiments accumulate automatically.

## Troubleshooting

Frontend cannot reach backend:

- Ensure backend is running at `http://localhost:8000`.
- Ensure `VITE_API_BASE_URL` points to backend base URL.

`404 Agent not found` errors:

- Verify correct `agent_id`.
- List agents via:

```bash
curl http://localhost:8000/api/agents
```

No proposals generated:

- Add more feedback events first.
- Run another cycle.
- Verify human and judge signals both exist.

## Demo Success Criteria

Demo is successful when all are true:

1. Setup wizard creates and activates an agent.
2. Dashboard shows non-empty metrics and trend chart.
3. Proposal queue contains at least one generated proposal.
4. Approve/reject actions update queue state.
5. Safety and regression views return data.
6. Experiment timeline reflects repeated cycle runs.
