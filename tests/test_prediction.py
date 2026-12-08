
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ai_engine"))

import detect as detect_module
import predict as prediction_module

from detect import detect_one


def valid_traffic():
    return {
        "duration": 10,
        "total_packets": 100,
        "total_bytes": 50000,
        "avg_packet_size": 500,
        "packets_per_second": 10,
        "bytes_per_second": 5000,
        "tls_handshakes": 5,
        "failed_handshakes": 0,
        "unique_destinations": 2,
    }


class FakeModel:
    def __init__(self, prediction, score):
        self.prediction = prediction
        self.score = score

    def predict(self, frame):
        return [self.prediction]

    def decision_function(self, frame):
        return [self.score]


def test_detect_normal_traffic():
    model = FakeModel(prediction=1, score=0.25)

    result = detect_one(valid_traffic(), model=model)

    assert result["prediction"] == "Normal"
    assert result["is_anomaly"] is False
    assert result["anomaly_score"] == -0.25


def test_detect_suspicious_traffic():
    model = FakeModel(prediction=-1, score=-0.20)

    result = detect_one(valid_traffic(), model=model)

    assert result["prediction"] == "Suspicious"
    assert result["is_anomaly"] is True
    assert result["anomaly_score"] == 0.20


def test_detect_rejects_invalid_features():
    data = valid_traffic()
    data["duration"] = 0

    with pytest.raises(ValueError):
        detect_one(data, model=FakeModel(1, 0.2))


def test_predict_combines_detection_and_risk_scoring(monkeypatch):
    detection_result = {
        **valid_traffic(),
        "prediction": "Suspicious",
        "is_anomaly": True,
        "anomaly_score": 0.20,
        "model": "IsolationForest",
    }

    monkeypatch.setattr(
        prediction_module,
        "detect_one",
        lambda data: detection_result,
    )

    result = prediction_module.predict(valid_traffic())

    assert result["prediction"] == "Suspicious"
    assert result["risk_score"] == 15
    assert result["risk_level"] == "Low"
    assert result["is_anomaly"] is True


def test_load_model_success(monkeypatch):
    fake_model = object()

    monkeypatch.setattr(
        detect_module.Path,
        "exists",
        lambda self: True,
    )
    monkeypatch.setattr(
        detect_module.joblib,
        "load",
        lambda path: fake_model,
    )

    assert detect_module.load_model() is fake_model


def test_load_model_missing_file(monkeypatch):
    monkeypatch.setattr(
        detect_module.Path,
        "exists",
        lambda self: False,
    )

    with pytest.raises(FileNotFoundError, match="Model not found"):
        detect_module.load_model()


def test_detect_output_contains_expected_fields():
    model = FakeModel(prediction=-1, score=-0.123456789)

    result = detect_one(valid_traffic(), model=model)

    assert result["model"] == "IsolationForest"
    assert result["anomaly_score"] == 0.123457
    assert result["is_anomaly"] is True
    assert result["prediction"] == "Suspicious"
