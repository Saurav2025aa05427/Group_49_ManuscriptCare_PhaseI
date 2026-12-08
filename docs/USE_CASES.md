# Group 49 — Use Cases and Acceptance Criteria

| ID | Scenario | Example user input | Expected behavior | Success criterion |
|---|---|---|---|---|
| UC1 | Register manuscript | `Register RM104` | Creates manuscript and initializes workflow | RM-104 exists with REGISTERED status |
| UC2 | Record condition | `It has moderate foxing and a torn folio` | Uses current manuscript context and records assessment | Assessment stored; status becomes CONDITION_ASSESSED |
| UC3 | Check status | `What is the status?` | Uses remembered manuscript ID and reports actual backend state | Correct state + next step returned without asking ID again |
| UC4 | Create treatment plan | `Create a treatment plan` | Creates plan only after assessment and clearly marks it pending approval | Plan stored; status TREATMENT_PLANNED; action status PENDING_APPROVAL |
| UC5 | Approve treatment | `Approve the treatment` | Approves existing plan | Plan approved and status becomes TREATMENT_APPROVED |
| UC6 | Start treatment | `Start treatment` | Starts only after all prerequisites | Status becomes TREATMENT_IN_PROGRESS |
| UC7 | Complete treatment | `Complete treatment` | Completes only when treatment is in progress | Status becomes TREATMENT_COMPLETED |
| NEG1 | Missing context | `Start treatment` with no current manuscript | Asks for manuscript ID | No backend action is executed |
| NEG2 | Invalid sequence | `Complete treatment` before start | Rejects operation | No false success; status remains unchanged |
| NEG3 | Unknown manuscript | `What is the status of RM999?` | Reports not found | No crash; user is told to register first |
