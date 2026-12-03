"""Round 22 original-row fit and independent three-way release ledger."""
import importlib.util
import json
import math
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;PRIOR=HERE.parents[1]/'round_21/prototype/a_fixture.py'
spec=importlib.util.spec_from_file_location('a_independent_fixture',PRIOR);a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a);old=a.old
L10,L20=math.log(10),math.log(20)
MATCHED=('unguarded','guarded','unguarded_no_fallback','guarded_no_fallback')
MODES=('base','warm_root','warm_tree','topology','immediate','original',*MATCHED,'root','bank')
GATED=('topology','original',*MATCHED,'root')
def alternatives(ti,tp,pi):
    return {m:('T' if ti>=L20 and (not m.startswith('guarded') or tp>=L10) else
               'P' if not m.endswith('no_fallback') and pi>=L20 else 'I') for m in MATCHED}

class Oracle(a.Oracle):
    def __init__(self,policy,preds=(0,1,2),width=3,warm=old.W):
        self.policy=policy;self.next_compare=None
        super().__init__('a_support' if policy in (*MATCHED,'original') else policy,preds,width,warm)
    def issue(self,t,q,m,x):
        v=super().issue(t,q,m,x);v['compare']=self.next_compare;self.next_compare=None
        return v
    def release(self,t,y,terminal):
        q,m,x,i,trial,p,ticket,idx,service=self.queue.pop(t);self.history.append((t,q,m,x,y.copy()))
        if ticket is None:return None,None
        stage=dict(t=t,origin=ticket['origin'],idx=idx,used=self.pending is ticket);self.progress.append(stage)
        if not stage['used']:return stage,None
        il,tl=a.loss(i,y),a.loss(trial,y);pl=None if p is None else a.loss(p,y)
        ti=float(np.sum(il-tl));tp=None if p is None else float(np.sum(pl-tl));pi=None if p is None else float(np.sum(il-pl))
        known=int(np.sum(np.isin(y[:,0],(0,1))))
        ticket['gain']+=ti;ticket['info']+=known;ticket['used'].append(t)
        split=ticket['action']=='split'
        if split:
            ticket['pg']+=tp;ticket['pi']=ticket.get('pi',0.)+pi
        cg=ticket['gain'];cp=ticket['pg'] if split else None;pc=ticket.get('pi')
        stage.update(gain=ti,tp=tp,pi=pi,cg=cg,cp=cp,pc=pc,info=ticket['info'],inc=float(il.sum()),trial=float(tl.sum()),parent=None if p is None else float(pl.sum()))
        limit=L20 if self.policy in MATCHED and split else L10
        n=len(ticket['used']);beyond=cg>=limit or cg<=-limit
        reason=('upper' if cg>=limit else 'lower' if cg<=-limit else 'horizon' if n==4 else
                'terminal_censored' if terminal and not any(z[6] is ticket for z in self.queue.values()) else None)
        if reason is None:return stage,None
        choices=None
        if split:
            if reason=='terminal_censored':choices=dict.fromkeys(MATCHED,'censored')
            elif abs(cg)<L20 and n<4:choices=dict.fromkeys(MATCHED,'censored' if terminal and n==len(ticket['sent']) else 'pending')
            else:choices=alternatives(cg,cp,pc)
        role=(choices[self.policy] if self.policy in MATCHED and split else 'T' if reason=='upper' else 'I')
        if reason=='terminal_censored':role='censored'
        install=not terminal and role in ('T','P')
        effective=self.last+1 if install else None
        event=dict(t=t,origin=ticket['origin'],reason=reason,installed=install,tail=terminal,sent=ticket['sent'][:],discard=ticket['sent'][n:],
                   I=ticket['S'],T=ticket['T'],P=ticket['parent'],ti=cg,tp=cp,pi=pc,edit=ticket['action'],info=ticket['info'],effective=effective,role=role,choices=choices)
        self.pending=None
        if install:self.tree=ticket['T'] if role=='T' else ticket['parent']
        if split and not terminal:
            self.next_compare=event
            if role=='T':self.new_service=dict(origin=ticket['origin'],parent=ticket['parent'])
        self.events.append(event);return stage,event

def run(policy,d,rows,preds=(0,1,2),width=3,warm=old.W):
    o=Oracle(policy,preds,width,warm);samples=[]
    for op,t,tail in old.clock(len(rows),d):
        q,m,x,y=rows[t]
        if op=='issue':
            v=o.issue(t,q,m,x)
            if t>=warm and (v['new'] is not None or v['compare']):samples.append(dict(t=t,I=v['tree'],T=v['new'],a=float(v['a'][0]),joint=v['p'][0].tolist()))
        else:o.release(t,y,tail)
    return o,dict(root=o.root,events=o.events,samples=samples)

def designed(profile,d=2):
    """Contrasting the last four warm panels with earlier ones leaves a nominated parent refit."""
    rows=[];warm=18;n=100
    for t in range(28):
        x=np.repeat([[0],[1]],n,axis=0);m=np.full(2*n,.50);q=np.tile([.22,.25,.29,.24],(2*n,1));y=np.zeros((2*n,2),int);y[:,1]=np.arange(2*n)%2
        if t<warm-5:fractions=(.08,.08)
        elif t<warm:fractions=(.61,.76) if profile=='same_forecasts' else (.61,.83)
        elif profile=='common':fractions=(.72,.72)
        elif profile=='growth':fractions=(.61,.83)
        elif profile=='reject':fractions=(.10,.10)
        elif profile=='same_forecasts':fractions=(.74,.74);x[:,0]=1
        elif profile in ('horizon_fallback','intermediate'):fractions=(.5,.5)
        elif profile=='empty':fractions=(.5,.5)
        else:raise ValueError(profile)
        for k,frac in enumerate(fractions):y[k*n:k*n+round(n*frac),0]=1
        if t>=warm:y[:,1]=-1
        if profile=='empty' and t>=warm:y[:]=-1
        if profile=='intermediate' and t>=warm:
            y[:]=-1;y[:7 if d==2 else 9,0]=1
        if profile=='horizon_fallback' and t>=warm:
            low,high,yl,yh=(16,11,11,6) if d==2 else (14,5,11,2)
            y[:]=-1;y[:low,0]=0;y[:yl,0]=1;y[n:n+high,0]=0;y[n:n+yh,0]=1
        rows.append((q,m,x,y))
    return rows

def boundary():
    below=lambda v:float(np.nextafter(v,0.))
    # A pure helper receives cumulative gains; direct numerical equality at a floating boundary is deliberate.
    return [(name,ti,tp,pi,alternatives(ti,tp,pi)) for name,ti,tp,pi in [
        ('both_at',L20,L10,L20-L10),('increment_below',L20,below(L10),L20-below(L10)),
        ('whole_below',below(L20),L10,below(L20)-L10),('parent_at_T_equals_P',L20,0.,L20),
        ('parent_below',below(L20),0.,below(L20)),('P_equals_I',L20,L20,0.),('negative_whole_parent_qualified',-L20,-2*L20,L20),
        ('standalone_parent_horizon',.4,.4-L20,L20)]]
def fixture():
    return dict(boundaries=boundary(),trajectories={str(d):{m:run(m,d,a.data())[1] for m in MODES} for d in (2,1)},
                targeted={k:{str(d):{m:run(m,d,designed(k,d),(0,),1,18)[1] for m in MATCHED} for d in (2,1)} for k in ('common','growth','reject','empty','horizon_fallback','same_forecasts')})
if __name__=='__main__':(HERE/'gate_fixture.json').write_text(json.dumps(fixture(),separators=(',',':'),allow_nan=False)+'\n')
