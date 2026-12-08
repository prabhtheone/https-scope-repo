
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ai_engine"))

from features import validate_features


def valid_row():
    return {
        "duration": 10,
        "total_packets": 20,
        "total_bytes": 10000,
        "avg_packet_size": 500,
        "packets_per_second": 2,
        "bytes_per_second": 1000,
        "tls_handshakes": 2,
        "failed_handshakes": 0,
        "unique_destinations": 1,
    }


def test_valid_feature_row():
    result = validate_features(valid_row())

    assert result["total_packets"] == 20


def test_failed_handshakes_cannot_exceed_total():
    row = valid_row()
    row["tls_handshakes"] = 1
    row["failed_handshakes"] = 2

    with pytest.raises(ValueError, match="failed_handshakes"):
        validate_features(row)


def test_missing_required_feature():
    row = valid_row()
    del row["total_packets"]

    with pytest.raises(ValueError, match="Missing required features"):
        validate_features(row)


def test_negative_feature_value():
    row = valid_row()
    row["total_bytes"] = -100

    with pytest.raises(ValueError, match="cannot be negative"):
        validate_features(row)


def test_zero_duration():
    row = valid_row()
    row["duration"] = 0

    with pytest.raises(ValueError, match="duration must be greater than zero"):
        validate_features(row)


def test_numeric_string_is_converted():
    row = valid_row()
    row["total_packets"] = "20"

    result = validate_features(row)

    assert result["total_packets"] == 20.0


def test_non_numeric_value_is_rejected():
    row = valid_row()
    row["total_packets"] = "invalid"

    with pytest.raises(ValueError):
        validate_features(row)
