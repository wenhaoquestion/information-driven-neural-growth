"""Enumerate optimal schedules, randomized weights and all missing-label completions on a finite grid."""

import json
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

import numpy as np

from allocation_ties import arm_score, inclusion, paired_score


HERE=Path(__file__).resolve().parent


def possibilities(hours,k):
    return [tuple(2*h+d for h,d in zip(used,ds))
            for used in combinations(range(hours),k) for ds in product((0,1),repeat=k)]


def reference(scores,k):
    all_schedules=possibilities(len(scores),k)
    values=[sum(scores.flat[j] for j in s) for s in all_schedules]
    opt=[s for s,v in zip(all_schedules,values) if v==max(values)]
    by_hours={}
    for s in opt:
        by_hours.setdefault(tuple(j//2 for j in s),[]).append(s)
    mass={s:Fraction(1,len(by_hours)*len(a)) for a in by_hours.values() for s in a}
    assert sum(mass.values())==1
    incl=[sum(w for s,w in mass.items() if j in s) for j in range(scores.size)]
    return opt,mass,incl


def expected_hits(y,opt,mass):
    hits=[sum(y[j] for j in s) for s in opt]
    expected=sum(mass[s]*v for s,v in zip(opt,hits))
    return min(hits),max(hits),expected


def main():
    scores=[
        np.array([[.875,.125],[.75,.75],[.75,.125],[.75,.75]]),
        np.array([[.875,.875],[.875,.75],[.125,.5],[.875,.875]]),
        np.full((4,2),.5)]
    results=[]
    for k in (0,1,2,4):
        distributions=[inclusion(p,k) for p in scores]
        refs=[reference(p,k) for p in scores]
        for dist,(_,mass,vec) in zip(distributions,refs):
            assert [Fraction(int(c),dist.denominator) for c in dist.weights.flat]==vec
        masks=(
            (-1,0,1,-1,0,-1,1,0),
            (1,0,0,1,1,1,0,1),
            (-1,)*8,
            (-1,1,0,1,-1,-1,0,-1))
        completed=0
        for pattern in masks:
            mask=[i for i,y in enumerate(pattern) if y<0]
            summaries=[[] for _ in distributions]
            for bits in product((0,1),repeat=len(mask)):
                y=list(pattern)
                for j,bit in zip(mask,bits):
                    y[j]=bit
                for store,(opt,mass,_) in zip(summaries,refs):
                    store.append(expected_hits(y,opt,mass))
                completed+=1
            given=np.asarray(pattern).reshape(4,2)
            for dist,store in zip(distributions,summaries):
                arm=arm_score(dist,given)
                assert (arm["attainable_hits_min"],arm["attainable_hits_max"]) == (min(x[0] for x in store),max(x[1] for x in store))
                assert (arm["expected_hits_lower"],arm["expected_hits_upper"]) == (min(x[2] for x in store),max(x[2] for x in store))
            for i,j in combinations(range(len(distributions)),2):
                difference=[a[2]-b[2] for a,b in zip(summaries[i],summaries[j])]
                pair=paired_score(distributions[i],distributions[j],given)
                assert (pair["lower"],pair["upper"])==(min(difference),max(difference))
        results.append(dict(budget=k,total_feasible_schedules=len(possibilities(4,k)),
                            optimal_schedule_counts=[len(o) for o,_,_ in refs],
                            completion_vectors_checked=completed))
    opt,mass,_=reference(scores[0],2)
    assert set(mass.values())=={Fraction(1,6),Fraction(1,3)}
    print(json.dumps(results,indent=2))
    (HERE/"allocation_ties_fixture.json").write_text(json.dumps(dict(cases=results,
        partial_tie_schedule_probabilities=[str(x) for x in sorted(mass.values())],
        uniform_over_all_maximizing_schedules_probability=str(Fraction(1,len(opt)))),indent=2)+"\n")


if __name__=="__main__":
    main()
