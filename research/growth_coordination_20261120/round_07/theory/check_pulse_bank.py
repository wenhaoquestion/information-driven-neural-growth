"""Compute two schedule losses directly from balanced-block sufficient statistics."""

from dataclasses import dataclass
import math
from pathlib import Path
import sys


J, K, B, WARM, T = 16, 3, 64, 384, 16384
HIDDEN = 3
PULSES = ((2049, 4096), (5121, 9216))
OFFSETS = (-2, -1, 0, 1, 2)
PHASE_ENDS = (("before", 2048), ("first", 4096), ("between", 5120),
              ("return", 9216), ("after", T))


def logsumexp(values):
    peak = max(values)
    return peak + math.log(sum(math.exp(value - peak) for value in values))


def side_evidence(negative, positive):
    # Marginal likelihood relative to a fair coin on this side.
    return logsumexp([
        (positive - negative) * offset / 2
        - (positive + negative) * math.log(math.cosh(offset / 2))
        for offset in OFFSETS
    ]) - math.log(5)


@dataclass(frozen=True)
class Head:
    zero_negative: int = 0
    zero_positive: int = 0
    one_negative: int = 0
    one_positive: int = 0

    def evidence(self):
        return (side_evidence(self.zero_negative, self.zero_positive)
                + side_evidence(self.one_negative, self.one_positive))

    def block(self, predictive_bit):
        if predictive_bit:
            updated = Head(self.zero_negative + B // 2, self.zero_positive,
                           self.one_negative, self.one_positive + B // 2)
        else:
            updated = Head(self.zero_negative + B // 2, self.zero_positive + B // 2,
                           self.one_negative, self.one_positive)
        return updated, updated.evidence() - self.evidence()


def scheduled(schedule, block):
    sweep, slot = divmod(block, J)
    if schedule == "dense" or math.isqrt(sweep) ** 2 == sweep:
        return slot
    return None


def run(schedule, has_signal=True):
    assert WARM % B == T % B == 0
    prior = [.5] + [.5 / K] * K
    log_mass = list(map(math.log, prior))
    ids = list(range(K))
    heads = [Head(WARM // 2, WARM // 2)] * (K + 1)  # incumbent, then residents
    reviews, promotions, charged = 0, [], 0
    losses, phases = [], {phase: 0. for phase, _ in PHASE_ENDS}
    admissions = []
    for block in range(T // B):
        first, last = block * B + 1, (block + 1) * B
        pulse = has_signal and any(start <= first <= last <= end for start, end in PULSES)
        phase = next(name for name, end in PHASE_ENDS if last <= end)
        candidate = scheduled(schedule, block)
        histories = [head.block(pulse and feature == HIDDEN)
                     for head, feature in zip(heads, [None] + ids)]
        heads, increments = map(list, zip(*histories))
        joint = [mass + inc for mass, inc in zip(log_mass, increments)]
        log_predictive = logsumexp(joint)
        loss = B * math.log(2) - log_predictive
        losses.append(loss)
        phases[phase] += loss
        log_mass = [value - log_predictive for value in joint]
        if candidate is None or candidate in ids:
            continue
        reviews += 1
        charged += B
        shadow, gain = Head().block(pulse and candidate == HIDDEN)
        weakest = min(range(K), key=lambda slot: increments[slot + 1])
        margin = gain - increments[weakest + 1]
        if candidate == HIDDEN or ids[weakest] == HIDDEN:
            admissions.append((last, candidate, ids[weakest], round(margin, 6)))
        if margin >= math.log(10):
            outgoing = ids[weakest]
            promotions.append((last, outgoing, candidate))
            ids[weakest] = candidate
            heads[weakest + 1] = shadow
        # Replacements inherit outgoing slot mass; every completed review shares.
        log_mass = [math.log(.95 * math.exp(mass) + .05 * restart)
                    for mass, restart in zip(log_mass, prior)]
    return dict(loss=math.fsum(losses), phases=phases, reviews=reviews, shadow_pairs=charged,
                candidate_pairs=K*T + charged, promotions=promotions, relevant_reviews=admissions)


def compare_prototype(dense, square):
    import numpy as np

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prototype"))
    from batched import run_arm
    from search_bank import warm_root

    warm = warm_root(J, ((.5, [0]*J, i % 2) for i in range(WARM)))
    for order in ("alternating", "shuffled"):
        labels = np.tile([0, 1], T // 2)
        if order == "shuffled":
            rng = np.random.default_rng(55871)
            for block in labels.reshape(-1, B):
                rng.shuffle(block)
        bits = np.zeros((T, J), dtype=int)
        for first, last in PULSES:
            bits[first-1:last, HIDDEN] = labels[first-1:last]
        for schedule, expected in (("dense", dense), ("square", square)):
            actual = run_arm(warm, np.full(T, .5), bits, labels, schedule + "_share")
            issued = actual["probabilities"]
            loss = -math.fsum(np.where(labels, np.log(issued), np.log1p(-issued)))
            work = actual["accounting"]
            events = [(e["step"], e["outgoing"], e["incoming"]) for e in actual["events"]]
            assert events == expected["promotions"], (order, schedule, events)
            assert work["candidate_forecasts"] == work["candidate_updates"] == expected["candidate_pairs"]
            assert work["proposal_reviews"] == expected["reviews"]
            assert abs(loss - expected["loss"]) < 1e-7, (order, schedule, loss)
            print(f"Prototype {order:11s} {schedule:6s} absolute loss error: {abs(loss-expected['loss']):.3g}")


if __name__ == "__main__":
    dense, square = run("dense"), run("square")
    assert square["promotions"] == []
    assert abs(square["loss"] - T * math.log(2)) < 1e-8
    assert len(dense["promotions"]) >= 1
    assert dense["loss"] < square["loss"]
    for name, result in (("dense", dense), ("square", square)):
        print(name, {k: v for k, v in result.items() if k != "relevant_reviews"})
        print("First six reviews involving the hidden ID or its threatened slot:",
              result["relevant_reviews"][:6])
    saved = dense["candidate_pairs"] - square["candidate_pairs"]
    gap = square["loss"] - dense["loss"]
    print(f"Square minus dense: {gap:.9f} nats; {saved} saved pairs; {gap/saved:.9f} nats/pair")
    null_dense, null_square = (run(mode, has_signal=False) for mode in ("dense", "square"))
    assert not null_dense["promotions"] and not null_square["promotions"]
    assert abs(null_dense["loss"] - null_square["loss"]) < 1e-9
    assert null_dense["candidate_pairs"] - null_square["candidate_pairs"] == 9984
    print("Balanced null: equal losses, 9,984 saved pairs")
    if "--prototype" in sys.argv[1:]:
        compare_prototype(dense, square)
