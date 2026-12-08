from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
DB_PATH = BASE_DIR / "manuscriptcare.db"
INTENT_DATASET = DATA_DIR / "intent_examples.csv"
