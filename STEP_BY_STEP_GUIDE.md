# Group 49 — Step-by-Step Execution Guide

## Step 0 — Team and repository
1. Register exactly four members and coordinator.
2. Create the GitHub repository.
3. Copy this project into the repository.
4. Replace `[NAME / REG]` placeholders.
5. Make the first commit: `assignment-1 phase1 baseline`.

## Step 1 — Run locally
```bash
python -m venv .venv
# activate the environment
pip install -r requirements.txt
pytest -q
python scripts/evaluate_nlu.py
uvicorn src.app.main:app --reload
```
Open `/` and `/docs`.

## Step 2 — Demonstrate the happy path
Use a fresh session:
1. `Register RM104`
2. `It has moderate foxing and a torn folio`
3. `What is the status?`
4. `Create a treatment plan`
5. `Approve the treatment`
6. `Start treatment`
7. `Complete treatment`

Capture the outputs in BITS Prayogshala.

## Step 3 — Demonstrate multi-turn memory
Use:
```text
Register RM105
It has severe foxing
What is the status?
```
The third message must resolve RM105 without asking for its ID again.

## Step 4 — Demonstrate negative behavior
Use a fresh manuscript:
```text
Register RM106
Complete treatment
```
Expected: rejection because treatment is not in progress.

Then test:
```text
Start treatment
```
Expected: rejection because assessment/plan/approval prerequisites are missing.

## Step 5 — Unknown input
```text
What is the status of RM999?
```
Expected: graceful not-found response; no crash and no false success.

## Step 6 — Collect test evidence
Run:
```bash
pytest -q
python scripts/evaluate_nlu.py
python scripts/run_scenarios.py
```
Save screenshots and copy actual outputs into the evidence folder.

## Step 7 — Git ownership
Each member must:
- own a real module;
- make meaningful commits;
- run their module;
- explain one challenge and resolution;
- have a matching timestamp in the Stream recording.

## Step 8 — Report
Update the report with:
- names/registration numbers;
- actual GitHub URL;
- actual Stream URL;
- actual commit IDs;
- actual video timestamps;
- BITS screenshots;
- actual test results.

## Step 9 — Final tag
```bash
git add .
git commit -m "assignment-1 phase1 final"
git tag assignment-1
git push origin main --tags
```

## Step 10 — Stream recording order
Recommended 15-minute structure:
- 0:00–1:30: Member 1 — problem + architecture
- 1:30–4:30: Member 1 — NLU + conversation module execution
- 4:30–7:00: Member 2 — SQLite + state machine execution
- 7:00–9:30: Member 3 — FastAPI + UI execution
- 9:30–12:30: Member 4 — tests + evaluation execution
- 12:30–14:30: full happy-path conversation
- 14:30–15:30: negative case + limitations + Phase II extension

Adjust timing so all four members have meaningful execution and explanation time.
