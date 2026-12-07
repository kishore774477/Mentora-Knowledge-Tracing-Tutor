from fastapi.testclient import TestClient
from mentora.server import create_app


def make_client():
    return TestClient(create_app(precompute=False))


def test_meta_lists_concepts():
    client = make_client()
    r = client.get("/api/meta")
    assert r.status_code == 200
    assert len(r.json()["concepts"]) == 14


def test_full_session_flow():
    client = make_client()
    session_id = client.post("/api/session/new").json()["session_id"]

    q = client.get(f"/api/session/{session_id}/next_question").json()
    assert q["done"] is False
    question_id = q["question"]["id"]

    hint = client.post(f"/api/session/{session_id}/hint").json()
    assert hint["available"] is True
    assert hint["hint_level"] == 1

    ans = client.post(f"/api/session/{session_id}/answer", json={"answer": "nonsense"}).json()
    assert "correct" in ans

    state = client.get(f"/api/session/{session_id}/state").json()
    assert state["n_attempts"] == 1
    assert state["current_question_id"] is None


def test_unknown_session_is_404():
    client = make_client()
    r = client.get("/api/session/doesnotexist/state")
    assert r.status_code == 404


def test_reveal_without_active_question_is_400():
    client = make_client()
    session_id = client.post("/api/session/new").json()["session_id"]
    r = client.post(f"/api/session/{session_id}/reveal")
    assert r.status_code == 400


def test_sweep_endpoint():
    client = make_client()
    r = client.get("/api/sweep")
    assert r.status_code == 200
    body = r.json()
    assert body["bkt_brier_score"] < body["naive_baseline_brier_score"]
