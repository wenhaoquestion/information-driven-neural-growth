"""Round-three audit via prefix likelihoods, with an independent FTRL replay.

Run from the project root with .venv/bin/python -B. No project model is
imported. A one-split stream's joint forecast likelihood is determined by the
expert likelihoods of full periods before/after promotion. At a constant
incoming probability these reduce to Bernoulli counts on each side.
"""
import argparse
import json
import math
from pathlib import Path
import random
import statistics

import numpy as np


HERE = Path(__file__).resolve().parent
MODES = ("lifetime", "reset_once", "epoch")
LOG2 = math.log(2)
SEEDS = range(73200, 73224)
REGIMES = ("sustained", "transient", "null")
HORIZON = 3072


def cumulative(x):
    """Prefix i includes precisely the first i labels."""
    return np.concatenate((np.zeros_like(x[:1]), np.cumsum(x, axis=0)))


def epoch_length(e):
    return math.ceil(128 * (1 + math.log(e)))


def marginal(scores):
    return np.logaddexp.reduce(scores, axis=-1) - math.log(5)


class Batch:
    def __init__(self, q, bits, y):
        self.n = len(q)
        self.n1 = cumulative(bits)
        self.incumbent = cumulative(np.where(y, -np.log(q), -np.log1p(-q)))
        # Each entry is the expert's log probability of this outcome, expressed
        # relative to FTRL. The common factor cancels from promotion evidence.
        def log_factors(grid):
            return y[:, None] * grid - np.log1p(q[:, None] * np.expm1(grid))
        coarse = log_factors(np.arange(-2, 3))
        self.by_side = [cumulative(coarse * (bits == side)[:, None]) for side in (0, 1)]
        self.coarse = cumulative(coarse)
        self.fine = cumulative(log_factors(np.linspace(-2, 2, 33)))

    def find(self, cut, mode):
        """Return (bank start, trigger, epoch); endpoints are eligible."""
        start = 0 if mode == "lifetime" else cut
        epoch = 1 if mode == "epoch" else None
        while start < self.n:
            stop = min(start + epoch_length(epoch), self.n) if epoch else self.n
            ix = np.arange(start + 1, stop + 1)
            n = ix - start
            n1 = self.n1[ix] - self.n1[start]
            score = sum(marginal(side[ix] - side[start]) for side in self.by_side)
            score -= (self.fine[ix] - self.fine[start]).max(axis=1) + n / 2048.
            threshold = math.log(40) + (math.log(epoch * (epoch + 1)) if epoch else 0)
            hits = ix[(np.minimum(n1, n - n1) >= 16) & (score >= threshold)]
            if len(hits):
                return start, int(hits[0]), epoch
            start = stop
            if epoch:
                epoch += 1
        return None

    def totals(self, cut, end, event):
        base_loss = self.incumbent[end] - self.incumbent[cut]
        # Frozen's single live posterior incorporates all labels through end.
        frozen = base_loss - marginal(self.coarse[end]) + marginal(self.coarse[cut])
        hard = frozen
        if event is not None and event[1] < end:
            bank, hit, _ = event
            assert hit > cut
            hard = base_loss - marginal(self.coarse[hit]) + marginal(self.coarse[cut])
            for side in self.by_side:
                # The numerator and denominator inherit from this bank only.
                hard -= marginal(side[end] - side[bank]) - marginal(side[hit] - side[bank])
        # Local and global coincide for one gate, so the shared policy,
        # initially .5 local / .25 hard / .25 frozen, has this exact joint.
        shared = LOG2 - float(np.logaddexp(-hard, -frozen))
        return dict(ftrl=float(base_loss), hard=float(hard), frozen=float(frozen),
                    shared=float(shared))

    def recurring_resets(self, cut, event):
        def completed(n):
            e = 1
            while n >= epoch_length(e):
                n -= epoch_length(e)
                e += 1
            return e - 1
        if event is None:
            return completed(self.n - cut)
        _, hit, e = event
        # The trigger is a promotion, even if it lands on the last bank row.
        # Each of the two new constant-bit leaves starts its own epoch clock.
        right = self.n1[-1] - self.n1[hit]
        return e - 1 + completed(right) + completed(self.n - hit - right)


def stream(cut, seed, regime):
    r = random.Random(seed)
    # Intercept, X=0, X=1, Z=0 and Z=1 are the five FTRL coordinates.
    ns, zs, ws = [0.] * 5, [0.] * 5, [0.] * 5
    bases, bs, ys = [], [], []
    for k in range(cut + HORIZON):
        warm = k < cut
        x = k % 2 if warm else r.getrandbits(1)
        z = (k // 2) % 2 if warm else r.getrandbits(1)
        bit = x ^ z
        active = (0, 1 + x, 3 + z)
        q = 1 / (1 + math.exp(-sum(ws[j] for j in active)))
        if warm:
            label = (k // 4) % 2
        else:
            t = k + 1 - cut
            present = t >= 902 and (regime == "sustained" or
                                    (regime == "transient" and t <= 1285))
            eg = math.exp(2 * bit - 1) if present else 1.
            p = q * eg / (1 - q + q * eg)
            label = int(r.random() < p)
        bases.append(q)
        bs.append(bit)
        ys.append(label)
        g = q - label
        for j in active:
            old = ns[j]
            ns[j] += g * g
            zs[j] += g - (math.sqrt(ns[j]) - math.sqrt(old)) / .2 * ws[j]
            ws[j] = -zs[j] / ((1 + math.sqrt(ns[j])) / .2 + 1)
    return Batch(np.asarray(bases), np.asarray(bs), np.asarray(ys))


def phase_probe():
    cut = 256
    horizon = epoch_length(1) + epoch_length(2)
    k = np.arange(cut + horizon)
    bit = k % 2
    pairs = {}
    for name, onset in (("fresh", 128), ("straddling", 112)):
        y = (k // 2) % 2
        pulse = slice(cut + onset, cut + onset + 32)
        y[pulse] = bit[pulse]
        batch = Batch(np.full(len(k), 0.5), bit, y)
        modes = {}
        for mode in MODES:
            event = batch.find(cut, mode)
            loss = batch.totals(cut, len(k), event)
            modes[mode] = dict(postcut_trigger=event[1]-cut if event else None,
                               shared_minus_frozen=loss["shared"]-loss["frozen"])
        pairs[name] = modes
    assert pairs["fresh"]["epoch"]["postcut_trigger"] == 160
    assert all(m["postcut_trigger"] is None for m in pairs["straddling"].values())
    # A separate bank sees the sixteenth minority-side outcome exactly on
    # its closing label. The label is scored for promotion before any reset.
    bits = np.zeros(128, dtype=int)
    bits[:15] = bits[-1] = 1
    endpoint = Batch(np.full(128, .5), bits, bits)
    assert endpoint.find(0, "epoch") == (0, 128, 1)
    return pairs


def reconstruct():
    out = {}
    for cut in (256, 2048):
        for regime in REGIMES:
            rows = []
            for seed in SEEDS:
                batch = stream(cut, seed, regime)
                policies = {}
                for mode in MODES:
                    event = batch.find(cut, mode)
                    assert event is None or event[1] > cut
                    periods = [batch.totals(cut, cut+h, event) for h in (901, 1285, HORIZON)]
                    resets = batch.recurring_resets(cut, event) if mode == "epoch" else 0
                    policies[mode] = dict(event=event, periods=periods, epoch_resets=resets)
                rows.append(policies)
            out[cut, regime] = rows
            def contrast(ref):
                xs = [r["epoch"]["periods"][-1]["shared"] - r[ref]["periods"][-1]["shared"]
                      for r in rows]
                return round(statistics.mean(xs), 6)
            delays = {m: [r[m]["event"][1] - cut - 901 for r in rows
                          if r[m]["event"] and r[m]["event"][1] > cut+901] for m in MODES}
            stats = {k: (len(v), statistics.median(v) if v else None) for k,v in delays.items()}
            print(cut, regime, "epoch minus lifetime/reset-once, cumulative nats:",
                  contrast("lifetime"), contrast("reset_once"), "post-onset n, median:", stats)
    return out


def verify(rows):
    saved = json.loads((HERE.parent / "prototype" / "results.json").read_text())
    max_error = 0.0
    n = 0
    for (cut, regime), paths in rows.items():
        archived = saved["warm_ages"][str(cut)]["conditions"][regime]["seeds"]
        for seed, policies, row in zip(SEEDS, paths, archived, strict=True):
            assert (cut, seed, regime) == (row["warm"], row["seed"], row["condition"])
            assert row["warm_width"] == 1 and row["ftrl_coordinate_updates"] == 3 * HORIZON
            for mode, calc in policies.items():
                recorded = row["modes"][mode]
                event = calc["event"]
                assert len(recorded["events"]) == int(event is not None)
                if event is not None:
                    bank, hit, epoch = event
                    e = recorded["events"][0]
                    assert (e["sample"], e["epoch"], e["visits"]) == (hit, epoch, hit - bank)
                assert recorded["cut_resets"] == int(mode != "lifetime")
                assert recorded["epoch_resets"] == calc["epoch_resets"]
                assert recorded["candidate_side_updates"] == HORIZON
                extra_visits = HORIZON + cut - event[1] if event else 0
                assert recorded["shared_calibrator_visit_pairs"] == HORIZON + extra_visits
                pre, pulse_end, all_rows = calc["periods"]
                for label, key in (("ftrl", "ftrl"), ("frozen", "frozen"),
                                   (mode+"_hard", "hard"), (mode+"_shared", "shared"),
                                   (mode+"_local", "shared")):
                    vals = (pre[key], pulse_end[key]-pre[key],
                            all_rows[key]-pulse_end[key], all_rows[key])
                    for period, expected in zip(("pre", "pulse", "tail", "all"), vals):
                        max_error = max(max_error, abs(row["loss"][period][label] - expected))
                n += 1
    assert max_error < 1e-7
    print(f"Verified {n} detector paths. Maximum cumulative loss discrepancy {max_error:.3g} nats.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase-only", action="store_true")
    args = parser.parse_args()
    print(json.dumps(phase_probe(), indent=2))
    if not args.phase_only:
        verify(reconstruct())
