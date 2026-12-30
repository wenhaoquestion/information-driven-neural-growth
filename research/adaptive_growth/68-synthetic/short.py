"""Frozen two-request panel. Bits 1 and 2 buy on X match and miss respectively."""
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def panel():
    # Initial prediction is 3X/8. Rows contain first-stage match status,
    # paid audit indicator, evidence (if any) and final source and weight.
    for mask in range(4):
        for match in (True, False):
            buy = bool(mask & (1 if match else 2))
            cases = (("agree", F(1, 2)), ("differ", F(7 if match else 1, 8))) if buy else (
                ("hidden", F(7, 11) if match else F(1, 5)),)
            for event, p in cases:
                yield [mask, match, buy, event, "X" if p >= F(1, 2) else "Z",
                       str(F(3, 4)*max(p, 1-p))]


def seal():
    digests = {name: sha256((ROOT/name).read_bytes()).hexdigest()
               for name in ("PROTOCOL.md", "short.py")}
    return dict(digests, first="3X/8", final=list(panel()))


if __name__ == "__main__":
    print(json.dumps(seal(), sort_keys=True))
