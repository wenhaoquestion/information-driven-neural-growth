"""Read-only audit of the released Round 18 synthetic budget paths."""

import argparse
import gzip
import hashlib
import json
from decimal import Decimal, localcontext
from itertools import product
from pathlib import Path

import numpy as np


RESULTS = Path(__file__).resolve().parents[1] / "prototype" / "results"
MODES = ("protected_small", "protected", "protected_large", "no_reinvest")
BUDGETS = (0.64, 3.2, 12.8, 3.2)
MATERIAL = 1e-10
TOL = 3e-10  # absolute nats for sums across one entire seed path


def close(a, b):
    np.testing.assert_allclose(a, b, rtol=0, atol=TOL)


def audit_path(r, p, m, y, quote_rows, quote, exposure, delay, budget, reinvest, events=None):
    n, width = r.shape
    assert r.shape == p.shape == m.shape == y.shape == quote_rows.shape
    assert np.all((m > 0) & (m < 1)) and np.isin(y, (0, 1)).all()
    # Use the two actual emitted outcome masses. Avoid differences of nearly equal logs.
    gap = m - r
    loss0, loss1 = np.log1p(gap / (1 - m)), np.log1p(-gap / m)
    w = np.maximum(loss0, loss1)
    excess = np.where(y, loss1, loss0)
    worst_panel, settled = w.sum(axis=1), excess.sum(axis=1)
    close(quote_rows.sum(axis=1), quote)
    row_underquote = float((w - quote_rows).max())
    assert row_underquote <= 2e-14
    assert np.max(np.abs(m - (r + exposure[:, None] * (p - r)))) < 4e-15

    idx = np.arange(n)
    visible = np.maximum(0, idx + 1 - delay)  # settled count immediately before issue
    issued = np.minimum(n, idx + delay)  # issue count when each origin settles
    loss_sum = np.r_[0.0, np.cumsum(settled)]
    gain = -settled
    capital = budget + np.r_[0.0, np.cumsum(gain if reinvest else np.minimum(gain, 0))]
    discarded = np.zeros(n + 1) if reinvest else np.r_[0.0, np.cumsum(np.maximum(gain, 0))]

    def pending(amount, starts, stops):
        # A lag has at most two outstanding reservations. Sum directly to avoid cancellation.
        return np.array([amount[a:b].sum() for a, b in zip(starts, stops)])

    quoted_at_issue = pending(quote, visible, idx)
    true_at_issue = pending(worst_panel, visible, idx)
    free = capital[visible] - quoted_at_issue
    pre_issue = loss_sum[visible] + true_at_issue
    partial_issue = pre_issue[:, None] + np.cumsum(w, axis=1)
    post_issue = loss_sum[visible] + pending(worst_panel, visible, idx + 1)
    close(partial_issue[:, -1], post_issue)
    assert (quote <= free / 2 + TOL).all()

    quoted_at_release = pending(quote, idx, issued)
    pre_release = loss_sum[idx] + pending(worst_panel, idx, issued)
    partial_release = pre_release[:, None] + np.cumsum(excess - w, axis=1)
    post_release = loss_sum[idx + 1] + pending(worst_panel, idx + 1, issued)
    close(partial_release[:, -1], post_release)
    assert np.all(partial_release <= pre_release[:, None] + TOL)
    assert max(partial_issue.max(), partial_release.max(), pre_release.max()) <= budget + TOL
    # Quoted (ideal mixture) vs actual emitted risk can differ slightly from roundoff.
    quote_slack = pending(quote - worst_panel, visible, idx + 1)
    close(budget - post_issue, free - quote + discarded[visible] + quote_slack)
    close(
        budget - post_release,
        capital[idx + 1]
        - pending(quote, idx + 1, issued)
        + discarded[idx + 1]
        + pending(quote - worst_panel, idx + 1, issued),
    )
    if events is not None:
        issues, releases = events

        def values(rows, key):
            return np.array([row[key] for row in rows])

        for rows, fields in (
            (
                issues,
                dict(
                    capital_before=capital[visible],
                    free_before=free,
                    free_after=free - quote,
                    reservation=quote,
                ),
            ),
            (
                releases,
                dict(
                    capital_before=capital[idx],
                    capital_after=capital[idx + 1],
                    free_before=capital[idx] - quoted_at_release,
                    free_after=capital[idx + 1] - quoted_at_release + quote,
                    realized_gain=gain,
                    reservation=quote,
                ),
            ),
        ):
            for key, val in fields.items():
                close(values(rows, key), val)

    # A release only lowers the direct completion envelope; an issue only raises it.
    margins = np.r_[budget, budget - post_issue]
    where = int(margins.argmin()) - 1
    material = np.max(abs(p - r), axis=1) > MATERIAL
    depleted = material & (free <= budget / 4)
    original_displacement = abs(p - r).sum(axis=1)
    emitted_displacement = abs(m - r).sum(axis=1)
    return dict(
        margin=float(margins.min()),
        at=where,
        min_cash=float(min(budget, (free - quote).min())),
        min_cash_before=float(free[material].min()) if material.any() else budget,
        underquote=max(0.0, row_underquote),
        prefix_count=2 * n * width,
        material=int(material.sum()),
        depleted=int(depleted.sum()),
        nearzero=int((material & (exposure <= 1e-6)).sum()),
        full=int((material & (exposure == 1)).sum()),
        offered=float(original_displacement[material].sum()),
        served=float(emitted_displacement[material].sum()),
        low_offered=float(original_displacement[depleted].sum()),
        low_served=float(emitted_displacement[depleted].sum()),
    )


def fixture():
    r = np.full((3, 2), 0.5)
    p = np.array([[0.8, 0.2], [0.65, 0.35], [0.9, 0.1]])
    x = np.array([0.04, 0.02, 0.01])
    m = r + x[:, None] * (p - r)
    y = np.array([[1, 0], [0, 1], [1, 1]])
    w = np.maximum(np.log(r / m), np.log((1 - r) / (1 - m)))
    for lag in (1, 2):
        for reinvest in (True, False):
            result = audit_path(r, p, m, y, w, w.sum(axis=1), x, lag, 0.1, reinvest)
            # Independent terminal-completion enumeration at each original issue prefix.
            brute = 0.0
            for t in range(len(y)):
                k = max(0, t + 1 - lag)
                for future in product((0, 1), repeat=2 * (t + 1 - k)):
                    labels = np.r_[y[:k].ravel(), future].reshape(t + 1, 2)
                    direct = np.where(
                        labels,
                        np.log(r[: t + 1] / m[: t + 1]),
                        np.log((1 - r[: t + 1]) / (1 - m[: t + 1])),
                    ).sum()
                    brute = max(brute, direct)
            close(result["margin"], 0.1 - brute)
            end = result["at"] + 1
            close(
                float(decimal_value(r[:end], m[:end], y[:end], max(0, end - lag), 0.1)),
                result["margin"],
            )
    print(
        "Small delayed fixture agrees with explicit binary completions on both clocks and both capital rules."
    )


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def summarize(rows):
    worst = min(rows, key=lambda a: a["margin"])

    def total(key):
        return sum(a[key] for a in rows)

    def ratio(numerator, denominator):
        d = total(denominator)
        return "-" if d == 0 else f"{100 * total(numerator) / d:.6f}"

    return (
        f"{worst['margin']:.10f} {worst['seed']} {worst['at'] + 24 if worst['at'] >= 0 else 'start'} "
        f"{min(a['min_cash'] for a in rows):.10f} {total('material')} {total('depleted')} "
        f"{ratio('served', 'offered')} {ratio('low_served', 'low_offered')} "
        f"{total('nearzero')} {total('full')}"
    )


def decimal_value(r, m, y, visible, budget):
    with localcontext() as ctx:
        ctx.prec = 45
        amount = Decimal.from_float(budget)
        for block, (rrow, mrow, labels) in enumerate(zip(r, m, y)):
            for rv, mv, label in zip(rrow, mrow, labels):
                if rv == mv:
                    continue
                ref, sent = Decimal.from_float(float(rv)), Decimal.from_float(float(mv))
                one = bool(label) if block < visible else mv < rv
                ratio = ref / sent if one else (1 - ref) / (1 - sent)
                amount -= ratio.ln()
        return amount


def precise_margin(worst, budget, manifest):
    """Recompute the tightest observed issue with 45-digit logs of the emitted binary64 masses."""
    t, delay, seed = worst["at"], worst["delay"], worst["seed"]
    if t < 0:
        return Decimal.from_float(budget)
    name = manifest["conditions"][worst["law"]]["archive"]
    with np.load(RESULTS / name, allow_pickle=False) as data:
        policy = manifest["policies"].index(worst["mode"])
        di = manifest["delays"].index(delay)
        s = slice(manifest["warm_blocks"], manifest["warm_blocks"] + t + 1)
        r, m = data[f"seed_{seed}_probabilities"][di, [4, policy], s]
        y = data[f"seed_{seed}_labels"][s]
    return decimal_value(r, m, y, max(0, t + 1 - delay), budget)


def audit_study():
    manifest_file = RESULTS / "controlled.json"
    runtime = json.loads((RESULTS / "runtime.json").read_text())
    assert digest(manifest_file) == runtime["controlled_sha256"] and runtime["exit_code"] == 0
    manifest = json.loads(manifest_file.read_text())
    laws, delays, seeds = manifest["laws"], manifest["delays"], manifest["seeds"]
    assert (laws, delays, seeds) == (
        ["replace", "persist", "reverse", "pulse", "weak"],
        [2, 1],
        list(range(91800, 91824)),
    )
    modes = manifest["policies"]
    assert modes[4:6] == ["reference", "proposal"] and tuple(modes[7:11]) == MODES
    warm = manifest["warm_blocks"]
    assert (warm, manifest["scored_blocks"], manifest["block_rows"]) == (24, 192, 64)
    rows = []
    print(
        "law delay mode min_margin seed global_issue min_free material depleted "
        "effective_pct depleted_effective_pct near_zero full"
    )
    for law in laws:
        c = manifest["conditions"][law]
        archive_name, event_name = c["archive"], c["events"]
        assert digest(RESULTS / archive_name) == manifest["ledgers"][archive_name]
        assert digest(RESULTS / event_name) == manifest["event_ledgers"][event_name]
        with (
            np.load(RESULTS / archive_name, allow_pickle=False) as archive,
            gzip.open(RESULTS / event_name, "rt") as log,
        ):
            for seed, line in zip(seeds, log, strict=True):
                event = json.loads(line)
                assert event["seed"] == seed

                def arr(key):
                    return archive[f"seed_{seed}_{key}"]

                assert arr("valid").all()
                outcome = arr("labels")[warm:]
                all_p, reservations = arr("probabilities"), arr("issue_reservations")
                exposures, charges = arr("exposures"), arr("protected_row_charges")
                assert np.array_equal(all_p[:, 4, :warm], all_p[:, 5, :warm])
                assert not np.any(reservations[:, :, :warm])
                for di, delay in enumerate(delays):
                    clock = event["clocks"][str(delay)]["policies"]
                    for wi, (mode, budget) in enumerate(zip(MODES, BUDGETS)):
                        mod = clock[mode]
                        issues, releases = mod["issues"][warm:], mod["releases"][warm:]
                        n = len(issues)
                        assert n == len(releases) == 192 and all(
                            a["block_id"] == b["block_id"] == warm + t
                            and b["release_before_issue"]
                            == (warm + t + delay if t + delay < n else None)
                            and bool(b["terminal"]) == (t + delay >= n)
                            for t, (a, b) in enumerate(zip(issues, releases))
                        )
                        z = audit_path(
                            all_p[di, 4, warm:],
                            all_p[di, 5, warm:],
                            all_p[di, 7 + wi, warm:],
                            outcome,
                            charges[di, wi, warm:],
                            reservations[di, wi, warm:],
                            exposures[di, 1 + wi, warm:],
                            delay,
                            budget,
                            mode != "no_reinvest",
                            (issues, releases),
                        )
                        rows.append(dict(seed=seed, law=law, delay=delay, mode=mode, **z))
        for delay in delays:
            for mode in MODES:
                group = [r for r in rows if (r["law"], r["delay"], r["mode"]) == (law, delay, mode)]
                print(law, delay, mode, summarize(group), flush=True)
    assert len(rows) == 24 * 5 * 2 * 4
    for mode, budget in zip(MODES, BUDGETS):
        group = [r for r in rows if r["mode"] == mode]
        print("pooled", mode, summarize(group))
        worst = min(group, key=lambda r: r["margin"])
        decimal_margin = precise_margin(worst, budget, manifest)
        close(float(decimal_margin), worst["margin"])
        assert decimal_margin >= 0
        print(
            "45-digit spot check",
            mode,
            worst["law"],
            worst["delay"],
            worst["seed"],
            worst["at"] + warm if worst["at"] >= 0 else "start",
            f"{decimal_margin:.12f}",
        )
    print(
        "All row-prefix checks",
        sum(r["prefix_count"] for r in rows),
        "largest positive emitted over native row charge",
        max(r["underquote"] for r in rows),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--fixture-only", action="store_true", help="run without reading any study files"
    )
    args = p.parse_args()
    fixture()
    if not args.fixture_only:
        audit_study()
