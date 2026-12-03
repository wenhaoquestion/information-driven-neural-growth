"""Decompose every frozen mutable-two replacement challenge on the original-law confirmation block."""

import csv
import gzip
import hashlib
import io
import json
import math
from collections import Counter
from itertools import combinations
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "prototype" / "results"
PAIRS = tuple(combinations(range(12), 2))
OFFSETS = (-1., -.5, .5, 1.)
LAW = "add_retire_old"
L10, L20 = math.log(10), math.log(20)


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def state(raw):
    return tuple(sorted(int(e) for e in raw if e > 0))


def format_state(s):
    return ",".join(map(str, s))


def forecast(q, masks, s):
    eta = np.log(q) - np.log1p(-q)
    for e in s:
        j, a = divmod(e-1, 4)
        left, right = PAIRS[j]
        differ = ((masks >> left) ^ (masks >> right)) & 1
        eta += OFFSETS[a]*(1-2*differ.astype(int))
    return 1/(1+np.exp(-eta))


def loss(p, y):
    return math.fsum(np.where(y, -np.log(p), -np.log1p(-p)))


def increment(stats, name, diff):
    stats[name] = max(stats.get(name, 0.), float(diff))


def read_events():
    path = RESULTS / (LAW + ".npz")
    checksum = sha(path)
    verification = json.loads((RESULTS/"exports_verification.json").read_bytes())
    assert verification["status"] == "PASS" and checksum == verification["ledger_sha256"][LAW]
    csv_path = RESULTS / "reviews.csv"
    with csv_path.open(newline="") as text:
        published = {(int(r["seed"]), int(r["delay"]), int(r["issue"])):r for r in csv.DictReader(text)
                     if r["law"] == LAW and r["arm"] == "mutable_two" and r["edit"] == "replace"}
    errors, events = {}, []
    with np.load(path, allow_pickle=False) as ar:
        for seed in range(91400, 91424):
            def field(key):
                return ar[f"seed_{seed}_{key}"]
            q, masks, y, valid = (field(k) for k in ("bases","feature_masks","labels","valid"))
            truth = field("true_entry_ids")
            u, = state(truth[24])
            v, = state(truth[120])
            assert set(state(truth[56])) == {u,v}
            issued, incumbent = field("probabilities")[:,7], field("active_ids")[:,7]
            shadow, nominees = field("shadow_probabilities")[:,2], field("nominee_ids")[:,2]
            for ci, delay in enumerate((2,1)):
                for t in range(24,216):
                    if nominees[ci,t,0] < 0:
                        assert not np.isfinite(shadow[ci,t]).any()
                        continue
                    s, new = state(incumbent[ci,t]), state(nominees[ci,t])
                    deleted, added = set(s)-set(new), set(new)-set(s)
                    if not (deleted and added):
                        continue
                    assert len(deleted) == len(added) == 1
                    drop, birth = deleted.pop(), added.pop()
                    k = tuple(sorted(set(s)&set(new)))
                    label = y[t,valid[t].astype(bool)]
                    mask = valid[t].astype(bool)
                    frozen_s, frozen_t = issued[ci,t,mask], shadow[ci,t,mask]
                    for st, archived in ((s, frozen_s),(new, frozen_t)):
                        reissued = forecast(q[t,mask], masks[t,mask], st)
                        increment(errors, "endpoint_probability", max(abs(reissued-archived), default=0.))
                    ls, lt = loss(frozen_s,label), loss(frozen_t,label)
                    lk = loss(forecast(q[t,mask],masks[t,mask],k),label)
                    g_sk, g_kt, g_st = ls-lk, lk-lt, ls-lt
                    increment(errors, "gain_identity_nats", abs(g_st-(g_sk+g_kt)))
                    pub = published.pop((seed,delay,t))
                    assert (pub["incumbent"],pub["challenger"]) == (format_state(s),format_state(new))
                    assert int(pub["valid"]) == len(label) and int(pub["due"]) == t+delay
                    for recorded, direct in (("incumbent_loss",ls),("challenger_loss",lt),("gain",g_st)):
                        increment(errors, "published_"+recorded+"_nats", abs(float(pub[recorded])-direct))
                    old_qualified = bool(len(label) and g_st>=L10)
                    net20, deletion20, incr10 = bool(len(label) and g_st>=L20), bool(len(label) and g_sk>=L20), bool(len(label) and g_kt>=L10)
                    terminal = t+delay>=216
                    assert (pub["qualified"]=="True",pub["installed"]=="True",pub["terminal"]=="True") == (
                        old_qualified,old_qualified and not terminal,terminal)
                    actual_truth = state(truth[t])
                    phase = "stable" if t<56 else "coexist" if t<120 else "retired"
                    if birth in actual_truth:
                        target_class = "true_signed"
                    elif any((birth-1)//4 == (e-1)//4 for e in actual_truth):
                        target_class = "true_pair_wrong_coefficient"
                    elif phase=="retired" and (birth-1)//4 == (u-1)//4:
                        target_class = "retired_original_pair"
                    else:
                        target_class = "other_pair"
                    # For a hypothetical frozen-menu comparison give T priority when both its tests pass.
                    choice = "T" if net20 and incr10 else "K" if deletion20 else "S"
                    events.append(dict(seed=seed,delay=delay,phase=phase,issue=t,due=t+delay,terminal=terminal,
                        valid=len(label),truth=format_state(actual_truth),U=u,V=v,S=format_state(s),K=format_state(k),
                        T=format_state(new),removed=drop,added=birth,new_signed_true=birth in actual_truth,
                        new_term_class=target_class,removed_signed_true=drop in actual_truth,removed_original_U=(drop==u),
                        changed_same_pair=(drop-1)//4==(birth-1)//4,loss_S=ls,loss_K=lk,loss_T=lt,
                        gain_SK=g_sk,gain_KT=g_kt,gain_ST=g_st,old_net10=old_qualified,
                        installed=old_qualified and not terminal,increment10=incr10,incumbent_to_K20=deletion20,
                        incumbent_to_T20=net20,net10_and_increment10=old_qualified and incr10,
                        net20_and_increment10=net20 and incr10,frozen_choice=choice))
    assert not published and max(errors.values()) < 1e-11
    assert all({e["seed"] for e in events if e["delay"]==d} == set(range(91400,91424)) for d in (1,2))
    return events, errors, {path.name:checksum, csv_path.name:sha(csv_path)}


def counts(rows):
    def n(test):
        return sum(test(r) for r in rows)
    return dict(reviews=len(rows),seeds=len({r["seed"] for r in rows}),terminal=n(lambda r:r["terminal"]),
        old_net10=n(lambda r:r["old_net10"]),original_installs=n(lambda r:r["installed"]),
        old_terminal_qualified=n(lambda r:r["terminal"] and r["old_net10"]),
        positive_deletion_negative_add=n(lambda r:r["gain_SK"]>0 and r["gain_KT"]<0),
        old_with_negative_add=n(lambda r:r["old_net10"] and r["gain_KT"]<0),
        old_with_zero_add=n(lambda r:r["old_net10"] and r["gain_KT"]==0),
        increment10=n(lambda r:r["increment10"]),net10_and_increment10=n(lambda r:r["net10_and_increment10"]),
        incumbent_to_T20=n(lambda r:r["incumbent_to_T20"]),incumbent_to_K20=n(lambda r:r["incumbent_to_K20"]),
        net20_and_increment10=n(lambda r:r["net20_and_increment10"]),
        old_gone_at_net20=n(lambda r:r["old_net10"] and not r["incumbent_to_T20"]),
        old_gone_at_increment10=n(lambda r:r["old_net10"] and not r["increment10"]),
        frozen_choice=dict(sorted(Counter(r["frozen_choice"] for r in rows).items())),
        frozen_choice_original_qualifiers=dict(sorted(Counter(r["frozen_choice"] for r in rows if r["old_net10"]).items())),
        negative_add_seeds=len({r["seed"] for r in rows if r["old_net10"] and r["gain_KT"]<0}),
        mean_gains_nats={k:math.fsum(r[k] for r in rows)/len(rows) if rows else None for k in ("gain_SK","gain_KT","gain_ST")})


def main():
    rows, errors, hashes = read_events()
    result = dict(scope="Frozen confirmation-block replacement reviews, mutable-two, add-retire-old law",
                  thresholds_nats={"increment10":L10,"incumbent20":L20},source_sha256=hashes,clocks={},maximum_errors=errors)
    for delay in (2,1):
        events = [r for r in rows if r["delay"]==delay]
        phases = {p:[r for r in events if r["phase"]==p] for p in ("stable","coexist","retired")}
        retired = phases["retired"]
        result["clocks"][str(delay)] = dict(all=counts(events),phases={p:counts(v) for p,v in phases.items()},
            phase_by_new_signed_truth={p:{str(label):counts([r for r in v if r["new_signed_true"]==label])
                                          for label in (False,True)} for p,v in phases.items()},
            retired_by_new_signed_truth={str(label):counts([r for r in retired if r["new_signed_true"]==label]) for label in (False,True)},
            retired_by_new_term_class={k:counts([r for r in retired if r["new_term_class"]==k]) for k in sorted({r["new_term_class"] for r in retired})},
            retired_removed_original={str(label):counts([r for r in retired if r["removed_original_U"]==label]) for label in (False,True)},
            retired_original_qualified_removing_U=counts([r for r in retired if r["removed_original_U"] and r["old_net10"]]),
            retired_original_qualified_K_equals_true_V=sum(r["old_net10"] and r["K"]==str(r["V"]) for r in retired),
            terminal_only=counts([r for r in events if r["terminal"]]),
            seeds={str(seed):counts([r for r in events if r["seed"]==seed]) for seed in range(91400,91424)})
    with (HERE/"replacement_parts.csv.gz").open("wb") as output:
        with gzip.GzipFile(filename="",mode="wb",fileobj=output,mtime=0) as compressed:
            with io.TextIOWrapper(compressed,encoding="utf-8",newline="") as text:
                writer=csv.DictWriter(text,fieldnames=list(rows[0]),lineterminator="\n")
                writer.writeheader()
                writer.writerows(rows)
    (HERE/"replacement_parts.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    for d, data in result["clocks"].items():
        for group, v in (("all",data["all"]),("retired",data["phases"]["retired"]),
                         *data["retired_by_new_signed_truth"].items()):
            print(d,group,json.dumps(v))


if __name__ == "__main__":
    main()
