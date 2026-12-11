# Phase I Test Matrix

## Functional and Conversational Scenarios

| ID | Scenario | Expected result | Actual result |
|---|---|---|---|
| T01 | Register manuscript | REGISTERED | PASS |
| T02 | Record condition using current context | CONDITION_ASSESSED | PASS |
| T03 | Status without repeating ID | Correct state + next step | PASS |
| T04 | Create treatment plan | PENDING_APPROVAL / TREATMENT_PLANNED | PASS |
| T05 | Approve treatment plan | SUCCESS / TREATMENT_APPROVED | PASS |
| T06 | Start treatment | SUCCESS / TREATMENT_IN_PROGRESS | PASS |
| T07 | Complete treatment | SUCCESS / TREATMENT_COMPLETED | PASS |
| T08 | Start with no manuscript | CLARIFICATION_REQUIRED | PASS |
| T09 | Complete before start | REJECTED, state unchanged | PASS |
| T10 | Approve without plan | REJECTED, state unchanged | PASS |
| T11 | Unknown manuscript | FAILED, no crash | PASS |
| T12 | Ambiguous treatment request | CLARIFICATION_REQUIRED | PASS |
| T13 | Blank API message | HTTP 422 | PASS |
| T14 | Duplicate registration | NO_CHANGE, existing manuscript selected | PASS |

## D5 Workflow-Safety Regression Tests

| ID | Scenario | Expected result | Actual result |
|---|---|---|---|
| T15 | Complete treatment before treatment starts | NOT_IN_PROGRESS; state remains TREATMENT_APPROVED | PASS |
| T16 | Complete treatment a second time after completion | NOT_IN_PROGRESS; state remains TREATMENT_COMPLETED | PASS |

### Test interpretation

*T15* verifies that the backend does not allow treatment completion before the treatment workflow has reached TREATMENT_IN_PROGRESS.

*T16* verifies that once treatment reaches TREATMENT_COMPLETED, another completion request does not change the state or falsely report another successful completion.

These tests provide negative/edge-case evidence for the deterministic treatment workflow.

## Automated test execution

The project automated test suite was executed using:

```text
$env:PYTHONPATH = "."
python -m pytest -q