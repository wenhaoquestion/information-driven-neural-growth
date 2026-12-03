"""Finite counterexamples and exhaustive checks for a fixed-cardinality directional allocation."""

from fractions import Fraction
from itertools import combinations, product
import json
import math
from pathlib import Path


HERE = Path(__file__).resolve().parent


def schedules(hours, k):
    for which in combinations(range(hours), k):
        for directions in product((0, 1), repeat=k):
            yield tuple(2*h+d for h,d in zip(which, directions))


def greedy(prob, k):
    best = [max((i,i+1), key=lambda j:(prob[j],-j)) for i in range(0,len(prob),2)]
    return tuple(sorted(sorted(best,key=lambda j:(-prob[j],j))[:k]))


def hits(ys, schedule):
    return sum(ys[i] for i in schedule)


def kl(p,q):
    p,q = float(p),float(q)
    return (p*math.log(p/q) if p else 0) + ((1-p)*math.log((1-p)/(1-q)) if p<1 else 0)


def expected_logloss(p,q):
    return math.fsum(-a*math.log(b)-(1-a)*math.log1p(-b) for a,b in zip(p,q,strict=True))


def verify_regret(ps,qs):
    k = (len(ps)//2)//10
    oracle, action = set(greedy(ps,k)), set(greedy(qs,k))
    sym = oracle ^ action
    m = len(oracle-action)
    actual = float(sum(ps[i] for i in oracle)-sum(ps[i] for i in action))
    q_margin = float(sum(qs[i] for i in action)-sum(qs[i] for i in oracle))
    info = sum(kl(ps[i],qs[i]) for i in sym)
    global_info = sum(kl(p,q) for p,q in zip(ps,qs,strict=True))
    bound = math.sqrt(m*info)
    assert 0 <= actual <= m and q_margin >= -1e-12
    assert actual <= bound-q_margin+1e-12 and actual<=math.sqrt(k*global_info)+1e-12
    return dict(oracle=sorted(oracle),issued=sorted(action),regret=actual,exchange_count=m,
                differing_marginal_kl_nats=info,all_marginal_kl_nats=global_info,
                q_exchange_margin=q_margin,local_bound=bound)


def dependent_fixture():
    hours=20
    counts = [1+(5*j+3) % 6 for j in range(2*hours)]
    counts[:4] = [7,1,7,7]  # First two hours have perfectly dependent northbound targets.
    atoms = [tuple(int((a+(j//4))%8 < counts[j]) for j in range(2*hours)) for a in range(8)]
    ps = [Fraction(sum(atom[j] for atom in atoms),len(atoms)) for j in range(2*hours)]
    assert all(atom[0]==atom[2] for atom in atoms)
    assert Fraction(sum(atom[0]*atom[2] for atom in atoms),8) != ps[0]*ps[2]
    k = hours//10
    ours = greedy(ps,k)
    policies = list(schedules(hours,k))
    values=[]
    for action in policies:
        expected = Fraction(sum(hits(atom,action) for atom in atoms),len(atoms))
        assert expected==sum(ps[i] for i in action)
        values.append(expected)
    best = max(values)
    assert sum(ps[i] for i in ours)==best and len(policies)==math.comb(hours,k)*2**k
    # Give every feasible schedule a distinct forecast example that selects precisely it.
    greatest_regret=0.
    for schedule in policies:
        candidate = [Fraction(4,5) if j in schedule else Fraction(1,5) for j in range(2*hours)]
        assert greedy(candidate,k)==schedule
        greatest_regret=max(greatest_regret,verify_regret(ps,candidate)["regret"])
    assert list(schedules(9,0))==[()] and greedy(ps[:18],0)==()
    return dict(hours=hours,shifts=k,joint_atoms=len(atoms),feasible_schedules=len(policies),
                enumerated_forecasts_for_regret=len(policies),optimal_schedules=values.count(best),
                oracle_expected_hits=str(best),tie_broken_oracle=ours,
                greatest_verified_regret=greatest_regret,north_first_two_covariance=str(ps[0]-ps[0]*ps[2]))


def incompatible_rankings():
    p=[.05]*20
    p[0],p[2]=.9,.8
    a=[.05]*20
    a[0],a[2]=.84,.85
    b=[.45]*20
    b[0],b[2]=.99,.90
    y=[0]*20
    y[0]=1
    results={}
    for name,q in (("A",a),("B",b)):
        chosen=greedy(q,1)
        results[name]=dict(action=chosen,expected_hits=hits(p,chosen),realized_hits=hits(y,chosen),
                           realized_logloss_nats=expected_logloss(y,q),expected_logloss_nats=expected_logloss(p,q))
    for field in ("realized_logloss_nats","expected_logloss_nats","realized_hits","expected_hits"):
        assert results["A"][field]<results["B"][field]
    return results


def shared_missing():
    base=[0]*40
    fixtures = [
        ("shared_missing_and_exclusive_missing",(0,2),(0,5),{0,5},{2},(0,1)),
        ("different_missing_directions_at_same_hour",(0,2),(0,3),{0,2,3},set(),(-1,1)),
        ("identical_schedule_all_missing",(0,2),(0,2),{0,2},set(),(0,0)),
    ]
    outcomes=[]
    for name,a,b,missing,positives,expected in fixtures:
        y=list(base)
        for j in positives:
            y[j]=1
        ma=(set(a)-set(b)) & missing
        mb=(set(b)-set(a)) & missing
        common=set(a)&set(b)&missing
        dif=hits(y,a)-hits(y,b)
        endpoints=(dif-len(mb),dif+len(ma))
        assert endpoints==expected
        deltas,ta,tb=[],[],[]
        for bits in product((0,1),repeat=len(missing)):
            for j,bit in zip(sorted(missing),bits):
                y[j]=bit
            va,vb=hits(y,a),hits(y,b)
            ta.append(va)
            tb.append(vb)
            deltas.append(va-vb)
        assert (min(deltas),max(deltas))==endpoints
        outcomes.append(dict(fixture=name,common_missing=len(common),exclusive_missing_A=len(ma),
                             exclusive_missing_B=len(mb),complete_label_vectors_checked=len(deltas),
                             sharp_difference=endpoints,separate_bounds_subtracted=(min(ta)-max(tb),max(ta)-min(tb))))
    return outcomes


def near_tie():
    ratios=[]
    for e in (.05,.005,.0005):
        p,q=[.1]*20,[.1]*20
        p[:2]=[.5-e,.5+e]
        q[:2]=[.5,.5]
        r=verify_regret(p,q)
        ratios.append(dict(epsilon=e,regret=r["regret"],bound=r["local_bound"],ratio=r["regret"]/r["local_bound"]))
    assert ratios[-1]["ratio"]>.99999
    return ratios


if __name__ == "__main__":
    result=dict(indexing="2*h north, 2*h+1 south, zero-based hour h",
                dependent_optimization=dependent_fixture(),score_rank_reversal=incompatible_rankings(),
                sharp_missing_differences=shared_missing(),near_tie_pinsker_constant=near_tie())
    output=json.dumps(result,indent=2,allow_nan=False)+"\n"
    (HERE/"allocation_theory.json").write_text(output)
    print(output,end="")
