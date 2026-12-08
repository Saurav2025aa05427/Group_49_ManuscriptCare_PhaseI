# System Design

## High-level flow
```text
User
  |
  v
FastAPI / Browser UI
  |
  v
Conversation Engine
  |---- Intent Classifier (TF-IDF word + char n-grams + Logistic Regression)
  |---- Entity Extraction (manuscript ID, condition, severity)
  |---- Session Context (current manuscript)
  |
  v
Workflow / Business Rules
  |
  v
SQLite Repository
  |
  v
Actual outcome -> Response generator -> User
```

## State machine
```text
REGISTERED
  -> CONDITION_ASSESSED
  -> TREATMENT_PLANNED
  -> TREATMENT_APPROVED
  -> TREATMENT_IN_PROGRESS
  -> TREATMENT_COMPLETED
```

Only the next valid transition is allowed. Invalid operations return a rejected/failed result and do not modify state.

## Data model
- `manuscripts`: identity and current workflow status.
- `condition_assessments`: condition evidence.
- `treatment_plans`: plan and approval status.
- `treatment_steps`: ordered workflow audit state.
- `conversation_sessions`: current manuscript and conversational state.

## Technology decisions
| Decision | Choice | Rationale |
|---|---|---|
| API | FastAPI | Lightweight Python API, interactive Swagger documentation, easy testing |
| UI | FastAPI-served HTML | Keeps Phase I stack small and reproducible |
| Database | SQLite | Local, deterministic, zero-admin persistence suitable for synthetic coursework data |
| NLU | TF-IDF + Logistic Regression | Actual NLP classifier, lightweight, reproducible, no API key |
| Entity extraction | Regex | Manuscript ID has controlled pattern; deterministic and auditable |
| Dialogue memory | SQLite session state | Demonstrates persistent multi-turn context |
| Workflow | Python state rules | Prevents unsafe/invalid treatment transitions |

## Phase II extension points
`ConversationEngine` can call a future knowledge-retrieval layer without changing the workflow repository. The proposed Phase II additions are cited retrieval over conservation guidelines, image comparison and review workflow.
