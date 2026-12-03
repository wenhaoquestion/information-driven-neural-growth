"""Audit issued tree functions, searched edits and split benefits against the fitted parent."""
import csv
import gzip
import json
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent / 'results'
WINDOWS = {'full': (24,216), 'stable': (24,56), 'changed': (56,216), 'early': (56,72), 'late': (72,216)}
GRID = np.array([-1.5,-1,-.5,-.25,-.125,0,.125,.25,.5,1,1.5])
MASKS = np.arange(4096)
X = (MASKS[:, None] >> np.arange(12)) & 1
SCORES = ('joint','conditional','marginal','expected_joint','expected_conditional','expected_marginal')
EVENTS = ('rankings','strict_rankings','candidates','supported_split_options','unsupported_split_options',
          'distinct_discordant_partitions','distinct_objective_partitions','nominations','installed','terminal_reviews',
          'terminal_qualified','upper','lower','horizon','terminal_censored','issued_shadows','used_shadows','discarded_shadows',
          'warm_splits','immediate_edits','confirmed_splits','signal_split_edits','nuisance_split_edits',
          'split_nominations','refit_nominations','merge_nominations','split_edits','refit_edits','merge_edits')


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


def scores(p,y,theta):
    n=p[...,1]+p[...,3];s=p[...,2]+p[...,3]
    nstar=theta[...,1]+theta[...,3];sstar=theta[...,2]+theta[...,3]
    logp=-np.log(p);c=-np.log(p[...,1:3]/(p[...,1]+p[...,2])[...,None])
    nbit=(y&1).astype(bool);sbit=(y>>1).astype(bool)
    mar=-.5*(np.log(np.where(nbit,n,1-n))+np.log(np.where(sbit,s,1-s)))
    emar=-.5*(nstar*np.log(n)+(1-nstar)*np.log1p(-n)+sstar*np.log(s)+(1-sstar)*np.log1p(-s))
    return np.stack([v.sum(axis=-1) for v in
        (np.take_along_axis(logp,y[...,None],axis=-1)[...,0],
         np.where(y==1,c[...,0],np.where(y==2,c[...,1],0)),mar,(theta*logp).sum(axis=-1),
         (theta[...,1:3]*c).sum(axis=-1),emar)],axis=-1)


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
        stream=gzip.open(path,'wt',newline='') if path.suffix=='.gz' else path.open('w',newline='')
        with stream:
            writer=None
            def add(row):
                nonlocal writer
                if writer is None:
                    writer=csv.DictWriter(stream,fieldnames=list(row));writer.writeheader()
                writer.writerow(row)
            yield add
    return open_table()


def read_law(law,manifest,emit):
    modes=manifest['policies'];gated=manifest['search_policies'];native=manifest['native_policies']
    with np.load(OUT/(law+'.npz')) as pack,gzip.open(OUT/(law+'.jsonl.gz'),'rt') as raw:
        for line in raw:
            rec=json.loads(line);seed=rec['seed'];roles=rec['coordinates']
            def data(key):return pack[f'seed_{seed}_{key}']
            p=data('probabilities');theta=data('true_probabilities');y=data('label_states').astype(int)
            q=data('bases');bits=data('feature_masks')
            ids=data('tree_ids');trees=[nested(t) for t in rec['tree_catalog']]
            src={name:data(name) for name in ('shadow_incumbent_probabilities','shadow_probabilities','parent_probabilities')}
            pos={tree:i for i,tree in enumerate(trees)}
            def tid(t):return pos.get(nested(t))
            assert np.all(data('complete'))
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
                    key=dict(law=law,seed=seed,delay=d,policy=mode)
                    arm=rec['clocks'][str(d)]['policies'].get(mode,{})
                    obj='marginal' if mode.startswith('marginal') else 'conditional'
                    gi=gated.index(mode) if mode in gated else None
                    ysc=1 if obj=='conditional' else 2
                    counts=[Counter() for _ in range(216)]
                    def inc(t,**values):counts[t].update(values)
                    def search(r):
                        inc(r['block_id'],rankings=1,strict_rankings=int(r['strict']),candidates=r['candidate_count'],
                            supported_split_options=r['eligible_splits'],unsupported_split_options=r['ineligible_splits'],
                            distinct_discordant_partitions=r['distinct_partitions'],distinct_objective_partitions=r['distinct_score_partitions'])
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
                    warm_size=None if (warm_tree is None or mode in ('bank','truth','product')) else structural(warm_tree)[0]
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
                        sv=scores(forecast,y[t],theta[t]);pv=scores(parent,y[t],theta[t]);diff=pv-sv
                        assert abs(diff[ysc]-ss['gain_over_parent'])<1e-10
                        emit['first'](dict(**key,origin=origin,service_issue=t,source=source,objective=obj,
                            tree_id=tid(tr),parent_tree_id=tid(pr),complete=ss['complete_count'],discordant=ss['discordant_count'],
                            terminal_release=int(ss['terminal']),native_gain=ss['gain_over_parent'],**vector_fields('gain',diff)))
                        if source=='confirmed':service[origin]=(t,diff)
                    if gi is not None:
                        incv,trial,par=(scores(src[n][ci,gi],y,theta) for n in src)
                    for e in arm.get('reviews',[]):
                        origin,t=e['origin'],e['block_id'];effective=e['effective_issue_id'];kind=e['edit'];r=ranks[origin]
                        chosen=e['issued_issue_ids'][:e['panels_used']];incumbent_gain=(incv[chosen]-trial[chosen]).sum(axis=0)
                        parent_gain=(par[chosen]-trial[chosen]).sum(axis=0) if kind=='split' else None
                        assert abs(incumbent_gain[ysc]-e['cumulative_gain'])<1e-8
                        assert abs(incumbent_gain[0]-incumbent_gain[1])<1e-8
                        if parent_gain is not None:assert abs(parent_gain[ysc]-e['split_gain_over_parent'])<1e-8
                        inc(origin,nominations=1,**{kind+'_nominations':1});inc(t,**{e['reason']:1},terminal_reviews=int(e['terminal']),terminal_qualified=int(e['terminal'] and e['qualified']))
                        if e['installed']:
                            inc(effective,installed=1);adoption(effective,kind,e['predicate'],'confirmed')
                        serve_id,serve_gain=service.get(origin,(None,None))
                        assert (serve_id is not None)==bool(e['installed'] and kind=='split')
                        emit['edits'](dict(**key,origin=origin,decisive_origin=t,release_before_issue=e['release_before_issue'],effective_issue=effective,
                            objective=obj,edit=kind,path=''.join(str(i) for i in e['path']),split_predicate=e['predicate'],
                            signal_predicate_at_origin=(int(e['predicate'] in targets[origin>=56][1]) if kind=='split' else None),
                            incumbent_id=tid(e['incumbent_tree']),nominee_id=tid(e['nominee_tree']),parent_id=tid(e['parent_tree']),
                            history_gain=r['incumbent_loss']-r['winner_loss'],history_gain_over_parent=(r['parent_history_loss']-r['winner_loss'] if kind=='split' else None),
                            issued=len(e['issued_issue_ids']),used=len(chosen),discarded=len(e['discarded_issue_ids']),complete=e['cumulative_complete'],
                            discordant=e['cumulative_discordant'],reason=e['reason'],qualified=int(e['qualified']),terminal=int(e['terminal']),installed=int(e['installed']),
                            first_service=serve_id,**vector_fields('confirmation_gain',incumbent_gain),
                            **vector_fields('confirmation_gain_over_parent',parent_gain),**vector_fields('first_service_gain_over_parent',serve_gain)))
                    discrete=mode in native and mode!='bank'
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
        path=OUT/name
        opener=gzip.open if path.suffix=='.gz' else open
        with opener(path,'rt') as f:yield from csv.DictReader(f)
    service=defaultdict(list)
    for r in rows('structure_service.csv'):
        if r['window']=='changed' and r['delay']=='2':service[r['law'],r['policy']].append(r)
    edits=defaultdict(list)
    for r in rows('structure_reviews.csv.gz'):
        if r['delay']=='2' and int(r['origin'])>=56 and r['edit']=='split':
            edits[r['law'],r['policy']].append(r)
    search=defaultdict(list)
    for r in rows('structure_search.csv'):
        if r['delay']=='2' and r['window']=='changed':search[r['law'],r['policy']].append(r)
    def total(rr,name):return sum(int(r[name]) for r in rr)
    doc=['# Structural service and fitted-parent comparisons','',
         'The 24 paired seeds give 3,840 changed-period issues per policy and law at each clock. A tree can name a predicate even when both branches implement the same offset. Effective dependence requires differing outputs on at least one pair of the 4,096 binary vectors that differ only at that coordinate. A correct conditional function matches every true direction offset. Under the shared-volume law the true aggregate masses also change, so adjusting direction alone cannot recover the full joint law.','',
         '## Service after the change under two-block release','',
         '| Law | Policy | Seeds never serving a split | Signal-predicate issues | Nuisance-predicate issues | Exact conditional issues | Exact full joint issues |',
         '|---|---|---:|---:|---:|---:|---:|']
    for law in ('hetero','uniform','interaction','volume','stationary'):
        for mode in ('conditional','root','marginal','marginal_root','immediate','named'):
            rr=service[law,mode];assert len(rr)==24
            doc.append('| '+' | '.join(map(str,[law,mode,total(rr,'never_served_split'),total(rr,'effective_signal_predicate_issues'),
                total(rr,'effective_nuisance_predicate_issues'),total(rr,'correct_conditional_issues'),total(rr,'correct_full_joint_issues')]))+' |')
    doc += ['','## Prospective splits against the best historical unsplit refit','',
        'Each nomination below began in the changed period. The confirmation and first-service columns sum realized loss of the fitted parent minus loss of the accepted split, using each policy’s own objective. The positive count uses a 10⁻¹⁰ tolerance. Repeated comparison is conditional on acceptance. The release calendar allows an accepted split to originate earlier than a reported service window.','',
        '| Law | Policy | Split nominees | Adopted | Positive on confirmation | Confirmation gain | Positive on first service | First-service gain | Ineligible / tested split options |',
        '|---|---|---:|---:|---:|---:|---:|---:|---:|']
    for law in ('hetero','uniform','interaction','volume','stationary'):
        for m in ('conditional','marginal','named'):
            rr=edits[law,m];kept=[r for r in rr if r['installed']=='1'];met='marginal' if m=='marginal' else 'conditional'
            one=[float(r['confirmation_gain_over_parent_'+met]) for r in kept];two=[float(r['first_service_gain_over_parent_'+met]) for r in kept]
            sr=search[law,m];i=total(sr,'unsupported_split_options');j=total(sr,'supported_split_options')
            doc.append(f'| {law} | {m} | {len(rr)} | {len(kept)} | {sum(v>1e-10 for v in one)} | {sum(one):.2f} | {sum(v>1e-10 for v in two)} | {sum(two):.2f} | {i} / {j+i} |')
    doc+=['','## Other edits, failed reviews and the warm start','',
        'Counts pool all 24 seeds in the changed period under two-block release. Confirmations and terminal dispositions are dated by the decisive evidence panel; split, refit and merge edits are dated by first effective issue. Discarded stages had already been issued when the review stopped. Fixed-root and fixed-tree arms stay in the service archive even when their post-cut edit counts are zero.','',
        '| Law | Policy | Split / refit / merge edits | Upper / lower / horizon | Terminal censored | Terminal qualified without service | Discarded / issued shadows |',
        '|---|---|---:|---:|---:|---:|---:|']
    for law in ('hetero','uniform','interaction','volume','stationary'):
        for m in ('conditional','root','marginal','marginal_root','immediate'):
            sr=search[law,m]
            nums=lambda fields:' / '.join(str(total(sr,f)) for f in fields.split())
            doc.append('| '+' | '.join([law,m,nums('split_edits refit_edits merge_edits'),nums('upper lower horizon'),
                nums('terminal_censored'),nums('terminal_qualified'),nums('discarded_shadows issued_shadows')])+' |')
    warm=Counter(r['commission_leaves'] for r in search['hetero','topology'])
    counts=', '.join(f'{n} leaves on {c} seeds' for n,c in sorted(warm.items()))
    doc += ['',f'At the heterogeneous two-block warm cut, the topology-only policy selected {counts}. Its fixed warm-tree counterpart used the same topology. The other laws share the arrived warm sample and the unrestricted adaptive policies start with one leaf.']
    doc+=['','A split option is one proposed predicate at one eligible-depth incumbent leaf, before child offset fits. A shared predicate partition can generate multiple structural candidates. The underlying search rows retain both distinct-partition counts. Warm greedy searches are priced in the original commission ledgers and resource report. A zero split-option denominator means no structural split was available to that policy.','',
        'The service archive includes both clocks, all policies and all five protocol windows. Its first delays count issues from the beginning of each window, including delay zero for a function already in service. Blank first delays indicate censoring; blank tree-only measures identify forecasts without a single serving tree. The search archive dates proposals by issue, decisions by decisive evidence origin and installations by first effective issue. It counts zero-edit paths. The review and first-service archives retain both fitted objectives, joint loss and the corresponding known-law expectations. A positive gain means lower loss for the proposed tree. [Structural service](structure_service.csv) · [Search and edits](structure_search.csv) · [All gated reviews](structure_reviews.csv.gz) · [All first-service split comparisons](structure_first_service.csv.gz)']
    (OUT/'structural_report.md').write_text('\n'.join(doc)+'\n')


def main():
    from contextlib import ExitStack
    manifest=json.loads((OUT/'controlled.json').read_text())
    with ExitStack() as stack:
        emit={key:stack.enter_context(table_writer(OUT/path)) for key,path in {'service':'structure_service.csv',
            'search':'structure_search.csv','edits':'structure_reviews.csv.gz','first':'structure_first_service.csv.gz'}.items()}
        for law in manifest['laws']:
            read_law(law,manifest,emit);print('structural service and original fitted-parent comparisons',law,flush=True)
    report()


if __name__=='__main__':main()
