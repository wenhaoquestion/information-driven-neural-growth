"""Certify route-grid rank changes using exact rational arithmetic and integer identities."""
from collections import defaultdict
import hashlib
import itertools
import json
import math
from pathlib import Path

import numpy as np
from sympy import ZZ
from sympy.polys.matrices import DomainMatrix


HERE = Path(__file__).resolve().parent


def grid_by_leaf(routers):
    """Construct the four independent categorical axes from their ordinal design."""
    rows = defaultdict(list)
    for h,m,d,b in itertools.product(range(24),range(12),range(3),range(9)):
        bits = [int(k<h) for k in range(23)]
        bits.extend([int(k<m) for k in range(11)])
        bits.extend([int(k==d) for k in range(3)])
        bits.extend([int(b!=8 and k<b) for k in range(7)])
        bits.append(int(b==8))
        leaf=0
        while leaf in routers:
            feature,left=routers[leaf]
            leaf=left+bits[feature]
        rows[leaf].append([2*x-1 for x in bits])
    if sum(map(len,rows.values()))!=7776:
        raise ValueError("feasible input count mismatch")
    return {r:np.asarray(x,dtype=np.int64) for r,x in rows.items()}


def identities(signs,pairs):
    """Certify rank over Q and express every dependent product in preceding pivots."""
    cols=[np.ones(len(signs),dtype=np.int64), *signs.T]
    labels=["intercept",*(f"z{i}" for i in range(signs.shape[1]))]
    start=len(cols)
    for i,j in pairs:
        cols.append(signs[:,i]*signs[:,j])
        labels.append(f"z{i}*z{j}")
    x=np.column_stack(cols)
    # Each summand is +/-1 and there are at most 7776 rows, far below int64 limits.
    gram=x.T@x
    rr,den,pivots=DomainMatrix.from_list(gram.tolist(),ZZ).rref_den(method="FF")
    rr=rr.to_list()
    terms=[]
    for pos,pair in enumerate(pairs,start):
        record={"pair":list(pair),"independent":pos in pivots,"rank_before":sum(p<pos for p in pivots),
                "rank_after":sum(p<=pos for p in pivots)}
        if pos not in pivots:
            coefficients={p:int(rr[r][pos]) for r,p in enumerate(pivots) if rr[r][pos]!=0}
            if any(p>=pos for p in coefficients):
                raise ArithmeticError("dependency references a later column")
            denominator=int(den)
            divisor=math.gcd(denominator,*coefficients.values())
            if denominator<0:
                divisor=-divisor
            denominator//=divisor
            coefficients={p:num//divisor for p,num in coefficients.items()}
            # Check the certificate directly against EVERY grid row. Arbitrary-
            # precision integers also support large certificates if rosters change.
            residual=x[:,pos].astype(object)*denominator
            for p,numerator in coefficients.items():
                residual-=x[:,p].astype(object)*numerator
            if np.any(residual):
                raise ArithmeticError("invalid exact dependence certificate")
            record["identity"]={"denominator":denominator,
                                "numerators":{labels[p]:int(v) for p,v in coefficients.items()}}
        terms.append(record)
    return dict(grid_rows=len(signs),main_rank=sum(i<start for i in pivots),final_rank=len(pivots),
                independent_directions_added=sum(i>=start for i in pivots),terms=terms)


def check_result(results):
    if set(results["streams"])!={"i94","beijing","jc","air"}:
        raise ValueError("expected all four registered streams")
    outputs={}
    for name,stream in results["streams"].items():
        maps=stream["shared_work"]
        routers=maps.get("router_splits")
        if routers is None:
            raise ValueError(f"{name}: missing frozen router map in shared work")
        splits={int(r):tuple(v) for r,v in routers.items()}
        grids=grid_by_leaf(splits)
        route_hash=hashlib.sha256()
        for r,signs in sorted(grids.items()):
            route_hash.update(f"{r}:{len(signs)}\n".encode())
            route_hash.update(signs.astype("i1").tobytes())
        result={}
        for arm in ("grow","fixed4"):
            observed=stream["route_grid_rank"][arm]
            verified={}
            rosters=stream["final"][arm]["selected"]
            if set(map(int,rosters))!=set(grids) or set(rosters)!=set(observed["routes"]):
                raise AssertionError((name,arm,"feasible and served routes disagree"))
            for key,pairs in rosters.items():
                report=identities(grids[int(key)],pairs)
                expected=observed["routes"][key]
                if ((report["main_rank"],report["final_rank"],report["grid_rows"])!=
                    (expected["main_rank"],expected["final_rank"],expected["feasible_inputs"]) or
                    [(t["pair"],int(t["independent"])) for t in report["terms"]]!=
                    [(t["pair"],t["rank_increase"]) for t in expected["terms"]]):
                    raise AssertionError((name,arm,key,"exact rank disagrees"))
                verified[key]=report
            directions=sum(v["independent_directions_added"] for v in verified.values())
            total=sum(len(v["terms"]) for v in verified.values())
            if directions!=observed["independent_directions_added"] or total!=observed["roster_terms"]:
                raise AssertionError((name,arm,"pooled rank disagrees"))
            result[arm]=dict(terms=total,independent=directions,dependent=total-directions,routes=verified)
        outputs[name]=dict(signed_grid_sha256=route_hash.hexdigest(),
                           grid_size=sum(map(len,grids.values())),policies=result)
    return outputs


def main():
    results_path=HERE/"results.json"
    data=results_path.read_bytes()
    out=dict(results_sha256=hashlib.sha256(data).hexdigest(),
             script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
             arithmetic="Form integer X^T X. Fraction-free Gauss-Jordan elimination over the integers yields pivot columns over the rationals. The Gram matrix and X share a null space, also for each column prefix.",
             identities="Denominator times the dependent pair's signed column equals the sum of listed earlier columns times their integer numerators, checked on every feasible input of that route.",
             streams=check_result(json.loads(data)))
    (HERE/"rank_verification.json").write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")
    print({k:{a:(s["independent"],s["terms"]) for a,s in v["policies"].items()} for k,v in out["streams"].items()})


if __name__=="__main__":
    main()
