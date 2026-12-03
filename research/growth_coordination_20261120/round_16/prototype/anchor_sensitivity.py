"""Deterministic sensitivity to a wrong or empty warm anchor on the full signed cube."""
import csv
import random

import numpy as np

from population import ENTRIES, LAWS, OUT, correction, evaluate_cube, family, geometry


def main():
    seed=6781;coords=list(range(12));random.Random(seed+1_000_000).shuffle(coords)
    nuisance=ENTRIES.index((tuple(sorted(coords[6:8])),1.))
    rows=[]
    modes=("served_parent","flat","ranked_generator","shifted_parent","pair_residual","named")
    for law in LAWS:
        h,u,v=geometry(seed,law)
        for label,a,ranked in (("correct",u,u),("half_coefficient",u-1,u-1),
                              ("unrelated_pair",nuisance,nuisance),("empty_ranked_true_pair",0,u)):
            risks,exact,bayes,eta,theta=evaluate_cube(h,u,v,a)
            direct=np.empty(len(ENTRIES))
            for i in range(len(ENTRIES)):
                p=1/(1+np.exp(-(eta+correction(i))))
                direct[i]=-(theta*np.log(p)+(1-theta)*np.log1p(-p)).mean()
            error=float(max(abs(direct-risks)))
            assert error<1e-14
            for mode in modes:
                ids=family(mode,a,ranked,v,0)
                best=risks[ids].min();r=int(ids[np.flatnonzero(risks[ids]<best+1e-13)[0]])
                rows.append(dict(geometry_seed=seed,law=law,imposed_anchor=label,anchor_id=a,ranked_pair_id=ranked,
                       policy=mode,legal_residual_states=len(ids),true_residual_reachable=int(v in ids),
                       exact_possible=int(exact[ids].any()),best_residual_id=r,bayes_risk=bayes,
                       optimal_population_risk=float(best),excess_above_bayes=float(best-bayes),
                       probability_domain_check_error=error))
    with (OUT/"anchor_sensitivity.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print("Verified",len(rows),"conditional population records on imposed fixture anchors")


if __name__=="__main__":main()
