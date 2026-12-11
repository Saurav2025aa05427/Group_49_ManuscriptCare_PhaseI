from src.app.db import init_db
from src.app.conversation import ConversationEngine


def test_multi_turn_context(tmp_path, monkeypatch):
    from src.app import config, db

    test_db = tmp_path / "conv.db"
    monkeypatch.setattr(config, "DB_PATH", test_db)
    monkeypatch.setattr(db, "DB_PATH", test_db)
    init_db()

    engine = ConversationEngine()

    r1 = engine.handle("s1", "Register RM201")
    assert r1["action_status"] == "SUCCESS"

    r2 = engine.handle("s1", "RM201 has moderate foxing")
    assert r2["action_status"] == "SUCCESS"
    assert r2["manuscript_id"] == "RM-201"

    r3 = engine.handle("s1", "What is the status?")
    assert r3["manuscript_id"] == "RM-201"
    assert "CONDITION_ASSESSED" in r3["response"]


def test_missing_context_requests_clarification(tmp_path, monkeypatch):
    from src.app import config, db

    test_db = tmp_path / "clarify.db"
    monkeypatch.setattr(config, "DB_PATH", test_db)
    monkeypatch.setattr(db, "DB_PATH", test_db)
    init_db()

    engine = ConversationEngine()
    r = engine.handle("s2", "Start treatment")

    assert r["action_status"] == "CLARIFICATION_REQUIRED"
    assert "manuscript" in r["response"].lower()


def test_unknown_manuscript_is_graceful(tmp_path, monkeypatch):
    from src.app import config, db

    test_db = tmp_path / "unknown.db"
    monkeypatch.setattr(config, "DB_PATH", test_db)
    monkeypatch.setattr(db, "DB_PATH", test_db)
    init_db()

    engine = ConversationEngine()
    r = engine.handle("s3", "What is the status of RM999")

    assert r["action_status"] == "FAILED"
    assert "register" in r["response"].lower()


def test_approve_treatment_plan_is_not_misclassified(tmp_path, monkeypatch):
    from src.app import config, db

    test_db = tmp_path / "approval.db"
    monkeypatch.setattr(config, "DB_PATH", test_db)
    monkeypatch.setattr(db, "DB_PATH", test_db)
    init_db()

    engine = ConversationEngine()

    engine.handle("s4", "Register RM301")
    engine.handle("s4", "RM301 has minor foxing")
    engine.handle("s4", "Create a treatment plan")

    r = engine.handle("s4", "Approve the treatment plan")

    assert r["intent"] == "approve_treatment"
    assert r["action_status"] == "SUCCESS"
    assert "approved" in r["response"].lower()
    assert "pending approval" not in r["response"].lower()


def test_treatment_plan_is_explicitly_pending_approval(tmp_path, monkeypatch):
    from src.app import config, db

    test_db = tmp_path / "pending.db"
    monkeypatch.setattr(config, "DB_PATH", test_db)
    monkeypatch.setattr(db, "DB_PATH", test_db)
    init_db()

    engine = ConversationEngine()
    engine.handle("s5", "Register RM302")
    engine.handle("s5", "RM302 has moderate foxing")

    r = engine.handle("s5", "Create a treatment plan")

    assert r["action_status"] == "PENDING_APPROVAL"
    assert "pending approval" in r["response"].lower()
    assert r["current_state"] == "TREATMENT_PLANNED"


def test_ambiguous_treatment_request_is_clarified(tmp_path, monkeypatch):
    from src.app import config, db

    test_db = tmp_path / "ambiguous.db"
    monkeypatch.setattr(config, "DB_PATH", test_db)
    monkeypatch.setattr(db, "DB_PATH", test_db)
    init_db()

    engine = ConversationEngine()
    engine.handle("s6", "Register RM303")
    engine.handle("s6", "RM303 has moderate foxing")
    engine.handle("s6", "Create a treatment plan")

    r = engine.handle("s6", "Handle the treatment for RM303")

    assert r["action_status"] == "CLARIFICATION_REQUIRED"
    assert "approve" in r["response"].lower()
    assert "start" in r["response"].lower()
    assert "complete" in r["response"].lower()


def test_invalid_start_preserves_state(tmp_path, monkeypatch):
    from src.app import config, db

    test_db = tmp_path / "invalid_start.db"
    monkeypatch.setattr(config, "DB_PATH", test_db)
    monkeypatch.setattr(db, "DB_PATH", test_db)
    init_db()

    engine = ConversationEngine()
    engine.handle("s7", "Register RM304")

    r = engine.handle("s7", "Start treatment for RM304")

    assert r["action_status"] == "REJECTED"
    assert "condition assessment" in r["response"].lower()
    assert r["current_state"] == "REGISTERED"


def test_invalid_completion_preserves_state(tmp_path, monkeypatch):
    from src.app import config, db

    test_db = tmp_path / "invalid_complete.db"
    monkeypatch.setattr(config, "DB_PATH", test_db)
    monkeypatch.setattr(db, "DB_PATH", test_db)
    init_db()

    engine = ConversationEngine()
    engine.handle("s8", "Register RM305")

    r = engine.handle("s8", "Complete treatment for RM305")

    assert r["action_status"] == "REJECTED"
    assert "not currently in progress" in r["response"].lower()
    assert r["current_state"] == "REGISTERED"


def test_approve_without_plan_is_rejected(tmp_path, monkeypatch):
    from src.app import config, db

    test_db = tmp_path / "approval_missing_plan.db"
    monkeypatch.setattr(config, "DB_PATH", test_db)
    monkeypatch.setattr(db, "DB_PATH", test_db)
    init_db()

    engine = ConversationEngine()
    engine.handle("s9", "Register RM306")
    engine.handle("s9", "RM306 has moderate foxing")

    r = engine.handle("s9", "Approve the treatment")

    assert r["action_status"] == "REJECTED"
    assert "no treatment plan" in r["response"].lower()
    assert r["current_state"] == "CONDITION_ASSESSED"


def test_help_is_safe_and_descriptive(tmp_path, monkeypatch):
    from src.app import config, db

    test_db = tmp_path / "help.db"
    monkeypatch.setattr(config, "DB_PATH", test_db)
    monkeypatch.setattr(db, "DB_PATH", test_db)
    init_db()

    engine = ConversationEngine()
    r = engine.handle("s10", "help")

    assert r["action_status"] == "SUCCESS"
    assert "register" in r["response"].lower()
    assert "treatment" in r["response"].lower()


def test_next_step_progresses_with_conversation_context(tmp_path, monkeypatch):
    from src.app import config, db

    test_db = tmp_path / "next.db"
    monkeypatch.setattr(config, "DB_PATH", test_db)
    monkeypatch.setattr(db, "DB_PATH", test_db)
    init_db()

    engine = ConversationEngine()
    engine.handle("s11", "Register RM307")

    r = engine.handle("s11", "What should I do next?")

    assert r["action_status"] == "SUCCESS"
    assert "condition assessment" in r["response"].lower()


def test_duplicate_registration_does_not_create_second_record(tmp_path, monkeypatch):
    from src.app import config, db, repository

    test_db = tmp_path / "duplicate.db"
    monkeypatch.setattr(config, "DB_PATH", test_db)
    monkeypatch.setattr(db, "DB_PATH", test_db)
    init_db()

    engine = ConversationEngine()

    first = engine.handle("s12", "Register RM308")
    second = engine.handle("s12", "Register RM308")

    assert first["action_status"] == "SUCCESS"
    assert second["action_status"] == "NO_CHANGE"
    assert repository.get_manuscript("RM308")["status"] == "REGISTERED"


def test_bare_status_uses_conversation_context(tmp_path, monkeypatch):
    from src.app import config, db

    test_db = tmp_path / "bare_status.db"
    monkeypatch.setattr(config, "DB_PATH", test_db)
    monkeypatch.setattr(db, "DB_PATH", test_db)
    init_db()

    engine = ConversationEngine()
    session_id = "saurav-status-context"

    engine.handle(session_id, "Register RM9001")
    engine.handle(
        session_id,
        "RM9001 has moderate foxing and some loose pages."
    )

    result = engine.handle(session_id, "status")

    assert result["intent"] == "get_status"
    assert result["manuscript_id"] == "RM-9001"
    assert result["current_state"] == "CONDITION_ASSESSED"
    assert "RM-9001" in result["response"]