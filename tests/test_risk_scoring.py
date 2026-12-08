
from ai_engine.risk_scoring import assess_risk


def base_result():
    return {
        "total_packets": 100,
        "packets_per_second": 10,
        "tls_handshakes": 5,
        "failed_handshakes": 0,
        "unique_destinations": 2,
        "is_anomaly": False,
    }


def test_low_risk():
    result = assess_risk(base_result())

    assert result["risk_score"] == 0
    assert result["risk_level"] == "Low"


def test_anomaly_adds_15_points():
    data = base_result()
    data["is_anomaly"] = True

    result = assess_risk(data)

    assert result["risk_score"] == 15


def test_elevated_handshake_failure():
    data = base_result()
    data["tls_handshakes"] = 10
    data["failed_handshakes"] = 3

    result = assess_risk(data)

    assert result["risk_score"] == 15


def test_high_handshake_failure():
    data = base_result()
    data["tls_handshakes"] = 10
    data["failed_handshakes"] = 6

    result = assess_risk(data)

    assert result["risk_score"] == 35


def test_multiple_risk_indicators():
    data = base_result()
    data.update({
        "total_packets": 300,
        "packets_per_second": 200,
        "tls_handshakes": 10,
        "failed_handshakes": 6,
        "unique_destinations": 15,
        "is_anomaly": True,
    })

    result = assess_risk(data)

    assert result["risk_score"] == 100
    assert result["risk_level"] == "High"


def test_risk_score_never_exceeds_100():
    data = base_result()
    data.update({
        "total_packets": 300,
        "packets_per_second": 200,
        "tls_handshakes": 10,
        "failed_handshakes": 10,
        "unique_destinations": 15,
        "is_anomaly": True,
    })

    result = assess_risk(data)

    assert result["risk_score"] <= 100


def test_disclaimer_is_present():
    result = assess_risk(base_result())

    assert "not proof" in result["disclaimer"]


def test_zero_handshakes_do_not_cause_division_error():
    data = base_result()
    data["tls_handshakes"] = 0
    data["failed_handshakes"] = 0

    result = assess_risk(data)

    assert result["risk_score"] == 0


def test_exactly_20_percent_handshake_failures():
    data = base_result()
    data["tls_handshakes"] = 10
    data["failed_handshakes"] = 2

    result = assess_risk(data)

    assert result["risk_score"] == 15
    assert "Elevated TLS handshake failure rate" in result["reasons"]


def test_exactly_50_percent_handshake_failures():
    data = base_result()
    data["tls_handshakes"] = 10
    data["failed_handshakes"] = 5

    result = assess_risk(data)

    assert result["risk_score"] == 35
    assert "High proportion of failed TLS handshakes" in result["reasons"]


def test_high_packet_rate_boundary():
    data = base_result()
    data["packets_per_second"] = 150

    result = assess_risk(data)

    assert result["risk_score"] == 25


def test_high_destination_count_boundary():
    data = base_result()
    data["unique_destinations"] = 12

    result = assess_risk(data)

    assert result["risk_score"] == 20
