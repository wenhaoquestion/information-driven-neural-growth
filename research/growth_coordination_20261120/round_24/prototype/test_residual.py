"""Compare original native residual issues against a literal known-A fit and release oracle."""
from collections import Counter
import hashlib
import json
import unittest
import numpy as np
import residual_fixture as f
HERE=f.HERE;COUNT=Counter()
def eq(x,y):assert x==y,(x,y)
def canon(st):return None if st is None else (tuple(st[0]),tuple(st[1]))
def match(actual,expected):eq(canon(actual),f.index_state(expected))
def near(x,y,t=2e-10):
    if y is None:eq(x,None)
    else:np.testing.assert_allclose(x,y,rtol=0,atol=t)
def check_fit(entry,fit,required):
    eq(tuple(entry['features']),fit.state[0]);eq(tuple(entry['cell_counts']),fit.counts)
    if required and not fit.eligible():
        for k in ('state','data_loss','penalty','objective'):eq(entry[k],None)
    else:
        match(entry['state'],fit.state);pen=sum(d*d/2 for d in fit.state[1]);near(entry['data_loss'],fit.value-pen);near(entry['penalty'],pen);near(entry['objective'],fit.value)

def targets(mode,inc,table):
    axes=inc[0]
    if mode=='immediate_stump':return {t for t in table if len(t)==1}
    if mode=='immediate_pair':return {t for t in table if len(t)==2}
    if mode=='global' or len(axes)==2:return set()
    if len(axes)==1:return {t for t in table if len(t)==2 and axes[0] in t}
    return {t for t in table if len(t)==1 or mode=='direct' and len(t)==2}

def check(profile,mode,d,rows=None,w=5):
    from residual_head import ResidualHead
    rows=f.data(profile) if rows is None else rows;ref=f.Oracle(rows[0][2].shape[1],mode,d,w)
    h=ResidualHead(ref.width,mode,d,w);samples=[];originals=[]
    for op,t,tail in f.clock(len(rows),d):
        q,b,x,y=rows[t]
        if op=='issue':
            old=ref.state;r=ref.issue(t,q,b,x);qqu,bb,xx=q.copy(),b.copy(),x.copy()
            p=h.issue(t,bb,xx,joint=qqu);bb[:]=.31;xx[:]=0;qqu[:]=.25
            near(p.a_probabilities,r['a'],2e-15);near(p.probabilities,r['q'],2e-15);match(p.state,ref.state)
            if all(v==0 for v in ref.state[1]):eq(p.a_probabilities.tobytes(),b.tobytes())
            eq(set(p.role_states),set(r['roles']))
            for k,s in r['roles'].items():
                match(p.role_states[k],s);near(p.role_a_probabilities[k],r['prob'][k],2e-15);near(p.role_probabilities[k],f.lift(q,r['prob'][k]),2e-15)
            auth=ref.ticket is not None and t-ref.ticket['origin']<4
            eq(p.review_origin,ref.ticket['origin'] if auth else None);eq(p.shadow_index,t-ref.ticket['origin']+1 if auth else None)
            eq(p.pending_review_block,ref.ticket['origin'] if ref.ticket else None)
            if ref.fit_at_open is None:eq(p.ranking,None)
            else:
                rr=p.ranking;table=ref.fit_at_open;match(rr['incumbent_state'],old);match(rr['selected_state'],ref.state);eq(list(rr['history_block_ids']),ref.opens[t]['history'])
                actual={tuple(z['features']) for z in rr['candidates']};wanted=targets(mode,old,table);eq(actual,wanted)
                for z in rr['candidates']:check_fit(z,table[tuple(z['features'])],True);COUNT['explicit_topologies_compared']+=1
                for z in (rr['refit'],*rr['nested'].values()):
                    if z is not None:check_fit(z,table[tuple(z['features'])],False)
                best=f.choose(table,wanted);match(rr['challenger_state'],best.state if best else None)
            if t in (w,w+3,w+4,w+3+d,len(rows)-1):samples.append(dict(t=t,state=ref.state,a=r['a'][::max(len(x)//4,1)].tolist()))
            originals.append((p.a_probabilities,p.a_probabilities.tobytes()))
        else:
            st,e=ref.release(t,y,tail);z=h.release(t,y,terminal=tail)
            eq(z['known_a_count'],int(np.isin(y,(0,1)).sum()));eq(z['a_zero_count'],int((y==0).sum()))
            eq(st is None,z['progress'] is None);eq(e is None,z['review'] is None)
            if st:
                g=z['progress'];eq(g['origin'],st['origin']);eq(g['shadow_index'],st['used'])
                for k,val in st['loss'].items():
                    near(g['role_losses'][k],val);near(g['cumulative_role_losses'][k],st['cumulative'][k])
                COUNT['original_stages']+=1
            if e:
                g=z['review'];eq((g['origin'],g['block_id'],g['terminal']),(e['origin'],e['decisive'],e['terminal']))
                eq(g['reason'],'four_releases' if e['full'] else 'terminal_censored');eq(g['decision_role'],e['role']);eq(g['installed_role'],e['installed']);eq(g['effective_issue_id'],e['effective']);match(g['post_state'],e['post'])
                for k,val in e['gains'].items():near(g['gains'][k],val)
                if e['full']:
                    vet=[k for k,n in [('ti',f.U20),('tr',f.U10),('ts0',f.U10),('ts1',f.U10)] if e['gains'][k] is not None and e['gains'][k]<n]
                    eq(tuple(g['vetoes']),tuple(vet))
                COUNT['decision_'+e['role']]+=1
                if e['terminal'] and e['role'] in ('T','R'):COUNT['terminal_qualified']+=1
    assert all(arr.tobytes()==raw for arr,raw in originals)
    return dict(openings=list(ref.opens.values()),closures=ref.closes,samples=samples)
class Tests(unittest.TestCase):
    def test_native(self):
        doc=json.loads((HERE/'residual_fixture.json').read_text())
        for profile,byclock in doc.items():
            for d in (2,1):
                for mode in f.MODES:
                    z=check(profile,mode,d);eq(json.loads(json.dumps(z)),byclock[str(d)][mode])
                first=byclock[str(d)]['direct']['closures'][0]
                if profile.startswith('veto'):
                    which,other=('ts0','ts1') if profile=='veto_x' else ('ts1','ts0')
                    assert first['gains']['ti']>f.U20 and min(first['gains']['tr'],first['gains'][other])>f.U10 and first['gains'][which]<f.U10
                elif profile=='support':eq(len(byclock[str(d)]['direct']['openings'][0]['roles']['T'][0]),2 if d==2 else 1)
                elif profile=='exact_tie':eq(byclock[str(d)]['direct']['openings'][0]['roles']['T'][0],[0])
                elif profile=='shrinkage':eq(byclock[str(d)]['global']['openings'][0]['roles']['R'][1],[.5])
    def test_terminal(self):
        for d in (2,1):
            for profile,role in [('parity','T'),('fallback','R')]:
                for n,expected in [(8,'censored'),(9,role)]:
                    e=check(profile,'direct',d,f.data(profile,blocks=n))['closures'][0]
                    eq(e['terminal'],True);eq(e['role'],expected);eq(e['installed'],None);eq(e['effective'],None)
    def test_inclusive(self):
        from residual_head import disposition
        for key,threshold in [('ti',f.U20),('tr',f.U10),('ts0',f.U10),('ts1',f.U10),('ri',f.U20)]:
            for adjacent in (False,True):
                gains=dict(ti=f.U20,tr=f.U10,ts0=f.U10,ts1=f.U10,ri=f.U20);gains[key]=float(np.nextafter(threshold,0.)) if adjacent else threshold
                if key=='ri':gains['ti']=-2.
                e=f.decision(gains['ti'],gains['tr'],[gains['ts0'],gains['ts1']],gains['ri']);eq(disposition(gains)[0],e)
                COUNT['threshold_boundary_cases']+=1
if __name__=='__main__':
    ok=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests)).wasSuccessful()
    if ok:
        paths=[HERE/n for n in ('test_residual.py','residual_fixture.py','residual_fixture.json','residual_head.py')]
        (HERE/'verification.json').write_text(json.dumps(dict(status='PASS',checks=COUNT,sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n')
    raise SystemExit(not ok)
