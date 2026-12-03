"""Enumerate all prospective label histories in one masked, moving-bank R24 review."""
from itertools import product
from math import ceil, comb, exp, log
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.dont_write_bytecode = True
sys.path.insert(0,str(HERE.parent/'prototype'))
sys.path.insert(0,str(ROOT/'round_22/prototype'))
import residual_fixture as fixture
from residual_head import ResidualHead
from gate_head import GateHead, predict_a

CELLS = np.array(list(product((0,1),repeat=2)),dtype=np.uint8)
X = np.repeat(CELLS,16,axis=0)
M = np.full(64,.5)
Q = np.full((64,4),.25)
BITS = np.array(list(product((0,1),repeat=4)),dtype=np.int8)
WARM = 6
ROLES = ('I','R','X','Z','T')


def warm_labels(counts):
    return np.concatenate([np.arange(16)<k for k in counts]).astype(np.int8)


def fitted(counts):
    y = warm_labels(counts)
    # At the first opening all four available historical issues are warm.
    table = fixture.fit_table([(j,M,X,y) for j in range(4)],2)
    assert fixture.choose(table,[(0,),(1,),(0,1)]).state[0] == (0,1)
    models = [fixture.ZERO]+[table[k].state for k in [(),(0,),(1,),(0,1)]]
    offsets = np.stack([np.asarray(ds)[fixture.cells(CELLS,ax)] for ax,ds in models])
    return models,offsets


def forecast_tree(counts,delay,mask_cells):
    """One bank prediction per prefix; future labels are never held fixed."""
    native = GateHead(2,'bank',delay,WARM)
    expert = np.stack([predict_a(e,np.full(4,.5),CELLS) for e in native.bank_entries])
    logp,logn = np.log(expert),np.log1p(-expert)
    warm_ll = logp@counts+logn@(16-np.array(counts))
    logprior = np.log(np.r_[.5,np.full(len(expert)-1,.5/(len(expert)-1))])
    # Four visible positions per block. Other original A and all B are withheld.
    fresh_ll = BITS@logp[:,mask_cells].T+(1-BITS)@logn[:,mask_cells].T
    history_ll = np.zeros((1,len(expert)))
    b_by_released = []
    for k in range(4):
        lg = logprior+(4-k)*warm_ll+history_ll
        w = np.exp(lg-lg.max(axis=1,keepdims=True))
        b_by_released.append((w/w.sum(axis=1,keepdims=True))@expert)
        if k < 3:
            history_ll = (history_ll[:,None,:]+fresh_ll[None,:,:]).reshape(-1,len(expert))
    return b_by_released


def enumerate_review(counts,delay,mask_cells=(0,1,2,3)):
    models,offsets = fitted(counts)
    bsets = forecast_tree(counts,delay,mask_cells)
    scores = np.zeros((1,len(ROLES)))
    for h in range(4):
        k = max(0,h-delay+1)
        bb = np.repeat(bsets[k],16**(h-k),axis=0)[:,mask_cells]
        eta = np.log(bb)-np.log1p(-bb)
        eta = eta[:,None,:]+offsets[None,:,mask_cells]
        assert eta.shape == (16**h,len(ROLES),4)
        lp = -np.logaddexp(0.,-eta)
        ln = -np.logaddexp(0.,eta)
        ll = np.einsum('hc,prc->phr',BITS,lp)+np.einsum('hc,prc->phr',1-BITS,ln)
        scores = (scores[:,None,:]+ll).reshape(-1,len(ROLES))
    masses = np.exp(scores)
    assert np.allclose(masses.sum(axis=0),1.,atol=1e-13,rtol=0)
    gate = scores[:,4,None]-scores[:,:4]
    passing = gate >= np.log([20,10,10,10])
    expand = passing.all(axis=1)
    fallback = ~expand & (scores[:,1]-scores[:,0]>=np.log(20))
    events = [expand,fallback,passing[:,:2].all(axis=1)]
    for j in (2,3):
        events.append(~passing[:,j] & np.delete(passing,j,axis=1).all(axis=1))
    probs = np.array([v.astype(float)@masses for v in events])
    assert probs[0,0] <= .05 and probs[0,1] <= .1
    assert all(probs[0,j] <= .1 for j in (2,3))
    assert probs[0,0]+probs[1,0] <= .1
    for j,th in enumerate((20,10,10,10)):
        # Exact likelihood change of measure on the finite observed path.
        assert np.allclose(masses[:,j]*np.exp(gate[:,j]),masses[:,4],atol=1e-16)
        assert probs[0,j] <= probs[0,4]/th+1e-14
    return models,probs,passing,scores,bsets


def waiting_cost(counts,delay,bsets,scores):
    _,offsets=fitted(counts)
    # Compute the expected stale price on 15 assessor-only cases per input cell.
    mass=np.exp(scores[:,4])
    per_issue=[]
    for h in range(3+delay):
        k=max(0,h-delay+1)
        prefix_mass=mass.reshape(16**k,-1).sum(axis=1)
        b=bsets[k]
        pt=fixture.sigmoid_bank(b,offsets[-1])
        kl=pt*np.log(pt/b)+(1-pt)*(np.log1p(-pt)-np.log1p(-b))
        per_issue.append(float(prefix_mass @ (15*kl.sum(axis=1))))
    return per_issue


def prefix_gains(counts,delay,bsets,bits):
    _,offsets=fitted(counts)
    ll=np.zeros(len(ROLES))
    stages=[]
    for h in range(4):
        k=max(0,h-delay+1)
        b=bsets[k][int(bits[:4*k] or '0',2)]
        p=fixture.sigmoid_bank(b[None,:],offsets)
        y=np.array([int(v) for v in bits[4*h:4*(h+1)]])
        ll+=np.where(y,np.log(p),np.log1p(-p)).sum(axis=1)
        stages.append(ll[4]-ll[:4])
    return np.array(stages)


def sample_native(counts,delay,bsets,scores,bits):
    bank = GateHead(2,'bank',delay,WARM)
    runner = ResidualHead(2,'direct',delay,WARM)
    index = int(bits,2)
    masks = np.arange(0,64,16)
    labels = np.full((4,64,2),-1,dtype=np.int8)
    labels[:,masks,0] = np.array([int(v) for v in bits]).reshape(4,4)
    warm = np.column_stack((warm_labels(counts),np.arange(64)%2)).astype(np.int8)
    errors = []
    review = None
    for t in range(WARM+4+delay):
        r = t-delay
        if r >= 0:
            yy = warm if r<WARM else labels[r-WARM]
            bank.release(r,yy)
            rec = runner.release(r,yy)
            if rec['review'] is not None:
                review = rec['review']
        panel = bank.issue(t,Q,X,m=M)
        if t<WARM:
            np.testing.assert_array_equal(panel.a_probabilities,M)
        h = t-WARM
        if 0 <= h < 4:
            k = max(0,h-delay+1)
            ident = int(bits[:4*k] or '0',2)
            errors.append(np.max(np.abs(panel.a_probabilities[masks]-bsets[k][ident])))
        out = runner.issue(t,panel.a_probabilities,X,joint=panel.probabilities)
        if t==WARM:
            assert out.ranking['challenger_state'][0] == (0,1)
    assert max(errors)<2e-14
    assert review is not None
    assert review['effective_issue_id'] in (None,WARM+3+delay)
    assert review['panels_used']==4 and review['cumulative_known_a']==16
    expected=np.r_[scores[index,4]-scores[index,:4],scores[index,1]-scores[index,0]]
    real=np.array([review['gains'][key] for key in ('ti','tr','ts0','ts1','ri')])
    assert np.max(np.abs(expected-real))<2e-12
    expected_role=fixture.decision(*expected[:2],expected[2:4],expected[4]).replace('P','R')
    assert review['decision_role']==expected_role
    errors.append(np.max(np.abs(expected-real)))
    return max(errors)


def schedule(warm,count,delay,change=None):
    end=warm+count
    starts=list(range(warm,end,3+delay))
    served=[s+3+delay for s in starts if s+3+delay<end]
    checked=sum(min(4,end-s) for s in starts)
    out=(len(starts),len(served),checked,count-checked,min(4,end-starts[-1]))
    if change is not None:
        overlap=next(s for s in starts if s+3>=change)
        all_new=next(s for s in starts if s>=change)
        all_fit=next(s for s in starts if s-delay-3>=change)
        return out,(overlap,all_new,all_fit)
    return out


def flat_bank_mask_witness():
    win=log(2/(1+exp(-1.5)))
    cutoff=ceil(log(20)/win)
    biased=sum(comb(16,k) for k in range(cutoff,17))/2**16
    assert cutoff==7 and biased==.7727508544921875
    parity=warm_labels((14,2,2,14))
    fits=fixture.fit_table([(j,M,X,parity) for j in range(4)],2)
    assert fits[(0,1)].state[1]==(1.5,-1.5,-1.5,1.5)
    assert all(all(v==0 for v in fits[key].state[1]) for key in [(),(0,),(1,)])
    return cutoff,biased


if __name__=='__main__':
    counts=(2,14,14,14)
    for d in (1,2):
        models,p,hits,scores,bsets=enumerate_review(counts,d)
        assert models[-1][1]==(-1.5,1.5,1.5,1.5)
        both=p[2]-p[0]-p[3]-p[4]
        assert min(both)>0 and min(p[1])>0
        margins=np.abs(scores[:,4,None]-scores[:,:4]-np.log([20,10,10,10])).min()
        assert margins>1e-7
        masks_p=enumerate_review(counts,d,(3,3,3,3))[1]
        assert np.all(masks_p[0]==0)
        err=0.
        for bits in ('0111'*4,'0111'*3+'0011','0111'*3+'0101','1111'*4,'0000'*4):
            err=max(err,sample_native(counts,d,bsets,scores,bits))
        print('delay',d,'moving-bank issue/native residual gain maximum absolute error',err,
              'minimum structural boundary separation',margins)
        print('masses under I,R,X,Z,T; rows admit, fallback, pass I+R, only X veto, only Z veto, both veto')
        print(np.array2string(np.vstack((p,both)),precision=9))
        i=int('0111011101110011',2)
        assert list(hits[i])==[True,True,False,True]
        prog=prefix_gains(counts,d,bsets,'0111011101110011')
        assert np.allclose(prog[-1],scores[i,4]-scores[i,:4])
        assert np.all(prog[2]>=np.log([20,10,10,10]))
        print('X-only veto, stage three and final gains',prog[2:])
        cost=waiting_cost(counts,d,bsets,scores)
        print('oracle wait price on 60 unobserved rows per issue, per issue and total',cost,sum(cost))
        print('schedule: openings, in-window decisions, validation issues, unpriced tail issues, last panels; '
              'then first change-overlap/new-validation/new-fit openings')
        print('controlled',schedule(24,192,d,56),'field',schedule(24,24,d))
    assert schedule(24,192,2,56)==((39,38,154,38,2),(54,59,64))
    assert schedule(24,192,1,56)==((48,47,192,0,4),(56,56,60))
    assert schedule(24,24,2)==(5,4,20,4,4)
    assert schedule(24,24,1)==(6,5,24,0,4)
    print('outcome-selected mask cutoff and probability',flat_bank_mask_witness())
