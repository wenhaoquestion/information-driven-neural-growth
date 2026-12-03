"""Audit single-use tickets, deterministic warm selection and paired archived probabilities."""
import csv
import gzip
import hashlib
import json
import math
import struct
from itertools import product

import numpy as np

from fixed_additive import HERE, ROUND, FixedFour, select, stream
from branch import CalibratedGrowth
from data_adapter import OnlineLogistic


def unit_check():
    # One exact separating bit and its duplicate exercise supervision and tie indexing.
    x = np.array([(*v, v[2]) for v in product((0, 1), repeat=4)] * 3)
    y = x[:, 2]
    b = np.full(len(x), .5)
    assert select(x, b, y)[0] == 2
    head = FixedFour(CalibratedGrowth(5), list(zip(b, x, y)))
    ids = tuple(head.heads[0].indices)
    p0, ticket = head.forecast(.5, x[1])
    assert head.forecast(.5, x[1])[0] == p0
    bad = x[1].copy()
    bad[ids[0]] = 1 - bad[ids[0]]
    try:
        head.update(.5, bad, 1, ticket)
    except ValueError:
        pass
    else:
        raise AssertionError("changed feature accepted")
    head.update(.5, x[1], 1, ticket)
    assert head.forecast(.5, x[1])[0] > p0 and tuple(head.heads[0].indices) == ids
    try:
        head.update(.5, x[1], 1, ticket)
    except ValueError:
        pass
    else:
        raise AssertionError("old ticket consumed twice")


def independent_step(state, ids, q, bits, y):
    coefficients, accumulated = state
    values = np.array([1.] + [2 * int(bits[i]) - 1 for i in ids])
    logit = math.log(q / (1 - q)) + np.dot(coefficients, values)
    p = 1 / (1 + math.exp(-logit))
    residual = y - p
    accumulated[0] += residual**2
    coefficients += .2 * residual * values / np.sqrt(accumulated[0])
    return -math.log(p) if y else -math.log1p(-p)


def verify(name, result):
    source, _ = stream(name)
    archived = ROUND / "evaluation/ledgers" / (name + ".csv.gz")
    digests = {m: hashlib.sha256() for m in ("fixed", "full", "adaptive", "grow")}
    base = OnlineLogistic()
    router = CalibratedGrowth(45)
    warm, deployed = [], []
    for stamp, bits, tags, y, scored in source:
        if scored:
            deployed.append((stamp.isoformat(), bits, y))
        else:
            q = base.forecast(tags)
            _, node = router.forecast(q, bits)
            router.update(q, bits, y, node)
            base.update(tags, q, y)
            warm.append((q, bits, y))
    indices = {int(k): v for k, v in result["features_by_route"].items()}
    states = {i: (np.zeros(5), np.ones(1)) for i in indices}
    for q, bits, y in warm:
        _, node = router.forecast(q, bits)
        independent_step(states[node], indices[node], q, bits, y)
    observed_losses = []
    with gzip.open(archived, "rt", newline="") as f:
        for record, (stamp, bits, y) in zip(csv.DictReader(f), deployed, strict=True):
            assert record["timestamp"] == stamp and int(record["y"]) == y
            node = int(record["route"])
            observed_losses.append(independent_step(states[node], indices[node], float(record["p_ftrl"]), bits, y))
            for m, d in digests.items():
                d.update(struct.pack(">d", float(record["p_" + m])))
    for m, d in digests.items():
        assert d.hexdigest() == result["forecast_sha256"][m], (name, m)
    difference = math.fsum(observed_losses) - result["total_loss_nats"]["additive"]
    assert abs(difference) < 1e-9
    return {"paired_rows": len(deployed), "four_registered_policy_forecast_hashes_match_ledger": True,
            "independent_additive_loss_minus_recorded_nats": difference,
            "registered_ledger_sha256": hashlib.sha256(archived.read_bytes()).hexdigest()}


if __name__ == "__main__":
    import fcntl
    unit_check()
    results = json.loads((HERE/"fixed_results.json").read_text())
    assert hashlib.sha256((HERE/"fixed_additive.py").read_bytes()).hexdigest() == results["model_sha256"]
    assert hashlib.sha256((HERE/"fixed_protocol.md").read_bytes()).hexdigest() == results["protocol_sha256"]
    with (ROUND.parents[1] / "pivot_20261024/TRAINING.lock").open("rb") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        report = {k: verify(k, v) for k, v in results["streams"].items()}
    (HERE/"fixed_verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
