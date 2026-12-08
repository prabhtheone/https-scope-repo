
from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)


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


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_predict_valid_traffic():
    response = client.post("/predict", json=valid_traffic())

    assert response.status_code == 200

    result = response.json()
    assert "prediction" in result
    assert "risk_score" in result
    assert "risk_level" in result
    assert "reasons" in result


def test_predict_rejects_zero_duration():
    data = valid_traffic()
    data["duration"] = 0

    response = client.post("/predict", json=data)

    assert response.status_code == 422


def test_predict_rejects_invalid_handshakes():
    data = valid_traffic()
    data["failed_handshakes"] = 8

    response = client.post("/predict", json=data)

    assert response.status_code == 400
    assert "failed_handshakes cannot exceed tls_handshakes" in response.json()["detail"]

def test_predict_rejects_missing_field():
    data = valid_traffic()
    del data["total_packets"]

    response = client.post("/predict", json=data)

    assert response.status_code == 422


def test_predict_rejects_negative_feature():
    data = valid_traffic()
    data["total_bytes"] = -100

    response = client.post("/predict", json=data)

    assert response.status_code == 422


def test_predict_rejects_invalid_input_type():
    data = valid_traffic()
    data["total_packets"] = "invalid"

    response = client.post("/predict", json=data)

    assert response.status_code == 422


def test_predict_handles_missing_model(monkeypatch):
    import api.main as main_module

    def raise_missing_model(data):
        raise FileNotFoundError("Model not found")

    monkeypatch.setattr(main_module, "predict", raise_missing_model)

    response = client.post("/predict", json=valid_traffic())

    assert response.status_code == 400
    assert response.json()["detail"] == "Model not found"
