# Group 49 — ManuscriptCare

## Conversational AI for Rare-Manuscript Conservation Treatment Tracking

BITS Pilani WILP — AIMLCZG521 Conversational AI — Assignment 1 Phase I

### 1. Problem
Conservation teams need to distinguish manuscript condition assessment from an approved treatment and prevent workflow actions from occurring out of sequence. ManuscriptCare provides a conversational interface that understands natural-language requests, maintains the current manuscript in session context, and uses a deterministic workflow/state machine to validate every backend action.

### 2. Phase I capabilities
- Register a rare manuscript.
- Record condition assessments.
- Check manuscript status.
- Create a treatment plan only after condition assessment; the result is explicitly marked PENDING_APPROVAL.
- Approve a treatment plan only when a plan exists.
- Start treatment only after assessment + plan + approval.
- Complete treatment only when treatment is in progress.
- Maintain multi-turn conversation context.
- Ask clarification questions when manuscript identity is missing.
- Gracefully reject invalid operations.

### 3. Conversational AI approach
The system uses a reproducible lightweight NLP pipeline:
1. User utterance enters the conversation engine.
2. Hybrid TF-IDF word and character n-gram features are passed to a Logistic Regression intent classifier.
3. Regex-based entity extraction identifies manuscript IDs such as `RM104` / `RM-104`.
4. Conversation state persists the current manuscript ID in SQLite.
5. Business rules/state transitions validate the requested operation.
6. A response is generated from the actual backend outcome.

No external API key or hosted chatbot is required for Phase I.

### 4. Workflow
```text
REGISTERED
   |
   v
CONDITION_ASSESSED
   |
   v
TREATMENT_PLANNED
   |
   v
TREATMENT_APPROVED
   |
   v
TREATMENT_IN_PROGRESS
   |
   v
TREATMENT_COMPLETED
```

Invalid transitions are rejected; the assistant never claims an action succeeded unless the backend records it.

### 5. Repository structure
```text
src/app/             application code
data/                synthetic intent training data
tests/               automated tests
scripts/             evaluation and scenario scripts
docs/                design and evaluation documentation
evidence/            screenshots/transcripts/test evidence
report/              technical report draft
requirements.txt     pinned dependencies
.env.example         safe configuration template
CONTRIBUTIONS.md     team ownership template
AI_ASSISTANCE.md     AI-assistance disclosure template
STREAM_LINK.txt      institutional Stream link placeholder
```

### 6. Setup
Python 3.11+ recommended.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

### 7. Run the application
```bash
uvicorn src.app.main:app --reload
```

Open:
- Chat UI: `http://127.0.0.1:8000/`
- Swagger API: `http://127.0.0.1:8000/docs`

### 8. Example conversation
```text
User: Register RM104
Assistant: RM-104 has been registered. The current workflow status is REGISTERED.

User: It has moderate foxing and a torn folio.
Assistant: Condition assessment recorded for RM-104. The workflow is now CONDITION_ASSESSED.

User: What is the status?
Assistant: RM-104 is currently CONDITION_ASSESSED. Next required step: Treatment Planning.

User: Create a treatment plan.
Assistant: Treatment plan created for RM-104. It is pending approval.

User: Approve the treatment.
Assistant: Treatment for RM-104 is now approved. The next step is to start treatment.

User: Start treatment.
Assistant: Treatment for RM-104 has started successfully. This is a recorded backend action.

User: Complete treatment.
Assistant: Treatment for RM-104 has been marked COMPLETED successfully.
```

### 9. Negative example
```text
User: Register RM200
Assistant: RM-200 has been registered...
User: Complete treatment
Assistant: I cannot mark RM-200 as completed because treatment is not currently in progress.
```

### 10. Testing
Run:
```bash
python -m pytest -q
python scripts/evaluate_nlu.py
python scripts/run_scenarios.py
```

The final local audit contains automated repository, conversation, API, multi-turn, ambiguity, negative-transition, duplicate-registration and validation tests. The local audit is expected to report 28 passing tests after the added regression coverage. The same commands must be rerun in BITS Prayogshala before submission and captured as authentic screenshots, as required by the assignment.

### 11. Reproducibility
- Synthetic dataset only.
- No credentials or confidential data.
- Fixed random seed for the intent model.
- Pinned library versions.
- Dataset size, train/test split, feature strategy and metric are documented by `scripts/evaluate_nlu.py`.

### 12. Phase II extension
The Phase I interfaces intentionally separate conversational understanding, workflow logic and persistence so that Phase II can add:
- cited retrieval/RAG over conservation guidelines,
- image comparison,
- reviewer/approval workflow.

### 13. Repository hygiene
Do not commit `.venv/`, `.pytest_cache/`, generated SQLite databases, Python bytecode, secrets or private data. The repository `.gitignore` excludes these generated artifacts.

### 14. Academic integrity
AI assistance must be disclosed and all four members must understand, test and defend their credited code. Replace placeholders in the contribution and AI-assistance files with the team's actual information and repository evidence.
