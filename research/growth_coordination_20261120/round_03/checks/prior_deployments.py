"""Exploratory epoch-detector replay on all four previously evaluated deployments.

Run from the project root with the NumPy-enabled .venv/bin/python -B.
Input archives, cuts, targets and FTRL/calibration controls follow the original
studies. Results are written only under this round's checks directory.
"""
import copy
import csv
import gzip
from datetime import datetime, timedelta
import hashlib
import io
import json
import math
from pathlib import Path
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROUND = HERE.parent
PROJECT = ROUND.parent
APP = PROJECT.parent / "continuation_20261120/application"
sys.path[:0] = [str(ROUND / "prototype"), str(PROJECT / "round_02/checks"),
                str(PROJECT / "checks"), str(APP / "shared_offset"), str(APP)]
from benchmark import ARCHIVE, EXPECTED_HASH, OnlineLogistic, location_tags, logloss
from branch import CalibratedGrowth
from features import FEATURE_NAMES, feature_bits
from check_deployment import read_source as read_beijing
from transfer_gates import traffic_rows
from fixed_bank import FixedBank

HOUR = timedelta(hours=1)
TOL = 1e-7  # Numerical tolerance in cumulative nats.
VARIANTS = ("lifetime", "reset_once", "epoch")


def require_digest(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Changed study archive: {path}")


def bicycle_rows(city):
    dc = city == "Washington"
    archive = ARCHIVE if dc else APP / "seoul/data/seoul.zip"
    digest = EXPECTED_HASH if dc else "139e9908f0a3544bb222386855c9ce107e96467306bb8e4ce936aab59e7baac4"
    require_digest(archive, digest)
    member = "hour.csv" if dc else "SeoulBikeData.csv"
    previous_time = previous_count = None
    with ZipFile(archive) as zipfile, zipfile.open(member) as file, \
         io.TextIOWrapper(file, encoding="utf8" if dc else "latin-1", newline="") as lines:
        for i, row in enumerate(csv.DictReader(lines), 1):
            if dc:
                stamp = datetime.fromisoformat(row["dteday"]).replace(hour=int(row["hr"]))
                workday = bool(int(row["workingday"]))
                count = int(row["cnt"])
                deployed = stamp.year == 2012
            else:
                stamp = datetime.strptime(row["Date"], "%d/%m/%Y").replace(hour=int(row["Hour"]))
                workday = stamp.weekday() < 5 and row["Holiday"] == "No Holiday"
                count = int(row["Rented Bike Count"])
                deployed = i > 4380
            assert previous_time is None or previous_time < stamp
            lag = previous_count if previous_time is not None and stamp-previous_time == HOUR else None
            yield stamp, location_tags(stamp, workday, lag), feature_bits(stamp, workday, lag), int(count>=200), deployed
            previous_time, previous_count = stamp, count


def beijing_rows():
    archive = PROJECT / "round_02/evaluation/data/beijing.zip"
    require_digest(archive, "40cdd29c24918e855133dce280ff59779bb0b5852898e05bafcf422a4cc0a175")
    values = read_beijing(archive)
    for stamp, value in sorted(values.items()):
        if value is None:
            continue
        raw_lag = values.get(stamp - HOUR)
        lag = raw_lag * 2 if raw_lag is not None else None
        weekday = stamp.weekday() < 5
        yield (stamp, location_tags(stamp, weekday, lag), feature_bits(stamp, weekday, lag),
               int(value >= 100), stamp >= datetime(2010, 4, 1))


def jersey_rows():
    folder = ROUND / "evaluation/data"
    path = folder / "hourly_counts.csv.gz"
    manifest = json.loads((folder / "source_manifest.json").read_text())
    require_digest(path, manifest["hourly_counts_sha256"])
    previous_stamp = previous_count = None
    with gzip.open(path, "rt", newline="") as file:
        for row in csv.DictReader(file):
            stamp = datetime.fromisoformat(row["timestamp"])
            lag = int(row["previous_count"]) if row["previous_count"] else None
            consecutive = previous_stamp is not None and stamp-previous_stamp == HOUR
            assert lag == (previous_count if consecutive else None)
            count = int(row["count"])
            scaled = 5*lag if lag is not None else None
            wd = stamp.weekday() < 5
            yield (stamp, location_tags(stamp, wd, scaled), feature_bits(stamp, wd, scaled),
                   int(count >= 40), stamp.year == 2020)
            previous_stamp, previous_count = stamp, count


def historic_reference(city):
    if city in ("Washington", "Seoul"):
        r = json.loads((APP / "shared_offset/results.json").read_text())[city]
        arms = {"ftrl":"ftrl", "frozen":"frozen_routing", "hard":"shared_offset_tree"}
        return r["n"], {key:r["n"] * r["log_loss"][k] for key,k in arms.items()}
    path = "evaluation/results.json" if city == "I-94" else "round_02/evaluation/results.json"
    r = json.loads((PROJECT / path).read_text())
    totals = r["cumulative_log_loss"]
    return r["evaluation"]["n"], {"ftrl":totals["ftrl"], "frozen":totals["frozen"],
                                   "hard":totals["growing"] if city == "I-94" else totals["hard"]}


def replay(city, rows, make_arm):
    base = OnlineLogistic()
    warm = CalibratedGrowth(len(FEATURE_NAMES))
    arms = None
    warm_n = n = 0
    base_loss, frozen_loss, bank_loss = [], [], []
    studies = {name:{"shared":[], "hard":[], "local":[], "candidate_side_updates":0,
                     "parent_updates":0, "promotions":[]} for name in VARIANTS}
    for stamp, tags, bits, y, deployed in rows:
        q = base.forecast(tags)
        if not deployed:
            assert arms is None
            _, leaf = warm.forecast(q, bits)
            warm.update(q, bits, y, leaf)
            base.update(tags, q, y)
            warm_n += 1
            continue
        if arms is None:
            first = stamp
            cut_width = len(warm.events)+1
            arms = {name:make_arm(warm, name) for name in VARIANTS}
            frozen = copy.deepcopy(warm)
            frozen.cap = cut_width
            bank = FixedBank(warm)
        n += 1
        pf, leaf = frozen.forecast(q, bits)
        pb, ticket = bank.forecast(q, bits)
        base_loss.append(logloss(q, y))
        frozen_loss.append(logloss(pf, y))
        bank_loss.append(logloss(pb, y))
        for name, arm in arms.items():
            study = studies[name]
            p, visit = arm.forecast(q, bits)
            assert abs(visit.frozen_probability - pf) < 1e-12
            for key, forecast in (("shared",p), ("hard",visit.hard_probability),
                                  ("local",visit.local_probability)):
                study[key].append(logloss(forecast,y))
            hard = arm.local.hard
            width = len(hard.events)+1
            study["candidate_side_updates"] += hard.j * int(width < hard.cap)
            study["parent_updates"] += len(visit.route.steps)
            arm.update(q, bits, y, visit)
            if len(hard.events)+1 > width:
                e = hard.events[-1]
                study["promotions"].append(dict(timestamp=stamp.isoformat(), depth=e["depth"],
                                                feature=int(e["feature"]), post_cut_label=n))
        frozen.update(q, bits, y, leaf)
        bank.update(q, y, ticket)
        base.update(tags, q, y)
        last = stamp

    base_total, frozen_total, bank_total = map(math.fsum, (base_loss, frozen_loss, bank_loss))
    for name, study in studies.items():
        detector = arms[name].local.hard
        assert detector.candidate_side_updates == study["candidate_side_updates"]
        study["cut_resets"] = detector.cut_resets
        study["epoch_resets"] = detector.epoch_resets
        for key in ("hard","local","shared"):
            study[key] = math.fsum(study[key])
        study["split_count"] = len(study["promotions"])
        study["end_width"] = cut_width + study["split_count"]
        study["shared_minus_ftrl"] = study["shared"] - base_total
        study["shared_minus_frozen"] = study["shared"] - frozen_total
        study["shared_minus_fixed_bank"] = study["shared"] - bank_total
        # Equal-prior global(local, equal-prior(hard, frozen)) joint likelihood.
        better = min(frozen_total, study["hard"], study["local"])
        weighted = sum(w*math.exp(better-ell) for w,ell in (
            (.25, frozen_total), (.25, study["hard"]), (.5, study["local"])))
        assert abs(study["shared"] - (better-math.log(weighted))) < TOL
    expected_n, reference = historic_reference(city)
    maximum_error = max(abs(value-reference[key]) for key,value in (
        ("ftrl",base_total), ("frozen",frozen_total), ("hard",studies["lifetime"]["hard"])))
    assert n == expected_n and maximum_error < TOL, (city, n, maximum_error)
    epoch_loss = studies["epoch"]["shared"]
    contrasts = {comparator:epoch_loss-loss for comparator,loss in (
        ("lifetime",studies["lifetime"]["shared"]), ("reset_once",studies["reset_once"]["shared"]),
        ("frozen",frozen_total), ("ftrl",base_total), ("fixed_bank_secondary",bank_total))}
    return dict(warmup=warm_n, deployed=n, first=first.isoformat(), last=last.isoformat(),
                warm_width=cut_width, ftrl=base_total, frozen=frozen_total, detector=studies,
                fixed_bank_secondary={"total_nats":bank_total, "candidate_side_updates":n*warm.j,
                                      "bank_array_bytes":bank.numeric_bytes, "split_count":0},
                epoch_minus=contrasts, max_archived_control_error_nats=maximum_error)


def main():
    from epoch import make_policy

    if sys.argv[1:] == ["--jersey-bank"]:
        # The primary preregistered arms and this secondary fixed-bank replay
        # use the same aggregate. Keep this output outside the four historical runs.
        base = OnlineLogistic()
        warm = CalibratedGrowth(len(FEATURE_NAMES))
        bank = None
        recorded = []
        for _, tags, bits, y, deployed in jersey_rows():
            q = base.forecast(tags)
            if deployed:
                if bank is None:
                    bank = FixedBank(warm)
                p, ticket = bank.forecast(q, bits)
                recorded.append(logloss(p, y))
                bank.update(q, y, ticket)
            else:
                _, leaf = warm.forecast(q, bits)
                warm.update(q, bits, y, leaf)
            base.update(tags, q, y)
        assert len(recorded) == 8782
        result = dict(n=len(recorded), online_fixed_bank_nats=math.fsum(recorded),
                      bank_array_bytes=bank.numeric_bytes, candidate_side_updates=len(recorded)*warm.j)
        (HERE / "jersey_bank_online.json").write_text(json.dumps(result, indent=2)+"\n")
        print(json.dumps(result))
        return
    streams = {"Washington":bicycle_rows("Washington"), "Seoul":bicycle_rows("Seoul"),
               "I-94":traffic_rows(), "Beijing":beijing_rows()}
    deployments = {city:replay(city, rows, make_policy) for city, rows in streams.items()}
    tallies = {}
    for other in ("lifetime", "reset_once", "frozen", "ftrl", "fixed_bank_secondary"):
        gaps = [r["epoch_minus"][other] for r in deployments.values()]
        tallies[other] = {"wins":sum(d < -TOL for d in gaps),
                          "ties":sum(abs(d) <= TOL for d in gaps),
                          "losses":sum(d > TOL for d in gaps)}
    result = {"scope":"Exploratory replay of four previously studied data streams at original cuts.",
              "metric":"Cumulative prequential natural log loss over every scored label.",
              "tie_tolerance_nats":TOL, "epoch_wins_ties_losses_by_deployment":tallies,
              "deployments":deployments}
    (HERE / "prior_deployments.json").write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")
    print(json.dumps({"tallies":tallies, "epoch_minus":{k:v["epoch_minus"] for k,v in deployments.items()}}, indent=2))


if __name__ == "__main__":
    main()
