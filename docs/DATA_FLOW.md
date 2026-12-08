# User-to-Response Data Flow

```text
User utterance
    |
    v
FastAPI request validation
    |
    v
Conversation Engine
    |-- intent prediction
    |-- manuscript ID extraction
    |-- session context lookup
    |-- clarification check
    |
    v
Repository / workflow rules
    |-- read current state
    |-- validate prerequisites
    |-- perform transaction if valid
    |
    v
SQLite
    |-- manuscripts
    |-- condition_assessments
    |-- treatment_plans
    |-- treatment_steps
    |-- conversation_sessions
    |
    v
Actual backend outcome
    |
    v
Response mapping
    |
    v
User
```

### Context example

Turn 1: `Register RM900` stores `RM-900` as the current manuscript in `conversation_sessions`.

Turn 2: `What is the status?` contains no manuscript ID. The engine retrieves `RM-900` from the session and queries SQLite, so the user does not have to repeat the ID.

### Outcome semantics

- `SUCCESS` — backend action completed.
- `PENDING_APPROVAL` — plan created but approval has not occurred.
- `REJECTED` — requested action is invalid for the current state; no state transition occurs.
- `FAILED` — requested manuscript/resource is unavailable.
- `CLARIFICATION_REQUIRED` — the system cannot safely determine the intended action.
- `NO_CHANGE` — request is valid but the requested state is already true.
