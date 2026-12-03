"""Bound how early a particular nonlinear term can influence a public forecast."""
import csv
import gzip
import hashlib
import itertools
import json
import math
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1]/"round_06/evaluation"
B, J = 64, 45


def opportunity(name, expected):
    p = SOURCE/"ledgers"/f"{name}.csv.gz"
    assert hashlib.sha256(p.read_bytes()).hexdigest() == expected["ledger_sha256"]
    with gzip.open(p,"rt",newline="") as file:
        visits = Counter(row["route"] for row in csv.DictReader(file))
    assert dict(visits) == expected["deployment"]["visits_by_route"]
    pairs = list(itertools.combinations(range(J),2))
    routes, eligible_future = {}, 0
    for route,n in sorted(visits.items()):
        count = min(len(pairs), (n-2)//B) if n>=2 else 0
        # Completing a qualifying window at t leaves the first subsequent forecast unchanged.
        available = sum(max(0, n-B*(i+1)-1) for i in range(len(pairs)))
        brute = sum(min(len(pairs), max(0,(t-2)//B)) for t in range(1,n+1))
        assert available == brute
        eligible_future += available
        routes[route] = dict(visits=n, potentially_useful_pairs=count,
                             last_eligible_lexicographic_pair=pairs[count-1] if count else None,
                             uniform_pair_upper_bound_on_fraction_of_influenced_rows=available/(n*len(pairs)))
    n=sum(visits.values())
    return dict(cases=n, dictionary_pairs=len(pairs), routes=routes,
                max_pairs_that_could_influence_any_forecast=max(r["potentially_useful_pairs"] for r in routes.values()),
                uniform_pair_upper_bound_on_fraction_of_influenced_rows=eligible_future/(len(pairs)*n))


def check_zero_init():
    zvals = list(itertools.product((-1,1), repeat=4))
    w = [.18,.31,-.7,.43,-.12]
    acc, rate = 7.3, .2
    maxerr, maxfirst, cases = 0.,0.,0
    for z0 in zvals:
        for y in (0,1):
            a = [1,*z0]
            prod = z0[1]*z0[3]
            u = a+[prod]
            longw = w+[0.]
            base = -.4
            parent = base + math.fsum(c*s for c,s in zip(w,a,strict=True))
            extended = base + math.fsum(c*s for c,s in zip(longw,u,strict=True))
            maxfirst = max(maxfirst, abs(extended-parent))
            residual = y - 1/(1+math.exp(-parent))
            step = rate*residual/math.sqrt(acc+residual*residual)
            v0=[c+step*s for c,s in zip(w,a,strict=True)]
            v1=[c+step*s for c,s in zip(longw,u,strict=True)]
            for z1 in zvals:
                nxt=[1,*z1]
                nxtprod=z1[1]*z1[3]
                new=math.fsum(c*s for c,s in zip(v1,nxt+[nxtprod],strict=True))
                old=math.fsum(c*s for c,s in zip(v0,nxt,strict=True))
                maxerr=max(maxerr,abs(new-old-step*prod*nxtprod))
                cases+=1
    assert maxfirst == 0 and maxerr < 1e-14
    return dict(two_visit_paths=cases,max_first_logit_difference=maxfirst,max_second_identity_error=maxerr)


if __name__=="__main__":
    ref=json.loads((SOURCE/"results.json").read_text())
    out=dict(block=B,features=J,public={k:opportunity(k,v) for k,v in ref["streams"].items()},
             zero_coefficient_identity=check_zero_init())
    (HERE/"coverage.json").write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")
    print({k:(v['max_pairs_that_could_influence_any_forecast'],v['uniform_pair_upper_bound_on_fraction_of_influenced_rows'])
           for k,v in out['public'].items()},out['zero_coefficient_identity'])
