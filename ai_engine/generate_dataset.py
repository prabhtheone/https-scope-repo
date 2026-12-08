
"""Generate a clearly labelled SYNTHETIC dataset for pipeline development only."""
from pathlib import Path

import numpy as np
import pandas as pd


OUT = Path(__file__).parent / "dataset" / "synthetic_https_traffic.csv"


def make_rows(n, suspicious=False, rng=None):
    """Generate synthetic traffic rows using the supplied random generator."""
    if rng is None:
        rng = np.random.default_rng(42)

    rows = []

    for _ in range(n):
        duration = float(np.clip(rng.lognormal(2.0, .55), 1, 300))

        if not suspicious:
            packets = int(np.clip(rng.lognormal(3.0, .55), 2, 180))
            avg_size = float(np.clip(rng.normal(850, 220), 100, 1450))
            handshakes = int(rng.integers(1, 5))
            failed = int(rng.binomial(handshakes, .025))
            destinations = int(rng.integers(1, 4))

        else:
            kind = int(rng.integers(0, 4))

            if kind == 0:  # volume spike
                packets = int(rng.integers(250, 1800))
                avg_size = float(rng.uniform(500, 1400))
                handshakes = int(rng.integers(2, 15))
                failed = int(rng.binomial(handshakes, .08))
                destinations = int(rng.integers(1, 8))

            elif kind == 1:  # handshake failures
                packets = int(rng.integers(10, 180))
                avg_size = float(rng.uniform(200, 1200))
                handshakes = int(rng.integers(8, 50))
                failed = int(
                    rng.integers(max(1, handshakes // 2), handshakes + 1)
                )
                destinations = int(rng.integers(1, 5))

            elif kind == 2:  # destination fan-out
                packets = int(rng.integers(30, 250))
                avg_size = float(rng.uniform(250, 1300))
                handshakes = int(rng.integers(10, 70))
                failed = int(rng.binomial(handshakes, .08))
                destinations = int(rng.integers(12, 90))

            else:  # unusually high packet rate
                duration = float(rng.uniform(1, 8))
                packets = int(rng.integers(400, 1500))
                avg_size = float(rng.uniform(200, 1300))
                handshakes = int(rng.integers(1, 20))
                failed = int(rng.binomial(handshakes, .15))
                destinations = int(rng.integers(1, 10))

        total_bytes = float(packets * avg_size)

        rows.append({
            "duration": duration,
            "total_packets": packets,
            "total_bytes": total_bytes,
            "avg_packet_size": total_bytes / packets,
            "packets_per_second": packets / duration,
            "bytes_per_second": total_bytes / duration,
            "tls_handshakes": handshakes,
            "failed_handshakes": failed,
            "unique_destinations": destinations,
            "label": int(suspicious),
        })

    return rows


def generate_dataset(output_path=OUT, random_state=42):
    """Generate and save the reproducible synthetic dataset."""
    rng = np.random.default_rng(random_state)

    rows = (
        make_rows(1500, suspicious=False, rng=rng)
        + make_rows(300, suspicious=True, rng=rng)
    )

    df = pd.DataFrame(rows)
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)

    print(f"Wrote {len(df)} synthetic rows to {output_path}")
    print(
        df["label"].value_counts().rename({
            0: "normal",
            1: "synthetic suspicious",
        })
    )

    return df


if __name__ == "__main__":
    generate_dataset()
