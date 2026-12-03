"""Small NumPy soft-trained / genuinely hard-routed two-expert reference."""
import os
for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[name]='1'
import hashlib
import time
import numpy as np

NAMESPACE='P09_F1_CONDITIONAL_COST_v1'
CONDITIONS=('shared','clear','ambiguous')
METHODS=('learned','frozen','dense_total','dense_active')

def seed(index,name):
    return int.from_bytes(hashlib.sha256(f'{NAMESPACE}/{index}/{name}'.encode()).digest()[:8],'little')

def sigmoid(v):
    return 1/(1+np.exp(-np.clip(v,-40,40)))

def dataset(index,condition):
    rng=np.random.default_rng(seed(index,'data'))
    z=rng.normal(size=(2816,8)); q,_=np.linalg.qr(rng.normal(size=(8,8))); x=z@q.T
    targets=[]
    for _ in range(2):
        w=rng.normal(scale=1.5/np.sqrt(7),size=(7,8)); b=rng.normal(scale=.2,size=8)
        a=rng.normal(scale=1/np.sqrt(8),size=8); targets.append(np.tanh(z[:,1:]@w+b)@a)
    u=rng.uniform(size=len(z)); noise=rng.normal(size=len(z))
    p=sigmoid((6. if condition=='clear' else 1.)*z[:,0])
    g0,g1=targets
    if condition=='shared':g1=g0.copy()
    group=u<p; clean=np.where(group,g1,g0)
    center=float(clean[:512].mean()); scale=float(clean[:512].std())
    g0=(g0-center)/scale; g1=(g1-center)/scale
    y=(clean-center)/scale+.05*noise
    mu=(1-p)*g0+p*g1; oracle=np.where(p>=.5,g1,g0)
    variance=p*(1-p)*(g1-g0)**2+.05**2
    data={'train_x':x[:512], 'train_y':y[:512], 'val_x':x[512:768], 'val_y':y[512:768],
          'test_x':x[768:], 'test_y':y[768:]}
    diagnostics={'center':center,'scale':scale,'noise_variance':.0025,
                 'bayes_expected_mse_test_x':float(variance[768:].mean()),
                 'bayes_empirical_mse_test':float(np.mean((mu[768:]-y[768:])**2)),
                 'oracle_hard_teacher_expected_mse_test_x':float(np.mean(variance[768:]+(oracle[768:]-mu[768:])**2)),
                 'oracle_hard_teacher_empirical_mse_test':float(np.mean((oracle[768:]-y[768:])**2)),
                 'latent_test_fraction':float(group[768:].mean()),'normalized_noisy_train_variance':float(y[:512].var())}
    return data,diagnostics

def augment(x):return np.column_stack((x,np.ones(len(x))))

class Expert:
    def __init__(self,index,width,label):
        r=np.random.default_rng(seed(index,label)); self.w=r.normal(scale=1/np.sqrt(8),size=(9,width)); self.w[-1]=0
        self.a=r.normal(scale=.1/np.sqrt(width),size=width); self.c=np.zeros(1)
    def params(self):return [self.w,self.a,self.c]
    def forward(self,z):return np.tanh(z@self.w)@self.a+self.c[0]
    def cached(self,z):
        h=np.tanh(z@self.w);return h@self.a+self.c[0],h
    def backward(self,z,h,g):return [z.T@((g[:,None]*self.a)*(1-h*h)),h.T@g,np.array([g.sum()])]

class Network:
    def __init__(self,index,method):
        self.method=method;self.is_moe=method in ('learned','frozen')
        if self.is_moe:
            self.experts=[Expert(index,64,f'expert{j}') for j in range(2)]
            r=np.random.default_rng(seed(index,'router')); direction=r.normal(size=8);direction/=np.linalg.norm(direction)
            self.router=np.r_[direction,0.]
        else:
            self.experts=[Expert(index,129 if method.startswith('dense_total') else 65,'dense_initial')]
            self.router=None
        self.m=[np.zeros_like(p) for p in self.trainable()];self.v=[np.zeros_like(p) for p in self.trainable()];self.step=0
    def trainable(self):
        ps=[p for e in self.experts for p in e.params()]
        return ps+([self.router] if self.method=='learned' else [])
    def parameter_count(self):return sum(p.size for e in self.experts for p in e.params())+(9 if self.is_moe else 0)
    def soft(self,x):
        z=augment(x)
        if not self.is_moe:return self.experts[0].forward(z)
        p=sigmoid(z@self.router);return (1-p)*self.experts[0].forward(z)+p*self.experts[1].forward(z)
    def hard(self,x,spy=None):
        z=augment(x)
        if not self.is_moe:return self.experts[0].forward(z)
        # sign(logit) equals p>=.5; no sigmoid or unselected expert execution needed.
        choice=z@self.router>=0;out=np.empty(len(x))
        for j in range(2):
            ids=np.flatnonzero(choice==j)
            if len(ids):
                if spy is not None:spy.append({'expert':j,'rows':ids.tolist()})
                out[ids]=self.experts[j].forward(z[ids])
        return out
    def breakdown(self,x):
        t0=time.perf_counter_ns();z=augment(x);choice=z@self.router>=0;t1=time.perf_counter_ns()
        groups=[np.flatnonzero(choice==j) for j in range(2)];gather=[z[ids] for ids in groups];t2=time.perf_counter_ns()
        values=[self.experts[j].forward(gather[j]) if len(groups[j]) else None for j in range(2)];t3=time.perf_counter_ns()
        out=np.empty(len(x))
        for j in range(2):
            if len(groups[j]):out[groups[j]]=values[j]
        t4=time.perf_counter_ns()
        return {'route_augment_ns':t1-t0,'group_gather_ns':t2-t1,'experts_ns':t3-t2,'assemble_ns':t4-t3,
                'instrumented_total_ns':t4-t0,'loads':[len(g) for g in groups],'expert_calls':sum(len(g)>0 for g in groups)}
    def gradients(self,x,y):
        z=augment(x)
        if not self.is_moe:
            pred,h=self.experts[0].cached(z);g=2*(pred-y)/len(y)
            return self.experts[0].backward(z,h,g),None
        e0,h0=self.experts[0].cached(z);e1,h1=self.experts[1].cached(z);p=sigmoid(z@self.router)
        g=2*((1-p)*e0+p*e1-y)/len(y)
        gs=self.experts[0].backward(z,h0,g*(1-p))+self.experts[1].backward(z,h1,g*p)
        if self.method=='learned':
            gr=z.T@(g*(e1-e0)*p*(1-p));gs.append(gr);norm=float(np.linalg.norm(gr))
        else:norm=None
        return gs,norm
    def update(self,x,y,lr):
        gs,norm=self.gradients(x,y);self.step+=1
        for i,(p,g) in enumerate(zip(self.trainable(),gs)):
            self.m[i]*=.9;self.m[i]+=.1*g;self.v[i]*=.999;self.v[i]+=.001*g*g
            p-=lr*(self.m[i]/(1-.9**self.step))/(np.sqrt(self.v[i]/(1-.999**self.step))+1e-8)
        return norm
    def state(self):
        d={f'expert{j}_{name}':value for j,e in enumerate(self.experts) for name,value in zip(('w','a','c'),e.params())}
        if self.is_moe:d['router']=self.router
        for i in range(len(self.m)):d[f'adam_m{i}']=self.m[i];d[f'adam_v{i}']=self.v[i]
        d['step']=np.array(self.step)
        return d
    def load(self,path):
        with np.load(path) as d:
            for j,e in enumerate(self.experts):
                for name,p in zip(('w','a','c'),e.params()):p[:]=d[f'expert{j}_{name}']
            if self.is_moe:self.router[:]=d['router']
        return self

def metrics(net,x,y):
    soft=net.soft(x);hard=net.hard(x) if net.is_moe else soft
    out={'soft_mse':float(np.mean((soft-y)**2)),'hard_mse':float(np.mean((hard-y)**2)),
         'soft_hard_prediction_mse':float(np.mean((soft-hard)**2))}
    if net.is_moe:
        p=sigmoid(augment(x)@net.router);loads=np.bincount((p>=.5).astype(int),minlength=2)
        out.update(hard_loads=loads.tolist(),mean_soft_route_probability=float(p.mean()),router_norm=float(np.linalg.norm(net.router)))
    return out

def mechanism_checks():
    d,_=dataset(0,'shared');x=d['train_x'][:13];y=d['train_y'][:13];net=Network(0,'learned')
    gs,norm=net.gradients(x,y);errors=[]
    for i,coord in ((0,(2,1)),(1,(3,)),(3,(4,2)),(6,(0,)),(6,(8,))):
        p=net.trainable()[i];old=p[coord];eps=1e-6
        p[coord]=old+eps;plus=np.mean((net.soft(x)-y)**2)
        p[coord]=old-eps;minus=np.mean((net.soft(x)-y)**2);p[coord]=old
        errors.append(float(abs((plus-minus)/(2*eps)-gs[i][coord])))
    assert max(errors)<1e-6 and norm>1e-10
    net.router[:]=0;net.router[0]=1
    allone=np.ones((7,8));spy=[];net.hard(allone,spy)
    assert len(spy)==1 and spy[0]['expert']==1 and spy[0]['rows']==list(range(7))
    mixed=allone.copy();mixed[:3,0]=-1;spy2=[];actual=net.hard(mixed,spy2)
    assert sorted(i for call in spy2 for i in call['rows'])==list(range(7))
    for call in spy2:assert all((mixed[i,0]>=0)==call['expert'] for i in call['rows'])
    z=augment(mixed);expected=np.where(mixed[:,0]>=0,net.experts[1].forward(z),net.experts[0].forward(z))
    assert np.max(abs(actual-expected))<1e-12
    frozen=Network(0,'frozen');learned=Network(0,'learned')
    assert all(np.array_equal(a,b) for a,b in zip(frozen.trainable(),learned.trainable()[:6]))
    assert np.array_equal(frozen.router,learned.router)
    return {'max_gradient_abs_error':max(errors),'task_router_gradient_norm':norm,'all_one_spy':spy,'mixed_spy':spy2,
            'hard_vs_dense_mask_reference_max_error':float(np.max(abs(actual-expected))),
            'parameters':{m:Network(0,m).parameter_count() for m in METHODS}}
