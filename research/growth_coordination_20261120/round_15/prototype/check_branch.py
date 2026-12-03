"""Compare original S/K/T forecasts, settled decisions, and post-release service to the frozen fixture."""
import json
from pathlib import Path
import numpy as np
from gate_head import GateHead

HERE=Path(__file__).resolve().parent


def unpack(r):
    y=np.array([1.]*r['ones']+[0.]*r['zeros']+[np.nan]*r['missing'])
    return np.full(len(y),r['q']),np.ones((len(y),2),dtype=np.int8),y


def main():
    f=json.loads((HERE/'branch_fixture.json').read_text())
    counts=dict(tests=0,reviews=0,terminal_qualifications=0,live_fallbacks=0)
    maxima=dict(forecast=0.,loss=0.,gain=0.)
    def near(x,y,key):
        err=float(np.max(abs(np.asarray(x)-y),initial=0))
        maxima[key]=max(maxima[key],err)
        assert err<3e-12,(err,key)
    warm=list(map(unpack,f['warm']));w=len(warm)
    for ds,clk in f['clocks'].items():
        d=int(ds)
        for c in clk['cases'].values():
            test=unpack(c['row']); extra=unpack(dict(q=.61,ones=2,zeros=2,missing=1))
            for mode,branch in c['branches'].items():
                for terminal in (False,True):
                    counts['tests']+=1
                    h=GateHead(2,mode,d,w,allowed_pairs=[(0,1)])
                    panels=warm+[test]+([extra]*d if not terminal else [])
                    def release(t,final):
                        rec=h.release(t,panels[t][2],terminal=final)
                        r=rec['review']
                        if t!=w:return
                        counts['reviews']+=1
                        assert r['decision_branch']==branch['decision']
                        for key in ('S','K','T'):
                            name={'S':'incumbent_loss','K':'cut_loss','T':'challenger_loss'}[key]
                            near(r[name],c['L_'+key],'loss')
                        for name in ('st','sk','kt'):near(r['gain_'+name],c['G_'+name.upper()],'gain')
                        assert tuple(r['cut_state'])==() and tuple(r['incumbent_state'])==(4,) and tuple(r['challenger_state'])==(1,)
                        depart=branch['decision']!='S'
                        assert bool(r['qualified'])==depart and bool(r['installed'])==(depart and not final)
                        assert tuple(r['result_state'])==tuple(branch['terminal_state' if final else 'ordinary_state'])
                        if final:counts['terminal_qualifications']+=int(depart)
                        if not final:counts['live_fallbacks']+=int(branch['decision']=='K')
                    for t,(q,z,y) in enumerate(panels):
                        if t>=d:release(t-d,False)
                        b=q.copy();x=z.copy()
                        p=h.issue(t,b,x);b.fill(.03);x.fill(-1)
                        if t==w:
                            assert p.anchor_id==clk['A'] and tuple(p.served_state)==(4,) and tuple(p.challenger_state)==(1,) and tuple(p.cut_state)==()
                            near(p.probabilities,c['p_S'],'forecast')
                            near(p.shadow_probabilities,c['p_T'],'forecast')
                            near(p.cut_probabilities,c['p_K'],'forecast')
                        if t==w+d:
                            assert tuple(p.served_state)==tuple(branch['ordinary_state'])
                    for t in range(len(panels)-d,len(panels)):
                        release(t,True)
    print(json.dumps(dict(status='PASS',counts=counts,maximum_absolute_error=maxima),indent=2))


if __name__=='__main__':main()
