"""Score the unchanged four-bit logistic head under the controlled R7 data law."""
import hashlib
import json
import math
from pathlib import Path
import random
import struct
import sys
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
R6 = HERE.parents[1] / "round_06/checks"
sys.path.insert(0, str(R6))
from fixed_additive import FixedFour

SEEDS = range(90700, 90732)
J, WARM, T = 16, 384, 16384
CONDITIONS = ("lasting", "recurring", "stationary")
STARTS = (2701, 5438, 8175, 10912, 13649)


def sig(x):
    return 1 / (1 + math.exp(-x))


def generate(seed):
    ids = list(range(J))
    random.Random(seed + 1_000_000).shuffle(ids)
    warm_feature, a, b, c, d = ids[:5]
    recurring_order = (a, b, c, d, a)
    phase = -1
    rng = random.Random(seed)
    warm, scored = [], []
    for i in range(1 - WARM, T + 1):
        bits = tuple(rng.getrandbits(1) for _ in range(J))
        base_logit = 0.4 * (2 * rng.getrandbits(1) - 1)
        draw = rng.random()
        q = sig(base_logit)
        calm = base_logit + .65 * (2 * bits[warm_feature] - 1)
        calm_y = int(draw < sig(calm))
        if i <= 0:
            warm.append((q, bits, calm_y))
            continue
        if i in STARTS:
            phase += 1
        if phase >= 0:
            lasting_y = int(draw < sig(calm + 1.8 * (2 * bits[a] - 1)))
            recurring_y = int(draw < sig(calm + 1.8 * (2 * bits[recurring_order[phase]] - 1)))
        else:
            lasting_y = recurring_y = calm_y
        scored.append((q, bits, (lasting_y, recurring_y, calm_y)))
    return warm, scored, ids[:5]


def input_bytes(q, bits, y):
    return struct.pack(">d", q) + bytes(bits) + bytes([y])


def simulate(seed):
    warm, scored, ids = generate(seed)
    warm_digest = hashlib.sha256()
    for q, bits, y in warm:
        warm_digest.update(input_bytes(q, bits, y))
    # A single root supplies the same synthetic route in warm-up and deployment.
    tree = SimpleNamespace(j=J, nodes=[None])
    from copy import deepcopy
    template = FixedFour(tree, warm)
    head = [deepcopy(template) for _ in CONDITIONS]
    selected = list(template.heads[0].indices)
    hs = [warm_digest.copy() for _ in CONDITIONS]
    ps = [hashlib.sha256() for _ in CONDITIONS]
    loss = [[] for _ in CONDITIONS]
    for q, bits, labels in scored:
        for k, model in enumerate(head):
            y = labels[k]
            p, ticket = model.forecast(q, bits)
            loss[k].append(-math.log(p) if y else -math.log1p(-p))
            ps[k].update(struct.pack(">d", p))
            hs[k].update(input_bytes(q, bits, y))
            model.update(q, bits, y, ticket)
    assert all(list(m.heads[0].indices) == selected for m in head)
    return {"seed": seed, "warm_A_B_C_D": ids, "selected": selected,
            "warm_sha256": warm_digest.hexdigest(),
            "conditions": {name: {"input_sha256": hs[k].hexdigest(), "forecast_sha256": ps[k].hexdigest(),
                                  "loss_nats": math.fsum(loss[k])} for k, name in enumerate(CONDITIONS)}}


def main():
    import fcntl
    with (R6.parents[2] / "pivot_20261024/TRAINING.lock").open("rb") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        seeds = [simulate(seed) for seed in SEEDS]
    files = [Path(__file__), R6 / "fixed_additive.py", HERE / "additive_protocol.md"]
    result = {"source_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
              "per_seed_regime": {"warm_rows": WARM, "scored_rows": T, "forecast_bit_reads": 4*T,
                                  "update_validation_bit_reads": 4*T, "slope_updates": 4*T, "intercept_updates": T,
                                  "accumulator_updates": T, "joint_logistic_forecasts": T, "numeric_head_bytes": 64},
              "seeds": seeds}
    (HERE / "additive_results.json").write_text(json.dumps(result, indent=2) + "\n")
    print("All 32 seed triples scored.")


if __name__ == "__main__":
    main()
