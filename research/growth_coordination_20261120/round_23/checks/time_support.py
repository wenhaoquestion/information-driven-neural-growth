"""Time support of the switch decomposition from frozen R22 native endpoints and decisions."""
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import io
import json
import math
from pathlib import Path
from statistics import fmean

import numpy as np


HERE = Path(__file__).resolve().parent
R22 = HERE.parents[1] / "round_22"
DATA = R22 / "prototype/results"
STEM = "common_subgroup_permanent"
PREFIXES = ("guarded", "unguarded")
PHASES = {"full": (24,216), "stable": (24,56), "phase_one": (56,120), "phase_two": (120,216)}
SCORES = ("busy_gain","quiet_gain","gain","expected_gain")
ROLES = {"T":"nominee","I":"incumbent","P":"parent"}
FIELDS = ("a_probabilities","assessment_mask","label_states","true_a","release_before_issue","native_valid")
TOPS = ("covered","uncovered")


def checksum(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def decisions(events, releases, original_p, delay, prefix):
    """Index the first actual service issue of each different action on this native prefix."""
    matches = {r["origin"]: r for r in events["next_comparisons"]}
    out, census, used = {}, Counter(), set()
    for r in events["reviews"]:
        if r["edit"] != "split":
            assert r["dispositions"] is None
            continue
        census["split_reviews"] += 1
        o, d = r["origin"], r["block_id"]
        comp = matches[o]
        assert r["terminal"] == comp["terminal"] and d == comp["decisive_origin"]
        assert o not in used
        used.add(o)
        t = r["release_before_issue"]
        assert comp["comparison_issue"] == t
        assert int(releases[d]) == (-1 if t is None else t)
        reason = r["reason"]
        if t is None:
            assert r["terminal"] and d + delay >= 216 and comp["service_comparisons_index"] is None
            census["terminal_split_reviews"] += 1
            if reason != "terminal_censored" and r["dispositions"]["guarded"] != r["dispositions"]["unguarded"]:
                census["terminal_resolved_disagreements"] += 1
            continue
        assert not r["terminal"] and t == d + delay and 24 <= t < 216 and o < t
        assert reason in ("upper","lower","horizon")
        gti, gtp, gpi = [r[n] for n in ("gain_ti","gain_tp","gain_pi")]
        assert abs(gti-gtp-gpi) < 1e-9
        fallback = "P" if gpi >= math.log(20) else "I"
        guard = "T" if gti >= math.log(20) and gtp >= math.log(10) else fallback
        unguard = "T" if gti >= math.log(20) else fallback
        assert (guard, unguard) == tuple(r["dispositions"][m] for m in PREFIXES)
        served = r["dispositions"][prefix]
        assert served == r["decision_role"] == comp["decision_role"]
        assert r["effective_issue_id"] == (None if served == "I" else t)
        svc = events["service_comparisons"][comp["service_comparisons_index"]]
        assert svc["origin"] == o and svc["block_id"] == t and svc["decision_role"] == served
        assert svc["source"] == {"I":"retained","P":"fallback","T":"confirmed"}[served]
        assert np.array_equal(original_p[t], svc[ROLES[served]+"_a_probabilities"])
        census["nonterminal_split_reviews"] += 1
        if guard == unguard:
            continue
        assert unguard == "T" and guard in ("I","P")
        assert r[ROLES[guard]+"_tree"] != r[ROLES[unguard]+"_tree"]
        assert t not in out
        out[t] = "T→"+guard
        census["disagreements"] += 1
        census["to_"+guard] += 1
        census["horizon_"+str(min(3,216-t))] += 1
    assert used == set(matches)
    return out, census


def issue_scores(p_g,p_u,mask,y,theta):
    hi = np.log(p_g) - np.log(p_u)
    lo = np.log1p(-p_g) - np.log1p(-p_u)
    busy = np.where(mask & y,hi,0.).sum(axis=1)
    quiet = np.where(mask & ~y,lo,0.).sum(axis=1)
    expected = np.where(mask,theta*hi+(1-theta)*lo,0.).sum(axis=1)
    return dict(busy_gain=busy,quiet_gain=quiet,gain=busy+quiet,expected_gain=expected)


def main():
    manifest_file = DATA / "controlled.json"
    manifest = json.loads(manifest_file.read_bytes())
    assert checksum(manifest_file) == json.loads((DATA/"runtime.json").read_bytes())["controlled_sha256"]
    source = manifest["conditions"][STEM]
    forecasts, events = DATA/source["archive"], DATA/source["events"]
    hashes = {p.name:checksum(p) for p in (forecasts,events,manifest_file)}
    assert hashes[forecasts.name]==manifest["ledgers"][forecasts.name] and hashes[events.name]==manifest["event_ledgers"][events.name]
    ref_path = R22/"checks/primary_controlled.json"
    ref = json.loads(ref_path.read_bytes())["comparisons"]
    hashes[ref_path.name] = checksum(ref_path)
    assert list(manifest["seeds"]) == list(range(92200,92224))
    assert all(list(v)==manifest["phase_ranges"][k] for k,v in PHASES.items())
    issue_rows, seed_rows = [], []
    check = Counter()
    counts = defaultdict(Counter)
    for_clock = {1:"prompt", 2:"delayed"}
    model = {m:manifest["policies"].index(m) for m in PREFIXES}
    with np.load(forecasts,allow_pickle=False) as archive, gzip.open(events,"rt") as stream:
        for seed,seed_file,line in zip(manifest["seeds"], source["seeds"],stream,strict=True):
            rec=json.loads(line)
            assert rec["seed"]==seed and rec["law"]=="common_subgroup" and rec["scenario"]=="permanent"
            arrays={k:archive[f"seed_{seed}_{k}"] for k in FIELDS}
            for k,a in arrays.items():
                assert hashlib.sha256(np.ascontiguousarray(a).view("u1")).hexdigest()==seed_file["array_sha256"][k]==rec["array_sha256"][k]
            mask=arrays["assessment_mask"]
            y=(arrays["label_states"] & 1).astype(bool)
            assert arrays["native_valid"].all() and not mask[:24].any()
            prescribed=np.array([[hashlib.sha256(f"R22-A|{seed}|{t}|{h}".encode()).digest()[0]<64 for h in range(64)] for t in range(24,216)])
            assert np.array_equal(mask[24:],prescribed)
            n, h = mask.sum(axis=1), (mask & y).sum(axis=1)
            for ci,delay in enumerate(manifest["delays"]):
                clock=for_clock[delay]
                g,u=(arrays["a_probabilities"][ci,model[m]] for m in PREFIXES)
                scores=issue_scores(g,u,mask,y,arrays["true_a"])
                for prefix in PREFIXES:
                    p = arrays["a_probabilities"][ci,model[prefix]]
                    marked,census=decisions(rec["clocks"][str(delay)]["policies"][prefix],
                                            arrays["release_before_issue"][ci],p,delay,prefix)
                    counts[clock,prefix].update(census)
                    ages=np.full(216,-1,dtype=int)
                    previous=None
                    for t in range(24,216):
                        if t in marked:
                            previous=t
                        if previous is not None:
                            ages[t]=t-previous
                        # Before any such native-prefix discrepancy there can be no difference in either endpoint.
                        if previous is None:
                            assert np.array_equal(g[t],u[t])
                        phase=next(ph for ph,(lo,hi) in list(PHASES.items())[1:] if lo<=t<hi)
                        issue_rows.append(dict(seed=seed,clock=clock,prefix=prefix,issue=t,phase=phase,
                            different_action_U_to_G=marked.get(t,""),most_recent_different_issue=previous,
                            age=None if previous is None else int(ages[t]),covered=int(0<=ages[t]<=2),
                            heldout=int(n[t]),busy=int(h[t]),quiet=int(n[t]-h[t]),**{k:float(z[t]) for k,z in scores.items()}))
                    covered=(ages>=0)&(ages<=2)
                    for phase,(lo,hi) in PHASES.items():
                        selected=np.zeros(216,bool);selected[lo:hi]=True
                        pieces={}
                        for part,which in [("total",selected),("covered",selected&covered),("uncovered",selected&~covered)]:
                            entry=dict(seed=seed,clock=clock,prefix=prefix,phase=phase,part=part,
                                       issues=int(which.sum()),heldout=int(n[which].sum()),busy=int(h[which].sum()),
                                       quiet=int((n[which]-h[which]).sum()),before_first_disagreement=int((which&(ages<0)).sum()),
                                       switches=int(sum(which[t] for t in marked)),**{k:float(z[which].sum()) for k,z in scores.items()})
                            pieces[part]=entry
                            seed_rows.append(entry)
                        for k in ("issues","heldout","busy","quiet","before_first_disagreement","switches",*SCORES):
                            err=abs(pieces["total"][k]-sum(pieces[part][k] for part in TOPS))
                            assert err<1e-10
                            check["partition_max_error"]=max(check["partition_max_error"],err)
                        if phase in ("full","phase_one","phase_two"):
                            original=ref[f"common_subgroup/{clock}/unguarded/{phase}"]["seeds"][seed-92200]
                            assert original["seed"]==seed and pieces["total"]["heldout"]==original["readings"]
                            for k in SCORES:
                                err=abs(pieces["total"][k]-original[k])
                                assert err<1e-10
                                check["prior_score_max_error"]=max(check["prior_score_max_error"],err)
                            check["seed_clock_prefix_phase_comparisons"]+=1
    assert len(issue_rows)==24*2*2*192 and len(seed_rows)==24*2*2*4*3
    with (HERE/"time_support.issues.csv.gz").open("wb") as file,gzip.GzipFile(filename="",mode="wb",fileobj=file,mtime=0) as gz,io.TextIOWrapper(gz,encoding="utf-8",newline="") as fh:
        w=csv.DictWriter(fh,fieldnames=list(issue_rows[0]),lineterminator="\n")
        w.writeheader();w.writerows(issue_rows)
    with (HERE/"time_support.seeds.csv").open("w",newline="") as fh:
        w=csv.DictWriter(fh,fieldnames=list(seed_rows[0]),lineterminator="\n")
        w.writeheader();w.writerows(seed_rows)
    summary={}
    for c in for_clock.values():
        for prefix in PREFIXES:
            vals={}
            for phase in PHASES:
                parts={}
                for part in ("total",*TOPS):
                    rr=[r for r in seed_rows if (r["clock"],r["prefix"],r["phase"],r["part"])==(c,prefix,phase,part)]
                    assert len(rr)==24
                    parts[part]={k:sum(r[k] for r in rr) for k in ("issues","heldout","busy","quiet","switches","before_first_disagreement")}
                    parts[part].update({k+"_mean":fmean(r[k] for r in rr) for k in SCORES})
                    for k in ("gain","expected_gain"):
                        parts[part][k+"_positive_zero_negative"]=[sum((r[k]>1e-10)-(r[k]<-1e-10)==s for r in rr) for s in (1,0,-1)]
                vals[phase]=parts
            summary[c+"/"+prefix]=dict(census=dict(counts[c,prefix]),phases=vals)
    outputs={n:checksum(HERE/n) for n in ("time_support.seeds.csv","time_support.issues.csv.gz")}
    result=dict(law="common_subgroup",seeds=manifest["seeds"],inputs_sha256=hashes,
                coverage="Union of issues t, t+1, t+2 that exist after any native-prefix disposition disagreement first feasible at t. Age is from the most recent such issue.",
                score="Sum of native unguarded loss minus guarded loss over held-out A rows. Expected scores use the archived true A probability on identical rows. Summary gain means average 24 seed totals.",
                phase_bounds_half_open=PHASES,checks=dict(check),aggregates=summary,outputs_sha256=outputs)
    (HERE/"time_support.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    for k,v in summary.items():
        print(k,v["census"],[(i,round(v["phases"]["full"][i]["gain_mean"],4),round(v["phases"]["full"][i]["expected_gain_mean"],4)) for i in ("total",*TOPS)])


if __name__=="__main__":
    main()
