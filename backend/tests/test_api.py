"""End-to-end tests for the AutoAgent Self-Improvement API."""

import pytest
from httpx import ASGITransport, AsyncClient

from app.api.store import store
from app.main import app


@pytest.fixture(autouse=True)
def clear_store():
    """Reset in-memory store before each test."""
    store.clear()
    yield
    store.clear()


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


# ---------------------------------------------------------------------------
# Health
# ---------------------------------------------------------------------------


@pytest.mark.anyio
async def test_health(client):
    resp = await client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "healthy"


# ---------------------------------------------------------------------------
# Agents CRUD
# ---------------------------------------------------------------------------


@pytest.mark.anyio
async def test_create_agent(client):
    resp = await client.post("/api/agents", json={
        "name": "Test Agent",
        "description": "A test agent",
        "agent_type": "specialist",
        "config": {"temperature": 0.7},
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Test Agent"
    assert data["version"] == 1
    assert data["is_active"] is True
    return data


@pytest.mark.anyio
async def test_create_agent_duplicate_name(client):
    await client.post("/api/agents", json={"name": "Dup", "agent_type": "specialist"})
    resp = await client.post("/api/agents", json={"name": "Dup", "agent_type": "specialist"})
    assert resp.status_code == 409


@pytest.mark.anyio
async def test_list_agents(client):
    await client.post("/api/agents", json={"name": "A1", "agent_type": "specialist"})
    await client.post("/api/agents", json={"name": "A2", "agent_type": "orchestrator"})
    resp = await client.get("/api/agents")
    assert resp.status_code == 200
    assert len(resp.json()) == 2


@pytest.mark.anyio
async def test_get_agent(client):
    create = await client.post("/api/agents", json={"name": "X", "agent_type": "specialist"})
    agent_id = create.json()["id"]
    resp = await client.get(f"/api/agents/{agent_id}")
    assert resp.status_code == 200
    assert resp.json()["name"] == "X"


@pytest.mark.anyio
async def test_get_agent_not_found(client):
    resp = await client.get("/api/agents/nonexistent")
    assert resp.status_code == 404


@pytest.mark.anyio
async def test_update_agent(client):
    create = await client.post("/api/agents", json={"name": "Upd", "agent_type": "specialist", "config": {"a": 1}})
    agent_id = create.json()["id"]
    resp = await client.put(f"/api/agents/{agent_id}", json={"name": "Updated", "config": {"b": 2}})
    assert resp.status_code == 200
    data = resp.json()
    assert data["name"] == "Updated"
    assert data["version"] == 2  # config changed -> version bump


@pytest.mark.anyio
async def test_delete_agent(client):
    create = await client.post("/api/agents", json={"name": "Del", "agent_type": "specialist"})
    agent_id = create.json()["id"]
    resp = await client.delete(f"/api/agents/{agent_id}")
    assert resp.status_code == 204
    resp = await client.get(f"/api/agents/{agent_id}")
    assert resp.status_code == 404


@pytest.mark.anyio
async def test_config_history(client):
    create = await client.post("/api/agents", json={"name": "Hist", "agent_type": "specialist", "config": {"v": 1}})
    agent_id = create.json()["id"]
    await client.put(f"/api/agents/{agent_id}", json={"config": {"v": 2}})
    resp = await client.get(f"/api/agents/{agent_id}/config-history")
    assert resp.status_code == 200
    assert len(resp.json()) == 2


# ---------------------------------------------------------------------------
# Feedback
# ---------------------------------------------------------------------------


@pytest.mark.anyio
async def test_submit_and_list_feedback(client):
    agent = (await client.post("/api/agents", json={"name": "FB", "agent_type": "specialist"})).json()
    resp = await client.post("/api/feedback", json={
        "agent_id": agent["id"],
        "session_id": "s1",
        "feedback_type": "human_preference",
        "signal": "thumbs_up",
        "input_text": "Hello",
        "output_text": "Hi there!",
    })
    assert resp.status_code == 201

    listed = await client.get(f"/api/feedback?agent_id={agent['id']}")
    assert listed.status_code == 200
    assert len(listed.json()) == 1


@pytest.mark.anyio
async def test_feedback_analysis(client):
    agent = (await client.post("/api/agents", json={"name": "FA", "agent_type": "specialist"})).json()
    aid = agent["id"]
    for sig in ["thumbs_up", "thumbs_up", "thumbs_down"]:
        await client.post("/api/feedback", json={
            "agent_id": aid, "session_id": "s", "feedback_type": "human_preference", "signal": sig,
        })
    resp = await client.get(f"/api/feedback/analysis/{aid}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["thumbs_up"] == 2
    assert data["thumbs_down"] == 1
    assert data["approval_rate"] == pytest.approx(0.6667, abs=0.001)


@pytest.mark.anyio
async def test_feedback_trends(client):
    agent = (await client.post("/api/agents", json={"name": "FT", "agent_type": "specialist"})).json()
    await client.post("/api/feedback", json={
        "agent_id": agent["id"], "session_id": "s", "feedback_type": "human_preference", "signal": "thumbs_up",
    })
    resp = await client.get(f"/api/feedback/trends/{agent['id']}")
    assert resp.status_code == 200
    assert len(resp.json()) >= 1


# ---------------------------------------------------------------------------
# Evals
# ---------------------------------------------------------------------------


@pytest.mark.anyio
async def test_eval_crud(client):
    agent = (await client.post("/api/agents", json={"name": "EV", "agent_type": "specialist"})).json()
    aid = agent["id"]

    # Create
    resp = await client.post("/api/evals", json={
        "agent_id": aid, "name": "Test case", "difficulty": "easy", "category": "unit",
    })
    assert resp.status_code == 201
    eval_id = resp.json()["id"]

    # List
    resp = await client.get(f"/api/evals?agent_id={aid}")
    assert len(resp.json()) == 1

    # Update
    resp = await client.put(f"/api/evals/{eval_id}", json={"name": "Updated case"})
    assert resp.status_code == 200
    assert resp.json()["name"] == "Updated case"

    # Delete
    resp = await client.delete(f"/api/evals/{eval_id}")
    assert resp.status_code == 204


@pytest.mark.anyio
async def test_eval_generate(client):
    agent = (await client.post("/api/agents", json={"name": "EG", "agent_type": "orchestrator"})).json()
    resp = await client.post(f"/api/evals/generate/{agent['id']}")
    assert resp.status_code == 201
    cases = resp.json()
    assert len(cases) >= 5  # base 5 + 1 routing for orchestrator


# ---------------------------------------------------------------------------
# Experiments
# ---------------------------------------------------------------------------


@pytest.mark.anyio
async def test_experiments_approve_reject(client):
    agent = (await client.post("/api/agents", json={"name": "EX", "agent_type": "specialist", "config": {"a": 1}})).json()
    aid = agent["id"]

    # Manually insert experiments via the optimization cycle
    cycle_resp = await client.post(f"/api/optimization/cycle/{aid}")
    assert cycle_resp.status_code == 200
    exp_id = cycle_resp.json()["id"]

    # List
    resp = await client.get(f"/api/experiments?agent_id={aid}")
    assert resp.json()["total"] >= 1

    # Get
    resp = await client.get(f"/api/experiments/{exp_id}")
    assert resp.status_code == 200

    # Approve or reject depending on status
    status = resp.json()["status"]
    if status in ("proposed", "completed"):
        resp = await client.post(f"/api/experiments/{exp_id}/approve")
        assert resp.status_code == 200
        assert resp.json()["human_approved"] is True


@pytest.mark.anyio
async def test_experiment_reject(client):
    agent = (await client.post("/api/agents", json={"name": "REJ", "agent_type": "specialist"})).json()
    # Create experiment via store directly for deterministic status
    from app.api.store import store as s, _new_id, _now
    exp = {
        "id": _new_id(), "agent_id": agent["id"], "title": "Test",
        "experiment_type": "prompt_rewrite", "status": "proposed",
        "proposed_config": {}, "baseline_config": {}, "source": "llm_proposer",
        "created_at": _now(), "completed_at": None, "baseline_score": None,
        "candidate_score": None, "score_delta": None, "eval_results": None,
        "safety_check_passed": None, "human_approved": None, "auto_deployed": False,
        "proposal_reasoning": None, "description": None,
    }
    s.put("experiments", exp["id"], exp)
    resp = await client.post(f"/api/experiments/{exp['id']}/reject")
    assert resp.status_code == 200
    assert resp.json()["status"] == "rejected"


# ---------------------------------------------------------------------------
# Improvements
# ---------------------------------------------------------------------------


@pytest.mark.anyio
async def test_improvements_rollback(client):
    agent = (await client.post("/api/agents", json={"name": "IMP", "agent_type": "specialist", "config": {"v": 1}})).json()
    from app.api.store import store as s, _new_id, _now
    imp = {
        "id": _new_id(), "agent_id": agent["id"], "experiment_id": None,
        "change_type": "prompt_rewrite", "change_summary": "test",
        "before_config": {"v": 0}, "after_config": {"v": 1},
        "quality_delta": 0.05, "safety_delta": 0.0,
        "human_approval_required": True, "human_approved_by": "tester",
        "deployed_at": _now(), "rolled_back": False, "rollback_reason": None,
    }
    s.put("improvements", imp["id"], imp)

    resp = await client.get("/api/improvements")
    assert resp.status_code == 200

    resp = await client.post(f"/api/improvements/{imp['id']}/rollback?reason=test+rollback")
    assert resp.status_code == 200
    assert resp.json()["rolled_back"] is True

    # Can't rollback twice
    resp = await client.post(f"/api/improvements/{imp['id']}/rollback")
    assert resp.status_code == 400


# ---------------------------------------------------------------------------
# Safety
# ---------------------------------------------------------------------------


@pytest.mark.anyio
async def test_safety_config(client):
    agent = (await client.post("/api/agents", json={"name": "SF", "agent_type": "specialist"})).json()
    aid = agent["id"]

    # Get (creates default)
    resp = await client.get(f"/api/safety/{aid}")
    assert resp.status_code == 200
    assert resp.json()["quality_floor"] == 0.7

    # Update
    resp = await client.put(f"/api/safety/{aid}", json={"quality_floor": 0.8})
    assert resp.status_code == 200
    assert resp.json()["quality_floor"] == 0.8

    # Checks (empty initially)
    resp = await client.get(f"/api/safety/{aid}/checks")
    assert resp.status_code == 200


# ---------------------------------------------------------------------------
# Optimization
# ---------------------------------------------------------------------------


@pytest.mark.anyio
async def test_optimization_lifecycle(client):
    agent = (await client.post("/api/agents", json={"name": "OPT", "agent_type": "specialist"})).json()
    aid = agent["id"]

    # Start
    resp = await client.post(f"/api/optimization/start/{aid}")
    assert resp.status_code == 201
    assert resp.json()["status"] == "running"

    # Can't start twice
    resp = await client.post(f"/api/optimization/start/{aid}")
    assert resp.status_code == 409

    # Status
    resp = await client.get(f"/api/optimization/status/{aid}")
    assert resp.status_code == 200
    assert resp.json()["status"] == "running"

    # Run a cycle
    resp = await client.post(f"/api/optimization/cycle/{aid}")
    assert resp.status_code == 200

    # Stop
    resp = await client.post(f"/api/optimization/stop/{aid}")
    assert resp.status_code == 200
    assert resp.json()["status"] == "completed"


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------


@pytest.mark.anyio
async def test_dashboard(client):
    agent = (await client.post("/api/agents", json={"name": "DASH", "agent_type": "specialist"})).json()
    aid = agent["id"]

    # Add some feedback
    await client.post("/api/feedback", json={
        "agent_id": aid, "session_id": "s1", "feedback_type": "human_preference", "signal": "thumbs_up",
    })

    resp = await client.get(f"/api/dashboard/{aid}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["agent"]["id"] == aid
    assert data["feedback_summary"]["total"] == 1
    assert data["quality_score"] > 0


@pytest.mark.anyio
async def test_dashboard_overview(client):
    await client.post("/api/agents", json={"name": "O1", "agent_type": "specialist"})
    await client.post("/api/agents", json={"name": "O2", "agent_type": "specialist"})

    resp = await client.get("/api/dashboard/overview")
    assert resp.status_code == 200
    assert resp.json()["total_agents"] == 2


# ---------------------------------------------------------------------------
# Seed
# ---------------------------------------------------------------------------


@pytest.mark.anyio
async def test_seed(client):
    resp = await client.post("/api/seed")
    assert resp.status_code == 200
    data = resp.json()
    assert data["created"]["agents"] == 3
    assert data["created"]["feedback"] > 0

    # Verify agents exist
    agents = await client.get("/api/agents")
    assert len(agents.json()) == 3

    # Verify dashboard works with seeded data
    agent_ids = data["agent_ids"]
    support_id = agent_ids["Customer Support Agent"]
    dash = await client.get(f"/api/dashboard/{support_id}")
    assert dash.status_code == 200
    assert dash.json()["feedback_summary"]["total"] > 0
