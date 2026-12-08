import json
import tempfile
from pathlib import Path
from src.app import config, db
from src.app.conversation import ConversationEngine

with tempfile.TemporaryDirectory() as d:
    db_path = Path(d) / "scenario.db"
    config.DB_PATH = db_path
    db.DB_PATH = db_path
    db.init_db()
    engine = ConversationEngine()
    sid = "evidence-session"
    messages = [
        "Register RM900",
        "RM900 has moderate foxing and a torn folio",
        "What is the status?",
        "Create a treatment plan",
        "Approve the treatment",
        "Start treatment",
        "Complete treatment",
    ]
    results=[]
    for m in messages:
        results.append(engine.handle(sid,m))
    print(json.dumps(results, indent=2))
