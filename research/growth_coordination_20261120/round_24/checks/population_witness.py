"""Four-cell population witness from exact finite expectations. Standard-library Decimal, 60 digits."""
from decimal import Decimal as D, getcontext
from itertools import permutations, product
import json
from pathlib import Path

getcontext().prec = 60
SIGNS = (-1, 1)
CELLS = tuple(product(SIGNS, repeat=2))
GRID = tuple(map(D, ("-1.5","-1","-.5","-.25","-.125","0",".125",".25",".5","1","1.5")))
TOL = D("1e-55")


def sigmoid(v):
    return 1 / (1 + (-v).exp())


def logit(p):
    return p.ln() - (1-p).ln()


def ce(p, q):
    return -p*q.ln() - (1-p)*(1-q).ln()


def mean(xs):
    a = tuple(xs)
    return sum(a)/len(a)


def monotone_envelope(true, sx, sz):
    """Minimize CE over all tables monotone in the indicated signed coordinate directions."""
    def precedes(i,j):
        x,z = CELLS[i]
        a,b = CELLS[j]
        return (x*sx,z*sz)!=(a*sx,b*sz) and x*sx<=a*sx and z*sz<=b*sz
    best = None
    for order in permutations(range(4)):
        if any(precedes(j,i) for a,i in enumerate(order) for j in order[a+1:]):
            continue
        for ends in product((False,True), repeat=3):
            groups = [[]]
            for i,v in enumerate(order):
                groups[-1].append(v)
                if i<3 and ends[i]:
                    groups.append([])
            values=[mean(true[i] for i in group) for group in groups]
            if values!=sorted(values):
                continue
            fitted = {i:prob for prob,group in zip(values,groups) for i in group}
            loss=mean(ce(true[i],fitted[i]) for i in range(4))
            if best is None or loss<best[0]:
                best=(loss,[fitted[i] for i in range(4)])
    return best


def main():
    true=tuple(sigmoid(D(x)/2+x*z) for x,z in CELLS)
    b=tuple(mean(p for (a,_),p in zip(CELLS,true) if a==x) for x,z in CELLS)
    bayes=mean(ce(p,p) for p in true)
    base=mean(ce(p,v) for p,v in zip(true,b))
    fits=[tuple(sigmoid(logit(v)+a) for a in GRID) for v in b]
    cells=[tuple(ce(p,q) for q in preds) for p,preds in zip(true,fits)]
    residual=tuple(v-p for v,p in zip(b,true))
    gradients={}
    for axis,name in enumerate(("X","Z")):
        indices=[[i for i,c in enumerate(CELLS) if c[axis]==s] for s in SIGNS]
        # The two offsets are separate parameters; include the probability 1/4 per cell.
        gradients[name]=[sum(residual[i] for i in ids)/4 for ids in indices]
        assert all(abs(g)<TOL for g in gradients[name])
        cand=[(sum(cells[i][k] for ids,k in zip(indices,(j,l)) for i in ids)/4,(GRID[j],GRID[l]))
              for j,l in product(range(len(GRID)),repeat=2)]
        opt,choices=min(cand)
        assert abs(opt-base)<TOL and choices==(0,0)
        assert sum(abs(v-opt)<TOL for v,_ in cand)==1
    assert abs(mean(residual))<TOL
    assert all(abs(mean(residual[i]*f(i)/(b[i]*(1-b[i])) for i in range(4)))<TOL
               for f in (lambda i:1,lambda i:CELLS[i][0],lambda i:CELLS[i][1]))
    four=[(mean(cells[i][j] for i,j in enumerate(idx)),idx)
          for idx in product(range(len(GRID)),repeat=4)]
    best,ix=min(four)
    assert sum(abs(v-best)<TOL for v,_ in four)==1
    leaf=[GRID[j] for j in ix]
    assert leaf==[D(x*z) for x,z in CELLS] and base>best>bayes
    assert all(len(set(fits[i]))==len(GRID) for i in range(4))
    split_one_branch=[]
    for x in SIGNS:
        q=[fits[i][ix[i]] if a==x else b[i] for i,(a,z) in enumerate(CELLS)]
        split_one_branch.append(base-mean(ce(p,v) for p,v in zip(true,q)))
    assert all(abs(g-(base-best)/2)<TOL for g in split_one_branch)
    # b is obtainable by mixing a neutral stump and a stump with X leaf logits ±0.5.
    w=(b[2]-D(".5"))/(sigmoid(D(".5"))-D(".5"))
    assert 0<w<1 and all(abs(b[i]-((1-w)/2+w*sigmoid(D(x)/2)))<TOL for i,(x,z) in enumerate(CELLS))
    pair_bounds=[]
    for ids in ((0,1),(2,3)):
        pool=mean(true[i] for i in ids)
        pair_bounds.append(sum(ce(true[i],pool)-ce(true[i],true[i]) for i in ids)/4)
    assert abs(pair_bounds[0]-pair_bounds[1])<TOL
    envelope={}
    for sx,sz in CELLS:
        val,table=monotone_envelope(true,sx,sz)
        envelope[f"{sx:+},{sz:+}"]=dict(excess=val-bayes,table=table)
    mono=min(r["excess"] for r in envelope.values())
    assert best-bayes<min(pair_bounds)<mono<base-bayes
    return dict(cell_order=CELLS,truth=true,ideal_bank=b,ideal_bank_weight_on_signed_half_stump=w,
                offsets_to_Bayes=[logit(p)-logit(v) for p,v in zip(true,b)],grid=GRID,
                score_gradient_at_zero=gradients,neutral_offset_optimum_for_each_stump=[0,0],
                grid_checks=dict(stump_refits_per_axis=len(GRID)**2,crossed_tables=len(four),crossed_minimizers=1),
                losses=dict(bayes=bayes,ideal_bank=base,crossed_grid=best),excess_over_Bayes=dict(ideal_bank=base-bayes,crossed_grid=best-bayes),
                best_crossed_offsets=leaf,best_crossed_probabilities=[fits[i][j] for i,j in enumerate(ix)],
                gain_over_ideal_bank=dict(global_refit=0,one_X_refit=0,one_Z_refit=0,one_child_split=split_one_branch[0],crossed_grid=base-best),
                calibrated_stump_mixture_excess_lower_bounds=dict(single_inverted_Z_pair=min(pair_bounds),
                    best_coordinatewise_monotone_envelope=mono,orientation_specific_envelopes=envelope),
                units="natural-log nats per observation, conditional on the independent uniform signs; numerical values rounded from 60-digit arithmetic")


if __name__=="__main__":
    result=main()
    path=Path(__file__).with_suffix(".json")
    path.write_text(json.dumps(result,indent=2,default=lambda x:float(x) if isinstance(x,D) else x,allow_nan=False)+"\n")
    print(json.dumps(result["losses"],default=float),json.dumps(result["calibrated_stump_mixture_excess_lower_bounds"],default=float))
