"""Fit finite unpenalized risk projections to a supplied bank forecast. No learner runs."""

import argparse
import gzip
import hashlib
from itertools import combinations, product
import json
from pathlib import Path

import numpy as np


GRID = np.asarray(sorted((-1.5,-1.,-.5,-.25,-.125,0.,.125,.25,.5,1.,1.5), key=lambda v:(abs(v),v)))
HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "prototype/results"
WINDOWS = {"full":(24,216),"stable":(24,56), "first16":(56,72), "remaining":(72,216),
           "late":(120,216),"changed":(56,216)}
SCOPES = ("all","held")
FAMILIES = ("global","stump","pair")
NATIVE_GRID = np.asarray(sorted(GRID))


def sha(path):
    with path.open("rb") as fp:
        return hashlib.file_digest(fp, "sha256").hexdigest()


def projection(bank, truth, y, flags, width):
    """Compute all leaf grid costs by summing the joint feature table over supersets."""
    n = len(bank)
    flags = np.asarray(flags, dtype=int)
    rs = truth-bank
    difference = np.log1p(bank[:,None]*np.expm1(GRID))-truth[:,None]*GRID
    # The last columns hold the centered observed label, true residual, and cell count.
    row = np.column_stack((difference,y-truth,rs,np.ones(n)))
    cells = np.zeros((1<<width,row.shape[1]))
    np.add.at(cells,flags,row)
    for j in range(width):
        split = cells.reshape(-1,2,1<<j,row.shape[1])
        split[:,0] += split[:,1]
    total = cells[0]
    chosen = []
    moments = {}
    for k in range(3):
        best = None
        for feats in combinations(range(width),k):
            if k == 0:
                leaves = total[None,:]
            elif k == 1:
                one = cells[1<<feats[0]]
                leaves = np.array([total-one,one])
            else:
                a,b = (1<<f for f in feats)
                both = cells[a|b]
                leaves = np.array([total-cells[a]-cells[b]+both,cells[b]-both,cells[a]-both,both])
            idx = np.argmin(leaves[:,:len(GRID)],axis=1)
            delta = leaves[np.arange(len(leaves)),idx].sum()
            criterion = (delta,feats)
            if best is None or criterion < best[0]:
                offsets = GRID[idx]
                observed = delta - np.dot(offsets,leaves[:,-3])
                best = (criterion,dict(ids=feats,offsets=offsets.tolist(),
                                       expected_gain=-64*delta/n,observed_gain=-64*observed/n))
            if k == 1:
                # Signed feature moment equals mean[(2*bit−1)(truth−bank)].
                moments[feats] = (leaves[1,-2]-leaves[0,-2])/n
            if feats == (0,1):
                moments[feats] = (leaves[3,-2]+leaves[0,-2]-leaves[1,-2]-leaves[2,-2])/n
        chosen.append(best[1])
    gains = [v["expected_gain"] for v in chosen]
    assert min(np.diff([0,*gains])) >= -1e-10
    z = -np.log1p(-bank)
    o = -np.log(bank)
    truth_loss = 64*np.mean(-(1-truth)*np.log1p(-truth)-truth*np.log(truth))
    parity = (2*(flags&1)-1)*(2*((flags>>1)&1)-1)
    fixed_pair = 64*np.mean(truth*parity-np.log1p(bank*np.expm1(parity)))
    jensen = 64*np.mean(truth*parity)
    for sign in (-1,1):
        selected = parity == sign
        if selected.any():
            jensen -= 64*selected.mean()*np.log1p(bank[selected].mean()*np.expm1(sign))
    assert chosen[2]["expected_gain"] >= fixed_pair-1e-9
    assert fixed_pair >= 64*(moments[0,1]-.125)-1e-10
    assert fixed_pair >= jensen-1e-10
    return dict(rows=n, families=chosen, expected_bank=64*np.mean((1-truth)*z+truth*o),
                observed_bank=64*np.mean((1-y)*z+y*o), bayes=truth_loss, fixed_pair=fixed_pair, jensen=jensen,
                moments=[total[-2]/n,moments[0,],moments[1,],moments[0,1],
                         max((abs(moments[j,]) for j in range(2,width)),default=0)])


def fixture():
    # The generating logit contains only X. W and Z carry no outcome signal.
    bits = np.array(list(product((0,1), repeat=3)))
    x,z,w = (2*bits-1).T
    sig = lambda v:1/(1+np.exp(-v))
    truth = sig(.5*x)
    flags = bits @ (1<<np.arange(3))
    banks = [a*truth+(1-a)*sig(1.5*w) for a in (.25,.75)]
    for label, forecasts in (("early",banks[:1]),("late",banks[1:]),("combined",banks)):
        b = np.concatenate(forecasts)
        t = np.tile(truth,len(forecasts))
        f = np.tile(flags,len(forecasts))
        result = projection(b,t,t,f,3)
        assert result["families"][1]["ids"] == (2,) and result["families"][2]["ids"] == (0,2)
        # Enumerate each row directly to verify fitted topology gains and routing order.
        for model in result["families"]:
            cell = np.zeros(len(t),int)
            for feat in model["ids"]:
                cell = 2*cell+((f>>feat)&1)
            d = np.asarray(model["offsets"])[cell]
            p = b*np.exp(d)/((1-b)+b*np.exp(d))
            loss = -64*np.mean(t*np.log(p)+(1-t)*np.log1p(-p))
            assert abs(result["expected_bank"]-loss-model["expected_gain"]) < 1e-12
        print("main-only generator; bank fixture",label,"loss per 64 bank/global/stump/pair",
              *(f"{result['expected_bank']-v:.8f}" for v in (0,*[m["expected_gain"] for m in result["families"]])))


def bank_coefficients(weights):
    """Constant and high-bit slopes of the as-issued single-stump probability mixture."""
    rates = 1/(1+np.exp(-NATIVE_GRID))
    order = [5,*[k for k in range(11) if k!=5]]
    low, high = np.array([(l,h) for l,h in product(range(11),repeat=2) if l!=h]).T
    blocks = weights[:,11:].reshape(-1,12,110)
    intercept = weights[:,:11] @ rates[order] + np.einsum("tjk,k->t",blocks,rates[low])
    slopes = np.einsum("tjk,k->tj",blocks,rates[high]-rates[low])
    return intercept,slopes


def predicted_by_state(states, state_ids, flags, bank, saved):
    """Reprice every active service or shadow from its literal original offset indices."""
    max_error = 0.
    count = 0
    for si in np.unique(state_ids):
        selects = state_ids == si
        if si == -1:
            assert np.isnan(saved[selects]).all()
            continue
        axes, indices = states[si]
        tt = np.nonzero(selects)[-1]
        cell = np.zeros_like(flags[tt],dtype=np.int32)
        for j in axes:
            cell=2*cell+((flags[tt]>>j)&1)
        d = NATIVE_GRID[np.asarray(indices)[cell]]
        b = bank[tt]
        val = np.where(d==0,b,b/(b+(1-b)*np.exp(-d)))
        actual = saved[selects]
        assert np.array_equal(b[d==0],actual[d==0])
        max_error = max(max_error,float(np.max(abs(val-actual))))
        count += len(actual)
    assert max_error < 2e-15
    return max_error,count


def audit_seed(z, event, modes):
    seed = event["seed"]
    def field(k):
        return z[f"seed_{seed}_{k}"]
    a = field("bank_a")
    issued = field("a_probabilities")
    assert np.array_equal(a,issued[modes.index("bank")])
    flags,truth,y = field("feature_masks"),field("true_a"),field("labels")[:,:,0]
    held,feedback = field("assessment_mask"),field("released_labels")
    tape = np.asarray([[hashlib.sha256(f"R24-A|{seed}|{s}|{i}".encode()).digest()[0]<64
                        for i in range(64)] for s in range(24,216)])
    assert np.array_equal(held[24:],tape) and not held[:24].any()
    assert np.array_equal(feedback[24:,:,0]<0,tape) and (feedback[24:,:,1]==-1).all()
    assert np.array_equal(feedback[24:,:,0][~tape],y[24:][~tape])
    w = field("bank_weights")
    assert np.max(abs(w.sum(axis=1)-1)) < 3e-15 and (w>=0).all()
    assert np.array_equal(np.asarray([list(hashlib.sha256(row.astype("<f8").tobytes()).digest())
                                      for row in w],dtype=np.uint8),field("bank_weight_hash"))
    base,slope = bank_coefficients(w)
    averaged = base+.5*slope[:,2:].sum(axis=1)
    fresh_cells = np.stack([averaged+i*slope[:,0]+j*slope[:,1] for i,j in product((0,1), repeat=2)])
    assert np.max(abs(fresh_cells[0]+fresh_cells[3]-fresh_cells[1]-fresh_cells[2])) < 1e-15
    bits = ((flags[:,:,None]>>np.arange(12))&1).astype(int)
    for v in range(4):
        assert (((2*bits[:,:,0]+bits[:,:,1])==v).sum(axis=1)==16).all()
    recon = base[:,None]+np.einsum("tj,tij->ti",slope,bits[24:])
    error = float(np.max(abs(recon-a[24:])))
    assert error < 1e-14 and np.all(a[:24]==.5)
    xx,zz = 2*bits[:,:,0]-1,2*bits[:,:,1]-1
    if event["law"]=="interaction":
        logit=.5*xx+xx*zz
    elif event["law"]=="main_effect":
        logit=.5*xx
    else:
        assert event["law"]=="stationary"
        logit = np.zeros_like(a)
    logit[:56]=0
    assert np.max(abs(truth-1/(1+np.exp(-logit)))) < 2e-15 and np.array_equal(issued[modes.index("truth")],truth)
    states = event["residual_states"]
    resid = [modes.index(k) for k in ("global","staged","direct","fixed_stump","fixed_pair")]
    svc = predicted_by_state(states,field("residual_state_ids"),flags,a,issued[resid])
    shadow = predicted_by_state(states,field("role_state_ids"),flags,a,field("role_a_probabilities"))
    values = {}
    for win,(lo,hi) in WINDOWS.items():
        for scope in SCOPES:
            ok = held[lo:hi] if scope=="held" else np.ones_like(held[lo:hi])
            selected=lambda arr:arr[lo:hi][ok]
            v = projection(selected(a),selected(truth),selected(y),selected(flags),12)
            values[win,scope] = v
    return values,(error,svc[0],shadow[0]),(svc[1],shadow[1])


def print_group(records):
    for (win,scope) in records[0]:
        rr = [s[win,scope] for s in records]
        means = np.mean([[s["expected_bank"],s["observed_bank"],s["bayes"],s["fixed_pair"]] for s in rr],axis=0)
        gains = np.mean([[[m["expected_gain"],m["observed_gain"]] for m in s["families"]] for s in rr],axis=0)
        moments = np.mean([s["moments"] for s in rr],axis=0)
        wins = [sum(row["families"][j]["ids"] == axes for row in rr)
                for j,axes in ((1,(0,)),(1,(1,)),(2,(0,1)))]
        print(win,scope,"n",sum(row["rows"] for row in rr),"bank E/O, Bayes, fixed-XZ gain",
              *(f"{v:.6f}" for v in means),"global/stump/cross gains E/O",
              *(f"{v:.6f}" for v in gains.flat),"moments bias,X,Z,XZ,max_distractor",
              *(f"{v:.7f}" for v in moments),"best X/Z/XZ seed counts",*wins)
        if win=="changed":
            signed=[v["moments"][3] for v in rr]
            fixed=[v["fixed_pair"] for v in rr]
            print("changed per-seed range",scope,"residual XZ",min(signed),max(signed),
                  "fixed crossed expected gain",min(fixed),max(fixed),
                  "mean empirical Jensen bound",np.mean([v["jensen"] for v in rr]),
                  "fixed gain below 6.08108 / 6.39375",sum(x<6.08108 for x in fixed),sum(x<6.39375 for x in fixed))


def original():
    path = RESULTS/"controlled.json"
    m = json.loads(path.read_bytes())
    runtime = json.loads((RESULTS/"runtime.json").read_bytes())
    assert runtime["controlled_sha256"] == sha(path)
    modes = m["policies"]
    total = np.zeros(2,int)
    worst = np.zeros(3)
    for stem in ("interaction_d2","interaction_d1","main_effect_d2","stationary_d2"):
        case,events = RESULTS/(stem+".npz"),RESULTS/(stem+".jsonl.gz")
        assert sha(case) == m["ledgers"][case.name] and sha(events) == m["event_ledgers"][events.name]
        records = []
        with np.load(case,allow_pickle=False) as z,gzip.open(events,"rt") as f:
            for seed,line in zip(range(92400,92424),f,strict=True):
                entry=json.loads(line)
                assert entry["seed"]==seed and f"{entry['law']}_d{entry['delay']}"==stem
                values,errors,counts = audit_seed(z,entry,modes)
                records.append(values)
                total += counts
                worst = np.maximum(worst,errors)
        print(stem)
        print_group(records)
    print("max absolute error from weights, served states, shadow states",*worst)
    print("reconstructed active service/role issue-panels",*total)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive",action="store_true",help="Audit the four finalized controlled archives.")
    args = parser.parse_args()
    fixture()
    if args.archive:
        original()
