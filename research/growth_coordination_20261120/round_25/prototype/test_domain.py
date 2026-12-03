"""Independent finite-domain numerical checks plus an exact frozen R24 differential."""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import struct
import unittest
import numpy as np
import domain_fixture as f
from domain_head import DomainHead,DomainContractError
from residual_head import ResidualHead
HERE=f.HERE
C=Counter()
def jsonable(v):return json.loads(json.dumps(v,default=lambda x:x.tolist()))
def eq(a,b):assert jsonable(a)==jsonable(b),(a,b)
def same(a,b):assert np.array_equal(a,b,equal_nan=True)
def amt(a,b):assert abs(a-b)<2e-12,(a,b)
def state(x,s):eq(x,f.old.index_state(s))
def commit(t,j,a):
    return hashlib.sha256(b'forecast\0'+struct.pack('<i',t)+np.asarray(j,'<f8').tobytes()+np.asarray(a,'<f8').tobytes()).digest()
def fit_record(r,v,support):
    ax=v.state[0];eq(r['features'],ax);eq(r['cell_counts'],v.counts);eq(r['reachable_cells'],v.reach)
    eq(r['reachable_leaves'],len(v.reach));eq(r['reachable_mask'],sum(1<<i for i in v.reach));eq(r['eligible'],support)
    if not support:
        assert all(r[k] is None for k in ('state','objective','data_loss','penalty','nonneutral_leaves'))
    else:
        state(r['state'],v.state);amt(r['objective'],v.value)
        penalty=sum(v.state[1][i]**2/2 for i in v.reach);amt(r['penalty'],penalty);amt(r['data_loss'],v.value-penalty)
        eq(r['nonneutral_leaves'],sum(v.state[1][i]!=0 for i in v.reach))
        assert all(d==0. for i,d in enumerate(v.state[1]) if i not in v.reach)
    C['fit_records']+=1
def check_rank(rr,mode,o,h,prior,t):
    cert=o.cert;table=o.fit_at_open;opts=f.families(mode,prior,o.width,o.band)
    good=[ax for ax in opts if table[ax].eligible() and (mode!='immediate_band' or len(table[ax].reach)==3)]
    eq([tuple(v['features']) for v in rr['candidates']],opts);eq(rr['attempted_candidates'],len(opts))
    eq(rr['eligible_candidates'],len(good));eq(rr['ineligible_candidates'],len(opts)-len(good))
    eq(rr['distinct_partitions'],cert.distinct(opts));eq(rr['eligible_distinct_partitions'],cert.distinct(good))
    id2part={};part2id={}
    for ax,z in zip(opts,rr['candidates']):
        fit_record(z,table[ax],ax in good);identity=cert.partition[ax];pid=z['partition_id']
        assert id2part.setdefault(pid,identity)==identity and part2id.setdefault(identity,pid)==pid
        eq(h.catalog[ax]['partition_id'],pid)
    for z in [rr['refit'],*rr['nested'].values()]:
        if z is not None:fit_record(z,table[tuple(z['features'])],True)
    win=f.choose(table,good);four=f.choose(table,[ax for ax in good if len(table[ax].reach)==2**len(ax)])
    for name,w in [('domain',win),('four_cell',four)]:
        state(rr['comparison'][name+'_state'],w.state if w else None)
        if w:amt(rr['comparison'][name+'_objective'],w.value)
        else:eq(rr['comparison'][name+'_objective'],None)
    state(rr['challenger_state'],win.state if win else None);state(rr['incumbent_state'],prior);state(rr['selected_state'],o.state)
    eq(rr['history_block_ids'],o.opens[t]['history']);C['openings']+=1

def trajectory(profile,mode,d,cap=None):
    domain,rows=f.tape(profile);rows=rows if cap is None else rows[:cap]
    cert=f.Certificate(4,domain);o=f.Oracle(4,mode,d,5,cert,((0,1),));h=DomainHead(4,mode,d,5,domain=domain,band_pairs=((0,1),))
    exposures=[];saved=[]
    for op,t,tail in f.old.clock(len(rows),d):
        q,b,x,y=rows[t]
        if op=='issue':
            prior=o.state;z=o.issue(t,q,b,x);a=h.issue(t,b,x,joint=q)
            same(a.a_probabilities,z['a']);same(a.probabilities,z['q']);state(a.state,o.state)
            eq(set(a.role_states)==set(z['roles']),True)
            for k,v in z['roles'].items():
                state(a.role_states[k],v);same(a.role_a_probabilities[k],z['prob'][k]);same(a.role_probabilities[k],f.old.lift(q,z['prob'][k]))
                saved.append((a.role_a_probabilities[k],a.role_a_probabilities[k].tobytes()));C['issued_roles']+=1
            live=o.ticket and t-o.ticket['origin']<4
            eq(a.shadow_index,t-o.ticket['origin']+1 if live else None);eq(a.pending_review_block,o.ticket['origin'] if o.ticket else None)
            if o.fit_at_open is not None:check_rank(a.ranking,mode,o,h,prior,t)
            else:eq(a.ranking,None)
            exposures.append(dict(t=t,state=o.state,states=z['roles'],a=[float(v) for v in z['a'][::16]]))
        else:
            st,e=o.release(t,y,tail);res=h.release(t,y,terminal=tail)
            eq(st is None,res['progress'] is None);eq(e is None,res['review'] is None)
            if st:
                native=res['progress'];eq((native['origin'],native['block_id'],native['shadow_index']),(st['origin'],t,st['used']))
                for k,ll in st['loss'].items():amt(native['role_losses'][k],ll);amt(native['cumulative_role_losses'][k],st['cumulative'][k])
                C['used_stages']+=1
            if e:
                z=res['review'];eq((z['decision_role'],z['installed_role'],z['effective_issue_id'],z['terminal']),(e['role'],e['installed'],e['effective'],tail))
                state(z['post_state'],e['post']);eq(z['reason'],'four_releases' if e['full'] else 'terminal_censored')
                for k,v in e['gains'].items():
                    if v is None:eq(z['gains'][k],None)
                    else:amt(z['gains'][k],v)
                C['closures_'+e['role']]+=1
    assert all(v.tobytes()==s for v,s in saved)
    return dict(openings=list(o.opens.values()),closures=o.closes,exposures=exposures)

class TestDomain(unittest.TestCase):
    def test_fixture(self):
        doc=json.loads((HERE/'domain_fixture.json').read_text())
        for profile,case in doc.items():
            dom,_=f.tape(profile);cert=f.Certificate(4,dom);eq(sorted(cert.codes),case['physical'])
            eq({str(ax):v for ax,v in cert.cells.items()},case['projections'])
            for d in (2,1):
                for m in f.MODES:eq(trajectory(profile,m,d),case['runs'][str(d)][m])
        first=lambda key,m:doc[key]['runs']['2'][m]['openings'][0]
        eq(first('seven','immediate_band')['eligible'],0);eq(first('eight','immediate_band')['eligible'],1)
        eq(first('rare','immediate_band')['eligible'],0)
        eq(first('flat','immediate_pair')['state'][0],[1,2])
        ext=doc['extension']['runs']['2']['staged']['openings'][1]
        eq(ext['prior'][0],[3]);eq(ext['roles']['T'][0],[0,3])
        eq(first('collapsed','immediate_pair')['eligible'],3)
    def test_terminal(self):
        for d in (2,1):
            for n,expected in [(8,'censored'),(9,'T')]:
                e=trajectory('bands','staged',d,n)['closures'][0]
                eq((e['terminal'],e['role'],e['installed'],e['effective']),(True,expected,None,None))
    def test_rejected_full_vector(self):
        dom=f.features([0,3,5,6],3);q=np.tile([.25]*4,(3,1));b=np.full(3,.5);x=dom[:3].copy()
        head=DomainHead(3,'direct',2,4,domain=dom,allowed_predicates=(0,1))
        ref=DomainHead(3,'direct',2,4,domain=dom[::-1],allowed_predicates=(0,1))
        invalid=x.copy();invalid[2]=1
        with self.assertRaises(DomainContractError) as caught:head.issue(0,b,invalid,joint=q)
        eq(head.last_domain_error,caught.exception.record);eq((head.last_domain_error['block_id'],head.last_domain_error['row_index'],head.last_domain_error['vector']),(0,2,(1,1,1)));eq(head.accounting()['domain_errors'],1)
        assert not head.accounting()['pending_blocks'];same(head.issue(0,b,x,joint=q).a_probabilities,ref.issue(0,b,x,joint=q).a_probabilities)
        C['forbidden_full_vector']+=1
    def test_all_four_r24_exact(self):
        width=3;dom=f.features(range(8),width)
        for d in (2,1):
            for m in f.old.MODES:
                for declared in (None,dom):
                    old=ResidualHead(width,m,d,5);new=DomainHead(width,m,d,5,domain=declared)
                    for op,t,tail in f.old.clock(18,d):
                        x=np.repeat(dom,16,axis=0);n=len(x);b=np.full(n,(.48,.5,.51)[t%3]);q=np.tile([.21,.29,.24,.26],(n,1))
                        rate=np.where(x[:,0]!=x[:,1],.9,.12) if t<11 else np.where(x[:,1],.2,.8)
                        labels=((np.arange(n)*7+t)%16<np.rint(16*rate)).astype('i1');labels[::17]=-1
                        if op=='release':
                            eq(new.release(t,labels,terminal=tail),old.release(t,labels,terminal=tail));C['old_exact_releases']+=1
                        else:
                            lhs=new.issue(t,b,x,joint=q);rhs=old.issue(t,b,x,joint=q)
                            eq((lhs.state,lhs.role_states,lhs.review_origin,lhs.shadow_index,lhs.pending_review_block),
                               (rhs.state,rhs.role_states,rhs.review_origin,rhs.shadow_index,rhs.pending_review_block))
                            for k in rhs.role_states:
                                eq(commit(t,lhs.role_probabilities[k],lhs.role_a_probabilities[k])==commit(t,rhs.role_probabilities[k],rhs.role_a_probabilities[k]),True);C['old_exact_role_hashes']+=1
                            if rhs.ranking:
                                for k in ('history_block_ids','incumbent_state','challenger_state','selected_state','eligible_candidates','attempted_candidates','ineligible_candidates'):eq(lhs.ranking[k],rhs.ranking[k])
                                for a,bfit in zip(lhs.ranking['candidates'],rhs.ranking['candidates']):
                                    for k in bfit:eq(a[k],bfit[k])
if __name__=='__main__':
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(TestDomain))
    if result.wasSuccessful():
        files=[Path(__file__),HERE/'domain_head.py',HERE/'domain_fixture.py',HERE/'domain_fixture.json',f.R24/'residual_fixture.py',f.R24/'residual_head.py']
        sources={str(p.relative_to(HERE.parents[1])):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
        (HERE/'verification.json').write_text(json.dumps(dict(status='PASS',checks=C,sha256=sources),indent=2)+'\n')
    raise SystemExit(not result.wasSuccessful())
