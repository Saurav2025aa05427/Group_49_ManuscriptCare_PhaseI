# Component Architecture and Interfaces

## Components

1. **Browser Chat UI** — collects a user utterance and sends `session_id` + `message` to `POST /chat`.
2. **FastAPI API layer** — validates the request with Pydantic and exposes `/chat`, manuscript, condition, treatment-plan and status endpoints.
3. **Conversation Engine** — orchestrates intent prediction, entity extraction, session context, clarification and response mapping.
4. **Intent Classifier** — TF-IDF word/character features + Logistic Regression trained from the synthetic intent dataset.
5. **Entity Extraction** — deterministic extraction of manuscript ID, severity, condition, title and treatment description.
6. **Workflow/Repository** — deterministic authorization of each treatment transition and persistence of the resulting state.
7. **SQLite persistence** — stores manuscripts, assessments, treatment plans, ordered treatment steps and conversation sessions.
8. **Response layer** — returns a response derived from the actual backend result and explicit action status.

## Main interface

`POST /chat`

Request:
```json
{"session_id":"demo-1","message":"Approve the treatment plan"}
```

Response fields:
- `intent`
- `manuscript_id`
- `response`
- `action_status`
- `current_state`
- `data`

## Control principle

The NLU model can suggest an intent, but it cannot authorize a treatment action. The repository checks the manuscript's persisted state and prerequisites before changing state. This separation is the key correctness control for Phase I.
