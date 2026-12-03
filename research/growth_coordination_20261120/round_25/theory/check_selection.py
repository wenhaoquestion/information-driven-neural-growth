"""Finite retrospective-fit and original prospective-price examples for Round 25."""
from itertools import combinations, product
from math import exp, fsum, log, log1p
from pathlib import Path
import sys

import numpy as np


GRID=(-1.5,-1.,-.5,-.25,-.125,0.,.125,.25,.5,1.,1.5)
PREF=sorted(GRID,key=lambda d:(abs(d),d))
DOMAIN=tuple((x,z,w) for x,z in ((0,0),(1,0),(1,1)) for w in (0,1))
N=np.array((8,8,16,16,8,8))
X=np.repeat(DOMAIN,N,axis=0).astype(np.uint8)
Q=np.full((len(X),4),.25)
M=np.full(len(X),.5)
WARM=6
ROLES=('I','R','T','S0','S1')
HERE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True


def cells(axes,domain=DOMAIN):
    return tuple(tuple(x[j] for j in axes) for x in domain)


def rate(b,d):
    return b if d==0 else b/(b+(1-b)*np.exp(-d))


def fit(counts,aware):
    # Four identical warm issues at b=.5. An original numeric cell is unchanged when eligible.
    def one(axes):
        group=cells(axes)
        certified=sorted(set(group)) if aware else list(product((0,1),repeat=len(axes)))
        selected={}
        total=0.
        for key in certified:
            n=4*sum(int(s) for s,k in zip(N,group) if k==key)
            a=4*sum(int(s) for s,k in zip(counts,group) if k==key)
            if axes and n<8:
                return None
            losses={d:n*log1p(exp(d))-a*d+d*d/2 for d in GRID}
            best=min(PREF,key=losses.get)
            selected[key]=best
            total+=losses[best]
        return (total,len(certified),axes),tuple(selected.get(k,0.) for k in product((0,1),repeat=len(axes)))
    allfits={a:one(a) for size in range(3) for a in combinations(range(3),size)}
    key,offs=min(v for k,v in allfits.items() if k and v is not None)
    target=key[2]
    assert len(target)==2
    return {k:(v[0][2],v[1]) for k,v in
            [('I',((0.,1,()),(0.,))),('R',allfits[()]),('T',(key,offs)),
             ('S0',allfits[(target[0],)]),('S1',allfits[(target[1],)])]},key[0]


def predict(model,b,x=X):
    axes,offsets=model
    idx=np.zeros(len(x),int)
    for j in axes:
        idx=2*idx+x[:,j]
    return np.array([rate(p,offsets[i]) for i,p in zip(idx,b)])


def labels(counts):
    return np.concatenate([np.arange(i)<k for i,k in zip(N,counts)]).astype('i1')


def loglik(p,y):
    return float(np.log(p[y==1]).sum()+np.log1p(-p[y==0]).sum())


def disposition(g):
    passed=g[0]>=log(20) and np.all(g[1:4]>=log(10))
    return 'T' if passed else 'R' if g[4]>=log(20) else 'I'


def score(models,feedback,bank=None):
    ll={role:0. for role in ROLES}
    for t,y in enumerate(feedback):
        b=M if bank is None else bank[t]
        for role in ROLES:
            ll[role]+=loglik(predict(models[role],b),y)
    return np.array([ll['T']-ll[r] for r in ('I','R','S0','S1')]+[ll['R']-ll['I']])


def histogram_price(p_old,p_new,p_true):
    """Signed original-minus-aware held loss on 32 independent first-service A labels."""
    from math import comb
    n=N//2
    counts=np.array(list(product(*(range(int(k)+1) for k in n))))
    logw=np.array([sum(log(comb(int(nn),int(kk))) for nn,kk in zip(n,k)) for k in counts])
    mass=np.exp(logw+counts@np.log(p_true)+(n-counts)@np.log1p(-p_true))
    gain=counts@np.log(p_new/p_old)+(n-counts)@(np.log1p(-p_new)-np.log1p(-p_old))
    assert np.isclose(mass.sum(),1.)
    expected=float(gain@mass)
    mean=float(n@(p_true*np.log(p_new/p_old)+(1-p_true)*(np.log1p(-p_new)-np.log1p(-p_old))))
    assert abs(mean-expected)<1e-12
    return expected,float(mass[gain>1e-10].sum()),float(mass[gain< -1e-10].sum()),float(gain.min()),float(gain.max())


def observed_case(delay,true_index,native):
    counts=(1,4,12,15,1,4)
    both=[fit(counts,k) for k in (False,True)]
    models=[item[0] for item in both]
    shortlist=[(item['T'][0],price) for item,price in both]
    assert [name for name,_ in shortlist]==[(0,2),(0,1)]
    sys.path.insert(0,str(HERE.parents[1]/'round_22/prototype'))
    from gate_head import GateHead
    bank=GateHead(3,'bank',delay,WARM)
    heads=[native(3,'direct',delay,WARM,domain=dom) for dom in (None,DOMAIN)]
    answers=[None,None]
    feedback=[]
    bases=[]
    first_service=WARM+3+delay
    starts=np.cumsum(np.r_[0,N[:-1]])
    held=np.concatenate([np.arange(n)%2==1 for n in N])
    for t in range(first_service+1):
        if t>=delay:
            yy=feedback[t-delay]
            partner=np.arange(64)%2 if t-delay<WARM else np.full(64,-1)
            bank.release(t-delay,np.column_stack((yy,partner)))
            for arm,head in enumerate(heads):
                ev=head.release(t-delay,yy)
                if ev['review'] is not None:
                    answers[arm]=ev['review']
        pan=bank.issue(t,Q,X,m=M)
        b=pan.a_probabilities
        bases.append(b)
        for arm,head in enumerate(heads):
            p=head.issue(t,b,X,joint=pan.probabilities)
            if t==WARM:
                r=p.ranking
                assert r['attempted_candidates']==6 and r['eligible_candidates']==5+arm
                axes,idx=r['challenger_state']
                assert axes==models[arm]['T'][0]
                assert tuple(GRID[i] for i in idx)==models[arm]['T'][1]
                best=next(c for c in r['candidates'] if c['features']==axes)
                assert abs(best['objective']-shortlist[arm][1])<5e-10
            if t==first_service:
                ref=models[arm][answers[arm]['decision_role']]
                assert p.state==(ref[0],tuple(GRID.index(d) for d in ref[1]))
                assert np.max(np.abs(p.a_probabilities-predict(ref,b)))<2e-15
        if t<WARM:
            feedback.append(labels(counts))
            continue
        theta=predict(models[true_index]['T'],b)[starts]
        seen=np.rint((N//2)*theta).astype(int)
        # The visible outcomes are prescribed. The held cells never enter the bank or either gate.
        yy=np.concatenate([np.repeat(np.arange(n//2)<k,2) for n,k in zip(N,seen)]).astype('i1')
        yy[held]=-1
        feedback.append(yy)
    gains=[score(m,feedback[WARM:WARM+4],bases[WARM:WARM+4]) for m in models]
    chosen=[disposition(g) for g in gains]
    assert chosen==(['T','I'] if true_index==0 else ['I','T'])
    for i,r in enumerate(answers):
        assert r['decision_role']==chosen[i] and not r['terminal']
        assert r['effective_issue_id']==(first_service if chosen[i] in ('T','R') else None)
        cg=np.array([r['gains'][key] for key in ('ti','tr','ts0','ts1','ri')])
        assert np.max(abs(cg-gains[i]))<5e-12
    p=[predict(m[sel],bases[-1])[starts] for m,sel in zip(models,chosen)]
    prices=histogram_price(*p,p[true_index])
    assert prices[0]<0 if true_index==0 else prices[0]>0
    return shortlist,gains,chosen,prices


def alias():
    counts=(2,8,14)
    validation=(2,12,12)
    def choose(n,k):
        return min(PREF,key=lambda d:n*log1p(exp(d))-k*d+d*d/2)
    pairs=[tuple(choose(64,4*k) for k in counts)]*3
    stumps=[tuple(choose(64,4*counts[i]) if i==j else choose(128,4*(sum(counts)-counts[i]))
                  for j in range(3)) for i in range(3)]
    def ll(ds):
        return 4*fsum(k*d-16*log1p(exp(d)) for d,k in zip(ds,validation))
    gains=[ll(pairs[0])-ll(v) for v in [(0,0,0),*stumps]]
    assert pairs[0]==(-1.5,0.,1.5)
    assert gains[0]>=log(20) and gains[1]<log(10)
    assert min(gains[2:])>=log(10)
    return gains


def native_alias(native):
    x=np.repeat(np.eye(3,dtype=np.uint8),16,axis=0)
    m=np.full(len(x),.5)
    rates=lambda ns: np.concatenate([np.arange(16)<n for n in ns]).astype('i1')
    domain=np.eye(3,dtype=np.uint8)
    heads=[native(3,'direct',2,6,domain=domain,allowed_predicates=a) for a in ((0,1,2),(1,2))]
    choices=[]
    for t in range(12):
        if t>=2:
            yy=rates((2,8,14) if t-2<6 else (2,12,12))
            for h in heads:
                r=h.release(t-2,yy)
                if r['review']:
                    choices.append(r['review']['decision_role'])
        issued=[h.issue(t,m,x) for h in heads]
        if t==6:
            assert [p.ranking['challenger_state'][0] for p in issued]==[(0,1),(1,2)]
            np.testing.assert_array_equal(issued[0].role_a_probabilities['T'],issued[1].role_a_probabilities['T'])
            recs=[r for r in issued[0].ranking['candidates'] if len(r['features'])==2]
            assert issued[0].ranking['eligible_candidates']==6 and issued[0].ranking['eligible_distinct_partitions']==4
            assert len({r['partition_id'] for r in recs})==1
            assert len({r['objective'] for r in recs})==1
    assert choices==['I','T']
    return choices


def original_transitions():
    """Count first operational divergence using only already published controlled receipts."""
    from collections import Counter
    from hashlib import file_digest
    import gzip
    import json
    root=HERE.parent/'prototype/results'
    manifest=root/'controlled.json'
    with manifest.open('rb') as src:
        assert file_digest(src,'sha256').hexdigest()=='cce95995e84f09c1199dee1750e501b293ccd2f897e38659948ba2ae9b625f75'
    man=json.loads(manifest.read_text())
    assert man['seeds']==list(range(92500,92524))
    for stem,cohort in man['conditions'].items():
        gz=root/cohort['events']
        with gz.open('rb') as src:
            assert file_digest(src,'sha256').hexdigest()==man['event_ledgers'][gz.name]
        totals=Counter()
        branch_origins=[]
        with gzip.open(gz,'rt') as src:
            for sample,row in zip(cohort['seeds'],src,strict=True):
                r=json.loads(row)
                assert (r['seed'],r['law'],r['delay'])==(sample['seed'],cohort['law'],cohort['delay'])
                assert r['array_sha256']==sample['array_sha256']
                a,b=[r['policies'][n] for n in ('direct','domain_direct')]
                services=[{v['review_origin']:v for v in z['first_service']} for z in (a,b)]
                totals['seeds']+=1
                first=True
                for op0,op1,e0,e1 in zip(a['openings'],b['openings'],a['reviews'],b['reviews'],strict=True):
                    s=e0['origin']
                    assert s==e1['origin']==op0['block_id']==op1['block_id']
                    assert op0['incumbent_state']==op1['incumbent_state']
                    assert op0['refit_state']==op1['refit_state']
                    cmp=op1['comparison']
                    assert (cmp['four_cell_state'],cmp['domain_state'])==(op0['challenger_state'],op1['challenger_state'])
                    if e0['terminal']:
                        assert e1['terminal'] and e0['effective_issue'] is e1['effective_issue'] is None
                        break
                    v0,v1=[q[s] for q in services]
                    assert e0['post_state']==v0['state'] and e1['post_state']==v1['state']
                    assert v0['effective_issue']==v1['effective_issue']==s+3+cohort['delay']
                    new_nom=cmp['four_cell_state']!=cmp['domain_state']
                    if new_nom:
                        assert cmp['domain_state'][0]==[0,1]
                        assert cmp['domain_objective']<=cmp['four_cell_objective']+1e-10
                        if first:
                            totals['first_nom_different']+=1
                            totals['first_nom_same_served']+=int(v0['state']==v1['state'])
                            first=False
                    if v0['state']!=v1['state']:
                        assert new_nom
                        totals['first_different_service']+=1
                        totals[e0['decision_role']+'/'+e1['decision_role']]+=1
                        totals['first_different_hash']+=int(v0['forecast_hash']!=v1['forecast_hash'])
                        branch_origins.append(v0['effective_issue'])
                        break
                    assert v0['forecast_hash']==v1['forecast_hash']
                    totals['prior_different_nominee_equal_service']+=int(new_nom)
        print(stem,dict(totals),'first differing service IDs',sorted(branch_origins))


if __name__=='__main__':
    if sys.argv[1:]==['--registered']:
        original_transitions()
        sys.exit(0)
    sys.path.insert(0,str(HERE.parent/'prototype'))
    from domain_head import DomainHead
    for lag,idx in product((1,2),(0,1)):
        hist,gates,roles,price=observed_case(lag,idx,DomainHead)
        print('lag',lag,'generating candidate',idx,'rankings',hist,'decisions',roles)
        print('I/R/S0/S1 gains and R:I, old and aware',np.round(gates,6))
        print('first-service expected gain, positive and negative probability, min/max',price)
    grid_weight=sum(exp(-d*d/2) for d in GRID)
    print('weighted grid: one, three, four leaves',grid_weight,grid_weight**3,grid_weight**4)
    print('aliased partition versus incumbent and each one-hot stump',alias())
    print('native alias choices for all predicates, then B/C only',native_alias(DomainHead))
