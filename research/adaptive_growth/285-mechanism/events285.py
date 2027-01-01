"""Second event count from the twelve old moment rows and original Gate bills."""
import json
from pathlib import Path
import numpy as np

OLD = Path('../221-mechanism')


def read(path):
    return np.genfromtxt(path,delimiter=',',names=True,dtype=None,encoding='utf8')


def match(a,b):
    assert np.max(abs(np.array(a)-b))<2e-12


def verify():
    panel = read('scores.csv')
    summary = read('example.csv')
    m = read(OLD/'policy.csv')
    m = m[m['kind']=='Gate']
    lines = read('../260-mechanism/lines.csv')
    lines = lines[lines['kind']=='Gate']
    prior = read(OLD/'panel.csv')
    bills = json.loads((OLD/'bills.json').read_text())['fixed_0_half_1']['Gate']
    coords = np.array([(x,y) for x in (1,3,5) for y in range(-x,x+1,2)])/5
    a,b = coords.T
    assert len(panel)==297 and len(summary)==3
    for i in range(1,100):
        j = max(i,100-i)
        r = m[m['score']==j]
        P,Q,U,V = [r[k] for k in 'PQUV']
        w = P+Q
        old = 2+w@((a*a+b*b)/2)-a@(U+V)-b@(U-V)
        hit = w[[0,3] if i>=50 else [1,4]].sum()
        band = 60<=i<=69
        current = panel[panel['score']==i]
        for row in current:
            mode = row['mode']
            buy = mode!='never'
            every = mode=='compulsory'
            query = 1 if every else hit if buy else 0
            change = hit if band and buy else 0
            neg = 0 if band else query
            fix = (1-hit) if every and band else 0
            x,y = r['new_pos'].copy(),r['new_neg'].copy()
            if buy and band:
                # Rebuild the alternative using only the four retained
                # opposite orbits for minus, even where Gate duplicated plus.
                use = np.ones(12,dtype=int)
                use[[2,6,7,8]] = -1
                q = lines[lines['score']==j]
                take = q[q['sign']==use[q['code']]]
                assert np.array_equal(take['code'],range(12))
                x,y = take['pos'],take['neg']
            red = 2+w@(y+j/100*(x-y))
            copy = 2+P@x+Q@y
            fee = .605+.02*r['ask'][0]+(4*query+change)*1e-6
            paid = 2*old+(red+copy)/2+fee
            match(list(row)[2:],[r['ask'][0],old,red,copy,query,neg,fix,change,fee,paid])
            if not buy:
                match(paid+2e-7,prior[i-1]['gate_upper'])
    for row in summary:
        v = panel[panel['mode']==row['mode']]
        assert np.array_equal(v['score'],range(1,100))
        match(list(row)[1:-1],[v[key].mean() for key in panel.dtype.names[2:]])
        if row['mode']=='never':
            fixed = 2*row['old_per_visit']+row['fees']
            match(bills,[fixed+row['new_redraw'],row['half'],fixed+row['new_copy']])
        assert abs(row['saving_micro']-1e6*(bills[1]-row['half']))<1e-8
    match(summary['old_per_visit'],summary[0]['old_per_visit'])
    print('297 sets of losses, prices and events matched including 99 original Gate bills')
    print('Ordered common example matches the published Gate at 0, half and full copying')
    print('Selective example outside charge and override rate',
          round(4*summary[1]['negative'],8),round(summary[1]['override'],8))


if __name__=='__main__':
    verify()
