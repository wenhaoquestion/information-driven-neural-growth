"""Commit the actions for every usable audit summary before integrating any losses."""

from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
T = 64
FEE = Q(1, 2)
READ = Q(1, 32)
HALF = Q(1, 2)
SIGNALS = (Q(0), HALF, Q(3, 4), Q(1))
EXTRA_PRIORS = (Q(5, 8), Q(7, 8))


def posterior(rho, prior, d):
    """d counts released disagreements won by X minus those won by Z."""
    if not d:
        return prior
    if rho == 1:
        return Q(d > 0)
    odds = prior / (1 - prior) * ((1 + rho) / (1 - rho)) ** d
    return odds / (1 + odds)


def decisions(rho, p, cost=READ):
    # Keys specify reads, including a zero-weight input if the port is always on.
    add = {"X": rho * p, "Z": rho * (1 - p)}
    source = "X" if p >= HALF else "Z"
    other = "Z" if source == "X" else "X"
    one = {source: add[source]}
    skip = add if add[other] ** 2 > cost else one
    return {"One": one, "Add": add, "Skip": skip, "SkipFee": skip}


def book():
    # Every b uses the same table. At n releases, -n <= d <= n.
    keys = [(r, HALF, d) for r in SIGNALS for d in range(1 - T, T)]
    keys.extend((Q(3, 4), pi, 0) for pi in EXTRA_PRIORS)  # b = T
    return {key: decisions(key[0], posterior(*key)) for key in keys}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def receipt(table):
    rows = [[*key, value] for key, value in sorted(table.items())]
    encoded = json.dumps(rows, sort_keys=True, default=str, separators=(",", ":"))
    return {
        "format": "joint access and linear coefficients v1",
        "source_sha256": {name: digest((ROOT / name).read_bytes())
                          for name in ("PROTOCOL.md", "policy.py")},
        "horizon": T, "fee": str(FEE), "second_read": str(READ),
        "summaries": len(rows), "decision_sha256": digest(encoded.encode("ascii")),
    }


if __name__ == "__main__":
    print(json.dumps(receipt(book()), sort_keys=True, indent=2))
