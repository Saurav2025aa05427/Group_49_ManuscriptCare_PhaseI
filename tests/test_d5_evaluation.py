import pytest

from src.app import config, db, repository


@pytest.fixture(autouse=True)
def fresh_db(tmp_path, monkeypatch):
    """Create an isolated database for every evaluation test."""
    test_db = tmp_path / "d5_evaluation.db"

    monkeypatch.setattr(config, "DB_PATH", test_db)
    monkeypatch.setattr(db, "DB_PATH", test_db)

    db.init_db()

    yield


def test_treatment_cannot_start_before_approval():
    """Treatment cannot start before the plan is approved."""
    repository.create_manuscript("RM-D502")

    repository.record_condition(
        "RM-D502",
        "moderate foxing",
        "moderate",
    )

    repository.create_plan(
        "RM-D502",
        "surface cleaning",
    )

    obj, status = repository.start_treatment("RM-D502")

    assert status == "APPROVAL_REQUIRED"
    assert obj["status"] == "TREATMENT_PLANNED"


def test_treatment_cannot_be_completed_before_start():
    """Treatment cannot be completed before it starts."""
    repository.create_manuscript("RM-D503")

    repository.record_condition(
        "RM-D503",
        "loose pages",
        "moderate",
    )

    repository.create_plan(
        "RM-D503",
        "page repair",
    )

    repository.approve_plan("RM-D503")

    obj, status = repository.complete_treatment("RM-D503")

    assert status == "NOT_IN_PROGRESS"
    assert obj["status"] == "TREATMENT_APPROVED"


def test_completed_treatment_cannot_be_completed_again():
    """A completed treatment cannot be completed a second time."""
    repository.create_manuscript("RM-D504")

    repository.record_condition(
        "RM-D504",
        "foxing and loose pages",
        "moderate",
    )

    repository.create_plan(
        "RM-D504",
        "surface cleaning and page repair",
    )

    repository.approve_plan("RM-D504")
    repository.start_treatment("RM-D504")

    obj, status = repository.complete_treatment("RM-D504")

    assert status == "COMPLETED"
    assert obj["status"] == "TREATMENT_COMPLETED"

    obj, status = repository.complete_treatment("RM-D504")

    assert status == "NOT_IN_PROGRESS"
    assert obj["status"] == "TREATMENT_COMPLETED"


def test_invalid_backward_workflow_transition_is_rejected():
    """A completed manuscript cannot move backwards to treatment."""
    repository.create_manuscript("RM-D505")

    repository.record_condition(
        "RM-D505",
        "moderate foxing",
        "moderate",
    )

    repository.create_plan(
        "RM-D505",
        "surface cleaning",
    )

    repository.approve_plan("RM-D505")
    repository.start_treatment("RM-D505")
    repository.complete_treatment("RM-D505")

    obj, status = repository.start_treatment("RM-D505")

    assert status == "INVALID_STAGE"
    assert obj["status"] == "TREATMENT_COMPLETED"


def test_treatment_requires_condition_assessment():
    """A treatment plan cannot be created before condition assessment."""
    repository.create_manuscript("RM-D506")

    obj, status = repository.create_plan(
        "RM-D506",
        "surface cleaning",
    )

    assert status == "ASSESSMENT_REQUIRED"
    assert obj["status"] == "REGISTERED"


def test_approval_requires_treatment_plan():
    """A treatment cannot be approved before a plan exists."""
    repository.create_manuscript("RM-D507")

    repository.record_condition(
        "RM-D507",
        "minor foxing",
        "low",
    )

    obj, status = repository.approve_plan("RM-D507")

    assert status == "PLAN_REQUIRED"
    assert obj["status"] == "CONDITION_ASSESSED"