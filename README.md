# SecureHTTPScope AI/ML starter module

This is a standalone, integration-ready anomaly detection module for aggregated HTTPS/TLS traffic metadata.

## Important dataset note
`synthetic_https_traffic.csv` is generated artificial data. It is for software development and pipeline testing only. It is **not** real network evidence and does not establish real-world attack-detection accuracy. Replace or supplement it with representative, legally collected PCAP-derived metadata before making performance claims.

## 1. Setup (Mac)
From this project folder in Terminal:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 2. Generate the starter dataset

```bash
python ai_engine/generate_dataset.py
```

The script writes `ai_engine/dataset/synthetic_https_traffic.csv`. Label `0` means generated normal-like traffic; label `1` means generated suspicious-like examples. These labels describe the generator, not verified real attacks.

## 3. Train and evaluate

```bash
python ai_engine/train_model.py
python ai_engine/evaluate_model.py
```

Isolation Forest is trained only on rows labelled `0`. Evaluation uses held-out synthetic rows.

## 4. Run the API

```bash
uvicorn api.main:app --reload
```

Open `http://127.0.0.1:8000/docs` to test `/predict`; health check is `/health`.

Example JSON:

```json
{
  "duration": 10,
  "total_packets": 300,
  "total_bytes": 240000,
  "avg_packet_size": 800,
  "packets_per_second": 30,
  "bytes_per_second": 24000,
  "tls_handshakes": 12,
  "failed_handshakes": 8,
  "unique_destinations": 15
}
```

## 5. Input contract for the PCAP teammate

One JSON object / CSV row represents one **aggregated observation window** (not an individual packet). The PCAP module must calculate the same features and units:

- `duration`: seconds
- `total_packets`: packet count
- `total_bytes`: bytes
- `avg_packet_size`: bytes per packet
- `packets_per_second`: packets / second
- `bytes_per_second`: bytes / second
- `tls_handshakes`: observed TLS handshakes
- `failed_handshakes`: observed failed handshakes
- `unique_destinations`: distinct destination endpoints in that window

Agree on window size and handshake-failure definition with the PCAP team before integration. Do not feed raw IP addresses as numeric ML features. Do not decrypt HTTPS payloads.

## Output
The API returns `prediction`, `is_anomaly`, `anomaly_score`, `risk_score`, `risk_level`, `reasons`, and a disclaimer. `anomaly_score` is a model-relative score, not a probability. `risk_score` is a transparent heuristic, not a calibrated probability.

## Integration boundary
The website/backend sends a feature JSON object to `POST /predict` and displays the returned JSON. The AI/ML module does not parse PCAP files itself in this starter version; that remains the PCAP analyzer's job.
