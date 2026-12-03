"""Independent equations over actual raw witnesses. Future admitted smoke only.

Does not call numerics kernels. Audit arithmetic is separate engineering work,
not additional Journal epochs and not part of the frozen numerical proxy.
"""
import numpy as np
from journal_reader import need

KEYS=('w','b','v','c')

def materialize(raw,s):
    return {k:({q:raw.array(a).copy() for q,a in v.items()} if k in ('p','m','v','age') else raw.array(v).copy() if k in ('ids','born') else v) for k,v in s.items()}

def same(a,b,label):
    need(a.shape==b.shape and a.dtype==b.dtype and np.isfinite(a).all() and np.isfinite(b).all(),label+' shape/finite')
    need(np.allclose(a,b,rtol=1e-13,atol=1e-14),label+' numerical mismatch')

def forward(s,x,y):
    hidden=np.tanh(x@s['p']['w']+s['p']['b'])
    logits=hidden@s['p']['v']+s['p']['c']
    shifted=logits-logits.max(axis=1,keepdims=True)
    exp=np.exp(shifted)
    return hidden,exp/exp.sum(axis=1,keepdims=True),np.log(exp.sum(axis=1))-shifted[np.arange(len(y)),y],logits.argmax(1)==y

def check_update(raw,before,after,data,ids):
    s=materialize(raw,before); target=materialize(raw,after)
    x,y=data.x[ids],data.y[ids]
    hidden,residual,_,_=forward(s,x,y)
    residual[np.arange(len(y)),y]-=1;residual/=len(y)
    dh=(residual@s['p']['v'].T)*(1-hidden*hidden)
    grads=dict(w=x.T@dh,b=dh.sum(0),v=hidden.T@residual,c=residual.sum(0))
    mult=min(1.,5./max(float(np.sqrt(sum(np.sum(grads[k]*grads[k]) for k in KEYS))),1e-300))
    for k in KEYS:
        grad=grads[k]*mult
        m=.9*s['m'][k]+.1*grad
        v=.999*s['v'][k]+(.001*grad)*grad
        age=s['age'][k]+1
        p=s['p'][k]-(.003*(m/(1-.9**age)))/(np.sqrt(v/(1-.999**age))+1e-8)
        for group,value in [('p',p),('m',m),('v',v),('age',age)]:same(value,target[group][k],group+'/'+k)
    need(target['step']==s['step']+1 and target['next_id']==s['next_id'],'step/next_id audit')
    for k in ('ids','born'):need(np.array_equal(s[k],target[k]),'identity audit')

def audit(raw,utility,selected_metrics,data):
    selected=materialize(raw,utility['selected_state'])
    rng=np.random.default_rng(np.random.SeedSequence([17,1,8]))
    same(selected['p']['w'],rng.normal(0,1/np.sqrt(2),(2,8)),'initial w')
    same(selected['p']['v'],rng.normal(0,1/np.sqrt(8),(8,6)),'initial v')
    need(np.array_equal(selected['ids'],np.arange(8,dtype=np.int64)) and np.array_equal(selected['born'],np.zeros(8,dtype=np.int64)),'initial IDs/births')
    need(selected['step']==0 and selected['next_id']==8,'untrained initial metadata')
    for group in ('m','v','age'):
        for a in selected[group].values():need(not np.any(a),'initial optimizer zeros')
    for k in ('b','c'):need(not np.any(selected['p'][k]),'initial bias zeros')
    _,_,losses,correct=forward(selected,data.dev_x,data.dev_y)
    same(losses,raw.array(selected_metrics['losses']),'selected loss')
    need(np.array_equal(correct,raw.array(selected_metrics['correct'])),'selected correctness')
    streams=[raw.array(x['indices']) for x in utility['streams']]
    branches=[utility['continuation']]+utility['units']
    epochs=0;metrics=1
    for branch in branches:
        previous=branch['initial_state']
        if 'immediate_losses' in branch:
            _,_,losses,_=forward(materialize(raw,previous),data.dev_x,data.dev_y)
            same(losses,raw.array(branch['immediate_losses']),'immediate loss');metrics+=1
        for index,state in enumerate(branch['states']):
            check_update(raw,previous,state,data,streams[index]);previous=state;epochs+=1
        _,_,losses,_=forward(materialize(raw,previous),data.dev_x,data.dev_y)
        same(losses,raw.array(branch.get('recovered_losses',branch.get('losses'))),'terminal loss');metrics+=1
    need(epochs==18 and metrics==18,'audit complete branch coverage')
    return dict(independent_gradient_adam_checks=18,independent_metric_checks=18,
                tolerance=dict(rtol=1e-13,atol=1e-14),audit_arithmetic_separately_charged=True)
