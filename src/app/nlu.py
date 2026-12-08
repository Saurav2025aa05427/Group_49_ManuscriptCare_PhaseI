import csv
import re
from pathlib import Path
from typing import Optional
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion
from sklearn.linear_model import LogisticRegression

INTENTS = [
    "register_manuscript",
    "record_condition",
    "get_status",
    "create_treatment_plan",
    "approve_treatment",
    "start_treatment",
    "complete_treatment",
    "next_step",
    "help",
]

class IntentClassifier:
    def __init__(self, dataset_path: Path):
        texts, labels = [], []
        with open(dataset_path, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                texts.append(row["text"])
                labels.append(row["intent"])
        self.vectorizer = FeatureUnion([
            ("word", TfidfVectorizer(lowercase=True, ngram_range=(1,2), sublinear_tf=True)),
            ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(3,5), sublinear_tf=True)),
        ])
        X = self.vectorizer.fit_transform(texts)
        self.model = LogisticRegression(max_iter=3000, random_state=42, C=2.0)
        self.model.fit(X, labels)

    def predict(self, text: str):
        X = self.vectorizer.transform([text])
        probs = self.model.predict_proba(X)[0]
        idx = probs.argmax()
        return self.model.classes_[idx], float(probs[idx])


def extract_manuscript_id(text: str) -> Optional[str]:
    match = re.search(r"\bRM[- ]?(\d{2,6})\b", text.upper())
    if not match:
        return None
    return f"RM-{match.group(1)}"


def extract_severity(text: str) -> str:
    t = text.lower()
    for s in ("severe", "moderate", "mild", "critical"):
        if s in t:
            return s
    return "moderate"


def extract_condition(text: str) -> str:
    t = text.strip()
    patterns = [
        r"(?:has|shows|with)\s+(.+?)(?:\.|$)",
        r"(?:condition|assessment)\s*(?:is|:)?\s*(.+?)(?:\.|$)",
    ]
    for p in patterns:
        m = re.search(p, t, flags=re.I)
        if m:
            value = m.group(1).strip()
            value = re.sub(r"^(moderate|mild|severe|critical)\s+", "", value, flags=re.I)
            return value
    return t


def extract_title(text: str) -> str:
    m = re.search(r"(?:called|titled|named)\s+['\"]?(.+?)['\"]?$", text.strip(), flags=re.I)
    return m.group(1).strip() if m else "Untitled Rare Manuscript"


def extract_treatment_description(text: str) -> str:
    generic = re.fullmatch(r"(?:create|make|prepare|plan|set up|propose|draft|design)\s+(?:a\s+)?(?:treatment|conservation)?\s*plan\.?", text.strip(), flags=re.I)
    if generic:
        return "Standard conservation treatment based on the recorded condition assessment."
    patterns = [
        r"(?:treatment plan|treatment|plan)\s*(?:is|:)?\s*(.+)$",
    ]
    for p in patterns:
        m = re.search(p, text.strip(), flags=re.I)
        if m and m.group(1).strip() and m.group(1).strip().lower() not in {"plan", "treatment plan"}:
            return m.group(1).strip()
    return "Standard conservation treatment based on the recorded condition assessment."


def clarify_if_ambiguous(text: str, predicted: str, confidence: float):
    # For workflow-changing operations, a low-confidence prediction should
    # never trigger a backend action. Ask the user to clarify instead.
    operational_intents = {
        "record_condition",
        "create_treatment_plan",
        "approve_treatment",
        "start_treatment",
        "complete_treatment",
    }
    if predicted in operational_intents and confidence < 0.45:
        return True
    return False
