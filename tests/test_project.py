import os

import pytest

os.environ["MANUSCRIPTCARE_TEST"] = "1"

from src.app import config, db, repository


@pytest.fixture(autouse=True)
def fresh_db(tmp_path, monkeypatch):
    test_db = tmp_path / "test.db"

    monkeypatch.setattr(config, "DB_PATH", test_db)
    monkeypatch.setattr(db, "DB_PATH", test_db)

    db.init_db()

    yield


def test_register_and_status():
    obj, status = repository.create_manuscript("RM104")

    assert status == "CREATED"
    assert obj["status"] == "REGISTERED"

    assert (
        repository.get_manuscript("RM-104")["manuscript_id"]
        == "RM-104"
    )


def test_duplicate_registration_is_no_change():
    repository.create_manuscript("RM104")

    obj, status = repository.create_manuscript("RM104")

    assert obj is None
    assert status == "ALREADY_EXISTS"


def test_invalid_sequence_rejects_start_before_assessment():
    repository.create_manuscript("RM104")

    obj, status = repository.start_treatment("RM104")

    assert status == "ASSESSMENT_REQUIRED"
    assert obj["status"] == "REGISTERED"


def test_plan_requires_condition_assessment():
    repository.create_manuscript("RM105")

    obj, status = repository.create_plan(
        "RM105",
        "cleaning",
    )

    assert status == "ASSESSMENT_REQUIRED"
    assert obj["status"] == "REGISTERED"


def test_approval_requires_plan():
    repository.create_manuscript("RM106")
    repository.record_condition(
        "RM106",
        "foxing",
        "moderate",
    )

    obj, status = repository.approve_plan("RM106")

    assert status == "PLAN_REQUIRED"
    assert obj["status"] == "CONDITION_ASSESSED"


def test_start_requires_approval():
    repository.create_manuscript("RM107")
    repository.record_condition(
        "RM107",
        "foxing",
        "moderate",
    )
    repository.create_plan(
        "RM107",
        "surface cleaning",
    )

    obj, status = repository.start_treatment("RM107")

    assert status == "APPROVAL_REQUIRED"
    assert obj["status"] == "TREATMENT_PLANNED"


def test_completion_requires_in_progress():
    repository.create_manuscript("RM108")

    obj, status = repository.complete_treatment("RM108")

    assert status == "NOT_IN_PROGRESS"
    assert obj["status"] == "REGISTERED"


def test_strict_sequence_rejects_replanning_after_start():
    repository.create_manuscript("RM109")
    repository.record_condition(
        "RM109",
        "foxing",
        "moderate",
    )
    repository.create_plan(
        "RM109",
        "surface cleaning",
    )
    repository.approve_plan("RM109")
    repository.start_treatment("RM109")

    obj, status = repository.create_plan(
        "RM109",
        "new plan",
    )

    assert status == "INVALID_STAGE"
    assert obj["status"] == "TREATMENT_IN_PROGRESS"


def test_strict_sequence_rejects_reassessment_after_treatment_started():
    repository.create_manuscript("RM110")
    repository.record_condition(
        "RM110",
        "foxing",
        "moderate",
    )
    repository.create_plan(
        "RM110",
        "surface cleaning",
    )
    repository.approve_plan("RM110")
    repository.start_treatment("RM110")

    obj, status = repository.record_condition(
        "RM110",
        "new damage",
        "severe",
    )

    assert status == "INVALID_STAGE"
    assert obj["status"] == "TREATMENT_IN_PROGRESS"


def test_full_valid_workflow():
    repository.create_manuscript("RM111")

    repository.record_condition(
        "RM111",
        "foxing and torn folio",
        "moderate",
    )

    repository.create_plan(
        "RM111",
        "surface cleaning and mending",
    )

    repository.approve_plan("RM111")

    obj, status = repository.start_treatment("RM111")

    assert status == "STARTED"
    assert obj["status"] == "TREATMENT_IN_PROGRESS"

    obj, status = repository.complete_treatment("RM111")

    assert status == "COMPLETED"
    assert obj["status"] == "TREATMENT_COMPLETED"


def test_next_step_progression():
    repository.create_manuscript("RM112")

    assert (
        repository.next_step("RM112")
        == "CONDITION_ASSESSMENT"
    )

    repository.record_condition(
        "RM112",
        "foxing",
        "moderate",
    )

    assert (
        repository.next_step("RM112")
        == "TREATMENT_PLANNING"
    )

    repository.create_plan(
        "RM112",
        "cleaning",
    )

    assert (
        repository.next_step("RM112")
        == "TREATMENT_APPROVAL"
    )

    repository.approve_plan("RM112")

    assert (
        repository.next_step("RM112")
        == "TREATMENT_IN_PROGRESS"
    )

    repository.start_treatment("RM112")

    assert (
        repository.next_step("RM112")
        == "TREATMENT_COMPLETED"
    )

    repository.complete_treatment("RM112")

    assert repository.next_step("RM112") == "NONE"


def test_completed_manuscript_cannot_restart_treatment():
    """
    Regression test for the centralized workflow transition rules.

    Once treatment reaches TREATMENT_COMPLETED, the workflow must
    not allow it to move backwards to TREATMENT_IN_PROGRESS.
    """

    repository.create_manuscript("RM113")

    repository.record_condition(
        "RM113",
        "foxing",
        "moderate",
    )

    repository.create_plan(
        "RM113",
        "surface cleaning",
    )

    repository.approve_plan("RM113")

    repository.start_treatment("RM113")

    repository.complete_treatment("RM113")

    obj, status = repository.start_treatment("RM113")

    assert status == "INVALID_STAGE"
    assert obj["status"] == "TREATMENT_COMPLETED"