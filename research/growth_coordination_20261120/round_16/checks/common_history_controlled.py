"""Independent common-history nomination audit for the registered 12-sign controlled cube."""
import argparse
from collections import Counter
import csv
import gzip
from hashlib import file_digest, sha256
import io
from itertools import combinations,product
import json
import math
import os
from pathlib import Path
import statistics
from time import perf_counter

for name in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
    os.environ[name]='1'
import numpy as np

HERE=Path(__file__).resolve().parent
DATA=HERE.parent/'prototype/results'
PAIRS=tuple(combinations(range(12),2))
TRIPLES=tuple(combinations(range(12),3))
OFFSETS=np.array([-1.,-.5,.5,1.])
FIRST=1+4*len(PAIRS)
FULL=np.r_[0,np.arange(FIRST,FIRST+4*len(TRIPLES))]
LAWS=('shared','one_overlap','disjoint','pair','stationary')
SEEDS=range(91600,91624)
LIBRARIES=('flat','served_parent','shifted_parent','ranked_generator')


def sha(path):
    with path.open('rb') as f:return file_digest(f,'sha256').hexdigest()


def local(full):
    if full==0:return 0
    if full<FIRST or full>=FIRST+4*len(TRIPLES):raise ValueError(f'invalid triple residual ID {full}')
    return int(full)-FIRST+1


def signs(masks):
    return (2*((masks[...,None]>>np.arange(12))&1)-1).astype('int8')


def products(z):
    i,j,k=np.asarray(TRIPLES).T
    return z[...,i]*z[...,j]*z[...,k]


def anchored(q,z,anchor):
    eta=np.log(q)-np.log1p(-q)
    if anchor:
        pair,offset=divmod(anchor-1,4);i,j=PAIRS[pair]
        eta+=OFFSETS[offset]*z[...,i]*z[...,j]
    return eta


def libraries(anchor,ranked):
    def pair(e):return PAIRS[(e-1)//4] if e else ()
    def children(pair):
        ids=[0]
        if pair:
            for j,tri in enumerate(TRIPLES):
                if set(pair)<=set(tri):ids.extend(range(1+j*4,5+j*4))
        return np.asarray(ids,dtype=int)
    parent=pair(anchor)
    shifted=tuple(sorted((i+1)%12 for i in parent))
    return dict(flat=np.arange(len(FULL)),served_parent=children(parent),
                shifted_parent=children(shifted),ranked_generator=children(pair(ranked)))


def correction(idx,phi):
    if idx==0:return np.zeros(phi.shape[:-1],dtype=float)
    monomial,coeff=divmod(idx-1,4)
    return OFFSETS[coeff]*phi[...,monomial]


def probability(eta,offset):
    return 1/(1+np.exp(-(eta+offset)))


def loss(eta,y,valid):
    return math.fsum(np.logaddexp(0.,np.where(y[valid],-eta[valid],eta[valid])).ravel())


class History:
    """Two possible signs per monomial recover all 881 exact block objectives."""
    def __init__(self,eta,phi,y,valid):
        self.eta,self.phi,self.y,self.valid=eta,phi,y,valid
        self.scores=np.full((len(eta),len(FULL)),np.nan)
        self.prepared=0
        self.preparation_seconds=0.

    def window(self,end):
        assert end>=3
        sl=slice(end-3,end+1)
        todo=np.flatnonzero(np.isnan(self.scores[sl,0]))+(end-3)
        if todo.size:
            tic=perf_counter();eta=self.eta[todo];valid=self.valid[todo];phi=self.phi[todo]
            sense=np.where(self.y[todo],-1.,1.)
            base=lambda b:np.where(valid,np.logaddexp(0.,sense*(eta+b)),0.)
            self.scores[todo,0]=base(0).sum(axis=1)
            for high,low,magnitude in ((2,1,.5),(3,0,1.)):
                plus,minus=base(magnitude),base(-magnitude)
                mid=((plus+minus)*.5).sum(axis=1)
                dot=np.einsum('br,brf->bf',(plus-minus)*.5,phi,dtype='float64')
                self.scores[todo,1+high::4]=mid[:,None]+dot
                self.scores[todo,1+low::4]=mid[:,None]-dot
            self.prepared+=len(todo);self.preparation_seconds+=perf_counter()-tic
        return Window(self.scores[sl].sum(axis=0),self.eta[sl],self.phi[sl],self.y[sl],self.valid[sl])


class Window:
    def __init__(self,scores,eta,phi,y,valid):
        self.scores=scores;self.eta=eta;self.phi=phi;self.y=y;self.valid=valid
        self.direct={}

    def raw(self,idx):
        idx=int(idx)
        if idx not in self.direct:
            value=loss(self.eta+correction(idx,self.phi),self.y,self.valid)
            if abs(value-self.scores[idx])>2e-10:raise ArithmeticError('block contraction disagrees with raw row losses')
            self.direct[idx]=value
        return self.direct[idx]

    def rank(self,ids,incumbent):
        allowed=ids if incumbent in ids else np.sort(np.append(ids,incumbent))
        initial=self.scores[allowed]
        near=allowed[initial<=initial.min()+5e-10] if self.valid.any() else allowed[:1]
        # Re-score the actual valid rows before applying the ten-decimal ordering.
        if self.valid.any():
            rounded=[round(self.raw(int(i)),10) for i in near]
            low=min(rounded);ties=[int(i) for i,v in zip(near,rounded) if v==low]
            canonical=min(ties);nties=len(ties)
        else:low=0.;canonical=int(allowed[0]);nties=len(allowed)
        choice=canonical if low<round(self.raw(incumbent),10) else incumbent
        return dict(choice=choice,canonical=canonical,raw=self.raw(choice),rounded=low,ties=nties,
                    size=len(allowed),incumbent_external=incumbent not in ids)


def matches_library(idx,ids,phi):
    if idx in ids:return True
    if not idx or len(ids)==1:return not phi.shape[0]
    monoid,a=divmod(idx-1,4);mask=np.unique((ids[ids>0]-1)//4)
    if not len(mask):return False
    # Each physical triple in a generated library has all four coefficients.
    target=phi[:,monoid,None];ref=phi[:,mask]
    return bool(np.any(np.all(target==ref,axis=0)|np.all(target==-ref,axis=0)))


def forward(g,h,y,valid):
    ell_g0=np.logaddexp(0.,g);ell_g1=np.logaddexp(0.,-g)
    l0=ell_g0-np.logaddexp(0.,h);l1=ell_g1-np.logaddexp(0.,-h)
    seen=math.fsum(np.where(y[valid],l1[valid],l0[valid]))
    return seen,seen+math.fsum(np.minimum(l0[~valid],l1[~valid])),seen+math.fsum(np.maximum(l0[~valid],l1[~valid]))


def fixture():
    rng=np.random.default_rng(12367)
    q=np.full((5,64),.5);z=rng.choice([-1,1],(5,64,12)).astype('int8')
    phi=products(z);anchor=4;ranked=4;libs=libraries(anchor,ranked);f=lambda tri,k:1+4*TRIPLES.index(tri)+k
    inc=f((3,5,7),3);y=(correction(inc,phi)>0)
    valid=np.ones_like(y,dtype=bool);valid[0]=False;valid[2,::4]=False
    eta=anchored(q,z,anchor)
    hist=History(eta,phi,y,valid);w=hist.window(3)
    brute=[loss(eta[:4]+correction(i,phi[:4]),y[:4],valid[:4]) for i in range(len(FULL))]
    np.testing.assert_allclose(w.scores,brute,rtol=0,atol=1e-10)
    expected=sorted(range(len(FULL)),key=lambda i:(round(brute[i],10),i))
    assert expected[0]==inc
    a=w.rank(libs['flat'],0);b=w.rank(libs['served_parent'],0)
    assert a['choice']==inc and a['rounded']<b['rounded'] and inc not in libs['served_parent']
    assert w.rank(libs['served_parent'],inc)['choice']==inc
    assert w.rank(libs['served_parent'],0)==w.rank(libs['ranked_generator'],0)
    empty=libraries(0,ranked)
    assert len(empty['served_parent'])==len(empty['shifted_parent'])==1 and len(empty['ranked_generator'])==41
    assert w.rank(empty['served_parent'],inc)['choice']==inc
    noobs=History(eta,phi,y,np.zeros_like(valid)).window(3)
    all_tie=noobs.rank(libs['flat'],inc);assert all_tie['canonical']==0 and all_tie['choice']==inc and all_tie['ties']==881
    canonical=f((0,1,2),3);aka=f((0,1,3),3)
    phi_alias=phi[4].copy();phi_alias[:,(aka-1)//4]=phi_alias[:,(canonical-1)//4]
    assert matches_library(aka,np.array([0,*range(canonical-3,canonical+1)]),phi_alias)
    # Equal rounded losses and distinct raw losses, with a noncanonical incumbent.
    crafted=Window(np.array([1.,1.-3e-12]),np.zeros((1,1)),np.ones((1,1,220)),np.zeros((1,1)),np.ones((1,1),dtype=bool))
    crafted.direct={0:1.,1:1.-3e-12}
    near_tie=crafted.rank(np.array([0,1]),1);assert near_tie['choice']==1 and near_tie['canonical']==0 and near_tie['ties']==2
    forward_mask=valid[4].copy();forward_mask[:3]=False
    g=eta[4]+correction(a['choice'],phi[4]);h=eta[4]+correction(b['choice'],phi[4])
    known,lo,hi=forward(g,h,y[4],forward_mask)
    completions=[]
    for values in product((False,True),repeat=3):
        labels=y[4].copy();labels[:3]=values
        completions.append(loss(g,labels,valid[4])-loss(h,labels,valid[4]))
    assert abs(min(completions)-lo)<1e-10 and abs(max(completions)-hi)<1e-10
    distinct=not matches_library(inc,libs['served_parent'],phi[4])
    assert distinct
    # With nonempty anchor, a restricted nominee can coincide with the flat winner.
    true_child=f((0,1,2),3);yc=correction(true_child,phi)>0
    wc=History(eta,phi,yc,valid).window(3)
    assert all(wc.rank(libs[k],0)['choice']==true_child for k in ('flat','served_parent','ranked_generator'))
    return dict(scope='Manufactured signs and labels only; no experimental inputs, policy results or public targets.',
        family_sizes={k:len(v) for k,v in libs.items()},history_valid=int(valid[:4].sum()),
        flat_outside_parent_id=int(FULL[inc]),retained_ineligible=True,retained_all_missing=True,
        ranker_matches_all_881_direct_losses=True,rounded_tie_keeps_noncanonical=True,
        ranked_equals_served_when_anchor_nonempty=True,empty_anchor_retains_external_incumbent=True,
        on_grid_alias_found=True,shared_flat_parent_winner=int(FULL[true_child]),
        missing_next_rows=3,known_delta=known,sharp_interval=[lo,hi],completions_checked=len(completions))


MODES=('base','warm_anchor','warm_two','warm_child','warm_flat','immediate','served_parent','flat','shifted_parent','ranked_generator','pair_residual')
FLAT=MODES.index('flat')
FLAT_GATE=MODES[6:].index('flat')


def check_close(errors,name,v,target,tol):
    delta=float(np.max(np.abs(np.asarray(v)-np.asarray(target)),initial=0.))
    errors[name]=max(errors.get(name,0.),delta)
    if not np.isfinite(delta) or delta>tol:raise AssertionError((name,delta,tol))


def seed_inputs(pack,seed,receipt):
    def get(key):
        x=pack[f'seed_{seed}_{key}']
        assert sha256(np.ascontiguousarray(x).view('u1')).hexdigest()==receipt['array_sha256'][key]
        return x
    q,mask,y,valid=(get(k) for k in ('bases','feature_masks','labels','valid'))
    assert q.shape==mask.shape==y.shape==valid.shape==(216,64)
    return dict(q=q,z=signs(mask),y=y,valid=valid.astype(bool),history=get('history_block_ids'),release=get('release_before_issue'),
        anchor=get('anchor_ids')[:,FLAT],ranked=get('ranked_parent_ids')[:,FLAT],inc=get('residual_ids')[:,FLAT],
        counts=get('neighbor_counts')[:,FLAT],libs=get('library_counts'),p=get('probabilities')[:,FLAT],
        nominee=get('nominee_ids')[:,FLAT_GATE],pending=get('pending_review_blocks')[:,FLAT_GATE],
        shadow=get('shadow_probabilities')[:,FLAT_GATE])


def get_ranks(data,receipt,k,d):
    f=receipt['clocks'][str(d)]['policies']['flat']; all_ranks=f['rankings']
    ranks={int(r['block_id']):r for r in all_ranks}
    assert len(ranks)==len(all_ranks)
    assert set(ranks)==set(np.flatnonzero(data['counts'][k]))
    for t in range(24,216):
        blocked=any(data['nominee'][k,u]>=0 for u in range(max(24,t-d+1),t))
        assert (t in ranks)==(not blocked)
        if blocked:assert t-d<data['pending'][k,t]<t and data['nominee'][k,t]<0
    return ranks


def audit_seed(law,seed,pack,receipt,cost,errors):
    data=seed_inputs(pack,seed,receipt)
    q,z,y,valid=(data[k] for k in ('q','z','y','valid'))
    phi=products(z)
    histories={};configs=[]
    for k,d in enumerate((2,1)):
        a=int(data['anchor'][k,24]);p=int(data['ranked'][k,24])
        assert 0<=a<FIRST and 0<=p<FIRST
        assert (data['anchor'][k,24:]==a).all() and (data['ranked'][k,24:]==p).all()
        libs=libraries(a,p)
        policies=receipt['clocks'][str(d)]['policies']
        for name,ids in libs.items():
            assert np.array_equal(FULL[ids],policies[name]['eligible_residual_ids'])
            assert (data['libs'][k,MODES.index(name),24:]==len(ids)).all()
        if a not in histories:histories[a]=History(anchored(q,z,a),phi,y,valid)
        configs.append((k,d,a,p,libs,get_ranks(data,receipt,k,d)))
    for t in range(24,216):
        for k,d,a,p,libs,ranks in configs:
            if t not in ranks:continue
            target=ranks[t];end=t-d
            hist_ids=list(range(end-3,end+1))
            assert list(data['history'][k,t])==hist_ids==target['history_block_ids']
            assert list(data['release'][k,hist_ids])==[u+d for u in hist_ids]
            assert int(valid[hist_ids].sum())==target['history_valid_rows']
            inc=local(int(data['inc'][k,t]));hist=histories[a]
            w=hist.window(end)
            tic=perf_counter()
            decisions={name:w.rank(ids,inc) for name,ids in libs.items()}
            cost['four_library_ranking_seconds']+=perf_counter()-tic
            g=decisions['flat'];gc=g['choice']; strict=gc!=inc
            assert int(FULL[inc])==target['incumbent_id']
            assert int(FULL[g['canonical']])==target['winner_id'] and strict==target['strict'],(law,seed,d,t,target['winner_id'],int(FULL[g['canonical']]))
            assert int(data['nominee'][k,t])==(int(FULL[gc]) if strict else -1)
            assert int(data['pending'][k,t])==(t if strict else -1)
            assert g['size']==target['neighborhood_size']==881
            check_close(errors,'history_incumbent_loss',w.raw(inc),target['incumbent_loss'],2e-9)
            check_close(errors,'history_winner_loss',w.raw(g['canonical']),target['winner_loss'],2e-9)
            # Raw orders agree; report decimal-boundary differences even when no ID or action changes.
            check_close(errors,'rounded_winner_loss',g['rounded'],target['winner_rounded_loss'],1.01e-10)
            check_close(errors,'rounded_incumbent_loss',round(w.raw(inc),10),target['incumbent_rounded_loss'],1.01e-10)
            if g['rounded']!=target['winner_rounded_loss']:cost['native_rounded_winner_value_differs']+=1
            if round(w.raw(inc),10)!=target['incumbent_rounded_loss']:cost['native_rounded_incumbent_value_differs']+=1
            cost['valid_raw_rows_rescored_for_winners_and_incumbent']+=int(valid[hist_ids].sum())*len(w.direct)
            for name,r in decisions.items():cost[name+'_candidate_rankings']+=r['size']
            tic=perf_counter();eta=hist.eta[t];off=correction(gc,phi[t]);pg=probability(eta,off)
            check_close(errors,'registered_flat_incumbent_probability',probability(eta,correction(inc,phi[t])),data['p'][k,t],2e-14)
            if strict:check_close(errors,'registered_flat_nominee_probability',pg,data['shadow'][k,t],2e-14)
            else:assert np.isnan(data['shadow'][k,t]).all()
            row=dict(law=law,seed=seed,delay=d,issue=t,phase='stable' if t<56 else 'changed',
                released_originals=','.join(map(str,hist_ids)),history_valid=int(w.valid.sum()),
                anchor=a,ranked_generator_id=p,incumbent=int(FULL[inc]),flat_action='hold' if not strict else 'delete' if not gc else 'propose',
                issued=len(q[t]),settled=int(valid[t].sum()),flat_issue_loss=loss(eta+off,y[t],valid[t]))
            for name,r in decisions.items():
                ch=r['choice'];h=correction(ch,phi[t])
                gap=round(r['rounded']-g['rounded'],10)
                assert gap>=0,(law,seed,d,t,name,gap)
                external=gc not in libs[name]
                different=(h!=off)
                for key,value in dict(choice=int(FULL[ch]),canonical=int(FULL[r['canonical']]),candidate_count=r['size'],ties=r['ties'],
                    incumbent_external=r['incumbent_external'],past_loss=r['raw'],rounded_loss=r['rounded'],history_gap=gap).items():
                    row[name+'_'+key]=value
                if name=='flat':continue
                observed,lo,hi=forward(eta+off,eta+h,y[t],valid[t])
                for key,value in dict(flat_external=external,flat_nominee_external=bool(strict and external),
                    external_matches_chosen_grid=bool(strict and external and not different.any()),
                    external_matches_any_generated_grid=bool(strict and external and matches_library(gc,libs[name],phi[t])),
                    changed_cases=int(different.sum()),changed_settled=int((different&valid[t]).sum()),delta=observed,lower=lo,upper=hi).items():
                    row[name+'_'+key]=value
            if a:assert row['served_parent_choice']==row['ranked_generator_choice']
            cost['forward_score_and_verification_seconds']+=perf_counter()-tic
            yield row
    cost['unique_prepared_blocks']+=sum(h.prepared for h in histories.values())
    cost['block_preparation_seconds']+=sum(h.preparation_seconds for h in histories.values())
    cost['peak_block_score_array_bytes_per_anchor']=max(cost['peak_block_score_array_bytes_per_anchor'],max(h.scores.nbytes for h in histories.values()))
    cost['peak_triple_sign_array_bytes']=max(cost['peak_triple_sign_array_bytes'],phi.nbytes)


def paired(values):
    mean=statistics.mean(values);radius=1.96*statistics.stdev(values)/math.sqrt(len(values))
    return dict(mean=mean,lower=mean-radius,upper=mean+radius,flat_wins=sum(v< -1e-8 for v in values),
                ties=sum(abs(v)<=1e-8 for v in values),flat_losses=sum(v>1e-8 for v in values))


def summarize(rows,lib):
    def val(r,key):return r[lib+'_'+key]
    sums={s:math.fsum(val(r,'delta') for r in rows if r['seed']==s) for s in SEEDS}
    num=lambda k:sum(bool(val(r,k)) for r in rows)
    total=lambda k:math.fsum(val(r,k) for r in rows)
    return dict(opportunities=len(rows),issued=sum(r['issued'] for r in rows),settled=sum(r['settled'] for r in rows),
        flat_holds=sum(r['flat_action']=='hold' for r in rows),flat_deletes=sum(r['flat_action']=='delete' for r in rows),
        flat_nonempty_proposals=sum(r['flat_action']=='propose' for r in rows),distinct_winner_id=sum(r['flat_choice']!=val(r,'choice') for r in rows),
        different_panels=num('changed_cases'),different_cases=int(total('changed_cases')),different_settled=int(total('changed_settled')),
        flat_strictly_better_history=num('history_gap'),historical_gain_nats=total('history_gap'),
        flat_historical_dominance_violations=sum(val(r,'history_gap')<0 for r in rows),
        flat_nominations_outside_library=num('flat_nominee_external'),outside_nominee_same_as_chosen_panel=num('external_matches_chosen_grid'),
        outside_nominee_same_as_any_generated_panel=num('external_matches_any_generated_grid'),
        outside_incumbent_considered=num('incumbent_external'),
        outside_incumbent_retained=sum(val(r,'incumbent_external') and r['incumbent']==val(r,'choice') for r in rows),
        flat_multiple_rounded_minima=sum(r['flat_ties']>1 for r in rows),library_multiple_rounded_minima=sum(val(r,'ties')>1 for r in rows),
        flat_minus_library_nats=total('delta'),sharp_lower_nats=total('lower'),sharp_upper_nats=total('upper'),per_seed=sums,paired=paired(list(sums.values())))


def report_text(r):
    lines=['# Controlled nominations on the same released history','',
        'At every eligible issue of the archived flat gated policy, all four libraries rank the same incumbent on the same four released blocks. The independent ranking first chooses a candidate, then scores it on the subsequently observed labels for that issue. Each comparison below is **flat minus the served-parent candidate**, summed on these issue panels and averaged across all 24 seeds. Negative values favor flat nomination. Intervals are paired mean ±1.96 seed standard errors.','',
        '| Law | Delay | Flat opportunities | Settled cases | Flat strictly lower historical loss | Different issued panels | Forward difference, nats/seed [95% interval] | Flat seed wins / ties / losses |',
        '|---|---:|---:|---:|---:|---:|---:|---:|']
    for law in LAWS:
        for d in (2,1):
            x=r['law_clock'][law][str(d)]['full']['served_parent'];p=x['paired']
            lines.append(f"| {law} | {d} | {x['opportunities']:,} | {x['settled']:,} | {x['flat_strictly_better_history']:,} | {x['different_panels']:,} | {p['mean']:+.3f} [{p['lower']:+.3f}, {p['upper']:+.3f}] | {p['flat_wins']} / {p['ties']} / {p['flat_losses']} |")
    primary=r['law_clock']['shared']['2']['full']['served_parent']
    lines+=['',f"On the primary delayed law, {primary['flat_nominations_outside_library']:,} actual flat nominees fell outside the parent's generated library. Of those, {primary['outside_nominee_same_as_chosen_panel']:,} issued exactly the same probabilities as the parent's selected candidate and {primary['outside_nominee_same_as_any_generated_panel']:,} matched any generated option on that issue grid. The restricted ranker retained an out-of-library incumbent {primary['outside_incumbent_retained']:,} times in {primary['outside_incumbent_considered']:,} eligible comparisons with one available."]
    lines+=['','The JSON gives each other library, all 24 seed totals, stable and changed phases, flat no-change, deletion and nonempty proposals, including zero-effect issues. Every issue record includes the history block IDs, frozen anchor, generator, incumbent, chosen and canonical candidate IDs, counts and rounded objectives. The full-support ID and equality on the issued input grid are tracked separately.','',
         f"The diagnostic checked {r['unique_issues']:,} unique law/seed/clock/issue panels across the five laws. All subsequent observations in this controlled release settled. On this dataset the unknown-outcome lower and upper bounds equal the observed signed totals. Current outcomes enter only after all four choices are made. A different candidate could fail fresh confirmation, and installing it could change future nominations. These scores describe unconstrained issuance of a candidate on its nomination panel. [Registered question](common_history.md) · [All comparisons, seed intervals, input digests and work](common_history_controlled.json) · [All issues](common_history_controlled.issues.csv.gz) · [Fixture](common_history_controlled.fixture.json)"]
    phase=r['law_clock']['shared']['2']
    w=r['audit_work'];err=r['verification_maximum_errors']
    lines+=['',f"The delayed shared-law forward difference comprised {phase['stable']['served_parent']['paired']['mean']:+.2f} nats per seed in the stable prefix and {phase['changed']['served_parent']['paired']['mean']:+.2f} after onset. After onset, flat minus served-parent was {r['law_clock']['one_overlap']['2']['changed']['served_parent']['paired']['mean']:+.2f} on the one-overlap law and {r['law_clock']['disjoint']['2']['changed']['served_parent']['paired']['mean']:+.2f} on the disjoint law. A restricted candidate in this audit can keep a flat incumbent outside its own library. An independently evolving served-parent policy starting empty cannot acquire that incumbent through its parent library.",'',
        f"All archived flat canonical winners, holds, opens, release histories and incumbent/nominee probabilities matched. The largest raw historical loss discrepancy was {max(err['history_winner_loss'],err['history_incumbent_loss']):.2g} nats. At ten decimal places {w.get('native_rounded_winner_value_differs',0)} winner values and {w.get('native_rounded_incumbent_value_differs',0)} incumbent values differed from the native value by one rounding unit. No candidate ID or strict decision changed. The independent calculation ranked {w['flat_candidate_rankings']:,} flat candidates and {w['served_parent_candidate_rankings']:,} served-parent candidates, including the incumbent where required. Preparing released blocks took {w['block_preparation_seconds']:.2f} s, ranking the four libraries took {w['four_library_ranking_seconds']:.2f} s and verifying and scoring issue panels took {w['forward_score_and_verification_seconds']:.2f} s in this run. These are audit timings."]
    (HERE/'common_history_controlled.md').write_text('\n'.join(lines)+'\n')


def run():
    manifest_path=DATA/'controlled.json';manifest=json.loads(manifest_path.read_text())
    assert tuple(manifest['policies'])==MODES and tuple(manifest['delays'])==(2,1) and tuple(manifest['seeds'])==tuple(SEEDS)
    expected=[None]+[[*term,a] for term in (*PAIRS,*TRIPLES) for a in OFFSETS]
    assert manifest['entries']==expected
    cost=Counter();errors={};summary={};fingerprints={};n=0
    out=HERE/'common_history_controlled.issues.csv.gz'
    started=perf_counter()
    with out.open('wb') as raw,gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0) as gz,io.TextIOWrapper(gz,newline='',encoding='utf8') as f:
        writer=None
        for law in LAWS:
            arrays=DATA/f'{law}.npz';events=DATA/f'{law}.jsonl.gz'
            for src,key in [(arrays,'ledgers'),(events,'event_ledgers')]:
                fingerprints[src.name]=sha(src);assert fingerprints[src.name]==manifest[key][src.name]
            rows=[]
            with np.load(arrays,allow_pickle=False) as ar,gzip.open(events,'rt') as event:
                for seed,line in zip(SEEDS,event,strict=True):
                    receipt=json.loads(line);assert receipt['seed']==seed and receipt['law']==law
                    rows.extend(audit_seed(law,seed,ar,receipt,cost,errors))
            keys={(x['seed'],x['delay'],x['issue']) for x in rows};assert len(keys)==len(rows)
            if writer is None:writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader()
            writer.writerows(rows);n+=len(rows)
            summary[law]={}
            for d in (2,1):
                rr=[r for r in rows if r['delay']==d]
                groups={'full':rr,'stable':[r for r in rr if r['phase']=='stable'],'changed':[r for r in rr if r['phase']=='changed']}
                groups.update({a:[r for r in rr if r['flat_action']==a] for a in ('hold','propose','delete')})
                summary[law][str(d)]={key:{name:summarize(group,name) for name in LIBRARIES[1:]} for key,group in groups.items()}
            print(law,len(rows),flush=True)
    r=dict(scope='Common flat-gate opportunities, all five controlled laws and both clocks, all 24 original seeds.',
        unique_issues=n,artifact_bytes=out.stat().st_size,issue_sha256=sha(out),inputs=fingerprints,
        manifest_sha256=sha(manifest_path),protocol_sha256=sha(HERE/'common_history.md'),script_sha256=sha(Path(__file__)),
        law_clock=summary,verification_maximum_errors=errors,audit_work=cost,elapsed_seconds=perf_counter()-started)
    (HERE/'common_history_controlled.json').write_text(json.dumps(r,indent=2,allow_nan=False)+'\n');report_text(r)


def adapter_fixture():
    # A ledger-shaped fixture exercises both real axis layouts and the unavailable-label case.
    seed=-19
    q=np.full((216,64),.5);masks=np.zeros_like(q,dtype=np.uint16)
    fields=dict(bases=q,feature_masks=masks,labels=np.zeros_like(q,dtype='u1'),valid=np.zeros_like(q,dtype=bool),
        release_before_issue=np.full((2,216),-1),history_block_ids=np.full((2,216,4),-1),
        nominee_ids=np.full((2,5,216),-1),pending_review_blocks=np.full((2,5,216),-1),
        shadow_probabilities=np.full((2,5,216,64),np.nan),probabilities=np.full((2,11,216,64),.5))
    for name in ('anchor_ids','ranked_parent_ids','residual_ids','neighbor_counts','library_counts'):
        fields[name]=np.zeros((2,11,216),dtype=int)
    fields['ranked_parent_ids'][:,:,24:]=4
    libs=libraries(0,4)
    for name,ids in libs.items():fields['library_counts'][:,MODES.index(name),24:]=len(ids)
    fields['neighbor_counts'][:,FLAT,24:]=881
    receipt=dict(seed=seed,law='designed',clocks={})
    for k,d in enumerate((2,1)):
        fields['release_before_issue'][k,:-d]=np.arange(d,216)
        hist=fields['history_block_ids'][k]
        records=[]
        for t in range(24,216):
            hist[t]=list(range(t-d-3,t-d+1))
            records.append(dict(block_id=t,incumbent_id=0,winner_id=0,strict=False,history_block_ids=hist[t].tolist(),
                history_valid_rows=0,neighborhood_size=881,incumbent_loss=0.,winner_loss=0.,winner_rounded_loss=0.,incumbent_rounded_loss=0.))
        pol={n:dict(eligible_residual_ids=FULL[ids].tolist()) for n,ids in libs.items()}
        pol['flat']['rankings']=records;receipt['clocks'][str(d)]=dict(policies=pol)
    receipt['array_sha256']={n:sha256(np.ascontiguousarray(v).view('u1')).hexdigest() for n,v in fields.items()}
    pack={f'seed_{seed}_{n}':v for n,v in fields.items()}
    errors={};rows=list(audit_seed('designed',seed,pack,receipt,Counter(),errors))
    assert len(rows)==384 and all(r['flat_action']=='hold' and r['settled']==0 and r['flat_ties']==881 for r in rows)
    assert all(r['served_parent_delta']==r['served_parent_lower']==r['served_parent_upper']==0 for r in rows)
    return dict(synthetic_unsettled_scored_issues=len(rows),max_probability_error=errors['registered_flat_incumbent_probability'])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--fixture',action='store_true')
    args=parser.parse_args()
    if args.fixture:
        r=fixture();r['archive_schema_fixture']=adapter_fixture();(HERE/'common_history_controlled.fixture.json').write_text(json.dumps(r,indent=2)+'\n');print(r)
    else:run()
