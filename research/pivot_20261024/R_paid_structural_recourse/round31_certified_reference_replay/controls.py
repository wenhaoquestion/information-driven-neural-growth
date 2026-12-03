"""The three frozen R31 controls. The general planner and verifier are separate."""
import argparse
import copy
from fractions import Fraction
import json
from pathlib import Path
import sys
from typing import NamedTuple

from shared import Source, cell_bounds, dump_json, load_input, precision_bits


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def frozen_sources():
    a = (
        (Fraction(1, 6),) * 6,
        tuple(Fraction(25 + 2 * i, 64) for i in range(1, 7)),
        Fraction(1, 262144),
    )
    b = (
        tuple(Fraction(w, 20) for w in (1, 4, 5, 5, 5)),
        tuple(map(Fraction, ("1/1024", "1/8", "1/2", "7/8", "1023/1024"))),
        Fraction(1, 8),
    )
    c = (
        (Fraction(1, 5),) * 5,
        tuple(Fraction(509 + i, 1024) for i in range(1, 6)),
        Fraction(1, 2),
    )
    return {"A": a, "B": b, "C": c}


def load_frozen(path, only_c):
    # Validate the unaggregated data and fixture values before enumerating or
    # constructing an interval-risk table. Only C needs the ordinary log writer.
    masses, x, eps = load_input(path)
    values = (tuple(masses), tuple(x), eps)
    for name, expected in frozen_sources().items():
        if values == expected and (not only_c or name == "C"):
            return name, ControlSource(masses, x, eps, precision_bits(masses, x, eps) + 4)
    raise ValueError("control accepts only the frozen fixture values for this command")


class ControlSource(NamedTuple):
    masses: list
    x: list
    eps: Fraction
    bits: int

    @property
    def n(self):
        return len(self.masses)


def cell_table(source):
    """True cell-risk brackets for every nonempty mask, regardless of contiguity."""
    bounds = {}
    reused = {}
    for mask in range(1, 1 << source.n):
        mass = Fraction(0)
        success = Fraction(0)
        for i, (m, x) in enumerate(zip(source.masses, source.x)):
            if mask & (1 << i):
                mass += m
                success += m * x
        key = (mass, success)
        if key not in reused:
            reused[key] = cell_bounds(mass, success, source.bits)
        bounds[mask] = reused[key]
    return bounds


def unrestricted_at_most(n, bounds):
    """Each unlabeled set partition is visited once, in least-member block order."""
    count = [0] * (n + 1)
    low_exact = [None] * (n + 1)
    high_exact = [None] * (n + 1)

    def visit(remaining, k, low, high):
        if remaining == 0:
            count[k] += 1
            if low_exact[k] is None or low < low_exact[k]:
                low_exact[k] = low
            if high_exact[k] is None or high < high_exact[k]:
                high_exact[k] = high
            return
        first = remaining & -remaining
        rest = remaining ^ first
        others = rest
        while True:
            block = first | others
            left, right = bounds[block]
            visit(rest ^ others, k + 1, low + left, high + right)
            if others == 0:
                break
            others = (others - 1) & rest

    visit((1 << n) - 1, 0, Fraction(0), Fraction(0))
    at_most = {}
    for k in range(1, n + 1):
        if not count[k]:
            raise ValueError(f"missing partition of size {k}")
        at_most[k] = (min(low_exact[1:k + 1]), min(high_exact[1:k + 1]))
    return count, at_most


def report_compare(fixture, source, cert_path, verified_path):
    # Complete the independent benchmark before opening either the certificate
    # or the replay program's output. No original-denominator DP is used here.
    masks = cell_table(source)
    count, benchmarks = unrestricted_at_most(source.n, masks)
    cert = read_json(cert_path)
    replay = read_json(verified_path)
    eps = source.eps
    width_limit = 1 + eps / 16
    failures = []
    coverage = {"accepted": replay.get("accepted") is True}
    if fixture == "A":
        coverage["generated_nontrivial_exchange"] = replay["J"] > 0
    if fixture == "B":
        coverage["one_light_atom"] = replay["s"] == 1
    if fixture == "C":
        moves = [(e["from"], e["to"], e["token"]) for e in cert["events"] if e["event"] == "E.old"]
        charges = [(e["token"], e["charge"]) for e in cert["events"] if e["event"] == "E.restore"]
        births = [(e["K"], e["at"]) for e in cert["events"] if e["event"] == "S.commit"]
        coverage["prescribed_moves"] = moves == [(2, 3, 1), (3, 2, 1)]
        coverage["both_crossings_charged"] = charges == [(1, "1/5"), (1, "1/5")]
        coverage["prescribed_births"] = births == [(3, 4), (4, 1)]
        coverage["round_trip_totals"] = (replay["M"], replay["J"], replay["S"]) == ("2/5", 2, 2)
    failures.extend(label for label, passed in coverage.items() if not passed)
    denominators = {}
    for k, (lo, hi) in benchmarks.items():
        dp_lo, dp_hi = map(Fraction, replay["denominators"][str(k)])
        if not 0 < lo <= hi or not 0 < dp_lo <= dp_hi:
            raise ValueError(f"capacity {k}: invalid denominator bracket")
        left = max(lo, dp_lo)
        right = min(hi, dp_hi)
        accepted = left <= right and hi <= width_limit * lo and dp_hi <= width_limit * dp_lo
        if not accepted:
            failures.append(f"capacity {k}: denominator overlap or width")
        denominators[str(k)] = {
            "unrestricted": [str(lo), str(hi)],
            "continuous_dp": [str(dp_lo), str(dp_hi)],
            "intersection": [str(left), str(right)] if left <= right else None,
            "unrestricted_width_ratio": str(hi / lo),
            "dp_width_ratio": str(dp_hi / dp_lo),
            "pass": accepted,
        }
    commits = [(e["K"], e["cuts"]) for e in cert["events"]
               if e["event"] in ("initial", "output")]
    if [k for k, _ in commits] != list(range(2, source.n)):
        raise ValueError("certificate does not cover all committed capacities")
    if commits != [(e["K"], e["cuts"]) for e in replay["outputs"]]:
        raise ValueError("replayed commitments differ from certificate")
    outputs = []
    for k, cuts in commits:
        edges = [0, *cuts, source.n]
        if (len(cuts) != k - 1 or any(type(v) is not int for v in cuts)
                or any(left >= right for left, right in zip(edges, edges[1:]))):
            raise ValueError(f"capacity {k}: malformed cut list")
        risk_upper = sum(masks[(1 << end) - (1 << begin)][1]
                         for begin, end in zip(edges, edges[1:]))
        u_lower = benchmarks[k][0]
        accepted = risk_upper <= (1 + eps) * u_lower
        if not accepted:
            failures.append(f"capacity {k}: committed risk upper exceeds threshold")
        outputs.append({
            "K": k, "cuts": cuts, "risk_upper": str(risk_upper),
            "unrestricted_denominator_lower": str(u_lower),
            "ratio_upper": str(risk_upper / u_lower), "pass": accepted,
        })

    return {
        "ok": not failures, "fixture": fixture, "n": source.n,
        "partition_count": sum(count), "partition_counts_exact_k": count[1:],
        "subsets": len(masks), "width_ratio_limit": str(width_limit),
        "output_ratio_limit": str(1 + eps), "denominators": denominators,
        "outputs": outputs, "frozen_behavior_checks": coverage, "failures": failures,
    }


def generate_c(source, path):
    from emitter import emit

    control = [[("E", 2, 3), ("E", 3, 2), ("S", 4)], [("S", 1)]]
    cert = emit(source, 2, control, {"origin": "frozen external C control"})
    dump_json(path, cert)
    return {"ok": True, "fixture": "C", "origin": "external prescribed route"}


def fault_cases(cert, directory):
    events = cert["events"]
    restored = [i for i, e in enumerate(events) if e["event"] == "E.restore"]
    if len(restored) != 2:
        raise ValueError("C control requires exactly two restores")
    first, returned = restored
    merge = next(i for i, e in enumerate(events) if e["event"] == "E.merge" and e["K"] == 3)
    token = events[first]["token"]
    if type(token) is int:
        wrong_token = token + 1
    elif type(token) is str:
        wrong_token = "t2" if token != "t2" else "t1"
    else:
        raise ValueError("unknown token encoding")
    if events[merge]["den"] != 3 or Fraction(events[returned]["charge"]) != Fraction(1, 5):
        raise ValueError("C clean certificate lacks the frozen denominator or return charge")

    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    changes = []
    for name, i, field, new in (("token", first, "token", wrong_token),
                                ("clock", merge, "den", 2),
                                ("return", returned, "charge", "0")):
        altered = copy.deepcopy(cert)
        old = altered["events"][i][field]
        altered["events"][i][field] = new
        dump_json(directory / (name + ".json"), altered)
        changes.append({"file": name + ".json", "event_index": i, "field": field,
                        "before": old, "after": new})
    return {"ok": True, "fixture": "C", "changes": changes}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    subs = ap.add_subparsers(dest="command", required=True)
    compare = subs.add_parser("compare")
    compare.add_argument("input")
    compare.add_argument("certificate")
    compare.add_argument("verified")
    clog = subs.add_parser("c-log")
    clog.add_argument("input")
    clog.add_argument("certificate")
    corrupt = subs.add_parser("faults")
    corrupt.add_argument("input")
    corrupt.add_argument("certificate")
    corrupt.add_argument("directory")
    args = ap.parse_args()
    try:
        fixture, source = load_frozen(args.input, only_c=args.command != "compare")
        if args.command == "compare":
            result = report_compare(fixture, source, args.certificate, args.verified)
        elif args.command == "c-log":
            result = generate_c(Source.load(args.input), args.certificate)
        else:
            result = fault_cases(read_json(args.certificate), args.directory)
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0 if result["ok"] else 1
    except (ValueError, OSError, KeyError, TypeError, StopIteration, ZeroDivisionError) as exc:
        print(f"control failure: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
