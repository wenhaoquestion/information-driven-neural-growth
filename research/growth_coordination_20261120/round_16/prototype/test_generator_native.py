"""Portable native checks of grouped row work, exhaustive losses, FIFO preservation and generator costs."""
import hashlib
from itertools import product
import json
from pathlib import Path
import unittest

import numpy as np

from generator_head import ACTIVE, FIXED, MODES, GeneratorHead

HERE=Path(__file__).resolve().parent
RESULT={}


def data():
    # All 32 sign patterns occur in each block. The changed law introduces a child of (0,1).
    signs=np.repeat(np.array(list(product((-1,1),repeat=5)),dtype=np.int8),20,axis=0)
    ordinal=np.tile(np.arange(20),32)
    rows=[]
    for t in range(18):
        z=signs.copy(); q=np.where(z[:,4]==1,.57,.43)
        eta=np.log(q)-np.log1p(-q)+z[:,0]*z[:,1]
        if 4<=t<11: eta-=z[:,0]*z[:,1]*z[:,2]
        if t>=11: eta+=z[:,0]*z[:,1]*z[:,3]
        labels=(ordinal<np.rint(20/(1+np.exp(-eta)))).astype(float)
        if t==7: labels[:]=np.nan
        if t==13: labels[::11]=-1
        rows.append((q,z,labels))
    return rows


def direct(q,z,entries,ids):
    eta=np.log(q)-np.log1p(-q)
    for idx in ids:
        if idx:
            term=entries[idx]; eta+=term[-1]*np.prod(z[:,term[:-1]],axis=1)
    return 1./(1.+np.exp(-eta))


def run(mode,delay):
    blocks=data(); warm=4
    pairs=((1,0),(0,1),(3,4),(1,2)); triples=((0,1,2),(0,1,3),(2,3,4),(0,2,3))
    h=GeneratorHead(5,mode,delay,warm,allowed_pairs=pairs,allowed_triples=triples,axes=((0,1,2,3),(4,)),
                    named_residual=(0,1,2) if mode=='named' else None)
    active=mode in ACTIVE; check=dict(scans=0,candidate_rows=0,offset_losses=0,contractions=0,
        term_sign_multiplications=0, generator_sign_multiplications=0,reviews=0,terminal_qualifications=0)
    pending={}; n=len(blocks[0][0]); max_err=0.; count=0; valid_total=0; full=[]
    def release(t,tail):
        q,z,y=blocks[t]; mask=(y==0)|(y==1)
        old=h.accounting()
        with unittest.TestCase().assertRaises(ValueError): h.release(t,[],terminal=tail)
        assert old==h.accounting()
        e=h.release(t,y,terminal=tail)['review']
        if t not in pending:
            assert e is None
            return
        s,c=pending.pop(t)
        def loss(p):return float(np.where(y[mask]==1,-np.log(p[mask]),-np.log1p(-p[mask])).sum())
        g=loss(s)-loss(c)
        assert abs(g-e['gain'])<1e-9 and e['qualified']==bool(mask.any() and g>=np.log(10))
        assert e['installed']==(e['qualified'] and not tail)
        check['reviews']+=1; check['terminal_qualifications']+=int(tail and e['qualified'])
    for t,(q,z,y) in enumerate(blocks):
        if t>=delay: release(t-delay,False)
        qp,zp=q.copy(),z.copy(); p=h.issue(t,qp,zp); qp[:]=.9; zp[:]=1
        s=direct(q,z,h.entries,p.served_state)
        assert not p.probabilities.flags.writeable and np.allclose(s,p.probabilities,rtol=0,atol=3e-15)
        full.append(p.probabilities.astype('>f8').tobytes()); count+=len(s)
        if p.nominee_id is not None:
            c=direct(q,z,h.entries,p.challenger_state)
            assert np.allclose(p.shadow_probabilities,c,rtol=0,atol=3e-15)
            pending[t]=s,c
        if p.ranking is None:continue
        rank=p.ranking; ids=rank['history_block_ids']; assert ids==tuple(range(max(0,t-delay-3),t-delay+1))
        old=h.accounting(); values=h.neighborhood_losses(); assert old==h.accounting()
        valid=sum(int(np.count_nonzero((blocks[b][2]==0)|(blocks[b][2]==1))) for b in ids)
        for residual,cost in values.items():
            loss=0.
            for b in ids:
                qb,zb,yb=blocks[b]; good=(yb==0)|(yb==1); ep=direct(qb[good],zb[good],h.entries,(p.anchor_id,residual))
                loss+=np.where(yb[good]==1,-np.log(ep),-np.log1p(-ep)).sum()
            max_err=max(max_err,float(abs(cost-loss))); assert abs(cost-loss)<1e-8
        terms=(len(values)-1)//4; check['scans']+=1; check['candidate_rows']+=valid*len(values)
        check['offset_losses']+=4*valid*bool(terms); check['contractions']+=2*valid*terms
        if terms:
            order=len(h.entries[h.residual_ids[1]])-1
            if h.generator_pair is not None:
                extra=int(not p.anchor_id or h.entries[p.anchor_id][:-1]!=h.generator_pair)*valid
                check['generator_sign_multiplications']+=extra; check['term_sign_multiplications']+=valid*terms+extra
            else:check['term_sign_multiplications']+=valid*terms*(order-1)
        valid_total+=valid
    for t in range(len(blocks)-delay,len(blocks)):release(t,True)
    a=h.accounting(); w=a['scored']; assert not pending and a['pending_payload_bytes']==0
    assert w['history_searches']==check['scans'] and w['history_pair_products']==(len(h.residual_ids)-1)//4*valid_total
    assert w['history_candidate_rows']==check['candidate_rows'] and w['history_offset_losses']==check['offset_losses']
    assert w['history_contraction_terms']==check['contractions'] and w['history_sign_multiplications']==check['term_sign_multiplications']
    assert w['history_generator_products']==check['generator_sign_multiplications'] and w['reviews']==check['reviews']
    assert a['history_numeric_bytes']==4*n*(8+5+1)*active
    assert a['cut_work']['archive_reread_rows']==(warm-delay+1)*n*(mode in FIXED)
    if mode!='base':assert a['anchor_id']==4 and h.commission_receipt['arrived_warm_valid_rows']==(warm-delay+1)*n
    return {**check,'verified_cases':count,'max_history_loss_error':max_err,'forecast_sha256':hashlib.sha256(b''.join(full)).hexdigest()}


class Native(unittest.TestCase):
    def test_streams(self):
        for d in (1,2):
            obs={m:run(m,d) for m in (*MODES,'named')}
            self.assertEqual(obs['served_parent'],obs['ranked_generator'])
            RESULT[str(d)]=obs

    def test_empty_anchor(self):
        q=np.full(2,.5); z=np.ones((2,3),np.int8)
        for m in ('served_parent','ranked_generator','shifted_parent','flat'):
            h=GeneratorHead(3,m,1,1); h.issue(0,q,z); h.release(0,[0,1]); h.issue(1,q,z)
            self.assertEqual(h.anchor_id,0); self.assertTrue(h.ranked_parent_id>0)
            self.assertEqual(len(h.residual_ids),5 if m in ('flat','ranked_generator') else 1)
        h=GeneratorHead(2,'ranked_generator',1,0,allowed_pairs=()); h.issue(0,q,z[:,:2]); self.assertEqual(h.ranked_parent_id,0)


if __name__=='__main__':
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(Native)
    if not unittest.TextTestRunner().run(suite).wasSuccessful():raise SystemExit(1)
    files=[Path(__file__),HERE/'generator_head.py',HERE/'API.md']
    (HERE/'native_verification.json').write_text(json.dumps(dict(status='PASS',scope='Deterministic 5-sign full cube, grouped arithmetic against direct per-state probabilities, both clocks, all 11 modes plus named diagnostic, atomic invalid releases and input ownership.',
        sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files},clocks=RESULT),indent=2,allow_nan=False)+'\n')
