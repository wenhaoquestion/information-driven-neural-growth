"""Independently reconstruct losses/admissions from block counts, without CostBank."""
import json
import math
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
J, BLOCK = 16, 64
G = np.arange(-2., 3.)
LOG_Q = -np.logaddexp(0., -G)
LOG_NO = -np.logaddexp(0., G)


def counts(y):
    return np.array([len(y), y.sum()], dtype=int)


def side_counts(b, y):
    return np.array([counts(y[b == s]) for s in (0, 1)])


def warm_state():
    t = range(256)
    y = np.array([(i & 17).bit_count() % 2 for i in t])
    return counts(y), [side_counts(np.array([(i & (j + 1)).bit_count() % 2 for i in t]), y)
                       for j in range(J)]


def generate(index, null):
    rng = np.random.Generator(np.random.PCG64(641900 + index))
    bits = rng.integers(0, 2, size=(4096, J))
    draw = rng.random(4096)
    matched = draw < 1 / (1 + math.exp(-2))
    return bits, (draw < 0.5 if null else np.where(matched, bits[:, index], 1 - bits[:, index]))


def likelihood(nk):
    n, k = nk.T
    # Each row is a separate five-point offset prior. Its normalization
    # cancels when we condition on previously acquired counts.
    values = k[..., None] * LOG_Q + (n - k)[..., None] * LOG_NO
    return np.logaddexp.reduce(values, axis=-1).sum()


def update(count, increment):
    old = likelihood(count)
    count += increment
    return old - likelihood(count)


def prior(n):
    return np.log([0.5] + [0.5 / n] * n)


def mix(log_prior, arm_losses):
    evidence = log_prior - arm_losses
    log_joint = np.logaddexp.reduce(evidence)
    return -log_joint, evidence - log_joint


def rebuild(row, null, horizon):
    index = row["signal_if_selective"]
    bits, y = generate(index, null)
    common, warm = warm_state()
    adaptive, fixed = (row["arms"][mode]["commissioning"] for mode in ("adaptive", "fixed"))
    residents = adaptive["selected"]["0"].copy()
    shadow = adaptive["challengers"]["0"]
    subset = fixed["selected"]["0"]
    active = {j: warm[j].copy() for j in residents + [shadow]}
    # Independent resident copies, including for IDs simultaneously used by both policies.
    stationary = {j: warm[j].copy() for j in subset}
    fixed_prior = prior(len(subset))
    loss_a = np.zeros(len(residents) + 1)
    loss_f = np.zeros(len(subset) + 1)
    total = {mode: np.zeros(2) for mode in ("adaptive", "fixed")}  # best and mixture price
    events = {e["step"]: e["served"] for e in row["arms"]["adaptive"]["admissions"]}
    segments = 0
    for end in range(BLOCK, horizon + 1, BLOCK):
        block = slice(end - BLOCK, end)
        b, labels = bits[block], y[block]
        shared = update(common, counts(labels))
        paid = residents + [shadow]
        # Shadow scores are paid and used only for review; their predictions
        # do not enter the served likelihood until the candidate is admitted.
        scores = [update(active[j], side_counts(b[:, j], labels)) for j in paid]
        loss_a += np.array([shared, *scores[:-1]])
        loss_f += np.array([shared, *(update(stationary[j], side_counts(b[:, j], labels))
                                      for j in subset)])
        weakest = int(np.argmax(scores[:-1]))
        admitted = scores[weakest] - scores[-1] >= math.log(10)
        assert admitted == (end in events), (row["seed"], end)
        if admitted or end == horizon:
            segments += 1
            la, _ = mix(prior(len(residents)), loss_a)
            lf, fixed_prior = mix(fixed_prior, loss_f)
            for name, arms, mixture in (("adaptive", loss_a, la), ("fixed", loss_f, lf)):
                best = min(arms)
                total[name] += [best, mixture - best]
                assert mixture >= best - 1e-9
            loss_a.fill(0)
            loss_f.fill(0)
        if admitted:
            # Warm tables are exactly balanced. A sequential floating-point
            # accumulation can break numerical ties between incumbent scores.
            # Condition on the recorded outgoing ID; verify it ties the maximum
            # to the stated tolerance, and independently verify the admission.
            changed = [k for k, j in enumerate(residents) if j != events[end][k]]
            assert len(changed) == 1 and events[end][changed[0]] == shadow
            assert abs(scores[weakest] - scores[changed[0]]) < 1e-8
            weakest = changed[0]
            old = residents[weakest]
            del active[old]
            residents[weakest] = shadow  # Keep the just-earned shadow posterior.
            assert residents == events[end]
        else:
            del active[shadow]
        # The next candidate is fresh, even if it was once a resident.
        shadow = (shadow + 1) % J
        while shadow in residents:
            shadow = (shadow + 1) % J
        active[shadow] = np.zeros((2, 2), dtype=int)
    loss_key = "loss" if horizon == 4096 else "loss_first_128"
    error = max(abs(total[m].sum() - row["arms"][m][loss_key]) for m in total)
    assert error < 1e-7
    return total["adaptive"], total["fixed"], error, segments


if __name__ == "__main__":
    original = json.loads((HERE / "check_discovery.json").read_text())
    output = {}
    for case in ("selective", "null"):
        output[case] = {}
        for horizon in (128, 4096):
            rows = [rebuild(row, case == "null", horizon) for row in original[case]["rows"]]
            adaptive = np.mean([r[0] for r in rows], axis=0)
            fixed = np.mean([r[1] for r in rows], axis=0)
            best_gap, price_gap = adaptive - fixed
            output[case][horizon] = {"mean_nonempty_segments": np.mean([r[3] for r in rows]),
                "adaptive_best_segment_loss": adaptive[0], "adaptive_mixture_price": adaptive[1],
                "fixed_best_same_segment_loss": fixed[0], "fixed_mixture_price": fixed[1],
                "best_segment_loss_difference": best_gap, "mixture_price_difference": price_gap,
                "adaptive_minus_fixed": best_gap + price_gap,
                "max_absolute_loss_error": max(r[2] for r in rows)}
    print(json.dumps(output, indent=2, allow_nan=False))
