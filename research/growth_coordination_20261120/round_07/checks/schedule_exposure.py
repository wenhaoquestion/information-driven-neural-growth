"""Count actual route visits when a periodic and a square-spaced sweep can differ."""
from collections import Counter
import csv
import gzip
import hashlib
import json
from math import isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVAL = HERE.parents[1] / "round_06/evaluation"
B = 64
J = 45
C = B * J


def visit_window(t):
    sweep = isqrt((t - 1) // C)
    offset = t - 1 - C*sweep*sweep
    return offset // B if offset < C else None


def count_file(name, scores):
    path = EVAL / "ledgers" / (name + ".csv.gz")
    assert hashlib.sha256(path.read_bytes()).hexdigest() == scores["ledger_sha256"]
    visits, dark, dormant_skips, first = Counter(), Counter(), 0, {}
    with gzip.open(path, "rt", newline="") as file:
        for row in csv.DictReader(file):
            route = row["route"]
            visits[route] += 1
            t = visits[route]
            dense_id = ((t - 1) // B) % J
            square = visit_window(t)
            if square is None:
                dark[route] += 1
                first.setdefault(route, row["timestamp"])
                if dense_id not in scores["warm_rankings"][route][:3]:
                    dormant_skips += 1
            else:
                assert dense_id == square

    # Direct independent integer enumeration of all scheduled open-interval lengths.
    expected = sum(n - sum(min(C, n - r*r*C) for r in range(isqrt((n-1)//C)+1))
                   for n in visits.values())
    assert expected == sum(dark.values())
    assert dict(visits) == scores["deployment"]["visits_by_route"]
    return dict(cases=sum(visits.values()), routes=len(visits), visits_by_route=dict(visits),
                rows_between_square_sweeps=sum(dark.values()), rows_by_affected_route=dict(dark),
                first_between_sweeps=first, resident_ids_fixed_to_warm_top_three_only=dict(
                    omitted_shadow_forecasts=dormant_skips, omitted_shadow_updates=dormant_skips),
                routes_never_between_sweeps=sorted(set(visits)-set(dark)))


if __name__ == "__main__":
    streams = json.loads((EVAL / "results.json").read_text())["streams"]
    out = {k: count_file(k, v) for k, v in streams.items()}
    (HERE / "schedule_exposure.json").write_text(json.dumps(out, indent=2) + "\n")
    for label, s in out.items():
        print(label, s["cases"], s["rows_between_square_sweeps"], s["rows_by_affected_route"],
              s["resident_ids_fixed_to_warm_top_three_only"]["omitted_shadow_updates"])
