"""Apply the frozen coexistence identity to issued forecasts. No model fitting."""
import argparse
from hashlib import file_digest
from itertools import combinations
import json
from pathlib import Path
import statistics

import numpy as np

from coexistence import contributions

HERE = Path(__file__).resolve().parent
RELEASE = HERE.parent/'prototype'/'results'
TOL = 1e-9


def offset(masks, ids, entries):
    """One entry per issue panel. Bit i of each row's mask is its positive sign."""
    ids = np.broadcast_to(np.asarray(ids), (len(masks),))
    out = np.zeros(masks.shape)
    for k in np.unique(ids):
        assert 0 <= k < len(entries)
        if k == 0:
            continue
        use = ids == k
        i,j,d = entries[k]
        parity = 1-2*(((masks[use]>>i)^(masks[use]>>j))&1).astype('int8')
        out[use] = d*parity
    return out


def score_state(q, masks, y, valid, anchor, residual, repair, entries, growth_p, repair_p, onset):
    """Inputs are scored-only [block, case], IDs [block], relative onset zero-based."""
    assert q.shape==masks.shape==y.shape==valid.shape==growth_p.shape==repair_p.shape
    h=np.log(q)-np.log1p(-q)
    a=offset(masks,anchor,entries)
    b=offset(masks,residual,entries)
    r=offset(masks,repair,entries)
    c=np.where((residual!=0)[:,None],b,a)
    growth_error=np.max(abs(1/(1+np.exp(-(h+a+b)))-growth_p))
    repair_error=np.max(abs(1/(1+np.exp(-(h+r)))-repair_p))
    assert max(growth_error,repair_error)<3e-15
    sign=np.where(y, -1., 1.)
    def loss(eta):
        return np.logaddexp(0.,sign*eta)
    Lg, Lr, Lc=loss(h+a+b),loss(h+r),loss(h+c)
    both, choices=Lg-Lc,Lc-Lr
    softplus=lambda x: np.logaddexp(0.,x)
    curvature=softplus(h+a+b)-softplus(h+a)-softplus(h+b)+softplus(h)
    assert np.all(curvature*a*b>=-1e-14) and np.all(abs(curvature)<=abs(a*b)/4+1e-14)
    direct=np.where(y,np.log(repair_p)-np.log(growth_p),np.log1p(-repair_p)-np.log1p(-growth_p))
    assert np.allclose(both+choices,direct,atol=2e-14,rtol=0)
    occupied=np.broadcast_to(((np.asarray(anchor)!=0)&(residual!=0))[:,None],q.shape)
    assert np.all(both[~occupied]==0.)
    blocks=np.arange(len(q))[:,None]
    parts={}
    for name,use in (('all',valid),('two_slots',valid&occupied),('at_most_one',valid&~occupied),
                     ('pre_change',valid&(blocks<onset)),('post_change',valid&(blocks>=onset))):
        part=dict(cases=int(use.sum()), curvature_delta=float(curvature[use].sum()),
                  curvature_absolute=float(abs(curvature[use]).sum()))
        for label,array in (('two_term_service',both),('one_slot_choices',choices),('growth_minus_repair',direct)):
            vals=array[use]
            part[label]=dict(delta=float(vals.sum()),lower_loss_rows=int((vals< -1e-12).sum()),
                             tied_rows=int((abs(vals)<=1e-12).sum()),higher_loss_rows=int((vals>1e-12).sum()))
        parts[name]=part
    assert abs(parts['all']['growth_minus_repair']['delta']-parts['all']['two_term_service']['delta']-parts['all']['one_slot_choices']['delta'])<TOL
    return dict(parts=parts,max_probability_error=float(max(growth_error,repair_error)))


def warm_anchor(q,masks,y,valid,entries,arrived):
    """Enumerate entries only on warm rows actually released before the first scored issue."""
    scores=np.zeros(len(entries))
    h=np.log(q)-np.log1p(-q)
    for k in range(1,len(entries)):
        d=offset(masks,k,entries)
        sign=np.where(y,-1.,1.)
        gains=np.where(valid,np.logaddexp(0.,sign*h)-np.logaddexp(0.,sign*(h+d)),0.).sum(axis=1)
        for gain in gains[:arrived]:
            scores[k]=2**(-.25)*scores[k]+gain
    return int(np.argmax(np.round(scores,12)))


def fixture():
    entries=[None,[0,1,1.],[1,2,-.5]]
    q=np.array([[.3,.7],[.4,.55],[.75,.6],[.55,.2]])
    masks=np.array([[0,1],[3,5],[7,4],[1,2]])
    b=np.array([0,2,2,0]); r=np.array([1,0,2,2]); y=np.array([[0,1],[1,0],[0,1],[1,1]])
    valid=np.array([[True,True],[True,False],[False,True],[True,True]])
    h=np.log(q)-np.log1p(-q)
    for anchor in (0,1):
        a_mat=offset(masks,anchor,entries); b_mat=offset(masks,b,entries); r_mat=offset(masks,r,entries)
        pg=1/(1+np.exp(-(h+a_mat+b_mat))); pr=1/(1+np.exp(-(h+r_mat)))
        case=score_state(q,masks,y,valid,anchor,b,r,entries,pg,pr,2)['parts']
        expected=np.array([contributions(float(h[i,j]),float(a_mat[i,j]),float(b_mat[i,j]),float(r_mat[i,j]),int(y[i,j]))
                           for i,j in zip(*np.nonzero(valid))])
        assert np.allclose(expected.sum(axis=0),[case['all'][k]['delta'] for k in ('two_term_service','one_slot_choices')],atol=1e-14)
        assert case['two_slots']['cases'] == (2 if anchor else 0)
    toy=json.loads((HERE.parent/'prototype'/'cut_fixture.json').read_text())
    warm=toy['rows'][:toy['warm_blocks']]; shape=(len(warm),max(len(row['base']) for row in warm))
    base=np.full(shape,.5); bits=np.zeros(shape,dtype=int); labels=np.zeros(shape,dtype=int)
    valid=np.zeros(shape,dtype=bool)
    for t,row in enumerate(warm):
        n=len(row['base']); base[t,:n]=row['base']
        bits[t,:n]=((np.array(row['signs'])>0)*(2**np.arange(toy['width']))).sum(axis=1)
        for j,y in enumerate(row['labels']):
            if y is not None:
                valid[t,j]=True; labels[t,j]=y
    for delay in (1,2):
        picked=warm_anchor(base,bits,labels,valid,toy['entries'],len(warm)-delay+1)
        assert picked==toy['clocks'][str(delay)]['anchor_id']
    print('Fixture agrees with the scalar identity for empty/occupied anchor, residual birth and deletion, and masked outcomes.')


def summarize(rows):
    panel={}
    metrics=('growth_minus_repair','two_term_service','one_slot_choices')
    for stage in rows[0]['parts']:
        data=[r['parts'][stage] for r in rows]
        hours=sum(d['cases'] for d in data)
        summary=dict(cases=hours,exposed_seeds=sum(d['cases']>0 for d in data),
                     signed_curvature_per_seed=statistics.mean(d['curvature_delta'] for d in data))
        for key in metrics:
            values=[d[key]['delta'] for d in data]
            mean=statistics.mean(values); radius=1.96*statistics.stdev(values)/len(values)**.5
            summary[key]=dict(mean_nats_per_seed=mean,mc95=[mean-radius,mean+radius],
                seed_wins_ties_losses=[sum(x< -1e-8 for x in values),sum(abs(x)<=1e-8 for x in values),sum(x>1e-8 for x in values)],
                row_wins_ties_losses=[sum(d[key][f] for d in data) for f in ('lower_loss_rows','tied_rows','higher_loss_rows')],
                nats_per_1000_exposed_rows=sum(values)*1000/hours if hours else None)
        panel[stage]=summary
    return panel


def sha(path):
    with path.open('rb') as f:
        return file_digest(f,'sha256').hexdigest()


def audit():
    path=RELEASE/'controlled.json'; raw=json.loads(path.read_text())
    warm=raw['warm_blocks']; start_change=raw['first_change_global']
    entries=[None]+[[i,j,d] for i,j in combinations(range(raw['width']),2) for d in (-1.,-.5,.5,1.)]
    assert raw['entries']==entries and raw['seeds']==list(range(91300,91324))
    canonical={}; seed_rows={}; summary={}
    selected=raw['policies'].index('protected'); single=raw['policies'].index('single')
    for law in raw['laws']:
        archive=RELEASE/(law+'.npz'); assert sha(archive)==raw['ledgers'][archive.name]
        runs={}
        with np.load(archive,allow_pickle=False) as ledger:
            for trial in raw['conditions'][law]['seeds']:
                seed=trial['seed']; get=lambda field: ledger[f'seed_{seed}_{field}']
                q,masks,y,valid=(get(s) for s in ('bases','feature_masks','labels','valid'))
                given,anchors,slots,occupants=(get(s) for s in ('probabilities','anchor_ids','residual_ids','occupant_ids'))
                runs[seed]={}
                for axis,d in enumerate(raw['delays']):
                    key=str(d); cut=warm-d+1; entry=runs[seed]; details=trial['clocks'][key]
                    if (seed,d) not in canonical:
                        canonical[seed,d]=(trial['warm_sha256'],warm_anchor(q[:warm],masks[:warm],y[:warm],valid[:warm],entries,cut))
                    warm_digest,expected=canonical[seed,d]
                    assert warm_digest==trial['warm_sha256']
                    a=int(anchors[axis,selected,warm]); b=slots[axis,selected,warm:]; r=occupants[axis,single,warm:]
                    assert a==expected==details['anchor_id'] and np.all(anchors[axis,selected,warm:]==a)
                    assert np.all(anchors[axis,single,warm:]==a) and r[0]==a and b[0]==0
                    assert details['policies']['protected']['commission']['pending_warm_block_ids']==list(range(cut,warm))
                    if a:
                        assert all(int(k)==0 or entries[k][:2]!=entries[a][:2] for k in np.unique(b))
                    rec=score_state(q[warm:],masks[warm:],y[warm:],valid[warm:].astype(bool),a,b,r,entries,
                                    given[axis,selected,warm:],given[axis,single,warm:],start_change-warm)
                    target=details['contrasts']['protected_minus_single']['loss']['all']
                    assert abs(rec['parts']['all']['growth_minus_repair']['delta']-target)<1e-8
                    extra={}
                    for other in ('warm_anchor','warm_two','immediate','bank','base'):
                        p=given[axis,raw['policies'].index(other),warm:]; g=given[axis,selected,warm:]
                        diff=np.where(y[warm:],np.log(p)-np.log(g),np.log1p(-p)-np.log1p(-g))
                        extra[other]=float(diff[valid[warm:]].sum())
                    openings=np.flatnonzero(b>0)
                    rec.update(anchor_id=a,true_warm_id=trial['old_entry'],available_warm_blocks=cut,
                               first_served_residual_global=int(openings[0])+warm if len(openings) else None,
                               protected_minus_controls=extra)
                    entry[key]=rec
        seed_rows[law]=runs; summary[law]={}
        for d in raw['delays']:
            key=str(d); rows=[runs[s][key] for s in raw['seeds']]
            summary[law][key]=dict(stages=summarize(rows),max_probability_error=max(r['max_probability_error'] for r in rows),
                correct_anchor_seeds=sum(r['anchor_id']==r['true_warm_id'] for r in rows),
                ever_served_residual=sum(r['first_served_residual_global'] is not None for r in rows),
                protected_minus_controls={name:statistics.mean(r['protected_minus_controls'][name] for r in rows)
                                          for name in rows[0]['protected_minus_controls']})
            s=summary[law][key]['stages']['all']; print(law,d, [round(s[k]['mean_nats_per_seed'],4) for k in
                  ('two_term_service','one_slot_choices','growth_minus_repair')],
                  'two-slot hours',summary[law][key]['stages']['two_slots']['cases'],flush=True)
    report=dict(plan_sha256=sha(HERE/'coexistence.md'),identity_sha256=sha(HERE/'coexistence.py'),
                controlled_sha256=sha(path),ledgers_sha256=raw['ledgers'],
                definitions='Signed observed nats. Service is growth minus C. Choices is C minus single-slot repair. C serves B when occupied, otherwise A. A diagnostic from issued choices. Row ties use 1e-12 nats and seed ties 1e-8.',
                summary=summary,seeds=seed_rows)
    (HERE/'coexistence_synthetic.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fixture',action='store_true')
    args=parser.parse_args()
    fixture()
    if not args.fixture:
        audit()
