"""Verify PULSES.md using the standard library; add --replay for the production banks."""

import argparse
import json
import math
from pathlib import Path
import random
import sys


J, B, WARM, T = 16, 64, 384, 6144
EVICTION = 256
PULSES = ((2049, 3072), (5121, 6144))
QUIET_BASE = 1e-6
MATCH = 1 / (1 + math.exp(-2))


def certificate():
    n_pulse = sum(end - start + 1 for start, end in PULSES)
    n_quiet = T - EVICTION - n_pulse
    advantage = math.log(2) + MATCH * math.log(MATCH) + (1 - MATCH) * math.log1p(-MATCH)
    quiet_loss = math.log1p(math.exp(2) * QUIET_BASE / (1 - QUIET_BASE))
    admission_margin = B * math.log(2 * MATCH) - 2 * math.log(5)
    assert admission_margin > math.log(10) > B * quiet_loss
    fixed_price = math.log(150) - ((T - 1) // B) * math.log(.95 + .05 / 6)
    append_price = math.log(150) - math.log(.95 + .05 / 8)
    base_gap = n_pulse * advantage - B - n_quiet * quiet_loss
    sweeps = 1 + math.isqrt((T - 1) // (J * B))
    square_pairs = 3 * T + sweeps * (J - 3) * B
    append_pairs = 3 * EVICTION + 4 * (T - EVICTION) + B
    return {"pulse_rows": n_pulse, "quiet_rows": n_quiet,
            "minimum_admission_margin": admission_margin, "maximum_quiet_margin": B * quiet_loss,
            "fixed_three_gap_lower_bound": base_gap - fixed_price,
            "append_once_gap_lower_bound": base_gap - append_price,
            "square_pairs": square_pairs, "fixed_three_pairs": 3 * T, "append_pairs": append_pairs,
            "sufficient_append_price_per_extra_pair": (base_gap - append_price) / (append_pairs - square_pairs)}


def opening(visit, divert=False):
    label = visit % 2
    bits = [label, label, label, 0] if not divert else [0, label, label, label]
    return .5, bits + [0] * (J - 4), label


def scored_rows():
    rng = random.Random(20261121)
    for visit in range(1, T + 1):
        if visit <= EVICTION:
            yield opening(visit, divert=visit > 3 * B)
        elif any(start <= visit <= end for start, end in PULSES):
            bit = rng.getrandbits(1)
            label = bit if rng.random() < MATCH else 1 - bit
            yield .5, [bit] + [0] * (J - 1), label
        else:
            yield QUIET_BASE, [0] * J, 0


def replay():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prototype"))
    from search_bank import SearchBank, warm_root

    warm = warm_root(J, (opening(t) for t in range(1, WARM + 1)))
    # Published loss rounded to six places, forecast/update pairs, reviews, admissions.
    reference = {
        "square_share": (1454.336691, 20928, 39, [(256, 0, 3)]),
        "three_share": (752.081552, 18432, 0, []),
        "square_append_once": (752.616443, 24384, 1, [(256, None, 3)]),
        "dense_share": (781.834614, 23552, 80, [(256, 0, 3), (2112, 1, 0), (2176, 2, 1)]),
    }
    result = {}
    for name, (published, pairs, reviews, admissions) in reference.items():
        bank = SearchBank(warm, name)
        loss = 0.
        events = []
        for t, (base, bits, label) in enumerate(scored_rows(), 1):
            probability, ticket = bank.forecast(base, bits)
            loss -= math.log(probability) if label else math.log1p(-probability)
            bank.update(base, bits, label, ticket)
            event = bank.last_event
            if event and event["step"] == t:
                events.append((t, event["outgoing"], event["incoming"]))
        work = bank.accounting()
        assert abs(loss - published) < 5.01e-7, (name, loss, published)
        assert work["candidate_forecasts"] == work["candidate_updates"] == pairs
        assert work["proposal_reviews"] == reviews and events == admissions, (name, work, events)
        result[name] = {"loss": loss, "pairs": pairs, "reviews": reviews, "admissions": events}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true", help="also check the four production arms")
    result = {"certificate": certificate()}
    if parser.parse_args().replay:
        result["replay"] = replay()
    print(json.dumps(result, indent=2))
