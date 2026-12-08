
"""Train Isolation Forest using only the normal training split."""
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.model_selection import train_test_split

from features import FEATURES

HERE = Path(__file__).parent
DATA = HERE / "dataset" / "synthetic_https_traffic.csv"
MODEL = HERE / "models" / "isolation_forest.joblib"


def train(data_path=DATA, model_path=MODEL):
    df = pd.read_csv(data_path)

    if "label" not in df.columns:
        raise ValueError("Dataset must include label (0=normal, 1=suspicious)")

    baseline = df.loc[df["label"] == 0, FEATURES]

    if len(baseline) < 100:
        raise ValueError("Need at least 100 normal baseline rows")

    baseline_train, _ = train_test_split(
        baseline,
        test_size=0.2,
        random_state=42,
    )

    model = IsolationForest(
        n_estimators=300,
        contamination=0.03,
        random_state=42,
        n_jobs=-1,
    )

    model.fit(baseline_train)

    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, model_path)

    print(f"Training rows: {len(baseline_train)}")
    print(f"Saved model to: {model_path}")

    return model


if __name__ == "__main__":
    train()
z