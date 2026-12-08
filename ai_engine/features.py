import math
"""Feature contract for one aggregated HTTPS traffic window."""
FEATURES = [
    "duration",
    "total_packets",
    "total_bytes",
    "avg_packet_size",
    "packets_per_second",
    "bytes_per_second",
    "tls_handshakes",
    "failed_handshakes",
    "unique_destinations",
]

def validate_features(data):
    missing = [name for name in FEATURES if name not in data]
    if missing:
        raise ValueError(f"Missing required features: {missing}")
    clean = {}
    for name in FEATURES:
        value = float(data[name])
        if not math.isfinite(value):
            raise ValueError(f"{name} must be a finite number")
        if value < 0:
            raise ValueError(f"{name} cannot be negative")
        clean[name] = value
    if clean["duration"] <= 0:
        raise ValueError("duration must be greater than zero")
    if clean["failed_handshakes"] > clean["tls_handshakes"]:
        raise ValueError("failed_handshakes cannot exceed tls_handshakes")
    return clean
