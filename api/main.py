
from pathlib import Path
import sys

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ai_engine"))

from predict import predict
from detect import load_model

app = FastAPI(
    title="SecureHTTPScope AI/ML API",
    version="1.0.0",
)


class TrafficWindow(BaseModel):
    duration: float = Field(gt=0)
    total_packets: float = Field(ge=0)
    total_bytes: float = Field(ge=0)
    avg_packet_size: float = Field(ge=0)
    packets_per_second: float = Field(ge=0)
    bytes_per_second: float = Field(ge=0)
    tls_handshakes: float = Field(ge=0)
    failed_handshakes: float = Field(ge=0)
    unique_destinations: float = Field(ge=0)


@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "SecureHTTPScope AI/ML",
    }


@app.get("/ready")
def ready():
    try:
        load_model()
        return {
            "status": "ready",
            "model": "IsolationForest",
        }
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="ML model is not ready",
        )


@app.post("/predict")
def predict_traffic(window: TrafficWindow):
    try:
        return predict(window.model_dump())
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))
