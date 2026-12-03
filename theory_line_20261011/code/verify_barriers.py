#!/usr/bin/env python3
"""Reproduce exact algebra, exhaustive finite checks, and bottleneck paths.

No training data, historical project code, or external dependencies are used
for exact checks. NumPy is used only for independent floating least squares.
All output stays in theory_line_20261011/results/.
"""
from fractions import Fraction as F
from heapq import heappop, heappush
from itertools import combinations
from pathlib import Path
import csv
import json
import platform
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results'
OUT.mkdir(exist_ok=True)


def risk(m, n, a, b):
    if a == m or b == n:
        return F(0)
    return F(m * (m-a) * (n-b), m*n-a*b)


def formula_barrier(m, n, width):
    if width >= m+n:
        return F(0)
    return max(risk(m,n,a,width-1-a) for a in range(width-n,m))


def minimax_path(m, n, width):
    """Dijkstra over ALL legal +/-1 edits, including backtracking."""
    start, goal = (m,0), (0,n)
    best, parent, heap = {start:F(0)}, {}, [(F(0),start)]
    while heap:
        cost, node = heappop(heap)
        if cost != best[node]:
            continue
        if node == goal:
            path=[node]
            while path[-1]!=start:
                path.append(parent[path[-1]])
            return cost, path[::-1]
        a,b=node
        for aa,bb in ((a+1,b),(a-1,b),(a,b+1),(a,b-1)):
            if not (0<=aa<=m and 0<=bb<=n and aa+bb<=width):
                continue
            other=(aa,bb)
            candidate=max(cost,risk(m,n,aa,bb))
            if other not in best or candidate<best[other]:
                best[other]=candidate
                parent[other]=node
                heappush(heap,(candidate,other))
    raise AssertionError('No path')


def rational_solve(A, b):
    n=len(b)
    M=[list(row)+[v] for row,v in zip(A,b)]
    for j in range(n):
        pivot=next(i for i in range(j,n) if M[i][j])
        M[j],M[pivot]=M[pivot],M[j]
        z=M[j][j]
        M[j]=[x/z for x in M[j]]
        for i in range(n):
            if i!=j:
                z=M[i][j]
                M[i]=[x-z*y for x,y in zip(M[i],M[j])]
    return [row[-1] for row in M]


def exact_support_risk(m,n,idx):
    # New atoms rescaled by sqrt(m/n): same subspaces, rational Gram.
    def gram(i,j):
        if i<m and j<m: return F(i==j)
        if i>=m and j>=m: return F(m,n)*int(i==j)
        return F(1,n)
    corr=[F(1) if i<m else F(m,n) for i in idx]
    if len(idx)==m+n: return F(0)
    coeff=rational_solve([[gram(i,j) for j in idx] for i in idx],corr)
    return F(m)-sum(x*y for x,y in zip(coeff,corr))


def make_dictionary(m,n):
    # Ambient m+n representation has a one-dimensional unused direction.
    old=np.eye(m+n)[:,:m]
    v=old.sum(axis=1)/np.sqrt(m)
    z=np.eye(m+n)[:,m:]
    z=z-z.mean(axis=1,keepdims=True)
    new=v[:,None]/np.sqrt(n)+z
    D=np.concatenate([old,new],axis=1)
    y=old.sum(axis=1)
    return D,y


def main():
    checks={'support_formula':0,'block_threshold':0,'global_optimum':0,
            'path_barrier':0,'conditioning':0,'float_least_squares':0}
    # Every named subset for small dictionaries, independently solve normal eqs.
    for m,n in ((3,2),(5,2),(6,3)):
        for size in range(m+n+1):
            for idx in combinations(range(m+n),size):
                a=sum(i<m for i in idx); b=size-a
                assert exact_support_risk(m,n,idx)==risk(m,n,a,b)
                checks['support_formula']+=1
    # Every q,p, including p>=q (penalty increases), below/at/above exact gate.
    for m in range(3,16):
        for n in range(2,m):
            for bound in range(n):
                theta=F(m*(n-bound),n*(m-bound))
                for lam in (theta/2,theta,theta+F(1,1000)):
                    vals=[]
                    for q in range(m+1):
                        for p in range(bound+1):
                            if q==p==0: continue
                            delta=risk(m,n,m-q,p)+lam*(p-q)
                            vals.append(delta)
                            checks['block_threshold']+=1
                    if lam<theta: assert min(vals)>0
                    elif lam==theta: assert min(vals)==0
                    else: assert min(vals)<0
            # Full risk+width landscape at 3 lambda values within sharp regime.
            for lam in (F(1,4),F(m,2*n),F(m,n)-F(1,1000)):
                for a in range(m+1):
                    for b in range(n+1):
                        val=risk(m,n,a,b)+lam*(a+b)
                        assert val>=lam*n
                        assert (val==lam*n)==(a==0 and b==n)
                        checks['global_optimum']+=1
    paths=[]
    for m in range(3,20):
        for n in range(2,m):
            for width in range(m,m+n+1):
                got,path=minimax_path(m,n,width)
                expected=formula_barrier(m,n,width)
                assert got==expected,(m,n,width,got,expected)
                checks['path_barrier']+=1
                if m==12 and n==4:
                    paths.append({'m':m,'n':n,'width':width,
                        'barrier_exact':str(got),'barrier':float(got),'path':path})
    rng=np.random.default_rng(20261011)
    max_error=0.
    for m,n in ((3,2),(6,3),(12,4),(24,6)):
        D,y=make_dictionary(m,n)
        assert np.allclose(D[:,:m].T@D[:,:m],np.eye(m))
        assert np.allclose(D[:,m:].T@D[:,m:],np.eye(n))
        assert np.allclose(D[:,:m].T@D[:,m:],np.full((m,n),1/np.sqrt(m*n)))
        for _ in range(200):
            a=int(rng.integers(m+1)); b=int(rng.integers(n+1))
            idx=list(rng.choice(m,a,replace=False))+list(m+rng.choice(n,b,replace=False))
            A=D[:,idx]
            coef=np.linalg.lstsq(A,y,rcond=None)[0]
            got=float(np.linalg.norm(y-A@coef)**2)
            err=abs(got-float(risk(m,n,a,b)))
            max_error=max(max_error,err)
            assert err<1e-10
            checks['float_least_squares']+=1
            if len(idx) and b<n:
                low=np.linalg.eigvalsh(A.T@A)[0]
                assert low>=1-np.sqrt(b/n)-1e-12
                checks['conditioning']+=1
    example={'m':12,'n':4,'max_added':2,'lambda':'1/4',
        'sharp_threshold':str(F(12*(4-2),4*(12-2))),
        'old_objective':3,'new_objective':1,
        'deletion_cost_per_old_unit':1,
        'min_block_delta':str(min(risk(12,4,12-q,p)+F(1,4)*(p-q)
          for q in range(13) for p in range(3) if q or p))}
    result={'date':'2026-10-11','status':'All assertions passed',
        'exact_checks':checks,'max_float_lstsq_error':max_error,
        'example':example,'paths':paths,
        'runtime':{'python':platform.python_version(),'numpy':np.__version__},
        'scope':'Deterministic finite checks and independent least squares; no statistical confirmation or neural training.'}
    (OUT/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
    with (OUT/'path_barriers.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=['m','n','width','barrier_exact','barrier'])
        writer.writeheader()
        for row in paths: writer.writerow({k:v for k,v in row.items() if k!='path'})
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
