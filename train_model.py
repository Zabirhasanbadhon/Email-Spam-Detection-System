"""Train, evaluate and save the spam classifier.  Run:  python train_model.py"""
import json
import os

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, classification_report,
                             confusion_matrix, f1_score, precision_score,
                             recall_score)
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC

from config import (DATASET_PATH, METRICS_PATH, MODEL_PATH, MODELS_DIR,
                    VECTORIZER_PATH, clean_text)

LABEL_COLS = ("v1", "label", "category", "class", "type", "spam")
TEXT_COLS = ("v2", "text", "message", "email", "sms", "body")
LABEL_MAP = {"spam": 1, "ham": 0, "1": 1, "0": 0, "1.0": 1, "0.0": 0}


def load_dataset(path=DATASET_PATH):
    """Load CSV, auto-detect columns, drop missing/duplicates, clean text."""
    if not os.path.isfile(path):
        raise FileNotFoundError(
            f"Dataset not found at:\n{path}\n\nDownload spam.csv and place it there "
            "(see README.md), or change DATASET_PATH in config.py.")
    df = None
    for enc in ("utf-8", "latin-1"):  # the popular Kaggle spam.csv is latin-1
        try:
            df = pd.read_csv(path, encoding=enc)
            break
        except UnicodeDecodeError:
            continue
    cols = {c.lower().strip(): c for c in df.columns}
    label_col = next((cols[c] for c in LABEL_COLS if c in cols), None)
    text_col = next((cols[c] for c in TEXT_COLS if c in cols and cols[c] != label_col), None)
    if label_col is None or text_col is None:
        raise ValueError(f"Could not find label/text columns. Found: {list(df.columns)}")

    df = df[[label_col, text_col]].copy()
    df.columns = ["label", "text"]
    raw_rows = len(df)
    df = df.dropna()                                        # missing values
    df["label"] = df["label"].astype(str).str.strip().str.lower().map(LABEL_MAP)
    df = df.dropna(subset=["label"])
    df["label"] = df["label"].astype(int)
    df = df.drop_duplicates(subset="text").reset_index(drop=True)  # duplicates
    df["clean"] = df["text"].map(clean_text)
    df = df[df["clean"].str.len() > 0].reset_index(drop=True)

    stats = {
        "dataset_name": os.path.basename(path), "raw_rows": raw_rows,
        "total": int(len(df)), "spam": int((df.label == 1).sum()),
        "ham": int((df.label == 0).sum()), "removed": int(raw_rows - len(df)),
    }
    return df, stats


def _metrics(y_true, y_pred):
    return {"accuracy": accuracy_score(y_true, y_pred),
            "precision": precision_score(y_true, y_pred, zero_division=0),
            "recall": recall_score(y_true, y_pred, zero_division=0),
            "f1": f1_score(y_true, y_pred, zero_division=0)}


def train(dataset_path=DATASET_PATH, progress=print):
    progress("Loading dataset...")
    df, stats = load_dataset(dataset_path)
    progress(f"Records: {stats['total']}  Spam: {stats['spam']}  Ham: {stats['ham']}  "
             f"(removed {stats['removed']} missing/duplicate rows)")

    X_train, X_test, y_train, y_test = train_test_split(
        df["clean"], df["label"], test_size=0.2, random_state=42, stratify=df["label"])

    vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True)
    Xtr = vectorizer.fit_transform(X_train)
    Xte = vectorizer.transform(X_test)

    candidates = {
        "Multinomial Naive Bayes": MultinomialNB(alpha=0.1),
        "Logistic Regression": LogisticRegression(max_iter=1000, class_weight="balanced"),
        "Support Vector Machine": LinearSVC(class_weight="balanced"),
    }
    comparison, main_model = [], None
    for name, clf in candidates.items():
        clf.fit(Xtr, y_train)
        m = _metrics(y_test, clf.predict(Xte))
        comparison.append({"model": name, **m})
        progress(f"{name:28s} acc={m['accuracy']:.4f} f1={m['f1']:.4f}")
        if name == "Multinomial Naive Bayes":   # deployed model (per project spec)
            main_model = clf

    pred = main_model.predict(Xte)
    main = _metrics(y_test, pred)
    results = {
        "model_name": "Multinomial Naive Bayes", **main,
        "confusion_matrix": confusion_matrix(y_test, pred, labels=[0, 1]).tolist(),
        "report": classification_report(y_test, pred, target_names=["Not Spam", "Spam"], digits=4),
        "comparison": comparison, "stats": stats,
        "preview": [{"label": "Spam" if r.label else "Ham", "text": r.text[:150]}
                    for r in df.head(100).itertuples()],
    }

    os.makedirs(MODELS_DIR, exist_ok=True)
    joblib.dump(main_model, MODEL_PATH)
    joblib.dump(vectorizer, VECTORIZER_PATH)
    with open(METRICS_PATH, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    progress(f"Saved model -> {MODEL_PATH}")
    return results


if __name__ == "__main__":
    try:
        train()
    except Exception as exc:
        print("Training failed:", exc)
