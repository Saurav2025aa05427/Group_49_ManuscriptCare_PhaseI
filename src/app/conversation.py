from .nlu import (
    IntentClassifier,
    extract_manuscript_id,
    extract_severity,
    extract_condition,
    extract_title,
    extract_treatment_description,
    clarify_if_ambiguous,
)
from . import repository as repo
from .config import INTENT_DATASET

HELP_TEXT = (
    "I can register a manuscript, record a condition assessment, check status, "
    "create and approve a treatment plan, start or complete treatment, and tell you "
    "the next required step. Example: 'Register RM104', "
    "'RM104 has moderate foxing', or 'What is the status of RM104?'"
)


class ConversationEngine:
    def __init__(self):
        self.classifier = IntentClassifier(INTENT_DATASET)

    def handle(self, session_id: str, message: str):
        session = repo.load_session(session_id)
        current = session["current_manuscript_id"]
        state = session["state"]

        intent, confidence = self.classifier.predict(message)
        manuscript_id = extract_manuscript_id(message) or current
        t = message.lower().strip()

        # High-signal phrase rules are applied before generic condition rules.
        # This reduces intent collisions for workflow commands.
        if (
            t in {"status", "state", "current status", "current state"}
            or (
                any(
                    phrase in t
                    for phrase in (
                        "what is the status",
                        "show me",
                        "where does",
                        "current state",
                        "how is",
                        "check status",
                    )
                )
                and any(word in t for word in ("status", "state", "where", "how"))
            )
        ):
            intent = "get_status"

        if "next" in t and any(word in t for word in ("step", "stage")):
            intent = "next_step"

        if any(
            phrase in t
            for phrase in (
                "approve",
                "approved",
                "authorize",
                "authorized",
                "approval",
                "sign off",
            )
        ):
            intent = "approve_treatment"

        if any(
            phrase in t
            for phrase in (
                "start treatment",
                "begin treatment",
                "commence treatment",
                "start work",
                "begin conservation work",
                "initiate treatment",
                "launch treatment",
            )
        ):
            intent = "start_treatment"

        if any(
            phrase in t
            for phrase in (
                "complete treatment",
                "complete the treatment",
                "finish treatment",
                "finish the treatment",
                "mark the work as done",
                "close treatment",
                "finish conservation work",
                "finalize treatment",
                "set to completed",
            )
        ):
            intent = "complete_treatment"

        # Do not let "approve the treatment plan" be overwritten by the
        # create-plan rule.
        create_terms = (
            "create",
            "make",
            "prepare",
            "plan",
            "set up",
            "propose",
            "draft",
            "design",
        )
        approval_terms = (
            "approve",
            "approved",
            "authorize",
            "authorized",
            "approval",
            "sign off",
        )
        if (
            "treatment plan" in t
            and any(term in t for term in create_terms)
            and not any(term in t for term in approval_terms)
        ):
            intent = "create_treatment_plan"

        # Only condition-specific vocabulary can override the classifier.
        # A generic word such as "has" must not turn workflow commands into
        # condition assessments.
        condition_terms = (
            "foxing",
            "torn",
            "water staining",
            "staining",
            "damage",
            "condition",
            "assessment",
            "brittle",
            "loose pages",
            "mold",
            "mould",
        )
        if any(term in t for term in condition_terms):
            if not any(
                phrase in t
                for phrase in (
                    "what is the status",
                    "show me",
                    "next step",
                    "approve",
                    "start treatment",
                    "complete treatment",
                )
            ):
                intent = "record_condition"

        if intent == "help":
            return self._save_and_response(
                session_id,
                current,
                state,
                intent,
                manuscript_id,
                HELP_TEXT,
                "SUCCESS",
                None,
            )

        if not manuscript_id and intent not in {"register_manuscript", "help"}:
            return self._save_and_response(
                session_id,
                current,
                state,
                intent,
                None,
                "Which manuscript should I use? Please provide a manuscript ID such as RM104.",
                "CLARIFICATION_REQUIRED",
                None,
            )

        if clarify_if_ambiguous(message, intent, confidence):
            return self._save_and_response(
                session_id,
                current,
                state,
                intent,
                manuscript_id,
                "I’m not confident which treatment action you mean. Please say whether "
                "you want to approve, start, or complete treatment.",
                "CLARIFICATION_REQUIRED",
                None,
            )

        if intent == "register_manuscript":
            manuscript_id = manuscript_id or extract_manuscript_id(message)
            if not manuscript_id:
                return self._save_and_response(
                    session_id,
                    current,
                    state,
                    intent,
                    None,
                    "Please provide a manuscript ID, for example RM104.",
                    "CLARIFICATION_REQUIRED",
                    None,
                )

            obj, status = repo.create_manuscript(
                manuscript_id,
                extract_title(message),
            )
            if status == "ALREADY_EXISTS":
                return self._save_and_response(
                    session_id,
                    manuscript_id,
                    state,
                    intent,
                    manuscript_id,
                    f"{manuscript_id} already exists. I have selected it as the current manuscript.",
                    "NO_CHANGE",
                    repo.get_manuscript(manuscript_id),
                )

            return self._save_and_response(
                session_id,
                manuscript_id,
                state,
                intent,
                manuscript_id,
                f"{manuscript_id} has been registered. The current workflow status is REGISTERED.",
                "SUCCESS",
                obj,
            )

        if intent == "record_condition":
            description = extract_condition(message)
            obj, status = repo.record_condition(
                manuscript_id,
                description,
                extract_severity(message),
            )
            messages = {
                "NOT_FOUND": (
                    f"I cannot record the assessment because {manuscript_id} is not registered.",
                    "FAILED",
                ),
                "INVALID_STAGE": (
                    f"I cannot record a new condition assessment for {manuscript_id} "
                    f"because treatment has already progressed beyond assessment.",
                    "REJECTED",
                ),
                "CREATED": (
                    f"Condition assessment recorded for {manuscript_id}. "
                    f"The workflow is now CONDITION_ASSESSED.",
                    "SUCCESS",
                ),
            }
            msg, action = messages[status]
            return self._save_and_response(
                session_id,
                manuscript_id,
                state,
                intent,
                manuscript_id,
                msg,
                action,
                obj,
            )

        if intent == "get_status":
            obj = repo.get_manuscript(manuscript_id)
            if not obj:
                return self._save_and_response(
                    session_id,
                    manuscript_id,
                    state,
                    intent,
                    manuscript_id,
                    f"I cannot find {manuscript_id}. Please register it first.",
                    "FAILED",
                    None,
                )
            next_s = repo.next_step(manuscript_id)
            next_label = (
                next_s.replace("_", " ").title() if next_s != "NONE" else "None"
            )
            return self._save_and_response(
                session_id,
                manuscript_id,
                state,
                intent,
                manuscript_id,
                f"{manuscript_id} is currently {obj['status']}. "
                f"Next required step: {next_label}.",
                "SUCCESS",
                obj,
            )

        if intent == "create_treatment_plan":
            description = extract_treatment_description(message)
            obj, status = repo.create_plan(manuscript_id, description)
            messages = {
                "NOT_FOUND": (
                    f"I cannot create a plan because {manuscript_id} is not registered.",
                    "FAILED",
                ),
                "ASSESSMENT_REQUIRED": (
                    f"A condition assessment is required before creating a treatment plan for {manuscript_id}.",
                    "REJECTED",
                ),
                "INVALID_STAGE": (
                    f"I cannot create another treatment plan for {manuscript_id} because "
                    f"the workflow is already {obj['status']}.",
                    "REJECTED",
                ),
                "CREATED": (
                    f"Treatment plan created for {manuscript_id}. It is pending approval.",
                    "PENDING_APPROVAL",
                ),
            }
            msg, action = messages[status]
            return self._save_and_response(
                session_id,
                manuscript_id,
                state,
                intent,
                manuscript_id,
                msg,
                action,
                obj,
            )

        if intent == "approve_treatment":
            obj, status = repo.approve_plan(manuscript_id)
            messages = {
                "NOT_FOUND": (
                    f"I cannot approve treatment because {manuscript_id} is not registered.",
                    "FAILED",
                ),
                "PLAN_REQUIRED": (
                    f"Treatment approval cannot proceed because {manuscript_id} has no treatment plan.",
                    "REJECTED",
                ),
                "ALREADY_APPROVED": (
                    f"Treatment for {manuscript_id} is already approved. "
                    f"The next step is to start treatment.",
                    "NO_CHANGE",
                ),
                "INVALID_STAGE": (
                    f"I cannot approve treatment for {manuscript_id} because the workflow is "
                    f"currently {obj['status']}.",
                    "REJECTED",
                ),
                "APPROVED": (
                    f"Treatment for {manuscript_id} is now approved. "
                    f"The next step is to start treatment.",
                    "SUCCESS",
                ),
            }
            msg, action = messages[status]
            return self._save_and_response(
                session_id,
                manuscript_id,
                state,
                intent,
                manuscript_id,
                msg,
                action,
                obj,
            )

        if intent == "start_treatment":
            obj, status = repo.start_treatment(manuscript_id)
            messages = {
                "NOT_FOUND": (
                    f"I cannot start treatment because {manuscript_id} is not registered.",
                    "FAILED",
                ),
                "ASSESSMENT_REQUIRED": (
                    f"Treatment cannot start for {manuscript_id}; condition assessment is missing.",
                    "REJECTED",
                ),
                "PLAN_REQUIRED": (
                    f"Treatment cannot start for {manuscript_id}; a treatment plan is missing.",
                    "REJECTED",
                ),
                "APPROVAL_REQUIRED": (
                    f"Treatment cannot start for {manuscript_id}; the treatment plan is not approved.",
                    "REJECTED",
                ),
                "INVALID_STAGE": (
                    f"Treatment cannot start for {manuscript_id} because the workflow is "
                    f"currently {obj['status']}.",
                    "REJECTED",
                ),
                "STARTED": (
                    f"Treatment for {manuscript_id} has started successfully. "
                    f"This is a recorded backend action.",
                    "SUCCESS",
                ),
            }
            msg, action = messages[status]
            return self._save_and_response(
                session_id,
                manuscript_id,
                state,
                intent,
                manuscript_id,
                msg,
                action,
                obj,
            )

        if intent == "complete_treatment":
            obj, status = repo.complete_treatment(manuscript_id)
            messages = {
                "NOT_FOUND": (
                    f"I cannot complete treatment because {manuscript_id} is not registered.",
                    "FAILED",
                ),
                "NOT_IN_PROGRESS": (
                    f"I cannot mark {manuscript_id} as completed because treatment "
                    f"is not currently in progress.",
                    "REJECTED",
                ),
                "COMPLETED": (
                    f"Treatment for {manuscript_id} has been marked COMPLETED successfully.",
                    "SUCCESS",
                ),
            }
            msg, action = messages[status]
            return self._save_and_response(
                session_id,
                manuscript_id,
                state,
                intent,
                manuscript_id,
                msg,
                action,
                obj,
            )

        if intent == "next_step":
            obj = repo.get_manuscript(manuscript_id)
            if not obj:
                return self._save_and_response(
                    session_id,
                    manuscript_id,
                    state,
                    intent,
                    manuscript_id,
                    f"I cannot find {manuscript_id}. Please register it first.",
                    "FAILED",
                    None,
                )

            next_s = repo.next_step(manuscript_id)
            if next_s == "NONE":
                msg = f"{manuscript_id} has completed all required treatment steps."
            else:
                msg = (
                    f"The next required step for {manuscript_id} is "
                    f"{next_s.replace('_', ' ').title()}."
                )

            return self._save_and_response(
                session_id,
                manuscript_id,
                state,
                intent,
                manuscript_id,
                msg,
                "SUCCESS",
                obj,
            )

        return self._save_and_response(
            session_id,
            current,
            state,
            intent,
            manuscript_id,
            "I could not safely map that request to a supported operation. "
            "Please rephrase or ask for help.",
            "CLARIFICATION_REQUIRED",
            None,
        )

    def _save_and_response(
        self,
        session_id,
        current,
        state,
        intent,
        manuscript_id,
        response,
        action_status,
        data,
    ):
        repo.save_session(session_id, manuscript_id or current, state)
        return {
            "session_id": session_id,
            "intent": intent,
            "manuscript_id": manuscript_id or current,
            "response": response,
            "action_status": action_status,
            "current_state": data.get("status") if data else None,
            "data": data,
        }