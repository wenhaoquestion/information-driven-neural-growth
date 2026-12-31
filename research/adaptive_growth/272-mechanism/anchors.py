"""Shift old-code surpluses at two auxiliary query prices, in millionths."""
from pathlib import Path
import sys
import csv
import numpy as np
BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0,str(BASE/'245-mechanism'))
from anchor import Plan, OLD, BAND, curves, dense, compose, integral, axes

CREDIT,PRICE = -512,6144
MESH = 4096


def integrate(root,i,q,coarse,functions):
    p = i/100
    fit = Plan(root,p,'Score').fit(q)
    reference = np.ascontiguousarray(fit[6][:,2:])
    cuts,group,lines = [0],[0],[]
    for s in fit[8]:
        for value in (CREDIT,PRICE):
            for family in functions[:4]:
                raw,nodes = dense((p+s)/2,family)
                mask = (nodes[1:]>=p/2)&(nodes[:-1]<=(1+p)/2)
                assert nodes[:-1][mask].min()<=p/2 and nodes[1:][mask].max()>=(1+p)/2
                lines.append(compose(p,raw[mask])+value*1e-6)
                cuts.append(cuts[-1]+int(mask.sum()))
        group.append(cuts[-1])
    prices = np.ascontiguousarray(np.vstack(lines))
    assert prices.min()>-.61
    result = np.zeros(len(prices)+1)
    leaves = integral(root)(MESH,coarse,axes(MESH),p,q,reference,
                            np.array(group,dtype=np.int32),prices,result)
    maxima = np.maximum.reduceat(result[1:],cuts[:-1]).reshape(12,2,4)
    assert np.all(maxima[:,0]>=maxima[:,1])
    return leaves,result[0],maxima.transpose(1,2,0).ravel()


def build(root):
    functions = curves(OLD)
    with (OLD/'fine.csv').open() as f:
        sizes = {(int(r['p']),int(r['ask'])):int(r['price_mesh']) for r in csv.DictReader(f)}
    with (root/'anchors.csv').open('w') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow('score clue reference mesh terms price'.split()+
                   [f'{v}_{t}_{j}' for v in (CREDIT,PRICE) for t in
                    ('plus','minus','small','missing') for j in range(12)])
        for i in range(50,100):
            for q in (0,1):
                k = 1024 if i in BAND and q else sizes[i,q]
                terms,z,row = integrate(root,i,q,k,functions)
                w.writerow([i,q,k,MESH,terms,z,*row])
                f.flush()
            if i%5==4:
                print('Both clue decisions through',i,flush=True)


if __name__=='__main__':
    build(Path(sys.argv[1]))
