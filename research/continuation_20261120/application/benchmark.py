"""One chronological year of high-volume bike-share forecasts from a growing tree."""
import argparse
import copy
import csv
from datetime import datetime, timedelta
import fcntl
import hashlib
import heapq
import io
import json
import math
import os
from pathlib import Path
import resource
import sys
import tempfile
import time
from zipfile import ZipFile

for key in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ[key] = "1"
import numpy as np
from features import FEATURE_NAMES, feature_bits, lag_bucket
from model import GrowingBernoulliTree

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE / "data" / "bike+sharing+dataset.zip"
EXPECTED_HASH = "b70182d0d0508e9abbb79306ce5c0cec34869000f8220175ac83d11dbe845401"
LOCK = HERE.parents[1] / "pivot_20261024" / "TRAINING.lock"
ARMS = ("growing", "frozen_routing", "stratified", "logistic", "monthly_cart", "mixture")
HOUR = timedelta(hours=1)


def location_tags(stamp, working, previous):
    h, m, wd = stamp.hour, stamp.month, stamp.weekday()
    b = lag_bucket(previous)
    daytype = 0 if working else (1 if wd == 5 else 2 if wd == 6 else 3)
    return ((0,), (1,h), (2,m), (3,daytype), (4,b),
            (5,h,int(working)), (6,h,b), (7,m,b))


class OnlineLogistic:
    def __init__(self):
        self.state = {}
        self.work = 0

    def forecast(self, tags):
        score = sum(self.state.get(t, (0., 0., 0.))[2] for t in tags)
        return 1./(1.+math.exp(-score))

    def update(self, tags, p, y):
        g = p-y
        for t in tags:
            n, z, w = self.state.get(t, (0.,0.,0.))
            next_n = n + g*g
            z += g - (math.sqrt(next_n)-math.sqrt(n))/.2*w
            w = -z / ((1.+math.sqrt(next_n))/.2 + 1.)
            self.state[t] = (next_n, z, w)
        self.work += len(tags)


class Stratified:
    def __init__(self):
        self.cells = {}

    def forecast(self, key):
        n,s = self.cells.get(key,(0,0))
        return (s+.5)/(n+1)

    def update(self, key, y):
        n,s = self.cells.get(key,(0,0))
        self.cells[key] = (n+1,s+y)


class MonthlyCart:
    """Binary entropy CART, restitched from prior examples each calendar month."""
    def __init__(self):
        self.nodes = []
        self.fit_work = 0
        self.path_work = 0
        self.widths = []

    def fit(self, features, labels):
        X = np.frombuffer(b"".join(features), dtype=np.uint8).reshape(len(labels), len(FEATURE_NAMES))
        Y = np.frombuffer(labels, dtype=np.uint8)
        # v*log(v) lookup, including its continuous value at zero.
        k = np.arange(len(Y)+1, dtype=np.float64)
        entropy_mass = np.zeros_like(k)
        entropy_mass[1:] = k[1:]*np.log(k[1:])
        def cost(n, ones):
            return entropy_mass[n] - entropy_mass[ones] - entropy_mass[n-ones]

        self.nodes = []
        queue = []
        def add(ids, depth):
            i = len(self.nodes)
            n, ones = len(ids), int(Y[ids].sum())
            self.nodes.append([n, ones, -1, -1, -1])
            if depth >= 8 or n < 64 or ones in (0,n):
                return i
            sub = X[ids]
            right_n = sub.sum(axis=0, dtype=np.int64)
            right_y = sub[Y[ids].astype(bool)].sum(axis=0, dtype=np.int64)
            gains = cost(n,ones) - cost(right_n,right_y) - cost(n-right_n,ones-right_y)
            gains[(right_n < 32) | (n-right_n < 32)] = -np.inf
            feature = int(np.argmax(gains))
            benefit = float(gains[feature])
            self.fit_work += n*len(FEATURE_NAMES)
            if benefit > 0:
                heapq.heappush(queue,(-benefit,i,feature,depth,ids))
            return i

        add(np.arange(len(Y)),0)
        leaves = 1
        while queue and leaves < 32:
            _,i,j,depth,ids = heapq.heappop(queue)
            mask = X[ids,j].astype(bool)
            left = add(ids[~mask], depth+1)
            right = add(ids[mask], depth+1)
            self.nodes[i][2:] = [j,left,right]
            leaves += 1
        self.widths.append(leaves)

    def route(self, bits):
        i = 0
        while self.nodes[i][2] >= 0:
            n = self.nodes[i]
            i = n[3+bits[n[2]]]
            self.path_work += 1
        return i

    def forecast(self, leaf):
        n,ones = self.nodes[leaf][:2]
        return (ones+.5)/(n+1)

    def update(self, leaf, y):
        self.nodes[leaf][0] += 1
        self.nodes[leaf][1] += y


def logadd(a,b):
    hi,lo = max(a,b), min(a,b)
    return hi+math.log1p(math.exp(lo-hi))


def logloss(p,y):
    if not 0. < p < 1.:
        raise ValueError("Probability outside the open unit interval")
    return -math.log(p) if y else -math.log1p(-p)


def update_group(groups, key, predicted, y):
    group = groups.setdefault(key, {"n":0,"ones":0,"totals":{arm:[0.,0.,0] for arm in ARMS}})
    group["n"] += 1
    group["ones"] += y
    for arm, p in predicted.items():
        out = group["totals"][arm]
        out[0] += logloss(p,y)
        out[1] += (p-y)**2
        out[2] += int((p>=.5)==bool(y))


def rates(groups):
    result = {}
    for key, stats in groups.items():
        n = stats["n"]
        result[key] = {"n":n,"positive":stats["ones"],"prevalence":stats["ones"]/n,
                       "arms":{a:{"log_loss":v[0]/n, "brier":v[1]/n, "accuracy":v[2]/n}
                               for a,v in stats["totals"].items()}}
    return result


def checkpoint(tree, stamp, path):
    tree.metadata = {"feature_names":list(FEATURE_NAMES), "last_observation":stamp.isoformat(),
                     "target_rentals":200}
    tree.save(path)


def benchmark(archive, output):
    if hashlib.sha256(archive.read_bytes()).hexdigest() != EXPECTED_HASH:
        raise ValueError("Unexpected source archive checksum")
    stats, widths, splits = {}, {}, []
    last_stamp, last_count, month = None, None, None
    history_bits, history_y = [], bytearray()
    raw = GrowingBernoulliTree(len(FEATURE_NAMES),max_leaves=32,alpha=.05)
    frozen, logistic, strata, cart = None, OnlineLogistic(), Stratified(), MonthlyCart()
    log_weights = [-math.log(2.)]*2
    warmup = {}
    gap_2011, gap_2012 = 0,0
    output.mkdir(parents=True, exist_ok=True)
    with ZipFile(archive) as zf, zf.open("hour.csv") as member, \
            io.TextIOWrapper(member, encoding="utf-8",newline="") as data, \
            (output/"hourly_predictions.csv").open("w",newline="") as predfile:
        writer = csv.writer(predfile)
        writer.writerow(["timestamp","target","previous_count","working_day","width_before","width_after",
                         *ARMS,"mixture_tree_weight_before"])
        for r in csv.DictReader(data):
            dt = datetime.fromisoformat(r["dteday"]) + timedelta(hours=int(r["hr"]))
            if dt.year not in (2011,2012) or (last_stamp and dt <= last_stamp):
                raise ValueError("Unexpected date range or time ordering")
            lag = last_count if last_stamp and dt-last_stamp == HOUR else None
            working = bool(int(r["workingday"]))
            bits = feature_bits(dt,working,lag)
            tags = location_tags(dt,working,lag)
            stratum = (dt.hour,working,lag_bucket(lag))
            p_logistic = logistic.forecast(tags)
            if dt.year == 2012:
                if frozen is None:
                    assert last_stamp.year == 2011 and history_y
                    checkpoint(raw,last_stamp,output/"bike_tree_2011.json")
                    frozen = copy.deepcopy(raw)
                    frozen.max_leaves = frozen.leaf_count
                    warmup = {"n":len(history_y),"positive":int(sum(history_y)), "width":raw.leaf_count,
                              "work":raw.work, "logistic_work":logistic.work,
                              "last_observation":last_stamp.isoformat()}
                if dt.month != month:
                    cart.fit(history_bits, history_y)
                    month = dt.month
                prevwidth = raw.leaf_count
                leaf = cart.route(bits)
                predicted = {"growing":raw.predict(bits), "frozen_routing":frozen.predict(bits),
                             "stratified":strata.forecast(stratum), "logistic":p_logistic,
                             "monthly_cart":cart.forecast(leaf)}
                # Use the smaller posterior when computing weights, preserving both tails.
                relative_log_w = log_weights[0]-log_weights[1]
                small = math.exp(-abs(relative_log_w))
                w = 1./(1.+small) if relative_log_w >= 0 else small/(1.+small)
                predicted["mixture"] = w*predicted["growing"]+(1.-w)*p_logistic
            # At this point all competing forecasts for this timestamp are fixed.
            cnt = int(r["cnt"])
            y = int(cnt>=200)
            if dt.year == 2012:
                update_group(stats, "all", predicted, y)
                update_group(stats, dt.strftime("%Y-%m"), predicted, y)
                peak = working and (7<=dt.hour<=9 or 16<=dt.hour<=19)
                update_group(stats, "working_commute" if peak else "all_other_hours", predicted, y)
                if lag is None:
                    gap_2012 += 1
                    update_group(stats, "missing_previous_hour", predicted, y)
                for i,name in enumerate(("growing","logistic")):
                    log_weights[i] -= logloss(predicted[name],y)
                frozen.update(bits,y)
                cart.update(leaf,y)
            elif lag is None:
                gap_2011 += 1
            prior_events = len(raw.events)
            raw.update(bits,y)
            if len(raw.events) != prior_events:
                event = raw.events[-1]
                splits.append({**event,"date":dt.isoformat(), "name":FEATURE_NAMES[event["feature"]]})
            strata.update(stratum,y)
            logistic.update(tags,p_logistic,y)
            if dt.year==2012:
                widths[dt.strftime("%Y-%m")] = {"tree_end_width":raw.leaf_count, "cart_width":cart.widths[-1]}
                writer.writerow([dt.isoformat(),y,"" if lag is None else lag,int(working),prevwidth,raw.leaf_count,
                                 *(format(predicted[a],".17g") for a in ARMS),format(w,".17g")])
            history_bits.append(bytes(bits))
            history_y.append(y)
            last_stamp,last_count=dt,cnt
    assert raw.seen == len(history_y) and frozen.leaf_count == warmup["width"]
    assert frozen.work==warmup["work"] and len(widths)==12 and len(cart.widths)==12
    assert len(set(s["sample"] for s in splits)) == raw.leaf_count-1
    n=stats["all"]["n"]
    mix_total=stats["all"]["totals"]["mixture"][0]
    best_total = min(-v-math.log(2.) for v in log_weights)
    exact_mixture=-logadd(*log_weights)
    assert abs(mix_total-exact_mixture)<1e-6 and mix_total-best_total<=math.log(2.)+1e-6
    checkpoint(raw,last_stamp,output/"bike_tree.json")
    loaded = GrowingBernoulliTree.load(output/"bike_tree.json")
    assert loaded.seen==raw.seen and loaded.predict(bits)==raw.predict(bits)
    result = dict(source_sha256=EXPECTED_HASH,features=list(FEATURE_NAMES),warmup_2011=warmup,
                  missing_lag_by_year={"2011":gap_2011,"2012":gap_2012},
                  groups=rates(stats),monthly_widths=widths,split_events=splits,
                  work={"growing_shadow_checks_2012":raw.work-warmup["work"],"growing_shadow_checks_total":raw.work,
                        "logistic_active_updates_2012":logistic.work-warmup["logistic_work"],
                        "cart_monthly_training_row_features_2012":cart.fit_work,"cart_prediction_feature_checks_2012":cart.path_work},
                  mix={"total_log_loss":mix_total,"best_expert_total":best_total,"excess_nats":mix_total-best_total,
                       "identity_abs_error":abs(mix_total-exact_mixture),"bound_per_hour":math.log(2.)/n},
                  final_width=raw.leaf_count, final_timestamp=last_stamp.isoformat())
    (output/"metrics.json").write_text(json.dumps(result, indent=2,allow_nan=False)+"\n")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=ARCHIVE)
    parser.add_argument("--out", type=Path, default=HERE)
    args=parser.parse_args()
    start = time.perf_counter()
    lock_file = LOCK.open("rb") if LOCK.exists() else (Path(tempfile.gettempdir()) / "growing-bike-benchmark.lock").open("a+b")
    with lock_file as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        result=benchmark(args.archive,args.out)
    seconds=time.perf_counter()-start
    peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/(1024**2 if sys.platform=="darwin" else 1024)
    receipt=dict(seconds=seconds, peak_rss_mib=peak, python=sys.version.split()[0], numpy=np.__version__,
                 held_single_thread_training_lock=True, hashes={p:hashlib.sha256((HERE/p).read_bytes()).hexdigest()
                 for p in ["model.py","features.py","benchmark.py","DESIGN.md"]})
    (args.out/"run_receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(json.dumps({"rows":result["groups"]["all"]["n"],**receipt}))


if __name__ == "__main__":
    main()
