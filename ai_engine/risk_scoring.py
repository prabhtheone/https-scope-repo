def assess_risk(result):
    """Heuristic severity, not a calibrated probability of attack."""
    reasons = []
    packets = result["total_packets"]
    pps = result["packets_per_second"]
    handshakes = result["tls_handshakes"]
    failed = result["failed_handshakes"]
    destinations = result["unique_destinations"]
    failure_rate = failed / handshakes if handshakes else 0.0

    if failure_rate >= 0.5 and handshakes >= 5:
        reasons.append("High proportion of failed TLS handshakes")
    elif failure_rate >= 0.2 and handshakes >= 5:
        reasons.append("Elevated TLS handshake failure rate")
    if pps >= 150:
        reasons.append("Unusually high packet rate")
    if packets >= 250:
        reasons.append("High packet volume in the observation window")
    if destinations >= 12:
        reasons.append("Unusually broad destination fan-out")
    if result.get("is_anomaly"):
        reasons.append("Traffic pattern differs from the learned baseline")

    # Transparent heuristic points; not a probability.
    points = 0
    points += 35 if failure_rate >= .5 and handshakes >= 5 else 15 if failure_rate >= .2 and handshakes >= 5 else 0
    points += 25 if pps >= 150 else 0
    points += 20 if packets >= 250 else 0
    points += 20 if destinations >= 12 else 0
    points += 15 if result.get("is_anomaly") else 0
    score = min(points, 100)

    if score >= 60:
        level = "High"
    elif score >= 25:
        level = "Medium"
    else:
        level = "Low"

    return {
        **result,
        "risk_score": score,
        "risk_level": level,
        "reasons": reasons or ["No configured high-risk indicators observed"],
        "disclaimer": "An anomaly or risk score is not proof of a cyberattack.",
    }
