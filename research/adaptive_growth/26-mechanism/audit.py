"""Writer cross-check using the standard library and the public receipts only."""
from csv import DictReader
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from statistics import mean, stdev

ROOT = Path(__file__).resolve().parent
E = ROOT / "evidence"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def same(x, y):
    require(abs(x-y) < 1e-12, (x, y))


def verify(directory, digests):
    for file, reference in digests.items():
        require(hashlib.sha256((directory/file).read_bytes()).hexdigest() == reference, file)


def nominal():
    """Enumerate joint likelihoods without using any fitted policy or outcomes."""
    totals = {k: F() for k in ("skip", "hard", "linear_skip", "linear")}

    def bill(pos, neg):
        # Hard costs include sign when sharing. Fixed two-head costs never do.
        mass = pos + neg
        base = mass * F(1043, 1000)
        tie = mass * (F(1023, 1000) + F(1, 3)) + F(8, 9) * min(pos, neg)
        separate = base + mass / 2
        soft = base + mass * (pos/(mass+2*pos) + neg/(mass+2*neg))
        return min(tie, separate), soft

    for i in range(1, 100):
        a, b = F(i, 100), F(100-i, 100)
        no = bill(a, b)
        d1, d2 = bill(a*18/25, b*7/25), bill(a*7/25, b*18/25)
        for j, (skip, adapt) in enumerate((("skip", "hard"), ("linear_skip", "linear"))):
            totals[skip] += no[j]/99
            totals[adapt] += min(no[j], d1[j]+d2[j]+F(1, 50))/99
    pre = json.loads((ROOT/"analytical.json").read_text())["18/25"]
    for skip, adapt in (("skip", "hard"), ("linear_skip", "linear")):
        require(totals[skip]-totals[adapt] == F(pre[adapt]["net_vs_skip"]), adapt)
    require(totals["linear_skip"] < totals["hard"], "population ordering")
    print("Nominal exact-law prices", {k: round(float(v), 9) for k, v in totals.items()})


def bill(row, name):
    signs, buys = (int(row[k]) for k in ("signs", "buys"))
    require(0 <= signs <= 512 and 0 <= buys <= 512, "counts")
    posterior = int(name.startswith(("project", "bayes")))
    projection = int(name.startswith("project"))
    milli = 512*(43+posterior+projection) - 20*signs + 20*buys
    require(milli == int(row["milli"]), name)
    return milli


def audit():
    receipt, seal, lock, summary = [json.loads((E/name).read_text()) for name in
                                   ("receipt.json", "seal.json", "lock.json", "summary.json")]
    verify(E, receipt["files"])
    verify(E, {"lock.json": seal["files"]["lock.json"], **lock["dev"]})
    require(seal["source"] == lock["source"], "source")
    verify(ROOT, seal["source"])
    with (E/"development.csv").open() as f:
        dev = list(DictReader(f))
    for rule in ("bayes", "project"):
        scores = {}
        total = 0
        for method in ("skip", "all", "hard", "linear"):
            subset = [r for r in dev if r["rule"] == rule and r["schedule"] == method]
            require([int(r["seed"]) for r in subset] == list(range(10, 18)), "dev seeds")
            for r in subset:
                n = bill(r, rule)
                total += n
                same(float(r["price"]), float(r["mse"]) + n/512000)
            scores[method] = mean(float(r["price"]) for r in subset)
        require(min(scores, key=scores.get) == lock["schedules"][rule], "tuning")
        require(total == lock["tuning_milli"][rule], "development bill")
    with (E/"paired.csv").open() as f:
        data = list(DictReader(f))
    require(len(data) == 4096 and len(seal["arm_order"]) == 16, "coverage")
    for law in seal["laws"]:
        paid, outcomes = {}, []
        for name in seal["arm_order"]:
            subset = [r for r in data if (r["law"], r["method"]) == (law, name)]
            require([int(r["seed"]) for r in subset] == list(range(1000, 1064)), "test seeds")
            tuning = (lock["tuning_milli"][name.split("_")[0]] / 512000 / 64
                      if name.endswith("_tuned") else 0)
            paid[name] = []
            for r in subset:
                require(int(r["gains"])+int(r["signs"]) == 1024, "slots")
                before = float(r["mse"]) + bill(r, name)/512000
                same(before, float(r["deploy"]))
                same(tuning, float(r["tuning"]))
                same(before + tuning, float(r["price"]))
                paid[name].append(before + tuning)
            result = summary[law]["arms"][name]
            diff = [a-b for a, b in zip(paid[name], paid["hard"])]
            avg, half = mean(diff), 3*stdev(diff)/8
            same(mean(paid[name]), result["price"])
            same(avg, result["paid"]["mean"])
            same(avg-half, result["paid"]["lo"])
            same(avg+half, result["paid"]["hi"])
            verdict = ("supported" if avg-half > 1e-12 else "defeated"
                       if avg+half < -1e-12 or all(abs(d) <= 1e-12 for d in diff)
                       else "inconclusive")
            require(verdict == result["verdict"], name)
            if name != "hard":
                outcomes.append(verdict)
            if law == "nominal":
                print(f"{name:15s} {mean(paid[name]):.7f}  {avg:+.7f} ± {half:.7f}")
        joint = ("defeated" if "defeated" in outcomes else
                 "inconclusive" if "inconclusive" in outcomes else "supported")
        require(joint == summary[law]["joint"], law)
        print(law, joint)
    print("Verified 64 development and 4096 test rows, prices, bands and decisions.")


if __name__ == "__main__":
    nominal()
    audit()
