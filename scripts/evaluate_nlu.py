import csv
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from src.app.nlu import IntentClassifier
from src.app.config import INTENT_DATASET

rows = list(csv.DictReader(open(INTENT_DATASET, encoding="utf-8")))
texts = [r["text"] for r in rows]
labels = [r["intent"] for r in rows]
train_x, test_x, train_y, test_y = train_test_split(texts, labels, test_size=0.25, random_state=42, stratify=labels)

# Independent evaluation model with the same feature strategy as the runtime classifier.
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion
from sklearn.linear_model import LogisticRegression
vectorizer = FeatureUnion([
    ("word", TfidfVectorizer(lowercase=True, ngram_range=(1,2), sublinear_tf=True)),
    ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(3,5), sublinear_tf=True)),
])
X_train = vectorizer.fit_transform(train_x)
model = LogisticRegression(max_iter=3000, random_state=42, C=2.0)
model.fit(X_train, train_y)
pred = model.predict(vectorizer.transform(test_x))
acc = accuracy_score(test_y, pred)
print(f"Dataset size: {len(rows)}")
print(f"Train size: {len(train_x)}")
print(f"Test size: {len(test_x)}")
print(f"Intent accuracy: {acc:.3f}")
print(classification_report(test_y, pred, digits=3, zero_division=0))
