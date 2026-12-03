"""Reconstruct every same-pair review from the registered controlled issue arrays."""
from collections import Counter, defaultdict
import hashlib
import json
import math
import mmap
from pathlib import Path

import numpy as np


PROTOTYPE = Path(__file__).resolve().parents[1] / "prototype"
RESULTS = PROTOTYPE / "results"
POLICIES = ("joint", "strict_joint", "separate_no_fallback", "separate")
MOVES = ("shrink", "strengthen", "flip")
TEN, TWENTY = math.log(10), math.log(20)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def metadata(data):
    first = data.find(b'"conditions":{')
    last = data.rfind(b'},"ledgers":')
    assert last > first >= 0
    return json.loads(data[:first] + b'"conditions":{}' + data[last+1:])


def native_seeds(data, law, seeds):
    # The compact producer JSON has one nested object per seed. Bound memory by
    # reading only one object, including its native S/K/T review receipts.
    starts = []
    for seed in seeds:
        marker = f'{{"seed":{seed},"law":"{law}"'.encode()
        starts.append(data.find(marker, starts[-1] if starts else 0))
    assert min(starts) >= 0
    end = data.find(b'}],"summary":{"clocks":', starts[-1]) + 1
    assert end > starts[-1]
    for first, stop in zip(starts, [s-1 for s in starts[1:]] + [end], strict=True):
        yield json.loads(data[first:stop])


def state(ids):
    return tuple(int(i) for i in ids if i > 0)


def measure(errors, key, residual, tolerance=2e-12):
    value = float(np.max(np.abs(residual)))
    errors[key] = max(errors[key], value)
    assert value < tolerance, (key, value)


def read_trial(arr, clock, policy, search, t, record, entries, stats, errors):
    s = state(arr["active_ids"][clock, policy, t])
    k = state(arr["cut_ids"][clock, search, t])
    target = state(arr["nominee_ids"][clock, search, t])
    assert (s, k, target) == tuple(tuple(record[key]) for key in
                                  ("incumbent_state", "cut_state", "challenger_state"))
    assert k == tuple(i for i in s if i in target)
    gone, new = set(s)-set(k), set(target)-set(k)
    same = len(gone) == len(new) == 1 and entries[next(iter(gone))][:2] == entries[next(iter(new))][:2]
    assert same == record["same_pair"]
    if not same:
        return
    old_id, new_id = gone.pop(), new.pop()
    old, new = entries[old_id][2], entries[new_id][2]
    move = "flip" if old*new < 0 else "shrink" if abs(old) > abs(new) else "strengthen"
    mask = arr["valid"][t]
    labels = arr["labels"][t, mask]
    n = len(labels)
    assert n == record["valid_count"] == 64
    bits = arr["feature_masks"][t, mask].astype(int)

    def column(entry):
        i, j, _ = entries[entry]
        return 1-2*(((bits >> i) ^ (bits >> j)) & 1)

    q = arr["bases"][t, mask]
    h = np.log(q)-np.log1p(-q)
    for entry in k:
        h += entries[entry][2]*column(entry)
    w = column(old_id)
    logits = np.stack((h+old*w, h, h+new*w))
    ysign = 1.-2.*labels
    losses = np.logaddexp(0., ysign*logits).sum(axis=1)
    ls, lk, lt = losses
    g, d, a = ls-lt, ls-lk, lk-lt
    original = np.stack((arr["probabilities"][clock, policy, t, mask],
                         arr["cut_probabilities"][clock, search, t, mask],
                         arr["shadow_probabilities"][clock, search, t, mask]))
    measure(errors, "issued probabilities", 1/(1+np.exp(-logits))-original, 2e-14)
    measure(errors, "native losses", losses-[record[key] for key in
            ("incumbent_loss", "cut_loss", "challenger_loss")])
    measure(errors, "native gains", np.array([g,d,a])-[record[key] for key in
            ("gain_st", "gain_sk", "gain_kt")])
    measure(errors, "gain additivity", g-d-a)
    if move == "flip":
        c = 1-old/new
        ps, pk, pt = np.logaddexp(0., logits)
        curvature = (ps+(c-1)*pt-c*pk).sum()
        measure(errors, "flip identity", g-c*a-curvature)
        assert curvature > 0 and (a<TEN or g>=TWENTY)
    else:
        mid = logits[2 if move == "shrink" else 0]
        p = 1/(1+np.exp(-mid))
        curvature = np.log1p(2*(math.cosh(.5)-1)*p*(1-p)).sum()
        gain_sum = g+a if move == "shrink" else a-2*g
        measure(errors, move+" identity", gain_sum-curvature)
        assert 0 < curvature <= n*2*math.log(math.cosh(.25)) + 1e-13
        if move == "shrink":
            assert g < TWENTY or a < TEN
        else:
            assert g < TWENTY or a >= TEN

    delay, arm = stats["clock"], stats["arm"]
    terminal = t+delay >= arr["bases"].shape[0]
    direct = g>=TEN if arm == "joint" else g>=TWENTY and (arm == "strict_joint" or a>=TEN)
    fallback = arm == "separate" and not direct and d>=TWENTY
    branch = "T" if direct else "K" if fallback else "S"
    choice = {"S": s, "K": k, "T": target}[branch]
    installed = branch != "S" and not terminal
    assert (branch, terminal, installed, branch != "S", choice) == (
        record["decision_branch"], record["terminal"], record["installed"],
        record["qualified"], tuple(record["decision_state"]))
    assert tuple(record["result_state"]) == (choice if installed else s)
    assert record["effective_issue_id"] == (t+delay if installed else None)
    if not terminal:
        assert state(arr["active_ids"][clock, policy, t+delay]) == choice

    cnt = stats[move]
    cnt["n"] += 1
    cnt[("terminal " if terminal else "live ")+branch] += 1
    cnt["below10"] += int(g<TEN)
    cnt["10only"] += int(TEN<=g<TWENTY)
    cnt["j20"] += int(g>=TWENTY)
    cnt["veto"] += int(g>=TWENTY and a<TEN)
    cnt["full"] += int(g>=TWENTY and a>=TEN)
    cnt["fallback without joint20"] += int(fallback and g<TWENTY)
    if move == "flip":
        truth = {tuple(entries[i][:2]): entries[i][2]
                 for i in state(arr["true_entry_ids"][t])}
        i, j, _ = entries[new_id]
        fixes_sign = truth.get((i,j), 0)*new > 0
        cnt["true physical pair"] += int((i,j) in truth)
        cnt["true proposed sign"] += int(fixes_sign)
        cnt["true proposed sign veto"] += int(fixes_sign and g>=TWENTY and a<TEN)


def run():
    freeze = PROTOTYPE/"freeze.json"
    model = PROTOTYPE/"model_lock.json"
    native_file = RESULTS/"controlled.json"
    verified = PROTOTYPE/"ledger_verification.json"
    with native_file.open("rb") as stream, mmap.mmap(stream.fileno(),0,access=mmap.ACCESS_READ) as data:
        meta = metadata(data)
        assert meta["freeze_sha256"] == digest(freeze)
        assert json.loads(freeze.read_text())["model_lock_sha256"] == digest(model)
        if verified.is_file():
            receipt = json.loads(verified.read_text())
            assert receipt["status"] == "PASS" and receipt["freeze_sha256"] == meta["freeze_sha256"]
            assert receipt["archive_sha256"] == meta["ledgers"]
            assert receipt["controlled_sha256"] == digest(native_file)
        print("Study freeze",meta["freeze_sha256"],"| additional independent ledger receipt",verified.is_file())
        stats = {(delay,arm): {"clock":delay, "arm":arm, **{m:Counter() for m in MOVES}}
                 for delay in meta["delays"] for arm in POLICIES}
        errors = defaultdict(float)
        opened = Counter()
        for law in meta["laws"]:
            archive = RESULTS/(law+".npz")
            assert digest(archive) == meta["ledgers"][archive.name]
            before = sum(c[m]["n"] for c in stats.values() for m in MOVES)
            with np.load(archive, allow_pickle=False) as npz:
                for seed, native in zip(meta["seeds"], native_seeds(data,law,meta["seeds"]), strict=True):
                    assert (native["seed"],native["law"]) == (seed,law)
                    keys = ("active_ids","nominee_ids","cut_ids","labels","valid","feature_masks","bases",
                            "probabilities","cut_probabilities","shadow_probabilities","true_entry_ids")
                    arr = {key:npz[f"seed_{seed}_{key}"] for key in keys}
                    for ci,delay in enumerate(meta["delays"]):
                        for arm in POLICIES:
                            pi,si = meta["policies"].index(arm),meta["search_policies"].index(arm)
                            rows = native["clocks"][str(delay)]["search"][arm]["reviews"]
                            times = np.flatnonzero(arr["nominee_ids"][ci,si,:,0]>=0)
                            assert np.array_equal(times,[r["block_id"] for r in rows])
                            opened[delay,arm] += len(rows)
                            for t,row in zip(times,rows,strict=True):
                                read_trial(arr,ci,pi,si,t,row,meta["entries"],stats[delay,arm],errors)
            count = sum(c[m]["n"] for c in stats.values() for m in MOVES)-before
            print(law, count, "same-pair reviews")
    for (delay,arm),group in stats.items():
        print(delay,arm,"all opened",opened[delay,arm])
        for move in MOVES:
            print(" ",move,dict(group[move]))
    for move in MOVES:
        print(move,"total",dict(sum((group[move] for group in stats.values()),Counter())))
    print("maximum absolute residuals",dict(errors))


if __name__ == "__main__":
    run()
