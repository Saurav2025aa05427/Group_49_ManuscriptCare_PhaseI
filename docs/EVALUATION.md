# ManuscriptCare – Evaluation Report

## 1. Purpose

This document describes the evaluation approach used for Phase I of ManuscriptCare.

The evaluation focuses on:

- Conversational behavior
- Multi-turn context handling
- Treatment workflow safety
- Negative and edge-case handling
- Prevention of false success claims
- Consistency between expected and actual system behavior

The evaluation was performed using the automated pytest suite and the defined conversational scenarios.

---

## 2. Evaluation Objectives

The evaluation checks whether the system can:

1. Register a manuscript correctly.
2. Record manuscript condition information.
3. Create a treatment plan only after condition assessment.
4. Approve a treatment plan before treatment begins.
5. Start treatment only after approval.
6. Complete treatment only when treatment is in progress.
7. Maintain manuscript context across conversational turns.
8. Handle unknown manuscripts gracefully.
9. Reject invalid workflow transitions.
10. Avoid falsely reporting that an operation succeeded when it did not.

---

## 3. Evaluation Method

The evaluation combines automated functional tests with scenario-based conversational testing.

### Automated Testing

The complete project test suite is executed using:

powershell
$env:PYTHONPATH = "."
python -m pytest -q


The dedicated D5 evaluation tests can be executed using:

powershell
$env:PYTHONPATH = "."
python -m pytest tests/test_d5_evaluation.py -q


The final test count should be updated after all team members' changes are merged into the main branch.

---

## 4. Conversational Evaluation

The system was evaluated against the five primary conversational scenarios defined for Phase I.

| Scenario | Expected Behavior | Evaluation |
|---|---|---|
| Manuscript registration | Create and identify the manuscript | Passed |
| Condition assessment | Record condition and update state | Passed |
| Treatment planning and approval | Enforce required sequence | Passed |
| Treatment execution | Allow start only after approval | Passed |
| Treatment completion/status | Report correct state and completion status | Passed |

The system is also evaluated for multi-turn interaction so that a follow-up question such as a status request can use the manuscript context established in earlier turns.

---

## 5. Multi-Turn Context Evaluation

A dedicated test verifies that the conversation engine retains the manuscript context.

Example interaction:

text
User: Register RM-D501

User: RM-D501 has moderate foxing and some loose pages.

User: status


Expected behavior:

- The system identifies RM-D501 from conversation context.
- The intent is identified as get_status.
- The current manuscript state is returned.
- The system does not unnecessarily ask the user to provide the manuscript ID again.

This behavior is covered by the D5 evaluation test suite.

---

## 6. Negative and Edge-Case Evaluation

The evaluation includes cases where the system must refuse or safely reject an operation.

### Case 1 – Unknown Manuscript

A status request is made for a manuscript that does not exist.

Expected behavior:

text
Status: NOT_FOUND


The system must not claim that the manuscript was successfully found or processed.

### Case 2 – Treatment Before Approval

An attempt is made to start treatment before the treatment plan has been approved.

Expected behavior:

text
Status: APPROVAL_REQUIRED


The manuscript must remain in the appropriate previous workflow state.

### Case 3 – Completion Before Treatment Starts

An attempt is made to complete treatment while treatment is not in progress.

Expected behavior:

text
Status: NOT_IN_PROGRESS


The system must not mark the treatment as completed.

### Case 4 – Repeated Completion

After treatment has already been completed, another completion request is submitted.

Expected behavior:

text
Status: NOT_IN_PROGRESS


The manuscript must remain:

text
TREATMENT_COMPLETED


### Case 5 – Invalid Backward Transition

After treatment has been completed, an attempt is made to start treatment again.

Expected behavior:

text
Status: INVALID_STAGE


The manuscript must remain:

text
TREATMENT_COMPLETED


---

## 7. Workflow Safety Evaluation

The treatment workflow follows the defined sequence:

text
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


The evaluation verifies that invalid transitions are rejected.

In particular, the system must prevent:

- Starting treatment before approval.
- Completing treatment before treatment starts.
- Restarting treatment after completion.
- Moving a completed manuscript backwards in the workflow.

This ensures that the conversational interface does not bypass the application's business rules.

---

## 8. Action Status Semantics

The evaluation also checks that system responses distinguish between successful and unsuccessful operations.

Examples include:

| Situation | Expected Status |
|---|---|
| Valid operation | Appropriate success status |
| Manuscript does not exist | NOT_FOUND |
| Treatment requires approval | APPROVAL_REQUIRED |
| Treatment is not in progress | NOT_IN_PROGRESS |
| Invalid workflow transition | INVALID_STAGE |
| Treatment successfully completed | COMPLETED |

The assistant should never report a successful treatment action when the underlying operation has been rejected.

---

## 9. Expected Evaluation Evidence

The following evidence should be retained for the final submission:

1. Screenshot of the complete pytest result.
2. Screenshot of the dedicated D5 evaluation tests.
3. Screenshot of the running application/API.
4. Screenshot of at least five conversational scenarios.
5. Screenshot of at least one multi-turn interaction.
6. Screenshot of negative/edge-case handling.
7. Relevant GitHub commit showing the evaluation contribution.

The evidence should be captured from the actual execution environment used for the assignment.

---

## 10. Limitations

The Phase I evaluation has the following limitations:

- The conversational domain is intentionally limited to rare-manuscript conservation workflow tracking.
- The treatment workflow uses simplified business rules.
- The system does not provide expert conservation advice.
- External conservation guideline retrieval is outside the Phase I scope.
- Image-based manuscript condition analysis is outside the Phase I scope.
- The evaluation uses predefined scenarios rather than a large real-world conversational dataset.
- SQLite is used for the Phase I implementation and is not intended as the final production-scale database architecture.

---

## 11. Overall Evaluation

The Phase I implementation demonstrates that ManuscriptCare can:

- Maintain manuscript conversation context.
- Track the manuscript through the required treatment workflow.
- Enforce treatment sequencing rules.
- Handle invalid and unsupported operations safely.
- Provide appropriate status information.
- Support automated regression testing.
- Distinguish successful operations from rejected or unsuccessful operations.

The automated evaluation and scenario testing provide evidence that the core Phase I conversational workflow behaves according to the defined requirements.