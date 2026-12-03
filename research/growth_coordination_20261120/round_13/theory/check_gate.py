"""Prospective 64-row tests of protected addition and one-slot replacement, no study data."""

import argparse
from itertools import product
import json
import math
from pathlib import Path
import sys

import numpy as np


sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"round_12/theory"))
import check_delay as previous


def B(x):
    return math.log1p(math.exp(x))


def row_law(regime, grow):
    """Original finite signs and Bernoulli labels; h, old term u and residual term w."""
    atoms = []
    stale = installed = 0.
    for baseline,anchor,u,w in product((-1,1),repeat=4):
        h = .4*baseline+.65*anchor
        old = h+u
        new = old+w if grow else h+w
        true = {"add":h+u+w, "replace":h+w, "stay":h+u}[regime]
        p = 1/(1+math.exp(-true))
        for y,mass in ((0,(1-p)/16),(1,p/16)):
            lr = y*(new-old)-B(new)+B(old)
            atoms.append((lr,mass))
        # Expected excess over the complete true law, per 64-row block.
        stale += 4*((B(old)-p*old)-(B(true)-p*true))
        installed += 4*((B(new)-p*new)-(B(true)-p*true))
    assert abs(stale-installed-64*math.fsum(m*g for g,m in atoms))<1e-12
    return atoms,stale,installed


def growth_power(atoms, grid, rows=64):
    # Positive-coefficient DP. Each exact row score lies within epsilon of its
    # integer representative divided by grid. Only ambiguity at the end is bracketed.
    rates = {}
    epsilon = 0.
    for gain,m in atoms:
        pos = round(grid*gain)
        rates[pos] = rates.get(pos,0.) + m
        epsilon = max(epsilon,abs(pos/grid-gain))
    bottom,top = min(rates),max(rates)
    mass = np.ones(1)
    for _ in range(rows):
        dest = np.zeros(len(mass)+top-bottom)
        for j,p in rates.items():
            start = j-bottom
            dest[start:start+len(mass)] += p*mass
        mass = dest
    assert abs(math.fsum(mass)-1) < 1e-12
    center = np.arange(len(mass))/grid+bottom*rows/grid
    allowance = rows*(epsilon+1e-14)
    tol = 1e-11
    lo = max(0.,math.fsum(mass[center>=math.log(10.)+allowance])-tol)
    hi = min(1.,math.fsum(mass[center>=math.log(10.)-allowance])+tol)
    return lo,hi


def verify_atoms(regime, grow, atoms):
    from mpmath import iv

    iv.dps=40
    def psi(x):
        return iv.ln(1+iv.exp(x))
    fitted = iter(atoms)
    for baseline,anchor,u,w in product((-1,1),repeat=4):
        h = iv.mpf(".4")*baseline+iv.mpf(".65")*anchor
        old = h+u
        new = old+w if grow else h+w
        true = {"add":h+u+w, "replace":h+w, "stay":h+u}[regime]
        p=1/(1+iv.exp(-true))
        for y,m in ((0,(1-p)/16),(1,p/16)):
            value,mass=next(fitted)
            assert abs(y*(new-old)-psi(new)+psi(old)-iv.mpf(value)) < 1e-14
            assert abs(m-iv.mpf(mass)) < 1e-16
    eps = 2**-53
    gamma = 34*eps/(1-34*eps)
    # One 32-term construction of atom bins, then up to 32 multiply-adds per
    # state per DP step. Nonnegative probabilities never cancel.
    assert math.expm1(64*(math.log1p(32e-16)+2*math.log1p(gamma)))+2*eps < 1e-11
    assert min(m for _,m in atoms)**64 > np.finfo(float).tiny


def swap_power(regime, rows=64):
    # Reuse R12's exact three-integer support. Given U != W, oriented parent,
    # new and true logits are x-1, x+1 and x+truth_offset respectively.
    core,delta = previous.atoms()
    offset = {"add":0., "replace":1., "stay":-1.}[regime]
    law = [(core[0][0], .5)]
    for (a,b,c),_ in core[1:]:
        x = b*.25+c*1.05
        law.append(((a,b,c),previous.sigmoid(a*(x+offset))/8))
    p,distance = previous.finite_sum(rows,law,delta)
    assert distance > 1e-6
    return p


def residual_inertia(mean_after, mean_old):
    # 24 warm+32 early scored blocks, scores initialized at zero.
    rho = 2**(-.25)
    gap = mean_old*(1-rho**56)/(1-rho)
    answer = []
    for n in range(1,13):
        gap = rho*gap+mean_after
        answer.append(gap)
    return answer


def cut_check():
    """Verify the outstanding warm receipt and two sealed shadows through the public API."""
    root = Path(__file__).resolve().parents[1]/"prototype"
    sys.path.insert(0,str(root))
    from anchor_head import AnchorHead

    fixture = json.loads((root/"cut_fixture.json").read_text())
    pairs = [tuple(pair) for pair in fixture["pairs"]]
    entries = fixture["entries"]
    def offset(z, ident):
        if not ident:
            return 0.
        i,j,d=entries[ident]
        return d*z[:,i]*z[:,j]
    for L in (1,2):
        oracle = fixture["clocks"][str(L)]
        for mode in ("protected","single"):
            model = AnchorHead(4, mode, L, 3, allowed_pairs=pairs)
            for t,row in enumerate(fixture["rows"]):
                if t>=L:
                    prev=fixture["rows"][t-L]
                    model.release(t-L,prev["labels"])
                z,q=np.array(row["signs"]),np.array(row["base"])
                panel = model.issue(t,q,z)
                if t>=3:
                    assert panel.anchor_id == oracle["anchor_id"]
                    if mode=="protected":
                        section = oracle["cut"] if t==3 else oracle["after_next_release"]
                        np.testing.assert_allclose(model.residual_scores,section["scores"],atol=3e-12,rtol=0.)
                if t==3:
                    np.testing.assert_allclose(panel.probabilities,oracle["first_scored_forecasts"]["A_only"],atol=3e-15,rtol=0.)
                    if mode=="protected":
                        winner=oracle["cut"]["winner_id"]
                        assert panel.nominee_id == (winner or None)
                if t>=3 and panel.nominee_id is not None:
                    eta=np.log(q)-np.log1p(-q)+offset(z,panel.nominee_id)
                    if mode=="protected":
                        eta+=offset(z,oracle["anchor_id"])
                    np.testing.assert_allclose(panel.shadow_probabilities,1/(1+np.exp(-eta)),atol=3e-15,rtol=0.)
        print("Native warm/scored fixture L",L,"anchor",oracle["anchor_id"],
              "outstanding warm IDs",oracle["pending_warm_ids"])


def main(grid,certify):
    assert grid>=2 and not grid&(grid-1)
    entries = {}
    for regime in ("add","replace","stay"):
        for grow in (True,False):
            atoms,old,new = row_law(regime,grow)
            if certify:
                verify_atoms(regime,grow,atoms)
            power = growth_power(atoms, grid) if grow else (swap_power(regime),)*2
            brute = math.fsum(math.prod(m for _,m in path) for path in product(atoms,repeat=3)
                              if math.fsum(g for g,_ in path)>=math.log(10.))
            if grow:
                left,right = growth_power(atoms,grid,3)
                assert left <= brute <= right
            else:
                assert abs(brute-swap_power(regime,3))<1e-12
            entries[regime,grow] = old,new,power
            print(regime,"grow" if grow else "swap","64-row old/new regrets",old,new,"pass",power)
            if regime!="stay":
                for lag in (1,2):
                    stale = [previous.stale(p,lag,160) for p in power]
                    price = sorted(160*new + (old-new)*v for v in stale)
                    print("  lag",lag,"expected stale blocks",min(stale),max(stale),"total expected regret",*price)
    # Exchanging the two true signs exchanges the two ablations on additive truth.
    # If only W remains, keeping extraneous U has the same null law as adding an
    # extraneous W to a correct U. The two ablation checks use the same labels.
    add_lo, add_hi = entries["add",True][2]
    rep_lo, rep_hi = entries["replace",True][2]
    print("Pass vs both ablations, additive lower bound", max(0., 2*add_lo-1),
          "replacement upper bound", entries["stay",True][2][1])
    print("Equal-prior probability of coexistence after one protected pass",
          add_lo/(add_lo+rep_hi), add_hi/(add_hi+rep_lo))
    for grow in (True,False):
        old,new,_=entries["stay",grow]
        ma,mb,_=entries["add",grow]
        gaps = residual_inertia(ma-mb,old-new)
        print("mean fixed-candidate score gaps after changed receipts 1–7", "grow" if grow else "swap",gaps[:7])
    assert abs(entries["add",False][0]-entries["add",False][1])<1e-12
    assert abs(entries["add",True][1])<1e-12 and entries["add",True][0]>0


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--grid",type=int,default=32768)
    p.add_argument("--certify",action="store_true")
    p.add_argument("--native",action="store_true")
    args=p.parse_args()
    main(args.grid,args.certify)
    if args.native:
        cut_check()
