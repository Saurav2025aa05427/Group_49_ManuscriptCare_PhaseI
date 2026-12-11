import json
from .db import db, utc_now

STEPS = [
    (1, "CONDITION_ASSESSMENT"),
    (2, "TREATMENT_PLANNING"),
    (3, "TREATMENT_APPROVAL"),
    (4, "TREATMENT_IN_PROGRESS"),
    (5, "TREATMENT_COMPLETED"),
]

# Phase I workflow is intentionally deterministic:
# REGISTERED -> CONDITION_ASSESSED -> TREATMENT_PLANNED
# -> TREATMENT_APPROVED -> TREATMENT_IN_PROGRESS -> TREATMENT_COMPLETED
WORKFLOW_STATES = {
    "REGISTERED",
    "CONDITION_ASSESSED",
    "TREATMENT_PLANNED",
    "TREATMENT_APPROVED",
    "TREATMENT_IN_PROGRESS",
    "TREATMENT_COMPLETED",
}

# Centralized Phase I workflow transition rules.
# Keeping the allowed transitions in one place prevents individual
# repository methods from accidentally allowing an out-of-order action.
ALLOWED_TRANSITIONS = {
    "REGISTERED": {"CONDITION_ASSESSED"},
    "CONDITION_ASSESSED": {"TREATMENT_PLANNED"},
    "TREATMENT_PLANNED": {"TREATMENT_APPROVED"},
    "TREATMENT_APPROVED": {"TREATMENT_IN_PROGRESS"},
    "TREATMENT_IN_PROGRESS": {"TREATMENT_COMPLETED"},
    "TREATMENT_COMPLETED": set(),
}


def _transition_allowed(current_status: str, next_status: str) -> bool:
    """Return True only when the requested workflow transition is legal."""
    return next_status in ALLOWED_TRANSITIONS.get(current_status, set())


def normalize_id(value: str) -> str:
    value = value.strip().upper().replace(" ", "")
    if value.startswith("RM-"):
        return value
    if value.startswith("RM") and value[2:].isdigit():
        return "RM-" + value[2:]
    return value


def create_manuscript(
    manuscript_id,
    title="Untitled Rare Manuscript",
    collection="Synthetic Collection",
):
    manuscript_id = normalize_id(manuscript_id)
    now = utc_now()

    with db() as conn:
        if conn.execute(
            "SELECT 1 FROM manuscripts WHERE manuscript_id=?",
            (manuscript_id,),
        ).fetchone():
            return None, "ALREADY_EXISTS"

        conn.execute(
            "INSERT INTO manuscripts("
            "manuscript_id,title,collection,status,created_at,updated_at"
            ") VALUES(?,?,?,?,?,?)",
            (
                manuscript_id,
                title,
                collection,
                "REGISTERED",
                now,
                now,
            ),
        )

        for order, name in STEPS:
            conn.execute(
                "INSERT INTO treatment_steps("
                "manuscript_id,step_order,step_name,status"
                ") VALUES(?,?,?,?)",
                (
                    manuscript_id,
                    order,
                    name,
                    "PENDING",
                ),
            )

    return get_manuscript(manuscript_id), "CREATED"


def get_manuscript(manuscript_id):
    manuscript_id = normalize_id(manuscript_id)

    with db() as conn:
        row = conn.execute(
            "SELECT * FROM manuscripts WHERE manuscript_id=?",
            (manuscript_id,),
        ).fetchone()

        if not row:
            return None

        result = dict(row)

        assessment = conn.execute(
            "SELECT * FROM condition_assessments "
            "WHERE manuscript_id=? "
            "ORDER BY assessment_id DESC LIMIT 1",
            (manuscript_id,),
        ).fetchone()

        plan = conn.execute(
            "SELECT * FROM treatment_plans "
            "WHERE manuscript_id=?",
            (manuscript_id,),
        ).fetchone()

        steps = conn.execute(
            "SELECT step_order,step_name,status,completed_at "
            "FROM treatment_steps "
            "WHERE manuscript_id=? "
            "ORDER BY step_order",
            (manuscript_id,),
        ).fetchall()

        result["latest_assessment"] = (
            dict(assessment) if assessment else None
        )
        result["treatment_plan"] = dict(plan) if plan else None
        result["steps"] = [dict(s) for s in steps]

        return result


def record_condition(
    manuscript_id,
    description,
    severity,
    assessed_by="Synthetic Conservator",
):
    manuscript_id = normalize_id(manuscript_id)
    manuscript = get_manuscript(manuscript_id)

    if not manuscript:
        return None, "NOT_FOUND"

    # Reassessment is allowed only before treatment planning.
    # This prevents an assessment from silently rolling a treatment
    # workflow back to an earlier stage.
    if (
        manuscript["status"] != "REGISTERED"
        and manuscript["status"] != "CONDITION_ASSESSED"
    ):
        return manuscript, "INVALID_STAGE"

    now = utc_now()

    with db() as conn:
        conn.execute(
            "INSERT INTO condition_assessments("
            "manuscript_id,description,severity,assessed_by,assessed_at"
            ") VALUES(?,?,?,?,?)",
            (
                manuscript_id,
                description,
                severity.lower(),
                assessed_by,
                now,
            ),
        )

        conn.execute(
            "UPDATE manuscripts "
            "SET status='CONDITION_ASSESSED',updated_at=? "
            "WHERE manuscript_id=?",
            (now, manuscript_id),
        )

        conn.execute(
            "UPDATE treatment_steps "
            "SET status='COMPLETED', completed_at=? "
            "WHERE manuscript_id=? AND step_order=1",
            (now, manuscript_id),
        )

    return get_manuscript(manuscript_id), "CREATED"


def create_plan(manuscript_id, description):
    manuscript_id = normalize_id(manuscript_id)
    manuscript = get_manuscript(manuscript_id)

    if not manuscript:
        return None, "NOT_FOUND"

    # A condition assessment is mandatory before treatment planning.
    if not manuscript["latest_assessment"]:
        return manuscript, "ASSESSMENT_REQUIRED"

    # Centralized workflow validation prevents illegal transitions.
    if not _transition_allowed(
        manuscript["status"],
        "TREATMENT_PLANNED",
    ):
        return manuscript, "INVALID_STAGE"

    now = utc_now()

    with db() as conn:
        conn.execute(
            "INSERT INTO treatment_plans("
            "manuscript_id,description,approved,created_at"
            ") VALUES(?,?,0,?) "
            "ON CONFLICT(manuscript_id) DO UPDATE SET "
            "description=excluded.description,"
            "approved=0,"
            "created_at=excluded.created_at,"
            "approved_at=NULL",
            (
                manuscript_id,
                description,
                now,
            ),
        )

        conn.execute(
            "UPDATE manuscripts "
            "SET status='TREATMENT_PLANNED',updated_at=? "
            "WHERE manuscript_id=?",
            (now, manuscript_id),
        )

        conn.execute(
            "UPDATE treatment_steps "
            "SET status='COMPLETED',completed_at=? "
            "WHERE manuscript_id=? AND step_order=2",
            (now, manuscript_id),
        )

        conn.execute(
            "UPDATE treatment_steps "
            "SET status='PENDING',completed_at=NULL "
            "WHERE manuscript_id=? AND step_order>=3",
            (manuscript_id,),
        )

    return get_manuscript(manuscript_id), "CREATED"


def approve_plan(manuscript_id):
    manuscript_id = normalize_id(manuscript_id)
    manuscript = get_manuscript(manuscript_id)

    if not manuscript:
        return None, "NOT_FOUND"

    if not manuscript["treatment_plan"]:
        return manuscript, "PLAN_REQUIRED"

    if manuscript["status"] == "TREATMENT_APPROVED":
        return manuscript, "ALREADY_APPROVED"

    # Centralized workflow validation.
    if not _transition_allowed(
        manuscript["status"],
        "TREATMENT_APPROVED",
    ):
        return manuscript, "INVALID_STAGE"

    now = utc_now()

    with db() as conn:
        conn.execute(
            "UPDATE treatment_plans "
            "SET approved=1,approved_at=? "
            "WHERE manuscript_id=?",
            (now, manuscript_id),
        )

        conn.execute(
            "UPDATE manuscripts "
            "SET status='TREATMENT_APPROVED',updated_at=? "
            "WHERE manuscript_id=?",
            (now, manuscript_id),
        )

        conn.execute(
            "UPDATE treatment_steps "
            "SET status='COMPLETED',completed_at=? "
            "WHERE manuscript_id=? AND step_order=3",
            (now, manuscript_id),
        )

    return get_manuscript(manuscript_id), "APPROVED"


def start_treatment(manuscript_id):
    manuscript_id = normalize_id(manuscript_id)
    manuscript = get_manuscript(manuscript_id)

    if not manuscript:
        return None, "NOT_FOUND"

    if not manuscript["latest_assessment"]:
        return manuscript, "ASSESSMENT_REQUIRED"

    if not manuscript["treatment_plan"]:
        return manuscript, "PLAN_REQUIRED"

    if not manuscript["treatment_plan"]["approved"]:
        return manuscript, "APPROVAL_REQUIRED"

    # Centralized workflow validation.
    if not _transition_allowed(
        manuscript["status"],
        "TREATMENT_IN_PROGRESS",
    ):
        return manuscript, "INVALID_STAGE"

    now = utc_now()

    with db() as conn:
        conn.execute(
            "UPDATE manuscripts "
            "SET status='TREATMENT_IN_PROGRESS',updated_at=? "
            "WHERE manuscript_id=?",
            (now, manuscript_id),
        )

        conn.execute(
            "UPDATE treatment_steps "
            "SET status='COMPLETED',completed_at=? "
            "WHERE manuscript_id=? AND step_order=4",
            (now, manuscript_id),
        )

    return get_manuscript(manuscript_id), "STARTED"


def complete_treatment(manuscript_id):
    manuscript_id = normalize_id(manuscript_id)
    manuscript = get_manuscript(manuscript_id)

    if not manuscript:
        return None, "NOT_FOUND"

    # Centralized workflow validation ensures that completion can happen
    # only after treatment has actually started.
    if not _transition_allowed(
        manuscript["status"],
        "TREATMENT_COMPLETED",
    ):
        return manuscript, "NOT_IN_PROGRESS"

    now = utc_now()

    with db() as conn:
        conn.execute(
            "UPDATE manuscripts "
            "SET status='TREATMENT_COMPLETED',updated_at=? "
            "WHERE manuscript_id=?",
            (now, manuscript_id),
        )

        conn.execute(
            "UPDATE treatment_steps "
            "SET status='COMPLETED',completed_at=? "
            "WHERE manuscript_id=? AND step_order=5",
            (now, manuscript_id),
        )

    return get_manuscript(manuscript_id), "COMPLETED"


def next_step(manuscript_id):
    manuscript = get_manuscript(manuscript_id)

    if not manuscript:
        return None

    for step in manuscript["steps"]:
        if step["status"] == "PENDING":
            return step["step_name"]

    return "NONE"


def save_session(session_id, current_manuscript_id, state):
    now = utc_now()

    with db() as conn:
        conn.execute(
            "INSERT INTO conversation_sessions("
            "session_id,current_manuscript_id,state_json,updated_at"
            ") VALUES(?,?,?,?) "
            "ON CONFLICT(session_id) DO UPDATE SET "
            "current_manuscript_id=excluded.current_manuscript_id,"
            "state_json=excluded.state_json,"
            "updated_at=excluded.updated_at",
            (
                session_id,
                current_manuscript_id,
                json.dumps(state),
                now,
            ),
        )


def load_session(session_id):
    with db() as conn:
        row = conn.execute(
            "SELECT * FROM conversation_sessions "
            "WHERE session_id=?",
            (session_id,),
        ).fetchone()

        if not row:
            return {
                "current_manuscript_id": None,
                "state": {},
            }

        return {
            "current_manuscript_id": row["current_manuscript_id"],
            "state": json.loads(row["state_json"] or "{}"),
        }