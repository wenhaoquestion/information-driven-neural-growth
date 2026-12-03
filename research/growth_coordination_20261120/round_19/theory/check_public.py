"""Read-only independent score and fixed-aggregate audit of the Round 19 public ledgers."""

from collections import Counter, defaultdict
import csv
import gzip
import hashlib
from itertools import groupby
import json
from math import fsum
from pathlib import Path
from statistics import median

import numpy as np

EVAL = Path(__file__).resolve().parents[1] / "evaluation"
FITTED = (
    "grow",
    "root",
    "marg_grow",
    "marg_root",
    "base",
    "warm_root",
    "warm_tree",
    "topology",
    "immediate",
    "bank",
)
FOCUS = ("grow", "root", "warm_tree", "warm_root", "base", "bank")
OTHER = ("product", "month", "pooled")
STATES = ("00", "10", "01", "11")
CLOCKS = ("delayed", "prompt")
DIRECTIONS = ("north", "south")


def sha(f):
    with (EVAL / f).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def load_json(fname):
    return json.loads((EVAL / fname).read_bytes())


def verify_inputs():
    assert (
        sha("execution_receipt.json")
        == "7a19549092bf98d506a437ae37ec6d0161e7a0f4e408291021dd6a92ff84e1e4"
    )
    receipt = load_json("execution_receipt.json")
    assert receipt["status"] == "passed" and receipt["identical_passes"] == 3
    for lock in ("protocol_lock", "implementation_lock"):
        assert sha(lock + ".json") == receipt[lock + "_sha256"]
    for f in ("panels.csv.gz", "issues.jsonl.gz", "work.json", "timing.json"):
        assert sha(f) == receipt["sha256"][f], f
    due = {}
    with gzip.open(EVAL / "issues.jsonl.gz", "rt") as stream:
        for line in stream:
            rec = json.loads(line)
            u = rec["due"]
            if u is None or u < 60:
                continue
            key = rec["clock"], u
            assert key not in due
            due[key] = rec["release"]
    assert len(due) == 72
    assert (
        sha("schedule.csv.gz") == "a59652ce57f0d69178f30a6e7cc214b6f4e2ff4712e7e8b8cf76e80dba54ef4d"
    )
    schedules = defaultdict(list)
    with gzip.open(EVAL / "schedule.csv.gz", "rt") as f:
        for row in csv.DictReader(f):
            if row["design"] == "exclusive" and row["arm"] in ("grow", "root"):
                key = row["clock"], row["month"], row["arm"]
                assert int(row["rank"]) == len(schedules[key]) + 1
                schedules[key].append((row["timestamp"], row["direction"]))
    return due, schedules


def choices(q, rows, y, archived):
    ranks = []
    for (north, south), r in zip(q[:, 1:3], rows, strict=True):
        stamp = r["timestamp"]

        def slot(side):
            h = hashlib.sha256(
                ("BGT-R15-allocation-v1|" + stamp + "|" + DIRECTIONS[side]).encode()
            ).digest()
            return (-(north, south)[side], h, stamp, DIRECTIONS[side], side)

        ranks.append(min(slot(0), slot(1)))
    index = sorted(range(len(rows)), key=ranks.__getitem__)[: len(rows) // 10]
    assert [(rows[i]["timestamp"], DIRECTIONS[ranks[i][-1]] + "bound") for i in index] == archived
    result = Counter(slots=len(index))
    for i in index:
        s = ranks[i][-1]
        a, b = y[i, s], y[i, 1 - s]
        if a == 1 and b == 0:
            result["hits"] += 1
        elif a != 0 and b != 1:
            result["unresolved"] += 1
    return result


def audit_panel(rows, original, schedules, max_error):
    y = np.array([[int(r[k]) if r[k] else -1 for k in ("y_north", "y_south")] for r in rows])
    complete = (y >= 0).all(axis=1)
    n, s = y[complete].T
    state = n + 2 * s
    idx = np.arange(len(state))
    discord = n != s
    result = Counter(
        hours=len(rows),
        complete=int(complete.sum()),
        discord=int(discord.sum()),
        north_only_label=int(((y[:, 0] >= 0) & (y[:, 1] < 0)).sum()),
        south_only_label=int(((y[:, 1] >= 0) & (y[:, 0] < 0)).sum()),
        neither_label=int(((y < 0).all(axis=1)).sum()),
    )
    result.update({st: int((state == k).sum()) for k, st in enumerate(STATES)})
    forecasts = {
        a: np.array([[float(r[f"p_{a}_{s}"]) for s in STATES] for r in rows])
        for a in (*FITTED, *OTHER)
    }
    base = forecasts["base"]
    result["months_zero_discord"] = int(not discord.any())
    result["months_no_complete"] = int(not complete.any())
    result["fully_known_months_zero_discord"] = int(complete.all() and not discord.any())
    result["terminal_discord"] = int(discord.sum()) if original["grow"]["terminal"] else 0
    result["base_expected_discord_complete"] = fsum(base[complete, 1] + base[complete, 2])
    by_arm = {}
    for a, q in forecasts.items():
        assert np.all(q > 0) and np.max(abs(q.sum(axis=1) - 1)) < 2e-14
        if a in FITTED:
            rel = original[a]
            assert (len(rows), len(state), int(discord.sum())) == (
                rel["row_count"],
                rel["complete_count"],
                rel["discordant_count"],
            )
            error = max(
                np.max(abs(q[:, (0, 3)] - base[:, (0, 3)])),
                np.max(abs(q[:, 1:3].sum(axis=1) - base[:, 1:3].sum(axis=1))),
            )
            max_error["aggregate"] = max(max_error["aggregate"], float(error))
            assert error < 2e-14
        p = q[complete]
        joint = -np.log(p[idx, state])
        d = p[:, 1:3].sum(axis=1)
        aggregate = -np.log(np.where(discord, d, p[idx, state]))
        conditional = np.zeros(len(state))
        conditional[discord] = -np.log(p[idx[discord], state[discord]] / d[discord])
        if len(state):
            err = float(np.max(abs(joint - aggregate - conditional)))
            max_error["decomposition"] = max(max_error["decomposition"], err)
            assert err < 2e-14
        marginal = p[:, 1:3] + p[:, 3, None]
        margin_loss = -0.5 * np.log(np.where(y[complete] == 1, marginal, 1 - marginal)).sum(axis=1)
        by_arm[a] = joint, aggregate, conditional, margin_loss
        for key, loss in zip(
            ("joint", "aggregate", "conditional", "marginal"), by_arm[a], strict=True
        ):
            result[a, key] = fsum(loss)
    grow, root = by_arm["grow"], by_arm["root"]
    delta = root[0] - grow[0]
    np.testing.assert_allclose(delta, root[2] - grow[2], atol=2e-14, rtol=0)
    for k, name in enumerate(STATES):
        result["gain", name] = fsum(delta[state == k])
    for a in ("root", "grow"):
        key = rows[0]["clock"], rows[0]["month"], a
        for j, v in choices(forecasts[a], rows, y, schedules.pop(key)).items():
            result[a, j] = v
    move = np.max(abs(forecasts["grow"] - forecasts["root"]), axis=1) > 1e-12
    result["material_hours"] = int(move.sum())
    result["material_complete"] = int(move[complete].sum())
    result["material_discord"] = int(move[complete][discord].sum())
    return result


def run():
    due, schedules = verify_inputs()
    stats = defaultdict(Counter)
    errors = Counter()
    with gzip.open(EVAL / "panels.csv.gz", "rt") as f:
        scored = (r for r in csv.DictReader(f) if r["phase"] == "scored")
        for (clock, block), g in groupby(scored, lambda r: (r["clock"], int(r["block"]))):
            rows = list(g)
            counts = audit_panel(rows, due.pop((clock, block)), schedules, errors)
            for period in ("all", rows[0]["month"][:4]):
                stats[clock, period].update(counts)
    assert not due and not schedules
    assert all(
        stats["delayed", "all"][k] == stats["prompt", "all"][k]
        for k in ("hours", "complete", *STATES)
    )
    print("maximum row errors", dict(errors))
    for clock in CLOCKS:
        for year in ("2023", "2024", "2025", "all"):
            x = stats[clock, year]
            print(
                clock,
                year,
                "hours complete 00/10/01/11 partialN/partialS/neither",
                [
                    x[k]
                    for k in (
                        "hours",
                        "complete",
                        *STATES,
                        "north_only_label",
                        "south_only_label",
                        "neither_label",
                    )
                ],
            )
            print(
                "joint gain, north/south contributions, avg marginal gain, material hours/complete/discordant, grow/root hits, unresolved, slots",
                [
                    x["root", "joint"] - x["grow", "joint"],
                    x["gain", "10"],
                    x["gain", "01"],
                    x["root", "marginal"] - x["grow", "marginal"],
                    x["material_hours"],
                    x["material_complete"],
                    x["material_discord"],
                    x["grow", "hits"],
                    x["root", "hits"],
                    x["grow", "unresolved"],
                    x["root", "unresolved"],
                    x["root", "slots"],
                ],
            )
            gain = x["root", "conditional"] - x["grow", "conditional"]
            assert abs(gain - (x["root", "joint"] - x["grow", "joint"])) < 1e-8
            print(
                "same-mask score gain per complete, per discordant and per intended",
                [gain / x[k] if x[k] else None for k in ("complete", "discord", "hours")],
            )
        x = stats[clock, "all"]
        print(
            "months zero observed discord / no complete / fully observed zero discord, terminal discord, forecast discord on complete:",
            x["months_zero_discord"],
            x["months_no_complete"],
            x["fully_known_months_zero_discord"],
            x["terminal_discord"],
            x["base_expected_discord_complete"],
        )
        for a in (*FOCUS, *OTHER):
            assert abs(x[a, "joint"] - x[a, "conditional"] - x[a, "aggregate"]) < 1e-8
            print(
                a,
                "joint/conditional/aggregate/marginal",
                [round(x[a, k], 8) for k in ("joint", "conditional", "aggregate", "marginal")],
            )
    print("receipt", sha("execution_receipt.json"))
    return stats


def costs():
    work = load_json("work.json")["clocks"]
    samples = load_json("timing.json")["passes"]
    assert (
        sha("standalone_costs.json")
        == "22a98289dd546b232a3528c7744ea4f0a9b0cad98d9b8060cd6044df31700e2a"
    )
    standalone = load_json("standalone_costs.json")
    assert standalone["panels_sha256"] == sha("panels.csv.gz")
    for clock in CLOCKS:
        heads = work[clock]["after_terminal"]["arms"]
        for a in FOCUS:
            h = heads[a]
            w, cut = h["scored"], h["cut_work"]
            t = standalone["clocks"][clock][a]
            print(
                clock,
                a,
                "cut/scored candidates, score-offset rows, bank dense issued, peak-state bytes, scored head wall ms",
                cut["ranked_candidates"],
                w["ranked_candidates"],
                w["score_offset_rows"],
                w["bank_expert_rows_issued"],
                h["peak_state_array_bytes"],
                round(
                    median(
                        sum(
                            v["clocks"][clock]["elapsed_ns"][a][op]
                            for op in (
                                "cut_issue",
                                "scored_issue",
                                "scored_release",
                                "terminal_release",
                            )
                        )
                        for v in samples
                    )
                    / 1e6,
                    3,
                ),
            )
            print(
                "rankings, projection cells, bank contraction cells, calendar + head issue/release us per scored hour",
                w["rankings"],
                w["split_score_projection_cells"],
                w["bank_probability_contraction_cells"],
                t["median_scored_issue_us_per_hour"],
                t["median_scored_release_us_per_hour"],
            )


if __name__ == "__main__":
    run()
    costs()
