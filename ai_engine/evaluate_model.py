
"""Evaluate Isolation Forest on unseen synthetic traffic."""
from pathlib import Path

import pandas as pd
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split

from detect import load_model
from features import FEATURES

DATA = Path(__file__).parent / "dataset" / "synthetic_https_traffic.csv"


def evaluate():
    df = pd.read_csv(DATA)

    normal = df.loc[df["label"] == 0, FEATURES]
    suspicious = df.loc[df["label"] == 1, FEATURES]

    _, normal_test = train_test_split(
        normal,
        test_size=0.2,
        random_state=42,
    )

    test = pd.concat(
        [normal_test, suspicious],
        ignore_index=True,
    )

    y_true = [0] * len(normal_test) + [1] * len(suspicious)

    model = load_model()

    predictions = (model.predict(test[FEATURES]) == -1).astype(int)

    print(f"Unseen normal samples: {len(normal_test)}")
    print(f"Suspicious samples: {len(suspicious)}")
    print(f"Total test samples: {len(test)}")

    print("\nConfusion matrix (rows=true, columns=predicted):")
    print(confusion_matrix(y_true, predictions, labels=[0, 1]))

    print("\nClassification report:")
    print(
        classification_report(
            y_true,
            predictions,
            labels=[0, 1],
            target_names=["normal", "synthetic suspicious"],
            zero_division=0,
        )
    )

    print("Reminder: These metrics apply only to synthetic data.")


if __name__ == "__main__":
    evaluate()
