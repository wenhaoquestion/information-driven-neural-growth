"""Numerical illustration only. Reuse the original Gate old fit on all 99 scores."""
from outside import csv, Path, sys, F, HERE, FEES, setup, MIC, N
from rates import feasible, FLIP
from example285 import EPS, moments, episode, TYPES


def choose(i,m,lines):
    # Count in the original orientation, even on scores below half.
    j = max(i,100-i)
    delta = [F(0),F(0)]
    for k,(a,b) in enumerate(TYPES):
        h = TYPES.index((a,b if i>=50 else -b))
        group = int(h in (2,6,7))
        P,Q,_,_ = m[j,k]
        left = (P+(P+Q)*F(j,100))/2
        x,y = lines[j,k,1]
        u,v = lines[j,k,-1]
        delta[group] += left*(u-x)+(P+Q-left)*(v-y)
    minus = [int(t<0 and 15<=i<=85) for t in delta]
    original = F(0)
    if j<=63:
        for k,(a,b) in enumerate(TYPES):
            if b<0:
                P,Q,_,_ = m[j,k]
                left = (P+(P+Q)*F(j,100))/2
                x,y = lines[j,k,1]
                u,v = lines[j,k,-1]
                original += left*(u-x)+(P+Q-left)*(v-y)
    return minus,(sum(t*use for t,use in zip(delta,minus))-original)/EPS


def run(root):
    d,*_ = setup(FEES)
    gate = feasible(HERE.parent/'260-mechanism',d)
    m,lines = moments()
    results = []
    with (root/'illustration.csv').open('w') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(['i','minus0','minus1','selective','no_query','mix','compulsory'])
        for i in range(1,100):
            j = max(i,100-i)
            minus,other = choose(i,m,lines)
            # Cross-check the alternative against the signed affine forms.
            x = [n if k in (2,6,7) else 0 for k,n in enumerate(N.tolist())]
            if i<50:
                x = [x[k] for k in FLIP]
            b,v = gate[j]
            left = sum(a*c for a,c in zip(x,v))
            right = sum(a*c for a,c in zip(N.tolist(),v))-left
            bill = b+min(0,left)+min(0,right) if 15<=i<=85 else b
            assert abs(other-F(bill-d.gate[j],MIC))<F('1e-30')
            original,sel,comp = [episode(m,lines,i,s)[-1] for s in ('never','selective','compulsory')]
            buy = (sel-original)/EPS
            mix = (9*buy+other)/10
            results.append([buy,other,mix,(comp-original)/EPS])
            out.writerow([i,*minus,*map(float,results[-1])])
    print('Nominal millionths versus one fixed Gate. Selective, no query, mixture, compulsory')
    means = [sum(col)/99 for col in zip(*results)]
    for label,vals in [('Saving',[-x for x in means]),('Excess 70',results[69]),('Excess 86',results[85])]:
        print(label,*[round(float(x),7) for x in vals])
    assert -means[2]>F('.04') and results[69][2]<0<results[85][2]
    print('Scores with positive excess in mixture',sum(r[2]>0 for r in results))


if __name__=='__main__':
    run(Path(sys.argv[1]))
