"""Population risk and combinatorial coverage of a single parent-pair extension."""

from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import comb, exp, fsum, log, log1p
from pathlib import Path
import json

import numpy as np


HERE = Path(__file__).resolve().parent
WIDTH = 12
FEATURES = ("H", "A", "B", "C", "D", "E", "F", "G", "I", "J", "K", "L")
PARENT = (1, 2)
OFFSETS = (-1., -.5, .5, 1.)


def sigmoid(x):
    return 1/(1+exp(-x))


def entropy(p):
    return -p*log(p) - (1-p)*log1p(-p)


def sufficient_risks():
    bayes, reduced, unchanged = [], [], []
    for b, h, u in product((-1,1), repeat=3):
        warm = .4*b + .65*h + u
        p0, p1 = sigmoid(warm-1), sigmoid(warm+1)
        m = (p0+p1)/2
        bayes.append((entropy(p0)+entropy(p1))/2)
        reduced.append(entropy(m))
        unchanged.append(-m*log(sigmoid(warm))-(1-m)*log1p(-sigmoid(warm)))
    truth, free_calibration, fixed = (fsum(x)/len(x) for x in (bayes, reduced, unchanged))
    return dict(bayes=truth, marginalized_flexible=free_calibration, fixed_parent=fixed,
                information_loss=free_calibration-truth, fixed_parent_miscalibration=fixed-free_calibration,
                fixed_parent_excess=fixed-truth)


def exhaustive_risk(audit):
    triples = list(combinations(range(WIDTH),3))
    # Last sign is the exogenous independent baseline coin, outside the candidate dictionary.
    signs = np.array(list(product((-1,1), repeat=WIDTH+1)), dtype=np.int8)
    warm = .4*signs[:,-1] + .65*signs[:,0] + signs[:,1]*signs[:,2]
    p_warm = 1/(1+np.exp(-warm))
    result = {}
    for name,target in (("shared_ABC",(1,2,3)),("disjoint_CDE",(3,4,5))):
        true_eta = warm - np.prod(signs[:,target], axis=1)
        p = 1/(1+np.exp(-true_eta))
        entropy_from_cube = np.mean(np.logaddexp(0,true_eta)-p*true_eta)
        assert abs(entropy_from_cube-audit["bayes"]) < 2e-15
        loss0 = float(np.mean(np.logaddexp(0,warm)-p*warm))
        assert abs(loss0-audit["fixed_parent"]) < 2e-15
        # Cache per-row loss for the five possible signed logit shifts; choose by feature sign.
        shifted = {d: np.logaddexp(0,warm+d)-p*(warm+d) for d in OFFSETS}
        restricted, flat = [(loss0,(),0.)], [(loss0,(),0.)]
        slopes = []
        for triple in triples:
            child = np.prod(signs[:,triple],axis=1)
            from_parent = set(PARENT).issubset(triple)
            if from_parent:
                slopes.append(float(np.mean(child*(p_warm-p))))
            for offset in OFFSETS:
                risk = float(np.mean(np.where(child>0, shifted[offset], shifted[-offset])))
                candidate = (risk,triple,offset)
                flat.append(candidate)
                if from_parent:
                    restricted.append(candidate)
        def describe(candidates):
            risk, triple, coef = min(candidates)
            return dict(candidates_including_empty=len(candidates), risk=risk, excess_above_bayes=risk-audit["bayes"],
                        triple="".join(FEATURES[k] for k in triple), coefficient=coef,
                        next_larger_risk=min(row[0] for row in candidates if row[0]>risk+1e-13),
                        ties_at_1e_13=sum(abs(row[0]-risk) < 1e-13 for row in candidates))
        result[name] = dict(restricted=describe(restricted), flat=describe(flat),
                            max_abs_parent_child_slope_at_zero=max(abs(v) for v in slopes))
        assert min(flat)[1:] == (target,-1.) and abs(min(flat)[0]-audit["bayes"])<2e-15
        if name == "shared_ABC":
            assert min(restricted)[1:] == (target,-1.)
        else:
            assert min(restricted)[1:] == ((),0.) and max(abs(v) for v in slopes)<2e-15
    return result


def coverage():
    pairs, triples = list(combinations(range(WIDTH),2)), list(combinations(range(WIDTH),3))
    covers = {parent:{t for t in triples if set(parent).issubset(t)} for parent in pairs}
    assert all(len(x)==WIDTH-2 for x in covers.values())
    assert all(sum(t in supported for supported in covers.values())==3 for t in triples)

    def union_count(parents):
        degree = Counter(v for e in parents for v in e)
        triangles = sum(all(e in parents for e in combinations(t,2)) for t in triples)
        return len(parents)*(WIDTH-2)-sum(comb(n,2) for n in degree.values())+triangles

    for group in (set(), {PARENT}, {(1,2),(2,3)}, {(1,2),(3,4)}, {(1,2),(1,3),(2,3)}, set(pairs)):
        assert union_count(group)==len(set().union(*(covers[e] for e in group)))
    # Average across every two-parent subset, checked against the without-replacement result.
    two_total=sum(len(covers[e] | covers[f]) for e,f in combinations(pairs,2))
    two_mean=Fraction(two_total, comb(len(pairs),2)*len(triples))
    assert two_mean==1-Fraction(comb(len(pairs)-3,2),comb(len(pairs),2))
    incorrect = [e for e in pairs if e != PARENT]
    shared_count = sum((1,2,3) in covers[e] for e in incorrect)
    disjoint_count = sum((3,4,5) in covers[e] for e in incorrect)
    assert (shared_count,disjoint_count)==(2,3)
    return dict(width=WIDTH, all_triples=len(triples), extensions_per_parent=len(covers[PARENT]),
                restricting_vs_flat_signed_candidates=[4*len(covers[PARENT]),4*len(triples)],
                fixed_parent_probability=str(Fraction(len(covers[PARENT]),len(triples))),
                uniform_wrong_parent_shared=str(Fraction(shared_count, len(incorrect))),
                uniform_wrong_parent_disjoint=str(Fraction(disjoint_count, len(incorrect))),
                two_random_distinct_parents_probability=str(two_mean),
                two_adjacent_parents_cover=union_count({(1,2),(2,3)}),
                two_disjoint_parents_cover=union_count({(1,2),(3,4)}),
                excluding_baseline_coordinate_probability=str(Fraction(WIDTH-3,comb(WIDTH-1,3))))


if __name__ == "__main__":
    audit = sufficient_risks()
    value = dict(scope="Population calculations, equal weight on all 8192 sign configurations, no sampled labels",
                 sufficient_sign_risks_nats_per_row=audit, enumeration=exhaustive_risk(audit),
                 parent_coverage=coverage())
    output = json.dumps(value, indent=2, allow_nan=False)+"\n"
    (HERE/"parent_extension.json").write_text(output)
    print(output,end="")
