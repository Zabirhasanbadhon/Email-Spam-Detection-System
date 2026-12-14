"""Central configuration + shared text preprocessing (used by training AND the GUI)."""
import os
import re
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ---- EDIT THIS to point to your dataset CSV --------------------------------
DATASET_PATH = os.path.join(BASE_DIR, "dataset", "spam.csv")
# -----------------------------------------------------------------------------

MODELS_DIR = os.path.join(BASE_DIR, "models")
MODEL_PATH = os.path.join(MODELS_DIR, "spam_model.pkl")
VECTORIZER_PATH = os.path.join(MODELS_DIR, "tfidf_vectorizer.pkl")
METRICS_PATH = os.path.join(MODELS_DIR, "metrics.json")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
HISTORY_PATH = os.path.join(BASE_DIR, "prediction_history.csv")

COLORS = {
    "primary": "#2563EB", "bg": "#F1F5F9", "sidebar": "#0F172A",
    "success": "#16A34A", "danger": "#DC2626", "text": "#1E293B",
    "muted": "#64748B", "card": "#FFFFFF", "border": "#E2E8F0",
}


def clean_text(text) -> str:
    """Lowercase, normalise URLs/emails/numbers, strip punctuation, drop stopwords."""
    text = str(text).lower()
    text = re.sub(r"https?://\S+|www\.\S+", " urltoken ", text)
    text = re.sub(r"\S+@\S+\.\S+", " emailtoken ", text)
    text = re.sub(r"\d+", " numtoken ", text)
    text = re.sub(r"[^a-z\s]", " ", text)
    words = [w for w in text.split() if w not in ENGLISH_STOP_WORDS and len(w) > 1]
    return " ".join(words)
