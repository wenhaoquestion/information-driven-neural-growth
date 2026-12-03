"""Audit issued tree functions, searched edits and split benefits against the fitted parent."""
import csv
import gzip
import json
import io
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent / 'results'
WINDOWS = {'full': (24,216), 'stable': (24,56), 'changed': (56,216), 'early': (56,72), 'late': (72,216)}
GRID = np.array([-1.5,-1,-.5,-.25,-.125,0,.125,.25,.5,1,1.5])
MASKS = np.arange(4096)
X = (MASKS[:, None] >> np.arange(12)) & 1
SCORES = ('latent_joint','latent_conditional','expected_joint','expected_conditional','complete_joint','complete_direction',
          'observed','north_single_observed','south_single_observed','north_single_latent_joint','south_single_latent_joint','neither_latent_joint')
EVENTS = ('rankings','strict_rankings','candidates','supported_split_options','unsupported_split_options',
          'distinct_discordant_partitions','distinct_objective_partitions','nominations','installed','terminal_reviews',
          'terminal_qualified','upper','lower','horizon','terminal_censored','issued_shadows','used_shadows','discarded_shadows',
          'warm_splits','immediate_edits','confirmed_splits','signal_split_edits','nuisance_split_edits',
          'ineligible_child_fits','split_nominations','refit_nominations','merge_nominations','split_edits','refit_edits','merge_edits')


def nested(tree):
    if tree is None:return None
    if tree[0] == 0:return tuple(tree)
    return (1, tree[1], nested(tree[2]), nested(tree[3]))


@lru_cache(maxsize=6000)
def cube(tree):
    """Exactly enumerate the offset for every possible physical feature vector."""
    if tree[0] == 0:return np.full(4096, GRID[tree[1]], dtype=np.float32)
    return np.where(X[:,tree[1]], cube(tree[3]), cube(tree[2]))


@lru_cache(maxsize=6000)
def structural(tree):
    if tree[0] == 0:return 1, frozenset()
    n1,p1=structural(tree[2]);n2,p2=structural(tree[3])
    return n1+n2, p1|p2|{tree[1]}


def truth_offset(law, changed, roles):
    a,b=roles['A'],roles['B']
    if changed and law=='hetero':return 2*X[:,a]-1, {a}
    if changed and law=='interaction':return (2*X[:,a]-1)*(2*X[:,b]-1), {a,b}
    return np.full(4096, int(changed and law=='uniform')),set()


def scores(p,y,theta,read):
    n,s=read[...,0],read[...,1];pair=(n>=0)&(s>=0);north=(n>=0)&(s<0);south=(s>=0)&(n<0);none=(n<0)&(s<0)
    logp=-np.log(p);c=-np.log(p[...,1:3]/(p[...,1]+p[...,2])[...,None])
    joint=np.take_along_axis(logp,y[...,None],axis=-1)[...,0]
    cond=np.where(y==1,c[...,0],np.where(y==2,c[...,1],0))
    nm=p[...,1]+p[...,3];sm=p[...,2]+p[...,3]
    north_loss=np.where(north,-np.log(np.where(n==1,nm,1-nm)),0.)
    south_loss=np.where(south,-np.log(np.where(s==1,sm,1-sm)),0.)
    complete_joint=np.where(pair,joint,0.)
    vals=(joint,cond,(theta*logp).sum(-1),(theta[...,1:3]*c).sum(-1),complete_joint,
        np.where(pair,cond,0),complete_joint+north_loss+south_loss,north_loss,south_loss,
        np.where(north,joint,0),np.where(south,joint,0),np.where(none,joint,0))
    return np.stack([v.sum(-1) for v in vals],axis=-1)


def check_gain(v):
    assert abs(v[0]-v[1])<1e-8 and abs(v[4]-v[5])<1e-8
    assert abs(v[6]-v[4]-v[7]-v[8])<1e-8
    assert abs(v[0]-v[4]-v[9]-v[10]-v[11])<1e-8


def early_stop(stage_gains,originals):
    total=0.
    for j,val in enumerate(stage_gains,1):
        total+=val
        if total>=np.log(10):return 'upper',j
        if total<=-np.log(10):return 'lower',j
    if len(originals)==4:return 'horizon',4
    return ('terminal_censored' if originals[-1]==215 else 'unissued_censored'),len(originals)


def vector_fields(name,values):
    return {name+'_'+s: (None if values is None else float(values[j])) for j,s in enumerate(SCORES)}


def ratio(a,b):
    return float(a/b) if b else None


def first(mask):
    where=np.flatnonzero(mask)
    return int(where[0]) if len(where) else None


def native_prob(tree,q,features):
    bits=np.asarray(features)[:]
    value=cube(tree)[bits]
    old=q[:,1]/(q[:,1]+q[:,2])
    new=1/(1+np.exp(-np.log(old/(1-old))-value))
    d=q[:,1]+q[:,2]
    return np.column_stack((q[:,0],d*new,d*(1-new),q[:,3]))


def table_writer(path):
    import contextlib
    @contextlib.contextmanager
    def open_table():
        with contextlib.ExitStack() as stack:
            if path.suffix=='.gz':
                raw=stack.enter_context(path.open('wb'))
                gz=stack.enter_context(gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0,compresslevel=3))
                stream=stack.enter_context(io.TextIOWrapper(gz,newline=''))
            else:stream=stack.enter_context(path.open('w',newline=''))
            writer=None
            def add(row):
                nonlocal writer
                if writer is None:
                    writer=csv.DictWriter(stream,fieldnames=list(row));writer.writeheader()
                writer.writerow(row)
            yield add
    return open_table()


def read_condition(law,scenario,manifest,emit):
    stem=law+'_'+scenario
    modes=manifest['policies'];gated=manifest['search_policies'];native=manifest['native_policies']
    with np.load(OUT/(stem+'.npz')) as pack,gzip.open(OUT/(stem+'.jsonl.gz'),'rt') as raw:
        for line in raw:
            rec=json.loads(line);seed=rec['seed'];roles=rec['coordinates']
            def data(key):return pack[f'seed_{seed}_{key}']
            p=data('probabilities');theta=data('true_probabilities');y=data('label_states').astype(int)
            q=data('bases');bits=data('feature_masks');supplied=data('released_labels');complete=data('complete')
            ids=data('tree_ids');trees=[nested(t) for t in rec['tree_catalog']]
            src={name:data(name) for name in ('shadow_probabilities','parent_probabilities')}
            pos={tree:i for i,tree in enumerate(trees)}
            def tid(t):return pos.get(nested(t))
            assert np.all(data('native_valid')) and np.array_equal(complete,np.all(supplied>=0,axis=-1))
            targets=[truth_offset(law,v,roles) for v in (False,True)]
            cube_result={}
            def tree_stats(id_,ch):
                key=(int(id_),ch)
                if key not in cube_result:
                    tree=trees[id_];v=cube(tree);true,sig=targets[ch];n,ps=structural(tree)
                    effective={j for j in ps if (v!=v[MASKS^(1<<j)]).any()}
                    cube_result[key]=(n,bool(ps & sig),bool(ps-sig),bool(effective & sig),bool(effective-sig),
                        float(np.mean((v-true)**2)),np.array_equal(true,v))
                return cube_result[key]
            for ci,d in enumerate(manifest['delays']):
                for mi,mode in enumerate(modes):
                    key=dict(law=law,scenario=scenario,seed=seed,delay=d,policy=mode)
                    arm=rec['clocks'][str(d)]['policies'].get(mode,{})
                    obj='observed' if mode in ('co','oo','root_oo','immediate_oo') else 'complete'
                    gi=gated.index(mode) if mode in gated else None
                    ysc=5 if obj=='complete' else 6
                    counts=[Counter() for _ in range(216)]
                    def inc(t,**values):counts[t].update(values)
                    def search(r):
                        inc(r['block_id'],rankings=1,strict_rankings=int(r['strict']),candidates=r['candidate_count'],
                            supported_split_options=r['eligible_splits'],unsupported_split_options=r['ineligible_splits'],
                            ineligible_child_fits=r['ineligible_split_candidates'],distinct_discordant_partitions=r['distinct_partitions'],distinct_objective_partitions=r['distinct_score_partitions'])
                    def adoption(t,kind,predicate,source):
                        inc(t,**{kind+'_edits':1})
                        if kind=='split':
                            signal=targets[t>=56][1]
                            inc(t,**{('signal' if predicate in signal else 'nuisance')+'_split_edits':1})
                        if source=='immediate':inc(t,immediate_edits=1)
                        if source=='confirmed' and kind=='split':inc(t,confirmed_splits=1)
                    ranks={r['block_id']:r for r in arm.get('rankings',[])}
                    for r in ranks.values():search(r)
                    commission=arm.get('commission') or {}
                    warm_ranks=commission.get('warm_rankings',[])
                    warm_tree=nested(commission.get('tree'))
                    warm_size=None if (warm_tree is None or mode in ('bank_cc','bank_oo','truth')) else structural(warm_tree)[0]
                    for r in commission.get('warm_rankings',[]):
                        if r['strict']:inc(24,warm_splits=1);adoption(24,'split',r['predicate'],'warm')
                    for e in arm.get('immediate_edits',[]):adoption(e['block_id'],e['edit'],e['predicate'],'immediate')
                    for s in arm.get('progress',[]):
                        inc(s['block_id'],issued_shadows=1,used_shadows=int(s['used']),discarded_shadows=int(s['discarded']))
                    service={}
                    for sc,ss in zip(arm.get('service_comparisons',[]),arm.get('split_service',[]),strict=True):
                        t,origin,source=sc['block_id'],sc['origin'],sc['source']
                        tr,pr=nested(sc['tree']),nested(sc['parent_tree'])
                        forecast,parent=np.array(sc['probabilities']),np.array(sc['parent_probabilities'])
                        assert (t,origin,source,tr,pr)==(ss['block_id'],ss['origin'],ss['source'],nested(ss['tree']),nested(ss['parent_tree']))
                        assert np.max(np.abs(forecast-native_prob(tr,q[t],bits[t])))<1e-12
                        assert np.max(np.abs(parent-native_prob(pr,q[t],bits[t])))<1e-12
                        sv=scores(forecast,y[t],theta[t],supplied[t]);pv=scores(parent,y[t],theta[t],supplied[t]);diff=pv-sv;check_gain(diff)
                        assert abs(diff[ysc]-ss['gain_over_parent'])<1e-10
                        emit['first'](dict(**key,origin=origin,service_issue=t,source=source,objective=obj,
                            tree_id=tid(tr),parent_tree_id=tid(pr),complete=ss['complete_count'],discordant=ss['discordant_count'],
                            north_only=ss['north_only_count'],south_only=ss['south_only_count'],neither=ss['neither_count'],terminal_release=int(ss['terminal']),native_gain=ss['gain_over_parent'],**vector_fields('gain',diff)))
                        if source=='confirmed':service[origin]=(t,diff)
                    if gi is not None:
                        incv=scores(p[ci,mi],y,theta,supplied);trial,par=(scores(src[n][ci,gi],y,theta,supplied) for n in src)
                        for stage in arm['progress']:
                            t=stage['block_id'];gain=incv[t]-trial[t];check_gain(gain)
                            v=stage['origin'];rank=ranks[v]
                            pg=par[t]-trial[t] if rank['edit']=='split' else None
                            if pg is not None:check_gain(pg)
                            assert not stage['used'] or abs(gain[ysc]-stage['gain'])<1e-8
                            emit['stage'](dict(**key,origin=v,stage_issue=t,stage_index=stage['shadow_index'],
                                rank_objective=rank['rank_objective'],gate_objective=obj,edit=rank['edit'],used=int(stage['used']),
                                discarded=int(stage['discarded']),terminal=int(stage['terminal']),complete=stage['complete_count'],
                                discordant=stage['discordant_count'],north_only=stage['north_only_count'],south_only=stage['south_only_count'],
                                neither=stage['neither_count'],**vector_fields('gain',gain),**vector_fields('gain_over_parent',pg)))
                    for e in arm.get('reviews',[]):
                        origin,t=e['origin'],e['block_id'];effective=e['effective_issue_id'];kind=e['edit'];r=ranks[origin]
                        chosen=e['issued_issue_ids'][:e['panels_used']];incumbent_gain=(incv[chosen]-trial[chosen]).sum(axis=0)
                        parent_gain=(par[chosen]-trial[chosen]).sum(axis=0) if kind=='split' else None
                        assert abs(incumbent_gain[ysc]-e['cumulative_gain'])<1e-8
                        check_gain(incumbent_gain)
                        if parent_gain is not None:assert abs(parent_gain[ysc]-e['split_gain_over_parent'])<1e-8
                        inc(origin,nominations=1,**{kind+'_nominations':1});inc(t,**{e['reason']:1},terminal_reviews=int(e['terminal']),terminal_qualified=int(e['terminal'] and e['qualified']))
                        if e['installed']:
                            inc(effective,installed=1);adoption(effective,kind,e['predicate'],'confirmed')
                        serve_id,serve_gain=service.get(origin,(None,None))
                        assert (serve_id is not None)==bool(e['installed'] and kind=='split')
                        origins=e['issued_issue_ids']
                        all_gains=(incv[origins]-trial[origins])
                        counter={}
                        for label,index in [('complete',5),('observed',6),('latent',0)]:
                            how,when=early_stop(all_gains[:,index],origins)
                            counter['same_shadow_'+label+'_reason']=how;counter['same_shadow_'+label+'_stages']=when
                            if label==obj:assert (how,when)==(e['reason'],e['panels_used'])
                        emit['edits'](dict(**key,**counter,origin=origin,decisive_origin=t,release_before_issue=e['release_before_issue'],effective_issue=effective,
                            rank_objective=r['rank_objective'],objective=obj,edit=kind,path=''.join(str(i) for i in e['path']),split_predicate=e['predicate'],
                            signal_predicate_at_origin=(int(e['predicate'] in targets[origin>=56][1]) if kind=='split' else None),
                            incumbent_id=tid(e['incumbent_tree']),nominee_id=tid(e['nominee_tree']),parent_id=tid(e['parent_tree']),
                            history_gain=r['incumbent_loss']-r['winner_loss'],history_gain_over_parent=(r['parent_history_loss']-r['winner_loss'] if kind=='split' else None),
                            issued=len(e['issued_issue_ids']),used=len(chosen),discarded=len(e['discarded_issue_ids']),complete=e['cumulative_complete'],
                            discordant=e['cumulative_discordant'],north_only=e['cumulative_north_only'],south_only=e['cumulative_south_only'],neither=e['cumulative_neither'],reason=e['reason'],qualified=int(e['qualified']),terminal=int(e['terminal']),installed=int(e['installed']),
                            first_service=serve_id,**vector_fields('confirmation_gain',incumbent_gain),
                            **vector_fields('confirmation_gain_over_parent',parent_gain),**vector_fields('first_service_gain_over_parent',serve_gain)))
                    discrete=mode in native and mode not in ('bank_cc','bank_oo')
                    attrs=None
                    if discrete:
                        attrs=np.array([tree_stats(ids[ci,mi,t],t>=56) for t in range(216)])
                        exact=attrs[:,6].astype(bool)
                    elif mode=='truth':
                        exact=np.ones(216,bool)
                    else:
                        # A witnessed row with a different direction conditional refutes full-cube equality.
                        orig=p[ci,mi];c=orig[...,1]/orig[...,1:3].sum(axis=-1)
                        target=theta[...,1]/theta[...,1:3].sum(axis=-1)
                        matches=np.max(np.abs(c-target),axis=-1)<1e-12
                        # Warm bank issues the base. For every scored non-tree forecast we require an observed counterexample.
                        assert not matches[24:].any(),(law,seed,d,mode,np.flatnonzero(matches[24:]))
                        exact=matches
                    joint=exact.copy()
                    if law=='volume' and mode!='truth':joint[56:]=False
                    for window,(lo,hi) in WINDOWS.items():
                        a=None if attrs is None else attrs[lo:hi]
                        path=exact[lo:hi];entire=joint[lo:hi]
                        def count(col):return None if a is None else int(a[:,col].sum())
                        grown=None if a is None else a[:,0]>1
                        served=Counter()
                        for c in counts[lo:hi]:served.update(c)
                        wkey=dict(**key,window=window,issues=hi-lo)
                        emit['service'](dict(**wkey,tree_issues=(hi-lo if discrete else 0),multileaf_issues=None if a is None else int(grown.sum()),
                            never_served_split=None if a is None else int(not grown.any()),first_multileaf_delay=None if a is None else first(grown),
                            leaf_sum=count(0),signal_predicate_issues=count(1),nuisance_predicate_issues=count(2),
                            effective_signal_predicate_issues=count(3),effective_nuisance_predicate_issues=count(4),
                            full_cube_offset_mse=None if a is None else float(a[:,5].mean()),correct_conditional_issues=int(path.sum()),
                            first_correct_conditional_delay=first(path),conditional_censored=int(not path.any()),correct_full_joint_issues=int(entire.sum()),
                            first_correct_full_joint_delay=first(entire),full_joint_censored=int(not entire.any()),
                            no_confirmed_splits=int(served['confirmed_splits']==0),no_split_edits=int(served['split_edits']==0)))
                        emit['search'](dict(**wkey,commission_leaves=warm_size,
                            warm_search_steps=len(warm_ranks),warm_supported_split_options=sum(r['eligible_splits'] for r in warm_ranks),
                            warm_unsupported_split_options=sum(r['ineligible_splits'] for r in warm_ranks),**{k:served[k] for k in EVENTS}))


def report():
    def rows(name):
        with (gzip.open if name.endswith('.gz') else open)(OUT/name,'rt') as f:yield from csv.DictReader(f)
    searches=defaultdict(list);services=defaultdict(list);edits=defaultdict(list);paired=defaultdict(Counter)
    for field,group in [('structure_search.csv',searches),('structure_service.csv',services)]:
        for r in rows(field):
            if r['delay']=='2' and r['window']=='changed':group[r['law'],r['scenario'],r['policy']].append(r)
    for r in rows('structure_reviews.csv.gz'):
        if r['delay']=='2' and int(r['origin'])>=56:
            key=(r['law'],r['scenario'],r['policy'])
            if r['edit']=='split':edits[key].append(r)
            c=paired[key];c['all']+=1
            for v in ('complete','observed','latent'):c[v+'_upper']+=int(r['same_shadow_'+v+'_reason']=='upper')
            for v in ('complete','observed'):c[v+'_unissued']+=int(r['same_shadow_'+v+'_reason']=='unissued_censored')
            smaller=int(r['same_shadow_observed_stages'])<int(r['same_shadow_complete_stages'])
            c['earlier_observed']+=int(smaller and r['same_shadow_observed_reason'] in ('upper','lower'))
    def total(rr,k):return sum(int(r[k]) for r in rr)
    doc=['# Structural growth with one or two observed meters','',
         'Each changed-period row pools 24 seeds and 3,840 original issues under two-block release. All factorial arms share the arrived complete-case warm root. A split needs one complete discordance in each child for every ranking objective. A support rejection removes 121 child-coefficient combinations at the proposed leaf and predicate. A true direction function must agree over all 4,096 binary input vectors. The volume law also changes aggregate state probabilities, which every native arm keeps fixed.','',
         '## Changed-period service','',
         '| Law | Feedback | Arm | Split / refit / merge edits | Never served split, seeds | Effective nuisance / signal issues | Exact conditional / joint issues | Rejected / tested split options |','|---|---|---|---:|---:|---:|---:|---:|']
    facts=[]
    for m,name in [('cc','Complete-only'),('oo','Observed-reading')]:
        rr=services['hetero','random',m];sr=searches['hetero','random',m];kept=[r for r in edits['hetero','random',m] if r['installed']=='1']
        first=[float(r['first_service_gain_over_parent_latent_joint']) for r in kept]
        facts.append(f"{name} growth served the exact latent function on {total(rr,'correct_full_joint_issues'):,} of 3,840 changed-period issues. Of {len(kept)} splits nominated after onset and installed, {sum(x>1e-10 for x in first)} improved on the fitted parent at first service by latent joint loss (total gain {sum(first):+.2f} nats).")
    doc[2:2]=['Under heterogeneous change, independent random outages and two-block release, all 24 seeds served a split. '+' '.join(facts),'']
    for (law,sc,m),sr in searches.items():
        if m not in ('cc','co','oc','oo'):continue
        rr=services[law,sc,m];assert len(rr)==24
        n=total(sr,'unsupported_split_options');tests=n+total(sr,'supported_split_options')
        doc.append(f"| {law} | {sc} | {m} | {total(sr,'split_edits')} / {total(sr,'refit_edits')} / {total(sr,'merge_edits')} | {total(rr,'never_served_split')} | {total(rr,'effective_nuisance_predicate_issues')} / {total(rr,'effective_signal_predicate_issues')} | {total(rr,'correct_conditional_issues')} / {total(rr,'correct_full_joint_issues')} | {n} / {tests} |")
    doc+=['','## Installed splits versus the fitted unsplit parent','',
        'The nomination window starts at issue 56. The comparator refits the historical parent using the arm’s own ranking objective. Confirmation sums cover only authoritative stages of installed splits. First service uses the first later issued panel. Positive gains favor splitting, in total nats over the original hours. Complete and observed columns reprice the exact same issued forecasts. Observed sums the compatible joint mass on visible bits; the final column reveals both latent meters only at assessment.','',
        '| Law | Feedback | Arm | Split nominees / installed | Confirmation complete / observed | First service complete / observed | First service latent joint |','|---|---|---|---:|---:|---:|---:|']
    for law,sc,m in searches:
        if m not in ('cc','oo'):continue
        rr=edits[law,sc,m];keep=[r for r in rr if r['installed']=='1']
        def gain(when,metric):return sum(float(r[when+'_gain_over_parent_'+metric]) for r in keep)
        doc.append(f"| {law} | {sc} | {m} | {len(rr)} / {len(keep)} | {gain('confirmation','complete_direction'):.2f} / {gain('confirmation','observed'):.2f} | {gain('first_service','complete_direction'):.2f} / {gain('first_service','observed'):.2f} | {gain('first_service','latent_joint'):.2f} |")
    doc+=['','## Two likelihoods on the same issued review','',
        'For each changed-period nominee, reapply each barrier to the exact frozen incumbent and challenger on every panel actually issued for that nomination. Already-issued discarded overlap remains available here only as a diagnostic. If the alternate rule needs a panel that the deployed policy never issued, the comparison is censored. The latent calculation supplies both true bits only to the evaluator. These comparisons do not replay the alternative policy’s subsequent nominations.','',
        '| Law | Feedback | Actual arm | Nominations | Upper complete / observed / latent | Observed crossed earlier | Unissued censor complete / observed |','|---|---|---|---:|---:|---:|---:|']
    for (law,sc,m),cnt in paired.items():
        if m not in ('cc','oo'):continue
        doc.append(f"| {law} | {sc} | {m} | {cnt['all']} | {cnt['complete_upper']} / {cnt['observed_upper']} / {cnt['latent_upper']} | {cnt['earlier_observed']} | {cnt['complete_unissued']} / {cnt['observed_unissued']} |")
    doc+=['','Full archives include every clock, law, mask, abstention and zero-growth path. Each original shadow retains its complete-only, observed and latent gains, with separate north-only and south-only contributions. Terminal evidence can qualify without installing. Forecasts for stages issued before an earlier crossing but released afterward appear with discarded=1 and have zero decision authority. Numeric first delays count from the beginning of the associated window; a blank delay with a censor indicator means the function never entered service there. [Original fields](../STUDY_API.md) · [Window service](structure_service.csv) · [Search and disposition counts](structure_search.csv) · [All closed reviews](structure_reviews.csv.gz) · [Every frozen shadow](structure_stage_evidence.csv.gz) · [First-service comparisons](structure_first_service.csv.gz)']
    (OUT/'structural_report.md').write_text('\n'.join(doc)+'\n')


def main():
    from contextlib import ExitStack
    manifest=json.loads((OUT/'controlled.json').read_text())
    with ExitStack() as stack:
        emit={key:stack.enter_context(table_writer(OUT/path)) for key,path in {'service':'structure_service.csv',
            'search':'structure_search.csv','edits':'structure_reviews.csv.gz','first':'structure_first_service.csv.gz','stage':'structure_stage_evidence.csv.gz'}.items()}
        for law in manifest['laws']:
            for scenario in manifest['scenarios']:
                read_condition(law,scenario,manifest,emit);print('reconciled growth and frozen comparisons',law,scenario,flush=True)
    report()


if __name__=='__main__':main()
