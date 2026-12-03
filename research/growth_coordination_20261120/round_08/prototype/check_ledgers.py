"""Audit complete results from recorded inputs and predictions, without importing the learned model."""

from contextlib import ExitStack
import hashlib
from itertools import combinations
import json
import math
from pathlib import Path
import random
from statistics import mean

import numpy as np


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
J, WARM, T, BLOCK, ONSET = 12, 384, 12288, 64, 2049
SEEDS = range(90800, 90824)
CONDITIONS = ("parity","linear","stationary")
PAIRS = list(combinations(range(J),2))
OFFSETS = np.array([-2.,-1.,0.,1.,2.])


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def raw_draws(seed):
    rng = random.Random(seed)
    ids = list(range(J))
    random.Random(seed + 1_000_000).shuffle(ids)
    bits = np.empty((T+WARM,J), dtype=np.uint8)
    b = np.empty(T+WARM)
    uniform = np.empty(T+WARM)
    for k in range(len(bits)):
        bits[k] = [rng.getrandbits(1) for _ in range(J)]
        b[k] = .4 if rng.getrandbits(1) else -.4
        uniform[k] = rng.random()
    q = np.array([1 / (1+math.exp(-u)) for u in b])
    masks = bits.astype(np.uint32) @ (1 << np.arange(J))
    return ids[:3], bits, masks, b, q, uniform


def labels_for(cond, ids, bits, base_logits, uniform):
    z = 2 * bits.astype(int) - 1
    a, i, j = ids
    eta = base_logits + .65*z[:,a]
    post = slice(WARM+ONSET-1,None)
    if cond == "parity":
        eta[post] += 1.8*z[post,i]*z[post,j]
    elif cond == "linear":
        eta[post] += 1.8*z[post,i]
    else:
        assert cond == "stationary"
    return (uniform < 1/(1+np.exp(-eta))).astype(np.uint8)


def trace_hashes(q, bits, y):
    # Raw contract = concatenation of each 8-byte big-endian base, J bit bytes and label.
    record = np.empty((len(y),8+J+1), np.uint8)
    record[:,:8] = q.astype(">f8").view(np.uint8).reshape(-1,8)
    record[:,8:-1] = bits
    record[:,-1] = y
    return hashlib.sha256(record.tobytes()).hexdigest(), hashlib.sha256(record[:WARM].tobytes()).hexdigest()


def reconstructed_growth(bits, y, p):
    """Recalculate each block directly from total likelihoods in probability space."""
    ids, events, reviews = [],[],[]
    checks = dict(served_pair_products=0,served_pair_coefficient_updates=0,shadow_pair_products=0,
                  shadow_component_forecasts=0,shadow_evidence_updates=0,reviews=0,admissions=0)
    candidate_at = np.full(T,-1,dtype=int)
    shadow = np.full(T, np.nan)
    for b in range(0,len(y),BLOCK):
        stop = min(b+BLOCK,len(y))
        n = stop-b
        checks["served_pair_products"] += n*len(ids)
        checks["served_pair_coefficient_updates"] += n*len(ids)
        pair = PAIRS[(b//BLOCK)%len(PAIRS)]
        if len(ids)==4 or pair in ids:
            continue
        checks["shadow_pair_products"] += n
        checks["shadow_component_forecasts"] += 5*n
        checks["shadow_evidence_updates"] += 5*n
        candidate_at[b:stop] = PAIRS.index(pair)
        i,j = pair
        vals = np.where(bits[b:stop,i]==bits[b:stop,j],1.,-1.)
        # Expit(logit(p) + d*val) implemented via odds and transposed relative likelihoods.
        base = p[b:stop,None]
        alternative = 1 / (1 + (1-base)/base * np.exp(-vals[:,None]*OFFSETS))
        ys = y[b:stop,None]
        relative = np.where(ys,alternative/base,(1-alternative)/(1-base))
        log_rows = np.log(relative)
        prefix = np.vstack((np.zeros((1,5)), np.cumsum(log_rows[:-1], axis=0)))
        weight = np.exp(prefix - prefix.max(axis=1,keepdims=True))
        shadow[b:stop] = np.sum(alternative*weight,axis=1) / weight.sum(axis=1)
        if n != BLOCK:
            continue
        log_evidence = np.logaddexp.reduce(log_rows.sum(axis=0)) - math.log(len(OFFSETS))
        reviews.append((stop,pair,float(log_evidence)))
        if log_evidence >= math.log(10):
            ids.append(pair)
            events.append((stop,pair))
    checks["reviews"] = len(reviews)
    checks["admissions"] = len(events)
    return events,reviews,checks,candidate_at,shadow


def warm_ranking(q, bits, y):
    from_v = 2*bits.astype(float)-1
    features = np.column_stack([np.ones(len(y)),from_v])
    main = np.zeros(J+1)
    acc = 1.
    all_scores = np.zeros((len(PAIRS),5))
    ij = np.array(PAIRS).T
    for value, row, label in zip(q,features,y,strict=True):
        eta = math.log(value/(1-value)) + np.dot(main,row)
        p = 1/(1+math.exp(-eta))
        v = row[1:][ij[0]]*row[1:][ij[1]]
        logits = eta+v[:,None]*OFFSETS
        # One Bernoulli log probability under each of 5 fixed offsets.
        signed = 2*int(label)-1
        all_scores += -np.logaddexp(0.,-signed*logits) + math.log1p(math.exp(-signed*eta))
        grad = label - p
        acc += grad*grad
        main += .2*grad/math.sqrt(acc)*row
    scores = np.round(np.logaddexp.reduce(all_scores,axis=1)-math.log(5),12)
    return sorted(PAIRS[i] for i in np.argsort(-scores,kind="stable")[:4])


def replay_forecasts(q, bits, y, rosters, events):
    """Refit all policies with independent dense design vectors on one seed."""
    columns = np.array(PAIRS).T
    signed = 2*bits.astype(np.int8)-1
    product = signed[:,columns[0]]*signed[:,columns[1]]
    x = np.column_stack((np.ones(len(y)),signed,product))
    modes = ("growing","fixed4","full","linear")
    mask = np.zeros((len(modes),x.shape[1]))
    mask[:,:1+J] = 1
    for k,mode in enumerate(modes):
        for r in rosters[mode]:
            mask[k,1+J+PAIRS.index(r)] = 1
    params = np.zeros_like(mask)
    acc = np.ones((len(modes),1))
    probabilities = np.empty((len(modes),T))
    e = {WARM+time-1:pair for time,pair in events}
    for t,(obs,row,label) in enumerate(zip(q,x,y,strict=True)):
        logits = math.log(obs/(1-obs)) + params @ row
        p = 1/(1+np.exp(-logits))
        if t>=WARM:
            probabilities[:,t-WARM] = p
        grad = (label-p)[:,None]
        acc += grad*grad
        params += .2*grad/np.sqrt(acc)*row[None,:]*mask
        if t in e:
            mask[0,1+J+PAIRS.index(e[t])] = 1
    return probabilities


def main():
    path = HERE/"results.json"
    result = json.loads(path.read_text())
    frozen = json.loads((HERE/"freeze.json").read_text())
    assert result["freeze_sha256"] == digest(HERE/"freeze.json")
    assert all(digest(ROOT/k)==sig for k,sig in frozen["sha256"].items())
    assert all(digest(HERE/k)==sig for k,sig in result["ledgers"].items())
    assert result["policies"] == ["growing","fixed4","full","linear","base"]
    highest_loss = highest_lr = highest_p = highest_shadow = 0.
    total_reviews=total_admissions=total_probe_visits=0
    deltas = {c:[] for c in CONDITIONS}
    with ExitStack() as stack:
        files={c:stack.enter_context(np.load(HERE/f"{c}_ledger.npz",allow_pickle=False)) for c in CONDITIONS}
        for u,seed in enumerate(SEEDS):
            hidden,bits,masks,base_logits,q,uniform = raw_draws(seed)
            independent_fixed = None
            for c,data in files.items():
                r = result["conditions"][c]["seeds"][u]
                assert r["seed"] == seed and hidden == [r["anchor"],r["A"],r["B"]]
                stem = f"seed_{seed}_"
                y = labels_for(c,hidden,bits,base_logits,uniform)
                assert np.array_equal(q,data[stem+"bases"]) and np.array_equal(masks,data[stem+"feature_masks"])
                assert np.array_equal(y,data[stem+"labels"])
                assert trace_hashes(q,bits,y) == (r["input_sha256"],r["warm_sha256"])
                if independent_fixed is None:
                    independent_fixed = warm_ranking(q[:WARM],bits[:WARM],y[:WARM])
                assert independent_fixed == list(map(tuple,r["policies"]["fixed4"]["initial_pairs"]))
                p = data[stem+"probabilities"]
                assert p.shape == (5,T) and np.array_equal(p[4],q[WARM:])
                assert np.all(np.isfinite(p) & (p>0) & (p<1))
                for k,m in enumerate(result["policies"]):
                    mrow = r["policies"][m]
                    assert hashlib.sha256(p[k].astype(">f8").tobytes()).hexdigest()==mrow["forecast_sha256"]
                    loss = -np.log(np.where(y[WARM:],p[k],1-p[k]))
                    for key,l in zip(("loss_nats","pre_onset_loss_nats","post_onset_loss_nats"),
                                     (loss,loss[:ONSET-1],loss[ONSET-1:]),strict=True):
                        highest_loss = max(highest_loss,abs(math.fsum(l)-mrow[key]))
                events,reviews,work,ids,shadow = reconstructed_growth(bits[WARM:],y[WARM:],p[0])
                total_admissions += len(events)
                total_reviews += len(reviews)
                total_probe_visits += int(np.sum(ids>=0))
                assert np.array_equal(ids,data[stem+"probe_ids"])
                saved_shadow = data[stem+"shadow_probabilities"]
                assert np.all(np.isnan(saved_shadow)==np.isnan(shadow))
                if np.any(ids>=0):
                    highest_shadow = max(highest_shadow, np.max(np.abs(shadow[ids>=0]-saved_shadow[ids>=0])))
                assert events == [(f["step"],tuple(f["pair"])) for f in r["admissions"]]
                for (step,pair,lr),f in zip(reviews,r["reviews"],strict=True):
                    assert (step,pair)==(f["step"],tuple(f["pair"]))
                    highest_lr = max(highest_lr,abs(lr-f["log_lr"]))
                w = r["policies"]["growing"]["final_work"]
                assert all(w[k]==v for k,v in work.items())
                assert list(map(tuple,w["selected"]["0"]))==[p for _,p in events]
                actual = next((t for t,pair in events if pair==tuple(sorted(hidden[1:]))),None)
                d = r["discovery"]
                assert d["admitted_visit"]==actual
                assert d["first_service_visit"]==(actual+1 if actual is not None and actual<T else None)
                assert d["first_possible_nonzero_contribution"]==(actual+2 if actual is not None and actual<=T-2 else None)
                assert d["unused_capacity"]==4-len(events)
                assert d["false_admissions"]==len(events)-int(c=="parity" and actual is not None and actual>=ONSET)
                if u==0:
                    r0={m:list(map(tuple,v["initial_pairs"])) for m,v in r["policies"].items() if m!="base"}
                    independently_fit = replay_forecasts(q,bits,y,r0,events)
                    highest_p = max(highest_p,float(np.max(np.abs(independently_fit-p[:4]))))
                deltas[c].append(r["policies"]["growing"]["loss_nats"]-r["policies"]["fixed4"]["loss_nats"])
    assert highest_loss<1e-8 and highest_lr<1e-8 and highest_p<1e-11 and highest_shadow<1e-12
    primary = {c:mean(values) for c,values in deltas.items()}
    for c,value in primary.items():
        assert abs(value-result["conditions"][c]["summary"]["contrasts"]["growing_minus_fixed4"]["mean_nats"])<1e-9
    receipt=dict(status="PASS",results_sha256=digest(path),freeze_sha256=result["freeze_sha256"],
                 verifier_sha256=digest(Path(__file__)),ledger_sha256=result["ledgers"],seeds=24,conditions=3,
                 full_inputs_regenerated=72,selected_warm_rosters_independently_ranked=24,
                 policy_loss_and_forecast_hash_rechecks=360,served_probabilities_rechecked=72*5*T,
                 full_trajectories_independently_refit=12,independent_refit_seed=SEEDS[0],
                 maximum_absolute_refit_probability_error=highest_p,maximum_absolute_recorded_loss_error=highest_loss,
                 checked_shadow_forecasts=total_probe_visits,checked_cold_reviews=total_reviews,checked_admissions=total_admissions,
                 maximum_absolute_shadow_probability_error=float(highest_shadow),maximum_absolute_log_lr_error=float(highest_lr),
                 primary_mean_differences_nats=primary)
    (HERE/"ledger_verification.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(f"Verified {total_reviews} review likelihoods, {total_admissions} admissions and {72*5} forecast vectors.")


if __name__=="__main__":
    main()
