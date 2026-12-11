from fastapi.testclient import TestClient

from src.app.main import app
from src.app import config, db


def _client(tmp_path, monkeypatch):
    test_db = tmp_path / "api.db"

    monkeypatch.setattr(
        config,
        "DB_PATH",
        test_db,
    )

    monkeypatch.setattr(
        db,
        "DB_PATH",
        test_db,
    )

    db.init_db()

    return TestClient(app)


def test_api_and_five_core_scenarios(
    tmp_path,
    monkeypatch,
):
    client = _client(
        tmp_path,
        monkeypatch,
    )

    sid = "api-demo"

    r = client.post(
        "/chat",
        json={
            "session_id": sid,
            "message": "Register RM700",
        },
    )

    assert r.status_code == 200
    assert r.json()["action_status"] == "SUCCESS"

    r = client.post(
        "/chat",
        json={
            "session_id": sid,
            "message": (
                "It has moderate foxing "
                "and a torn folio"
            ),
        },
    )

    assert r.json()["action_status"] == "SUCCESS"

    r = client.post(
        "/chat",
        json={
            "session_id": sid,
            "message": "What is the status?",
        },
    )

    assert r.json()["current_state"] == (
        "CONDITION_ASSESSED"
    )

    assert r.json()["manuscript_id"] == "RM-700"

    r = client.post(
        "/chat",
        json={
            "session_id": sid,
            "message": "Create a treatment plan",
        },
    )

    assert r.json()["action_status"] == (
        "PENDING_APPROVAL"
    )

    r = client.post(
        "/chat",
        json={
            "session_id": sid,
            "message": "Approve the treatment plan",
        },
    )

    assert r.json()["action_status"] == "SUCCESS"

    r = client.post(
        "/chat",
        json={
            "session_id": sid,
            "message": "Start treatment",
        },
    )

    assert r.json()["action_status"] == "SUCCESS"

    r = client.post(
        "/chat",
        json={
            "session_id": sid,
            "message": "Complete treatment",
        },
    )

    assert r.json()["action_status"] == "SUCCESS"

    assert r.json()["current_state"] == (
        "TREATMENT_COMPLETED"
    )


def test_negative_invalid_operation(
    tmp_path,
    monkeypatch,
):
    client = _client(
        tmp_path,
        monkeypatch,
    )

    sid = "negative"

    client.post(
        "/chat",
        json={
            "session_id": sid,
            "message": "Register RM701",
        },
    )

    r = client.post(
        "/chat",
        json={
            "session_id": sid,
            "message": "Complete treatment",
        },
    )

    body = r.json()

    assert body["action_status"] == "REJECTED"

    assert (
        "not currently in progress"
        in body["response"]
    )


def test_health_endpoint(
    tmp_path,
    monkeypatch,
):
    client = _client(
        tmp_path,
        monkeypatch,
    )

    r = client.get("/health")

    assert r.status_code == 200

    assert r.json()["status"] == "ok"

    assert (
        r.json()["service"]
        == "ManuscriptCare"
    )


def test_api_validation_returns_structured_error(
    tmp_path,
    monkeypatch,
):
    client = _client(
        tmp_path,
        monkeypatch,
    )

    r = client.post(
        "/chat",
        json={
            "session_id": "validation",
            "message": "",
        },
    )

    assert r.status_code == 422

    body = r.json()

    assert (
        body["action_status"]
        == "REJECTED"
    )

    assert (
        "validation"
        in body["message"].lower()
    )


def test_api_status_unknown_manuscript_is_graceful(
    tmp_path,
    monkeypatch,
):
    client = _client(
        tmp_path,
        monkeypatch,
    )

    r = client.get(
        "/manuscripts/RM999"
    )

    assert r.status_code == 200

    assert (
        r.json()["action_status"]
        == "FAILED"
    )


def test_api_chat_rejects_missing_session_id(
    tmp_path,
    monkeypatch,
):
    client = _client(
        tmp_path,
        monkeypatch,
    )

    r = client.post(
        "/chat",
        json={
            "message": "Register RM702"
        },
    )

    assert r.status_code == 422