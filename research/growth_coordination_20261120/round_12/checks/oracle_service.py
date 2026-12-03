"""Decompose issued one-slot service regret without training or simulating policies."""

from collections import Counter
import hashlib
from itertools import combinations, product
import json
import math
from pathlib import Path
import random

import numpy as np


HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "prototype/results"
LAWS = ("replace_cd", "reverse_ab", "remove_ab", "add_cd", "stationary")
SLOTS = ("base", "warm_fixed", "immediate", "permanent", "replaceable")
DELAYS = (2, 1)
SEEDS = tuple(range(91200, 91224))
PAIRS = tuple(combinations(range(12), 2))
OFFSETS = (-1., -.5, .5, 1.)
ENTRIES = (None,) + tuple((i, j, d) for (i, j), d in product(PAIRS, OFFSETS))
CLASSES = ("empty",) + tuple(f"{pair}{d:+g}" for pair, d in product(("AB","CD","other"), OFFSETS))
FIELDS = ("capacity", "occupant", "input_fluctuation", "label_innovation", "realized")
WARM, PRE, TOTAL, N = 24, 32, 192, 64
LOCK = "03d712a50b73fb78db301fc70a3b3607bbbb92eba91bfe3a12acfd99ad0f5dbc"


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def sigmoid(s):
    return 1/(1+np.exp(-s))


def correction(law, u, v):
    return {"replace_cd": -v, "reverse_ab": -u, "remove_ab": 0*u,
            "add_cd": u-v, "stationary": u}[law]


def classes_for(ab, cd):
    names = ["empty"]
    for i,j,d in ENTRIES[1:]:
        pair = "AB" if (i,j) == ab else "CD" if (i,j) == cd else "other"
        names.append(f"{pair}{d:+g}")
    return np.array([CLASSES.index(k) for k in names])


def population():
    # Fresh input law collapsed to baseline, anchor, AB, CD and another fair product.
    b,k,u,v,w = np.array(list(product((-1,1), repeat=5))).T
    h = .4*b+.65*k
    candidates = np.array([h] + [h+d*z for z,d in product((u,v,w), OFFSETS)])
    # Independently compute each of the 265 risks on the full 12-sign cube.
    signs = np.array(list(product((-1,1), repeat=13)), dtype=np.int8)
    base = .4*signs[:,0]+.65*signs[:,1]
    z = signs[:,1:]
    ab, cd = (1,2), (3,4)
    ids = classes_for(ab,cd)
    full_candidates = np.column_stack([base] + [base+d*z[:,i]*z[:,j] for i,j,d in ENTRIES[1:]])
    full_log_partition = np.logaddexp(0.,full_candidates)
    out = {}
    for law in LAWS:
        truth = h+correction(law,u,v)
        p = sigmoid(truth)
        oracle = np.mean(np.logaddexp(0.,truth)-p*truth)
        excess = np.mean(np.logaddexp(0.,candidates)-p*candidates,axis=1)-oracle
        full_truth = base+correction(law,z[:,1]*z[:,2],z[:,3]*z[:,4])
        full_p = sigmoid(full_truth)
        full_risks = (full_log_partition-full_p[:,None]*full_candidates).T.copy()
        ref = full_risks.mean(axis=1)
        np.testing.assert_allclose(ref, oracle+excess[ids], rtol=0., atol=1e-13)
        excess[np.abs(excess)<1e-14] = 0.
        optimum = float(excess.min())
        optimal = np.flatnonzero(np.abs(excess-optimum)<1e-12)
        out[law] = dict(bayes_risk=float(oracle), minimum_excess=optimum,
                        optimal_classes=[CLASSES[i] for i in optimal], excess=dict(zip(CLASSES,excess,strict=True)))
    assert abs(out["add_cd"]["minimum_excess"] - .087945101801) < 1e-11
    assert abs(N*out["replace_cd"]["excess"]["AB+1"] - 13.27886052) < 1e-8
    return out


def seed_data(law, seed, row, data):
    prefix = f"seed_{seed}_"
    q, masks, y, valid = (data[prefix+k] for k in ("bases","feature_masks","labels","valid"))
    assert q.shape == masks.shape == y.shape == valid.shape == (WARM+TOTAL,N) and valid.all()
    bits = ((masks[:,:,None]>>np.arange(12))&1).astype("u1")
    raw = np.empty(y.shape,dtype=[("q",">f8"),("bits","u1",(12,)),("y","u1")])
    raw["q"],raw["bits"],raw["y"] = q,bits,y
    assert hashlib.sha256(raw.tobytes()).hexdigest() == row["input_sha256"]
    coords = list(range(12))
    random.Random(seed+1_000_000).shuffle(coords)
    assert coords[:5] == [row["coordinates"][k] for k in ("anchor","A","B","C","D")]
    anchor, a,b,c,d = coords[:5]
    ab, cd = tuple(sorted((a,b))), tuple(sorted((c,d)))
    z = 2*bits[WARM:].astype("i1")-1
    # Decode the true generating baseline directly, before binary64 sigmoid rounding.
    h = np.full_like(q[WARM:], np.nan)
    for k in (-1,1):
        for t in (-1,1):
            v = .4*t+.65*k
            h[(z[:,:,anchor] == k)&(q[WARM:] == 1/(1+math.exp(-v)))] = v
    assert np.max(np.abs(sigmoid(h)-q[WARM:])) < 2e-16
    u, v = z[:,:,a]*z[:,:,b], z[:,:,c]*z[:,:,d]
    s = h+u
    s[PRE:] = h[PRE:]+correction(law,u[PRE:],v[PRE:])
    return q[WARM:], z, y[WARM:], s, classes_for(ab,cd)


def audit_arm(law, ars, idx_classes, occupied, p, q, z, y, s, official):
    assert np.all((0 <= occupied) & (occupied < len(ENTRIES)))
    # Recover each issued probability from only its incumbent and original base.
    idx = np.maximum(0,occupied-1)
    pair = np.asarray(PAIRS)[idx//4]
    delta = np.where(occupied==0,0., np.asarray(OFFSETS)[idx%4])
    blocks = np.arange(TOTAL)[:,None]
    cases = np.arange(N)[None,:]
    eta = np.log(q)-np.log1p(-q) + delta[:,None]*z[blocks,cases,pair[:,0,None]]*z[blocks,cases,pair[:,1,None]]
    np.testing.assert_allclose(sigmoid(eta),p,atol=4e-16,rtol=0)
    pstar = sigmoid(s)
    labels = y.astype(float)
    one, zero = np.log(p), np.log1p(-p)
    t1, t0 = -np.logaddexp(0.,-s), -np.logaddexp(0.,s)
    observed_loss = -np.where(y,one,zero)
    assert abs(observed_loss.sum()-official["loss"]["all"]) < 1e-8
    observed = observed_loss + np.where(y,t1,t0)
    conditional = pstar*(t1-one) + (1-pstar)*(t0-zero)
    label = (labels-pstar)*(s-(one-zero))
    np.testing.assert_allclose(observed,conditional+label,atol=2e-15,rtol=0.)
    occupied_classes = idx_classes[occupied]
    pcost = np.empty(TOTAL)
    floor = np.empty(TOTAL)
    for regime,span in (("stationary",slice(None,PRE)),(law,slice(PRE,None))):
        oracle = ars[regime]
        table = np.array([oracle["excess"][k] for k in CLASSES])
        pcost[span] = N*table[occupied_classes[span]]
        floor[span] = N*oracle["minimum_excess"]
    metrics = np.column_stack((floor,pcost-floor,conditional.sum(axis=1)-pcost,label.sum(axis=1),observed.sum(axis=1)))
    np.testing.assert_allclose(metrics[:,:4].sum(axis=1),metrics[:,-1],rtol=0.,atol=1e-13)
    optimal = metrics[PRE:,1] < 1e-12
    pos = np.flatnonzero(optimal)
    before = int(pos[0]) if len(pos) else TOTAL-PRE
    result = dict(
        pre=dict(zip(FIELDS,metrics[:PRE].sum(axis=0),strict=True)),
        post=dict(zip(FIELDS,metrics[PRE:].sum(axis=0),strict=True)),
        optimal_post_blocks=int(optimal.sum()), delay_to_first_optimal=(before if len(pos) else None),
        before_first_optimal_extra=float(metrics[PRE:PRE+before,1].sum()),
        after_first_optimal_extra=float(metrics[PRE+before:,1].sum()))
    if np.any(occupied):
        first = int(np.flatnonzero(occupied)[0])
        result["first_nonempty"] = dict(scored_block=first+1, id=int(occupied[first]),
            entry_class=CLASSES[occupied_classes[first]],
            post_blocks_with_this_entry=int((occupied[PRE:]==occupied[first]).sum()))
    else:
        result["first_nonempty"] = None
    return metrics, result


def summarize(seeds):
    out = {}
    for delay in map(str,DELAYS):
        rows = [x["clocks"][delay] for x in seeds]
        arms = {}
        for arm in SLOTS:
            rr = [r["arms"][arm] for r in rows]
            arms[arm] = {
                "mean_post": {k: math.fsum(r["post"][k] for r in rr)/len(rr) for k in FIELDS},
                "post_blocks_at_optimum": sum(r["optimal_post_blocks"] for r in rr),
                "never_attained_optimum": sum(r["delay_to_first_optimal"] is None for r in rr),
                "mean_extra_before_first_optimal": math.fsum(r["before_first_optimal_extra"] for r in rr)/len(rr),
                "mean_extra_after_first_optimal": math.fsum(r["after_first_optimal_extra"] for r in rr)/len(rr),
            }
        first = Counter()
        for r in rows:
            ep = r["arms"]["permanent"]["first_nonempty"]
            first[ep["entry_class"] if ep else "never installed"] += 1
        paired = {k: math.fsum(r["paired_post"][k] for r in rows)/len(rows) for k in FIELDS}
        out[delay] = dict(arms=arms, mean_paired_post=paired, first_permanent=dict(first),
            label_noise_scale_for_paired_mean=math.sqrt(math.fsum(r["paired_post_label_variance"] for r in rows))/len(rows))
    return out


def main():
    assert sha(HERE/"oracle_service_protocol.md")==LOCK
    risks = population()
    (HERE/"oracle_service_population.json").write_text(json.dumps(risks,indent=2,allow_nan=False)+"\n")
    release = RESULTS/"controlled.json"
    paths = {law:RESULTS/f"{law}.npz" for law in LAWS}
    missing = [p.name for p in (release,*paths.values()) if not p.is_file()]
    if missing:
        raise SystemExit("Population enumeration verified. Waiting for final published files: "+", ".join(missing))
    reg = json.loads(release.read_bytes())
    assert reg["seeds"]==list(SEEDS) and reg["delays"]==list(DELAYS)
    assert reg["entries"]==[list(x) if x else None for x in ENTRIES]
    assert sha(RESULTS.parent/"freeze.json")==reg["freeze_sha256"]
    policies = reg["policies"]
    for p in paths.values():
        assert sha(p)==reg["ledgers"][p.name]
    report = {"protocol_sha256":LOCK, "release_sha256":sha(release), "ledger_sha256":reg["ledgers"],
        "seeds":list(SEEDS),"delays":list(DELAYS),"slot_policies":list(SLOTS),"fields":list(FIELDS),"laws":{}}
    archive = dict(laws=LAWS,seeds=SEEDS,delays=DELAYS,slots=SLOTS,fields=FIELDS,
                   scored_block_one_based=np.arange(1,TOTAL+1))
    seed_receipts = {}
    for law, path in paths.items():
        rows = reg["conditions"][law]["seeds"]
        assert [r["seed"] for r in rows]==list(SEEDS)
        seed_stats = []
        # axes are seed, delay, slot policy, scored block, and additive field
        totals = np.empty((len(SEEDS),len(DELAYS),len(SLOTS),TOTAL,len(FIELDS)))
        innovation_variance = np.empty((len(SEEDS),len(DELAYS),TOTAL))
        occupants = np.empty(totals.shape[:-1], dtype=np.int16)
        with np.load(path,allow_pickle=False) as data:
            for si,(seed,row) in enumerate(zip(SEEDS,rows,strict=True)):
                q,z,y,s,idx_classes = seed_data(law,seed,row,data)
                raw_p = data[f"seed_{seed}_probabilities"]
                raw_ids = data[f"seed_{seed}_incumbent_ids"]
                assert raw_p.shape==(2,len(policies),WARM+TOTAL,N) and raw_ids.shape==raw_p.shape[:-1]
                ref = (row["through_pre_sha256"],row["features_base_sha256"],
                       hashlib.sha256(raw_p[:,:,:WARM+PRE].astype(">f8").tobytes()).hexdigest())
                assert seed_receipts.setdefault(seed,ref)==ref
                clocks = {}
                for ci,delay in enumerate(DELAYS):
                    arm_stats = {}
                    details = row["clocks"][str(delay)]
                    for ai,arm in enumerate(SLOTS):
                        pi=policies.index(arm)
                        ids = raw_ids[ci,pi,WARM:]
                        p = raw_p[ci,pi]
                        outcome = details["policies"][arm]
                        assert hashlib.sha256(p.astype(">f8").tobytes()).hexdigest()==outcome["forecast_sha256"]
                        metrics, synopsis = audit_arm(law,risks,idx_classes,ids,p[WARM:],q,z,y,s,outcome)
                        totals[si,ci,ai], occupants[si,ci,ai], arm_stats[arm] = metrics,ids,synopsis
                        if arm=="permanent" and synopsis["first_nonempty"]:
                            first=synopsis["first_nonempty"]
                            assert np.all(ids[first["scored_block"]-1:]==first["id"])
                    ri,pi=(SLOTS.index(a) for a in ("replaceable","permanent"))
                    delta = totals[si,ci,ri]-totals[si,ci,pi]
                    published = details["contrasts"]["replaceable_minus_permanent"]["loss"]
                    for part,span in (("all",slice(None)),("pre",slice(None,PRE)),("post",slice(PRE,None))):
                        assert abs(delta[span,-1].sum()-published[part])<1e-8
                    r,p=(raw_p[ci,policies.index(a),WARM:] for a in ("replaceable","permanent"))
                    slope=(np.log(p)-np.log1p(-p))-(np.log(r)-np.log1p(-r))
                    pstar=sigmoid(s)
                    innovation_variance[si,ci]=(pstar*(1-pstar)*slope**2).sum(axis=1)
                    clocks[str(delay)]=dict(arms=arm_stats,paired_post=dict(zip(FIELDS,delta[PRE:].sum(axis=0),strict=True)),
                        paired_post_label_variance=float(innovation_variance[si,ci,PRE:].sum()))
                seed_stats.append(dict(seed=seed,clocks=clocks))
        archive[law+"_sums"],archive[law+"_occupants"],archive[law+"_paired_label_variance"]=totals,occupants,innovation_variance
        report["laws"][law]=dict(seeds=seed_stats,summary=summarize(seed_stats))
    np.savez_compressed(HERE/"oracle_service_blocks.npz",**archive)
    report["block_archive_sha256"] = sha(HERE/"oracle_service_blocks.npz")
    (HERE/"oracle_service_results.json").write_text(json.dumps(report,separators=(",",":"),allow_nan=False)+"\n")


if __name__=="__main__":
    main()
