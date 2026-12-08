# Requirements

## Functional requirements
FR1. Accept natural-language conversational input.
FR2. Identify supported intents.
FR3. Extract manuscript identifiers.
FR4. Maintain the current manuscript across turns.
FR5. Register manuscripts.
FR6. Record condition assessments.
FR7. Create treatment plans only after condition assessment.
FR8. Approve treatment only when a plan exists.
FR9. Start treatment only after approval.
FR10. Complete treatment only while treatment is in progress.
FR11. Return the actual backend result and distinguish success/rejection/failure/clarification.
FR12. Provide a callable API and browser-based interface.
FR13. Persist workflow and conversation state in SQLite.
FR14. Provide graceful handling of missing, unknown or invalid inputs.

## Non-functional requirements
NFR1. Reproducible with pinned dependencies.
NFR2. No secrets or PII in the repository.
NFR3. Deterministic workflow validation.
NFR4. Clear module ownership for four team members.
NFR5. Testable through automated tests and documented scenarios.
NFR6. Phase II extensibility through separation of NLU, workflow and persistence.
