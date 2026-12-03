"""Price one three-issue cutoff per original target, without executing a learner."""

import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
import struct

import numpy as np


HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parents[1] / "round_22/prototype/results"
RESULTS = HERE.parent / "prototype/results"
SEEDS = range(92200, 92224)
ISSUES = range(24, 216)
ORDERS = ("G_prefix", "U_prefix")
MODES = ("guarded", "unguarded")
NAMES = ("held_zero", "held_one", "held", "expected_zero", "expected_one", "expected")
OFFSETS = np.array([-1.5, -1, -.5, -.25, -.125, 0, .125, .25, .5, 1, 1.5])
WINDOWS = {"full": (24,216), "stable": (24,56), "changed": (56,216), "phase_one": (56,120),
           "phase_two": (120,216), "early_phase_one": (56,72), "early_phase_two": (120,136),
           "transient_after": (72,216)}


def digest(path):
    with path.open("rb") as fp:
        return hashlib.file_digest(fp, "sha256").hexdigest()


def path_hash(hexes):
    return hashlib.sha256(b"".join(bytes.fromhex(h) for h in hexes)).hexdigest()


def native_data(archive, manifest, seed):
    def field(name):
        return archive[f"seed_{seed}_{name}"]
    ci = manifest["delays"].index(2)
    mi = [manifest["policies"].index(m) for m in MODES]
    data = {k: field(k) for k in ("bases","base_a","feature_masks","true_a","assessment_mask")}
    data["labels"] = field("labels")[:,:,0]
    assert np.array_equal(data["labels"], field("label_states") & 1)
    assert np.array_equal(field("released_labels")[24:,:,0] < 0, data["assessment_mask"][24:])
    data["native_p"] = field("a_probabilities")[ci,mi]
    data["native_hash"] = [[bytes(v).hex() for v in arm] for arm in field("forecast_hash")[ci,mi]]
    return data


def leaf_indices(tree, flags):
    if tree[0] == 0:
        return np.full(len(flags), tree[1], dtype=int)
    assert tree[0] == 1
    return np.where(((flags >> tree[1]) & 1) != 0,
                    leaf_indices(tree[3], flags), leaf_indices(tree[2], flags))


def forecast(tree, data, s, expected_hash):
    ix = leaf_indices(tree, data["feature_masks"][s])
    m = data["base_a"][s]
    scaled = m * np.exp(OFFSETS[ix])
    p = np.where(ix == 5, m, scaled / ((1-m)+scaled))
    q = data["bases"][s]
    joint = q.copy()
    rows = p != q[:,1]+q[:,3]
    for lo, hi, mass in ((0,2,1-p), (1,3,p)):
        total = q[rows,lo] + q[rows,hi]
        for j in (lo,hi):
            joint[rows,j] = mass[rows] * (q[rows,j] / total)
    h = hashlib.sha256(b"forecast\0" + struct.pack("<i",s))
    for values in (joint,p):
        h.update(np.ascontiguousarray(values,dtype="<f8"))
    assert h.hexdigest() == expected_hash, (s,tree)
    return p


def price(p, data, s):
    mask = data["assessment_mask"][s]
    y, rate = data["labels"][s,mask], data["true_a"][s,mask]
    zero, one = -np.log1p(-p[mask]), -np.log(p[mask])
    z, o = zero[y==0].sum(), one[y==1].sum()
    ez, eo = np.dot(1-rate,zero), np.dot(rate,one)
    return [z,o,z+o,ez,eo,ez+eo]


def primary_rows(path):
    with path.open(newline="") as fp:
        return [r for r in csv.DictReader(fp) if r["law"]=="common_subgroup" and int(r["delay"])==2]


def score_order(order_id, record, baseline, data, native_loss):
    # The most recent changed cut supplies the suffix at k. Equal transitions reuse its trajectory.
    base = baseline["native"]
    previous = list(base["issue_hashes"])
    assert record["baseline_sha256"] == path_hash(previous)
    changed = None
    switches = record["switches"]
    assert [r["issue_id"] for r in switches] == list(ISSUES)
    parts = []
    hybrid_rows = []
    for i,s in enumerate(ISSUES):
        if i >= 3:
            cut = switches[i-3]
            assert cut["issue_id"] == s-3
            if cut["changed"]:
                changed = cut
                previous[i-3:] = cut["suffix_issue_hashes"]
            assert path_hash(previous) == cut["hybrid_sha256"]
        if changed is None:
            tree, signature = base["trees"][i], base["issue_hashes"][i]
        else:
            j = s-changed["issue_id"]
            tree, signature = changed["suffix_trees"][j], changed["suffix_issue_hashes"][j]
        direct = forecast(tree,data,s,signature)
        hybrid_rows.append(direct)
        hybrid = np.array(price(direct,data,s))
        assert signature == previous[i]
        guarded, unguarded = native_loss[:,i]
        if order_id == 0:
            near, later = hybrid-guarded, unguarded-hybrid
        else:
            near, later = unguarded-hybrid, hybrid-guarded
        if i < 3:
            np.testing.assert_array_equal(later,np.zeros(len(NAMES)))
        parts.append([near,later])
    return np.array(parts), np.array(hybrid_rows)


def label_noise(data, hybrid_rows, seed_parts):
    """Conditional label-noise covariance for the two later-minus-near contrasts."""
    held = data["assessment_mask"][24:]
    truth = data["true_a"][24:][held]
    y = data["labels"][24:][held]
    def logits(p):
        return np.log(p)-np.log1p(-p)
    g,u = logits(data["native_p"][:,24:][:,held])
    h,j = logits(np.asarray(hybrid_rows)[:,held])
    coefs = np.array([2*h-g-u,g+u-2*j])
    differences = seed_parts[:,1]-seed_parts[:,0]
    np.testing.assert_allclose(coefs @ (y-truth), differences[:,2]-differences[:,5], rtol=0,atol=2e-10)
    return (coefs*(truth*(1-truth))) @ coefs.T


def compare_target_ranges(parts, seed_row, windows):
    differences = []
    for window,(lo,hi) in WINDOWS.items():
        totals = parts[lo-24:hi-24].sum(axis=0)
        segments = (totals[0],totals[1],totals.sum(axis=0),totals[1]-totals[0])
        for j,name in enumerate(("first3","later","total","later_minus_first3")):
            for k,metric in enumerate(NAMES):
                differences.append(abs(segments[j][k]-float(windows[window][f"{name}_{metric}"])))
                if window == "full":
                    differences.append(abs(segments[j][k]-float(seed_row[f"{name}_{metric}_gain"])))
    return max(differences)


def archived_native_check(m, case):
    with gzip.open(ORIGINAL/case["events"], "rt") as events, np.load(ORIGINAL/case["archive"]) as archive:
        count = 0
        for seed,line in zip(SEEDS,events,strict=True):
            entry = json.loads(line)
            assert entry["seed"] == seed
            data = native_data(archive,m,seed)
            trees = archive[f"seed_{seed}_tree_ids"]
            for a,mode in enumerate(MODES):
                ids = trees[m["delays"].index(2),m["native_policies"].index(mode)]
                for s in ISSUES:
                    p = forecast(entry["tree_catalog"][ids[s]],data,s,data["native_hash"][a][s])
                    np.testing.assert_array_equal(p,data["native_p"][a,s])
                    count += 1
    print("Verified original direct/joint commitments and endpoint probabilities:",count)


def registered():
    m = json.loads((ORIGINAL/"controlled.json").read_bytes())
    case = m["conditions"]["common_subgroup_permanent"]
    assert digest(ORIGINAL/case["archive"]) == m["ledgers"][case["archive"]]
    assert digest(ORIGINAL/case["events"]) == m["event_ledgers"][case["events"]]
    return m,case


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native-check", action="store_true", help="Check only the pre-existing R22 native forecasts.")
    args = parser.parse_args()
    m,case = registered()
    if args.native_check:
        archived_native_check(m,case)
        return
    seal = json.loads((RESULTS/"controlled.json").read_bytes())
    runtime = json.loads((RESULTS/"runtime.json").read_bytes())
    assert runtime["controlled_sha256"] == digest(RESULTS/"controlled.json")
    assert seal["source_sha256"][case["archive"]] == m["ledgers"][case["archive"]]
    assert seal["source_sha256"]["controlled.json"] == digest(ORIGINAL/"controlled.json")
    assert seal["orders"] == list(ORDERS) and len(seal["cohort"]) == 96
    # Expect the study's final export inventory before accessing either path or score table.
    print("controlled manifest",digest(RESULTS/"controlled.json"))
    for name in ("controlled_paths.jsonl.gz","controlled_seeds.csv"):
        assert digest(RESULTS/name) == seal["files"][name]["sha256"], name
    seed_rows = {(int(r["seed"]),r["order"]):r for r in primary_rows(RESULTS/"controlled_seeds.csv")}
    win = {(int(r["seed"]),r["order"],r["window"]):r for r in primary_rows(RESULTS/"seed_windows.csv")
           if r["axis"]=="target"}
    result = []
    covariances = []
    max_seed_error = max_issue_error = 0.
    nheld = 0
    with np.load(ORIGINAL/case["archive"]) as z, gzip.open(RESULTS/"controlled_paths.jsonl.gz","rt") as stream:
        for seed in SEEDS:
            rec = [json.loads(next(stream)) for _ in ORDERS]
            for r,o in zip(rec,ORDERS):
                assert (r["seed"],r["law"],r["delay"],r["order"]) == (seed,"common_subgroup",2,o)
            data = native_data(z,m,seed)
            native_loss = np.empty((2,len(ISSUES),len(NAMES)))
            for a,r in enumerate(rec):
                native = r["native"]
                assert native["issue_ids"] == list(ISSUES) and native["issue_hashes"] == data["native_hash"][a][24:]
                assert native["path_sha256"] == path_hash(native["issue_hashes"])
                for i,s in enumerate(ISSUES):
                    p = forecast(native["trees"][i],data,s,native["issue_hashes"][i])
                    np.testing.assert_array_equal(p,data["native_p"][a,s])
                    native_loss[a,i] = price(p,data,s)
            by_order = []
            hybrid_rows = []
            for a,r in enumerate(rec):
                o = ORDERS[a]
                parts, forecasts = score_order(a,r,rec[1-a],data,native_loss)
                hybrid_rows.append(forecasts)
                endpoint = native_loss[1]-native_loss[0]
                max_issue_error = max(max_issue_error,abs(parts.sum(axis=1)-endpoint).max())
                ws = {name:win[seed,o,name] for name in WINDOWS}
                max_seed_error = max(max_seed_error,compare_target_ranges(parts,seed_rows[seed,o],ws))
                by_order.append(parts.sum(axis=0))
            result.append(by_order)
            covariances.append(label_noise(data,hybrid_rows,np.array(by_order)))
            nheld += int(data["assessment_mask"][24:].sum())
    assert max_seed_error < 1e-8 and max_issue_error < 1e-12
    print("held readings, physical targets, order-targets, seed orders",nheld,len(ISSUES)*len(SEEDS),
          2*len(ISSUES)*len(SEEDS),2*len(SEEDS))
    print("maximum target identity and seed/window reference errors",max_issue_error,max_seed_error)
    result = np.asarray(result)
    lead = json.loads((HERE.parent/"checks/primary_switches.json").read_bytes())
    assert lead["checked_switches"] and lead["gain_columns"][:len(NAMES)] == list(NAMES)
    assert lead["source_sha256"]["controlled_paths.jsonl.gz"] == seal["files"]["controlled_paths.jsonl.gz"]["sha256"]
    independent_error = 0.
    for a,o in enumerate(ORDERS):
        peer = lead["strata"]["common_subgroup/delayed"]["orders"][o]["seeds"]
        for i,(seed,row) in enumerate(zip(SEEDS,peer,strict=True)):
            assert row["seed"] == seed
            n,l = result[i,a]
            for section,values in (("first3",n),("later",l),("later_minus_first3",l-n)):
                independent_error = max(independent_error,np.max(abs(row[section][:len(NAMES)]-values)))
    assert independent_error < 1e-8
    print("maximum disagreement with independent switch-sum seed components",independent_error)
    cov_mean = np.sum(covariances,axis=0)/len(SEEDS)**2
    print("conditional covariance of the two mean contrasts",cov_mean.tolist())
    print("conditional SE(G-U) from shared assessment labels",
          float(np.sqrt(np.array([1,-1]) @ cov_mean @ np.array([1,-1]))))
    for a,o in enumerate(ORDERS):
        for j in (2,5):
            vals = result[:,a,:,j]
            diff = vals[:,1]-vals[:,0]
            avg = diff.mean()
            half = 1.96*diff.std(ddof=1)/np.sqrt(len(diff))
            print(o,NAMES[j],"mean first3/later/later-first3, paired normal 95% interval",
                  *[f"{v:.9f}" for v in (*vals.mean(axis=0),avg,avg-half,avg+half)])
            if j == 2:
                print(o,"conditional label SE, observed paired-seed SE",np.sqrt(cov_mean[a,a]),half/1.96)
    for seed,prices,cov in zip(SEEDS,result,covariances):
        print("seed",seed,"G first3/later held,expected; U same; label VarG,VarU,CovGU",
              *(f"{v:.8f}" for a in range(2) for m in (2,5) for v in prices[a,:,m]),
              *(f"{v:.8f}" for v in (cov[0,0],cov[1,1],cov[0,1])))


if __name__ == "__main__":
    main()
