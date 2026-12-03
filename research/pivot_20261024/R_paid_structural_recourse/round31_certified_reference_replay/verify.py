"""Verify an r31-v1 history from the original source and the portable certificate."""
import argparse
import json
import sys
from fractions import Fraction
from pathlib import Path

from shared import EXPRESSIONS, Source


class Rejected(ValueError):
    """A certificate field or a replayed physical invariant failed."""


def require(condition, location, message):
    if not condition:
        raise Rejected(f"{location}: {message}")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "JSON", f"duplicate key {key!r}")
        result[key] = value
    return result


def exact(actual, expected, location):
    """JSON booleans and floats must not pass as integer IDs or indices."""
    require(type(actual) is type(expected), location,
            f"expected {type(expected).__name__}, got {type(actual).__name__}")
    if isinstance(expected, list):
        require(len(actual) == len(expected), location, "wrong list length")
        for index, value in enumerate(expected):
            exact(actual[index], value, f"{location}[{index}]")
    elif isinstance(expected, dict):
        require(actual.keys() == expected.keys(), location, "wrong object fields")
        for key, value in expected.items():
            exact(actual[key], value, f"{location}.{key}")
    else:
        require(actual == expected, location, f"expected {expected!r}, got {actual!r}")


def read_fraction(text, location):
    require(type(text) is str, location, "expected a reduced rational string")
    try:
        value = Fraction(text)
    except (ValueError, ZeroDivisionError) as exc:
        raise Rejected(f"{location}: invalid rational") from exc
    require(str(value) == text, location, "expected canonical rational spelling")
    return value


def original_denominators(src):
    """Bounds for the exact original min/log DAG, independent of all plan costs.

    For univariate ordered binary posteriors the original at-most-k optimum
    has an exact k-cell interval representative (fixed-report assignment
    followed by refitting, and strict improvement by splitting). The min over
    possible last nonempty cells therefore includes an original optimizer.
    Lower/upper comparisons are independent and can select different edges.
    """
    n = src.n
    low = {j: src.lower[0, j] for j in range(1, n + 1)}
    high = {j: src.upper[0, j] for j in range(1, n + 1)}
    denominators = {1: (low[n], high[n])}
    for k in range(2, n + 1):
        next_low = {}
        next_high = {}
        for j in range(k, n + 1):
            next_low[j] = min(low[i] + src.lower[i, j] for i in range(k - 1, j))
            next_high[j] = min(high[i] + src.upper[i, j] for i in range(k - 1, j))
        low, high = next_low, next_high
        denominators[k] = (low[n], high[n])
    for k, (lower, upper) in denominators.items():
        require(0 < lower <= upper <= (1 + src.eps / 16) * lower,
                f"original U_{k}", "denominator precision insufficient")
    return denominators


class Replay:
    def __init__(self, src, certificate):
        self.src = src
        self.certificate = certificate
        self.den = original_denominators(src)
        self.events = certificate["events"]
        self.index = 0
        self.k = 2
        self.tokens = {}  # occupied gap -> permanent token ID
        self.next_token = 2
        self.mass = Fraction(0)
        self.moves = 0
        self.splits = 0
        self.peak = 0
        self.outputs = []

    def location(self, label):
        return f"events[{self.index}] K={self.k} {label}"

    def peek(self, label):
        require(self.index < len(self.events), self.location(label), "missing event")
        row = self.events[self.index]
        require(type(row) is dict, self.location(label), "expected event object")
        return row

    def integer(self, row, key, label):
        value = row.get(key)
        require(type(value) is int, self.location(f"{label}.{key}"), "expected integer")
        return value

    def accept(self, kind, cuts, resident, extra=None, formal=False):
        location = self.location(kind)
        row = self.peek(kind)
        exact(row.get("event"), kind, location + ".event")
        expected = {"K": self.k, "den": self.k, "W": resident, "cuts": cuts}
        if extra:
            expected.update(extra)
        require(set(row) == set(expected) | {"event", "l", "u"}, location,
                "unexpected or missing event field")
        for field, value in expected.items():
            exact(row[field], value, f"{location}.{field}")

        require(len(cuts) + 1 <= resident <= self.k + 1, location + ".W",
                "invalid resident/service occupancy")
        bounds = [0, *cuts, self.src.n]
        cells = list(zip(bounds, bounds[1:]))
        numerator_low = sum(self.src.lower[cell] for cell in cells)
        numerator_high = sum(self.src.upper[cell] for cell in cells)
        denom_low, denom_high = self.den[self.k]
        claimed_low = read_fraction(row["l"], location + ".l")
        claimed_high = read_fraction(row["u"], location + ".u")
        require(0 < claimed_low <= numerator_low / denom_high, location + ".l",
                "claimed lower end does not enclose the rebuilt ratio")
        require(numerator_high / denom_low <= claimed_high, location + ".u",
                "claimed upper end does not enclose the rebuilt ratio")
        require(claimed_high <= (1 + self.src.eps / 8) * claimed_low, location,
                "ratio enclosure too wide")
        if formal:
            require(claimed_high <= 1 + self.src.eps, location + ".u",
                    "committed output exceeds the allowed upper endpoint")
            self.outputs.append({"K": self.k, "cuts": list(cuts)})
        self.peak = max(self.peak, resident)
        self.index += 1

    def move(self):
        row = self.peek("E.old")
        old = self.integer(row, "from", "E.old")
        new = self.integer(row, "to", "E.old")
        cuts = sorted(self.tokens)
        q = len(cuts) + 1
        require(old in self.tokens, self.location("E.old.from"), "unoccupied source gap")
        position = cuts.index(old)
        left = cuts[position - 1] if position else 0
        right = cuts[position + 1] if position + 1 < len(cuts) else self.src.n
        require(left < new < right and old != new, self.location("E.old.to"),
                "target must be another gap strictly inside the adjacent pair")
        token = self.tokens[old]
        self.accept("E.old", cuts, q, {"token": token, "from": old, "to": new})
        self.accept("E.buffer", cuts, q + 1)
        merged = [p for p in cuts if p != old]
        self.accept("E.merge", merged, q + 1)
        self.accept("E.release1", merged, q)
        self.accept("E.release2", merged, q - 1)
        self.accept("E.prepare", merged, q)
        restored = sorted([*merged, new])
        charge = abs(self.src.prefix[new] - self.src.prefix[old])
        self.accept("E.restore", restored, q, {"token": token, "charge": str(charge)})
        del self.tokens[old]
        self.tokens[new] = token
        self.moves += 1
        self.mass += charge

    def split(self):
        row = self.peek("S.prepare")
        gap = self.integer(row, "at", "S.prepare")
        cuts = sorted(self.tokens)
        require(0 < gap < self.src.n and gap not in self.tokens,
                self.location("S.prepare.at"), "split needs a new internal gap")
        left = max((p for p in cuts if p < gap), default=0)
        right = min((p for p in cuts if p > gap), default=self.src.n)
        q = len(cuts) + 1
        self.accept("S.prepare", cuts, q + 1, {"at": gap, "parent": [left, right]})
        self.accept("S.commit", sorted([*cuts, gap]), q + 1, {
            "at": gap, "token": self.next_token, "children": [[left, gap], [gap, right]],
        })
        self.tokens[gap] = self.next_token
        self.next_token += 1
        self.splits += 1

    def run(self):
        row = self.peek("initial")
        cuts = row.get("cuts")
        require(type(cuts) is list and len(cuts) == 1 and type(cuts[0]) is int
                and 0 < cuts[0] < self.src.n, self.location("initial.cuts"),
                "free initial state must have exactly one internal cut")
        self.tokens[cuts[0]] = 1
        self.accept("initial", sorted(self.tokens), 2, {"token": 1}, formal=True)

        for k in range(3, self.src.n):
            self.k = k
            self.accept("enter", sorted(self.tokens), k - 1)
            stage_s = 0
            while True:
                kind = self.peek("stage").get("event")
                if kind == "E.old":
                    self.move()
                elif kind == "S.prepare":
                    require(stage_s == 0, self.location("S.prepare"), "second stage split")
                    self.split()
                    stage_s += 1
                elif kind == "output":
                    require(stage_s == 1 and len(self.tokens) + 1 == k,
                            self.location("output"), "stage lacks its one split")
                    self.accept("output", sorted(self.tokens), k, formal=True)
                    break
                else:
                    raise Rejected(f"{self.location('stage')}: unexpected event {kind!r}")

        require(self.index == len(self.events), f"events[{self.index}]", "trailing event")
        totals = {"M": str(self.mass), "J": self.moves, "S": self.splits, "W": self.peak}
        exact(self.certificate["totals"], totals, "totals")
        n, eps = self.src.n, self.src.eps
        light = sum(m < Fraction(1, 2 * n) for m in self.src.masses)
        require(self.splits == n - 3, "totals.S", "wrong number of permanent births")
        require(eps * self.mass ** 4 <= 44 ** 4, "totals.M", "mass budget exceeded")
        require(self.moves <= (n - 2) ** 2 // 4
                and eps * max(0, self.moves - 10 * light ** 2) ** 4 <= (64 * n) ** 4,
                "totals.J", "movement budget exceeded")
        return {
            "accepted": True, **totals, "s": light, "events": self.index,
            "outputs": self.outputs,
            "denominators": {str(k): [str(lo), str(hi)] for k, (lo, hi) in self.den.items()},
        }


def verify(source_path, certificate_path):
    src = Source.load(source_path)
    # A valid trace has O(N^2) transactions and at most O(N) cuts per event.
    # Limit untrusted serialized proofs before allocating the JSON tree.
    max_bytes = 65536 * (src.n + 1) ** 3 * (Path(source_path).stat().st_size + 1) ** 2
    require(Path(certificate_path).stat().st_size <= max_bytes,
            "certificate", "exceeds source-dependent size limit")
    with open(certificate_path, encoding="utf-8") as stream:
        cert = json.load(stream, object_pairs_hook=unique_object)
    require(type(cert) is dict and set(cert) == {
        "format", "expressions", "events", "totals", "metadata"
    }, "certificate", "wrong top-level fields")
    exact(cert["format"], "r31-v1", "format")
    exact(cert["expressions"], EXPRESSIONS, "expressions")
    require(type(cert["metadata"]) is dict, "metadata", "expected provenance object")
    require(type(cert["events"]) is list, "events", "expected event array")
    require(len(cert["events"]) <= 1 + 4 * (src.n - 3) + 7 * ((src.n - 2) ** 2 // 4),
            "events", "event count exceeds the possible movement budget")
    return Replay(src, cert).run()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("certificate", type=Path)
    args = parser.parse_args()
    try:
        report = verify(args.source, args.certificate)
    except (ValueError, OSError, KeyError, TypeError, ZeroDivisionError, RecursionError) as exc:
        print(f"REJECT {exc}", file=sys.stderr)
        return 1
    print(json.dumps(report, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
