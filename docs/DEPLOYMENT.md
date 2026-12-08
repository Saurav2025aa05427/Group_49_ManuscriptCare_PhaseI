# Deployment and Reproduction

## Phase I deployment technique

The application is intentionally deployed as a local FastAPI service using Uvicorn. This keeps the implementation reproducible and avoids external credentials or hosted chatbot dependencies.

### Startup

```powershell
.\.venv\Scripts\Activate.ps1
$env:PYTHONPATH = "."
uvicorn src.app.main:app --reload
```

Open `http://127.0.0.1:8000/` for the browser UI and `/docs` for Swagger.

### Testing

```powershell
python -m pytest -q
python scripts/evaluate_nlu.py
python scripts/run_scenarios.py
```

The final institutional verification must be executed in BITS Prayogshala as required by the assignment.
