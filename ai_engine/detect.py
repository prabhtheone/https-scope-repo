from pathlib import Path
import joblib
import pandas as pd
from features import FEATURES, validate_features

MODEL_PATH = Path(__file__).parent / "models" / "isolation_forest.joblib"

def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError("Model not found. Run: python ai_engine/train_model.py")
    return joblib.load(MODEL_PATH)

def detect_one(data, model=None):
    clean = validate_features(data)
    if model is None:
        model = load_model()
    frame = pd.DataFrame([clean], columns=FEATURES)
    raw = float(model.decision_function(frame)[0])  # lower means more anomalous
    pred = int(model.predict(frame)[0])             # -1 anomaly, +1 normal
    return {
        **clean,
        "prediction": "Suspicious" if pred == -1 else "Normal",
        "is_anomaly": pred == -1,
        "anomaly_score": round(-raw, 6),  # higher means more anomalous
        "model": "IsolationForest",
    }
