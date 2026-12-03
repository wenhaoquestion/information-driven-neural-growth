"""Verify the first newborn/explicit step, its signed-query response and dimension scaling."""
from itertools import combinations, product
import argparse
import math
from pathlib import Path
import random
import sys


RATE = .1
RIDGE = 1e-4


def response(width, residual):
    m = width-1
    c = 1/math.sqrt(m)
    anchor = c - RATE*RIDGE*c/math.sqrt(1+(RIDGE*c)**2)
    leaf = RATE*residual*c/math.sqrt(1+(residual*c)**2)
    star, cross = anchor*leaf, leaf**2
    num_cross = math.comb(m, 2)
    explicit = RATE*residual/math.sqrt(1+residual**2)
    return dict(star=star, cross=cross, explicit=explicit,
                same=m*star+num_cross*cross,
                worst=m*abs(star)+num_cross*cross,
                rms=math.sqrt(m*star**2+num_cross*cross**2),
                step_norm=math.hypot(anchor-c, math.sqrt(m)*leaf))


def step(x, k, residual):
    v = [0.]*len(x)
    v[k] = 1/math.sqrt(len(x)-1)
    projection = sum(a*b for a,b in zip(v,x))
    tangent = [projection*z-w for z,w in zip(x,v)]
    assert math.isclose(sum(a*a for a in tangent), 1.)
    gradient = [residual*t-RIDGE*w for t,w in zip(tangent,v)]
    clipped = [max(-2., min(2., g)) for g in gradient]
    assert clipped == gradient
    return [w+RATE*g/math.sqrt(1+g*g) for w,g in zip(v,clipped)]


def check_cube(width):
    inputs = list(product((-1, 1), repeat=width))
    pairs = list(combinations(range(width), 2))
    worst_error = 0.
    for k in range(width):
        for x in inputs:
            for r in (-.9, -.5, 0., .5, .9):
                v = step(x, k, r)
                formula = response(width, r)
                betas = [v[i]*v[j] for i,j in pairs]
                raw = [sum(b*z[i]*z[j] for b,(i,j) in zip(betas,pairs)) for z in inputs]
                for i,z in enumerate(inputs):
                    s = sum(zi*xi for j,(zi,xi) in enumerate(zip(z,x)) if j != k)
                    delta = (formula["star"]*(z[k]*x[k])*s
                             + formula["cross"]*(s*s-(width-1))/2)
                    worst_error = max(worst_error, abs(raw[i]-delta))
                worst_error = max(worst_error, abs(sum(raw)/len(raw)),
                                  abs(math.sqrt(sum(q*q for q in raw)/len(raw))-formula["rms"]),
                                  abs(max(map(abs,raw))-formula["worst"]))
    assert worst_error < 1e-13
    return worst_error


def check_dimension(width, r):
    # Enumerate the independent anchor sign and the binomial leaf-sign count.
    # This covers every query with combinatorial weights even for width 45.
    m = width-1
    f = response(width, r)
    first = second = maximum = 0.
    for n in range(m+1):
        s = 2*n-m
        p = math.comb(m,n)*2.**(-m-1)
        for sign in (-1, 1):
            q = f["star"]*sign*s + f["cross"]*(s*s-m)/2
            first += p*q
            second += p*q*q
            maximum = max(maximum, abs(q))
    assert abs(first) < 1e-13 and abs(math.sqrt(second)-f["rms"]) < 1e-13
    assert abs(maximum-f["worst"]) < 1e-13
    return f


def check_prototype(width):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"prototype"))
    from birth_head import commission

    j = width
    universe = list(combinations(range(j), 2))
    d = len(universe)
    r1 = 8*(3*j+2)
    r2 = r1+16*j
    search = 25*d
    expected = {"rank1": (r1,r1), "rank2": (r2,r2), "cut": (r2,r2),
                "selected": (r1+search+d+40,r2+search+d),
                "blind": (r1+search+40,r2+search),
                "explicit": (r1+search+40,r1+search+16),
                "linear": (8*(j+2),)*2, "full_scaled": (8*(j+2)+24*d,)*2}
    bit_rng = random.Random(916271)
    endpoint_bits = [bit_rng.getrandbits(1) for _ in universe]
    # Noncontiguous allowed list whose opener has a different bit at its full index.
    idx = max(i for i,bit in enumerate(endpoint_bits[:-1]) if bit != endpoint_bits[0])
    mask = [universe[idx], universe[-1]]
    supported = sorted(set(mask[0]+mask[1]))
    for mode in ("selected","blind","explicit","cut"):
        head = commission(j,[0],[],mode,allowed_pairs={0:mask})
        work = head.accounting()
        if mode == "selected":
            assert work["endpoint_bit_bytes"] == work["endpoint_bit_draws"] == d
        if mode in ("blind","cut"):
            assert work["blind_endpoint_operand_reads"] == 4
            assert work["blind_distinct_endpoint_count"] == len(supported)
            if mode == "cut":
                assert head.birth_coordinate(0) == random.Random(915271).choice(supported)
        else:
            assert work["blind_coordinate_draws"] == 0
        if mode != "cut":
            assert work["state_array_bytes"] == r1+50+40+(d if mode=="selected" else 0)
            rng = random.Random(2810)
            i,k = mask[0]
            for _ in range(64):
                x = [rng.getrandbits(1) for _ in range(j)]
                _,t = head.forecast(0,.5,x)
                head.update(0,.5,x,int(x[i]==x[k]),t)
            assert head.last_birth["pair"] == mask[0]
            if mode == "selected":
                assert head.birth_coordinate(0) == mask[0][endpoint_bits[idx]]
            if mode == "blind":
                assert head.birth_coordinate(0) == random.Random(915271).choice(supported)
        empty = commission(j,[0],[],mode,allowed_pairs={0:[]}).accounting()
        assert empty["state_array_bytes"] == r1+(d if mode=="selected" else 0)
        assert empty["evidence_bytes"] == empty["blind_coordinate_draws"] == 0

    heads = {mode:commission(j,[0],[],mode) for mode in expected}
    for mode,head in heads.items():
        assert head.accounting()["state_array_bytes"] == expected[mode][0]
    exact = commission(j,[0],[],"exact").accounting()
    assert exact["state_array_bytes"] == 8*(j+2)+25*d+40
    gated = ("selected", "blind", "explicit")
    rng = random.Random(2810)
    for _ in range(64):
        x = [rng.getrandbits(1) for _ in range(j)]
        y = int(x[0]==x[1])
        for mode in (*gated,"rank1"):
            h=heads[mode]
            _,t=h.forecast(0,.5,x)
            if mode in gated:
                assert t.signs.nbytes == j and t.alternative_logits.nbytes == 40
            h.update(0,.5,x,y,t)
    for mode in gated:
        work = heads[mode].accounting()
        assert heads[mode].last_birth["route_visit"] == 64
        assert work["state_array_bytes"] == expected[mode][1]
        assert work["exact_sign_products"] == work["exact_score_updates"] == 64*d
        assert work["shadow_component_forecasts"] == work["shadow_evidence_updates"] == 320
        assert work["dictionary_id_bytes"] == 16*d and work["unserved_mask_bytes"] == d
        assert work["statistic_update_workspace_bound_bytes"] == 10*d

    x = [rng.getrandbits(1) for _ in range(j)]
    z = [2*t-1 for t in x]
    ref,tref = heads["rank1"].forecast(0,.5,x)
    heads["rank1"].update(0,.5,x,0,tref)
    f = response(j,-ref)
    worst_error = 0.
    for mode in gated:
        head = heads[mode]
        p,t = head.forecast(0,.5,x)
        assert p == ref and t.eta == tref.eta
        head.update(0,.5,x,0,t)
        k = head.birth_coordinate(0)
        for i,l in universe:
            delta = head.effective_pair(0,i,l)-heads["rank1"].effective_pair(0,i,l)
            signed = z[i]*z[l]
            if mode == "explicit":
                coeff = f["explicit"] if (i,l)==(0,1) else 0.
            else:
                coeff = f["star"] if k in (i,l) else f["cross"]
            worst_error = max(worst_error, abs(delta-coeff*signed))
        work=head.accounting()
        assert work["statistic_live_labels"] == 64 and work["evidence_bytes"] == 0
        assert work["stopped_gate_visits"] == 1
        assert work["singleton_projection_scalar_products"] == int(mode!="explicit")

    h=commission(j,[0],[],"selected")
    for i in range(64):
        x=[0]*j
        _,t=h.forecast(0,.5,x)
        h.update(0,.5,x,i%2,t)
    work=h.accounting()
    assert not h.last_test["admitted"] and work["nomination_pool_mask_reads"] == d
    assert work["ranked_pairs"] == d-1 and work["peak_nomination_workspace_bound_bytes"] == 24*(d-1)
    assert worst_error < 1e-13
    print(f"J={j} prototype first step: max coefficient error {worst_error:.3g}")
    for mode,(before,after) in expected.items():
        print(f"  {mode}: {before} -> {after} persistent array bytes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prototype",action="store_true",help="cross-check live heads and work counters")
    args = parser.parse_args()
    for width in (2, 5):
        print(f"J={width} exhaustive verification: max error {check_cube(width):.3g}")
    for width in (12, 45):
        print(f"J={width}, r=-0.5")
        print("  " + "  ".join(f"{key}={val:.9f}" for key,val in check_dimension(width,-.5).items()))
        if args.prototype:
            check_prototype(width)
    assert response(45, -.5)["same"] > 0 > response(45, -.5)["explicit"]
