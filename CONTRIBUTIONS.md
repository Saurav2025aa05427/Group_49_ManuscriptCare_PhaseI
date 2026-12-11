# Group 49 – ManuscriptCare Phase I
## Team Contributions

This document records the actual technical contributions of all four team members for Assignment 1 Phase I.

| Member | Registration | Technical Module | Files / Functions | Commit |
|---|---|---|---|---|
| **Saurav Sinha** | 2025AA05427 | Conversation + NLU | `src/app/conversation.py`, `tests/test_conversation.py` | `00c7eb8` |
| **Dinesh Kumar Sahoo** | 2025AA05545 | Database + Treatment Workflow | `src/app/repository.py`, `tests/test_project.py` | `abb15fc` |
| **Soumya Kant Das** | 2025AA05372 | FastAPI / API | `src/app/main.py`, `tests/test_api_and_scenarios.py` | `d203d11` |
| **Sudarshan** | 2025AB05257 | Testing + Evaluation | `tests/test_d5_evaluation.py`, `docs/TEST_MATRIX.md`, `docs/EVALUATION.md` | `6901386` |

> **Note:** The commit IDs above are the individual technical commits shown in the GitHub history. The final `main` branch also contains the corresponding merge commits.

---

## 1. Saurav Sinha – Conversation + NLU

**Registration:** 2025AA05427

### Technical contribution

Saurav worked on the conversation orchestration and contextual status handling. The implementation ensures that a status request can be interpreted using the conversation context rather than unnecessarily requiring the manuscript identifier again.

### Files / functions

- `src/app/conversation.py`
- `tests/test_conversation.py`

### Challenge

A bare status request such as `"status"` could be interpreted without using the manuscript context established in earlier turns.

### Resolution

The conversation handling logic was extended to recognize status-related requests and use the active conversation context. A regression test was added to verify the behavior.

### Commit

`00c7eb8` — Improve contextual status handling

### Video timestamp

**To be filled after the final Microsoft Stream recording.**

---

## 2. Dinesh Kumar Sahoo – Database + Treatment Workflow

**Registration:** 2025AA05545

### Technical contribution

Dinesh strengthened the database and treatment workflow implementation by centralizing treatment-state transition validation.

The treatment workflow follows:

```text
REGISTERED
    ↓
CONDITION_ASSESSED
    ↓
TREATMENT_PLANNED
    ↓
TREATMENT_APPROVED
    ↓
TREATMENT_IN_PROGRESS
    ↓
TREATMENT_COMPLETED
```

### Files / functions

- `src/app/repository.py`
- `tests/test_project.py`

### Challenge

Treatment operations needed to consistently enforce the required sequence and prevent invalid backward transitions.

### Resolution

Centralized workflow transition validation was implemented and regression testing was added to verify that completed treatment cannot be restarted.

### Commit

`abb15fc` — Centralize treatment workflow validation

### Video timestamp

**To be filled after the final Microsoft Stream recording.**

---

## 3. Soumya Kant Das – FastAPI / API

**Registration:** 2025AA05372

### Technical contribution

Soumya strengthened the FastAPI application layer and API validation. The changes include improved request validation, health checking, API behavior and regression coverage.

### Files / functions

- `src/app/main.py`
- `tests/test_api_and_scenarios.py`

### Challenge

The API needed consistent validation and clear handling of invalid requests while maintaining the existing conversational functionality.

### Resolution

FastAPI validation handling and health-check behavior were improved, and API regression tests were added for successful and invalid requests.

### Commit

`d203d11` — Improve FastAPI validation and health checks

### Video timestamp

**To be filled after the final Microsoft Stream recording.**

---

## 4. Sudarshan – Testing + Evaluation

**Registration:** 2025AB05257

### Technical contribution

Sudarshan developed the dedicated D5 testing and evaluation module. His contribution covers workflow safety, negative and edge-case evaluation, test documentation and evaluation methodology.

### Files / functions

- `tests/test_d5_evaluation.py`
- `docs/TEST_MATRIX.md`
- `docs/EVALUATION.md`

### Challenge

The project needed dedicated evaluation coverage for invalid workflow operations and edge cases without interfering with the modules owned by the other team members.

### Resolution

A separate D5 evaluation test module was created. It validates treatment sequencing, invalid transitions, repeated completion attempts and workflow safety. Supporting test-matrix and evaluation documentation was also added.

### Commit

`6901386` — Add D5 evaluation and testing module

### Video timestamp

**To be filled after the final Microsoft Stream recording.**

---

## 5. Integrated Test Evidence

After all four members' contributions were merged into the `main` branch, the complete automated test suite was executed.

**Final integrated result:**

```text
36 passed, 3 warnings
```

The warnings were dependency/deprecation/resource warnings and did not cause any test failure.

The dedicated D5 evaluation module also passed independently:

```text
6 passed
```

---

## 6. GitHub Integration

All four technical contributions were merged into the project's `main` branch.

Repository:

https://github.com/Saurav2025aa05427/Group_49_ManuscriptCare_PhaseI

The GitHub history contains the individual technical commits and the subsequent merge commits.

---

## 7. Microsoft Stream Evidence

The final Stream recording must identify all four members individually and show:

- Each member's technical module.
- The files/functions owned by the member.
- The member's implementation.
- Execution or testing of the owned module.
- One challenge and its resolution.

Final video timestamps will be added after recording.

| Member | Stream Timestamp |
|---|---|
| Saurav Sinha | To be filled |
| Dinesh Kumar Sahoo | To be filled |
| Soumya Kant Das | To be filled |
| Sudarshan | To be filled |

---

## 8. Contribution Integrity Statement

Each contribution listed above corresponds to work committed to the project repository and merged into the final `main` branch.

The contribution matrix, GitHub history, test evidence and Microsoft Stream demonstration should remain consistent with the actual work performed by each team member.