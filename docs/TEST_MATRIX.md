# Phase I Test Matrix

| ID | Scenario | Expected result | Local actual result |
|---|---|---|---|
| T01 | Register manuscript | `REGISTERED` | PASS |
| T02 | Record condition using current context | `CONDITION_ASSESSED` | PASS |
| T03 | Status without repeating ID | Correct state + next step | PASS |
| T04 | Create treatment plan | `PENDING_APPROVAL` / `TREATMENT_PLANNED` | PASS |
| T05 | Approve treatment plan | `SUCCESS` / `TREATMENT_APPROVED` | PASS |
| T06 | Start treatment | `SUCCESS` / `TREATMENT_IN_PROGRESS` | PASS |
| T07 | Complete treatment | `SUCCESS` / `TREATMENT_COMPLETED` | PASS |
| T08 | Start with no manuscript | `CLARIFICATION_REQUIRED` | PASS |
| T09 | Complete before start | `REJECTED`, state unchanged | PASS |
| T10 | Approve without plan | `REJECTED`, state unchanged | PASS |
| T11 | Unknown manuscript | `FAILED`, no crash | PASS |
| T12 | Ambiguous treatment request | `CLARIFICATION_REQUIRED` | PASS |
| T13 | Blank API message | HTTP 422 | PASS |
| T14 | Duplicate registration | `NO_CHANGE`, existing manuscript selected | PASS |

Automated suite at final local audit: **28 passed**.

The BITS Prayogshala run must be repeated and captured separately; local evidence does not replace the assignment's required institutional execution evidence.
