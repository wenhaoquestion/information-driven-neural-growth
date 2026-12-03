"""Audit issued tree functions, searched edits and split benefits against the fitted parent."""
import csv
import hashlib
import gzip
import json
import io
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent / 'results'
WINDOWS = {'full': (24,216), 'stable': (24,56), 'changed': (56,216), 'early': (56,72), 'late': (72,216), 'before_recovery':(24,120),'after_recovery':(120,216)}
GRID = np.array([-1.5,-1,-.5,-.25,-.125,0,.125,.25,.5,1,1.5])
MASKS = np.arange(4096)
X = (MASKS[:, None] >> np.arange(12)) & 1
SCORES=('known_a','held_a','held_a_zero','held_a_one','latent_a','expected_held_a','expected_a','latent_joint','expected_joint','complete_a','held_a_known_b')
EVENTS=('rankings','strict_rankings','candidate_trees','legal_locations','eligible_a','eligible_legacy','blocked_by_legacy',
        'chosen_supported','chosen_unsupported','removed_child_fits','history_known_a','history_complete_discordant','nominations','confirmed_splits',
        'installed','qualified','terminal_qualified','terminal_censored','upper','lower','horizon','shadows','used','discarded',
        'immediate','warm_splits','split_edits','refit_edits','merge_edits','signal_split_edits','nuisance_split_edits')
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


def truth_offset(law,changed,roles):
    x,z=roles['X'],roles['Z']
    if changed and law=='subgroup':return 2*X[:,x]-1,{x}
    if changed and law=='interaction':return (2*X[:,x]-1)*(2*X[:,z]-1),{x,z}
    return np.full(4096,int(changed and law=='uniform')),set()


def losses(a,joint,y,theta,true_a,assessment,released):
    y_a=(y&1).astype(bool);nll=-np.where(y_a,np.log(a),np.log1p(-a))
    exp=-(true_a*np.log(a)+(1-true_a)*np.log1p(-a))
    known=released[...,0]>=0;pair=np.all(released>=0,axis=-1)
    assert np.array_equal(assessment,~known)
    mask=lambda val,keep:np.where(keep,val,0)
    logj=-np.log(joint)
    observed=np.take_along_axis(logj,y[...,None],-1)[...,0]
    xs=(mask(nll,known),mask(nll,assessment),mask(nll,assessment&~y_a),mask(nll,assessment&y_a),nll,
        mask(exp,assessment),exp,observed,(theta*logj).sum(-1),mask(nll,pair),mask(nll,assessment&(released[...,1]>=0)))
    return np.stack([v.sum(axis=-1) for v in xs],axis=-1)


def check_gain(v):
    assert abs(v[1]-v[2]-v[3])<1e-8 and abs(v[4]-v[1]-v[0])<1e-8
    assert abs(v[4]-v[7])<1e-8 and abs(v[6]-v[8])<1e-8


@lru_cache(None)
def tie_order(t):
    return sorted(range(64),key=lambda i:(hashlib.sha256(f'R19-synthetic|{t}|{i}|N'.encode()).digest(),i))


def schedule(t,a):
    # Stable sort retains the registered digest order for equal A probability.
    order=np.array(tie_order(t))
    return order[np.argsort(-a[order],kind='stable')[:6]]


def assignments(t,a,parent,labels,true_a,held):
    chosen=schedule(t,a);other=schedule(t,parent)
    touched=len(set(chosen)-set(other));ya=labels&1
    actual=lambda ix:int(ya[ix].sum())
    expect=lambda ix:float(true_a[ix].sum())
    obs=lambda ix:int((held[ix]*ya[ix]).sum())
    return dict(changed_a_hours=touched,split_busy_hits=actual(chosen),parent_busy_hits=actual(other),busy_hits_gain=actual(chosen)-actual(other),
        expected_busy_hits_gain=expect(chosen)-expect(other),held_busy_hits_gain=obs(chosen)-obs(other))
    

def vector_fields(name,values):
    return {name+'_'+s: (None if values is None else float(values[j])) for j,s in enumerate(SCORES)}


def ratio(a,b):
    return float(a/b) if b else None


def first(mask):
    where=np.flatnonzero(mask)
    return int(where[0]) if len(where) else None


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
    stem=law+'_'+scenario;modes=manifest['policies'];gated=manifest['search_policies'];native=manifest['native_policies']
    with np.load(OUT/(stem+'.npz')) as pack,gzip.open(OUT/(stem+'.jsonl.gz'),'rt') as raw:
        for line in raw:
            rec=json.loads(line);seed=rec['seed'];roles=rec['coordinates']
            def data(k):return pack[f'seed_{seed}_{k}']
            p=data('probabilities');a=data('a_probabilities');theta=data('true_probabilities');true_a=data('true_a')
            y=data('label_states').astype(np.intp);hold=data('assessment_mask');read=data('released_labels')
            ids=data('tree_ids');trees=[nested(t) for t in rec['tree_catalog']];pos={v:i for i,v in enumerate(trees)}
            lookup=lambda t:None if t is None else pos[nested(t)]
            shadow=data('shadow_probabilities');sha_a=data('shadow_a_probabilities')
            parent=data('parent_probabilities');par_a=data('parent_a_probabilities')
            targets=[truth_offset(law,changed,roles) for changed in (False,True)]
            cache={}
            def tree_stats(id_,ch):
                k=(int(id_),ch)
                if k not in cache:
                    v=cube(trees[id_]);target,sig=targets[ch];n,pr=structural(trees[id_])
                    eff={j for j in pr if (v!=v[MASKS^(1<<j)]).any()}
                    cache[k]=n,bool(eff & sig),bool(eff-sig),bool(pr & sig),bool(pr-sig),float(np.mean((v-target)**2)),bool(np.array_equal(v,target))
                return cache[k]
            for ci,d in enumerate(manifest['delays']):
                for mi,m in enumerate(modes):
                    key=dict(law=law,scenario=scenario,seed=seed,delay=d,policy=m)
                    arm=rec['clocks'][str(d)]['policies'].get(m,{})
                    gi=gated.index(m) if m in gated else None
                    tally=[Counter() for _ in range(216)]
                    def add(t,**v):tally[t].update(v)
                    def adopt(t,kind,predicate):
                        add(t,**{kind+'_edits':1})
                        if kind=='split':add(t,**{('signal' if predicate in targets[t>=56][1] else 'nuisance')+'_split_edits':1})
                    commission=arm.get('commission') or {}
                    for r in commission.get('warm_rankings',[]):
                        if r['strict']:adopt(24,'split',r['predicate']);add(24,warm_splits=1)
                    ranks={r['block_id']:r for r in arm.get('rankings',[])}
                    for t,r in ranks.items():
                        active=r['eligible_splits'];legal=r['legal_split_locations'];e1=r['eligible_a_splits'];e0=r['eligible_legacy_splits']
                        assert 0<=e0<=e1<=legal and r['blocked_by_legacy_locations']==e1-e0
                        assert active==(e0 if r['support_rule']=='complete_discordant' else e1)
                        assert legal-active==r['ineligible_splits'] and 121*(legal-active)==r['ineligible_split_candidates']
                        if scenario!='available' and 24+d+3<=t<(216 if scenario=='permanent' else 120+d):
                            assert e0==r['discordant_rows']==0
                        add(t,rankings=1,strict_rankings=int(r['strict']),candidate_trees=r['candidate_count'],legal_locations=legal,
                            eligible_a=e1,eligible_legacy=e0,blocked_by_legacy=e1-e0,chosen_supported=active,
                            chosen_unsupported=legal-active,removed_child_fits=121*(legal-active),
                            history_known_a=r['known_a_rows'],history_complete_discordant=r['discordant_rows'])
                        emit['rank'](dict(**key,issue=t,incumbent=lookup(r['incumbent_tree']),winner=lookup(r['winner_tree']),strict=int(r['strict']),
                            edit=r['edit'],predicate=r['predicate'],history_origins=' '.join(map(str,r['history_block_ids'])),known_a=r['known_a_rows'],
                            complete=r['complete_rows'],discordant=r['discordant_rows'],a_only=r['a_only_rows'],b_only=r['b_only_rows'],neither=r['neither_rows'],
                            legal_locations=legal,eligible_a=e1,eligible_legacy=e0,blocked_by_legacy=e1-e0,active_eligible=active,
                            candidates=r['candidate_count'],ineligible_child_fits=r['ineligible_split_candidates']))
                    for r in arm.get('immediate_edits',[]):
                        t=r['block_id'];adopt(t,r['edit'],r['predicate']);add(t,immediate=1)
                    first_by_origin={}
                    for sc,e in zip(arm.get('service_comparisons',[]),arm.get('split_service',[]),strict=True):
                        t=sc['block_id'];o=sc['origin'];c=np.array(sc['a_probabilities']);pa=np.array(sc['parent_a_probabilities'])
                        child=losses(c,np.array(sc['probabilities']),y[t],theta[t],true_a[t],hold[t],read[t])
                        par=losses(pa,np.array(sc['parent_probabilities']),y[t],theta[t],true_a[t],hold[t],read[t])
                        gain=par-child;check_gain(gain);assert abs(gain[0]-e['gain_over_parent'])<1e-8
                        act=assignments(t,c,pa,y[t],true_a[t],hold[t])
                        meta=dict(service_issue=t,source=sc['source'],tree_id=lookup(sc['tree']),parent_id=lookup(sc['parent_tree']),
                            known_a=e['known_a_count'],held_a=int(hold[t].sum()),held_pos=int((hold[t]* (y[t]&1)).sum()),
                            complete=e['complete_count'],discordant=e['discordant_count'],terminal=int(e['terminal']))
                        emit['first'](dict(**key,origin=o,**meta,**vector_fields('gain',gain),**act))
                        if sc['source']=='confirmed':first_by_origin[o]=(t,gain,act)
                    if gi is not None:
                        used=losses(a[ci,mi],p[ci,mi],y,theta,true_a,hold,read)
                        trial=losses(sha_a[ci,gi],shadow[ci,gi],y,theta,true_a,hold,read)
                        old=losses(par_a[ci,gi],parent[ci,gi],y,theta,true_a,hold,read)
                        for s in arm['progress']:
                            t=s['block_id'];o=s['origin'];split=ranks[o]['edit']=='split';alt=old[t]-trial[t] if split else None
                            gains=used[t]-trial[t];check_gain(gains)
                            if split:check_gain(alt)
                            if s['used']:assert abs(gains[0]-s['gain'])<1e-8
                            add(t,shadows=1,used=int(s['used']),discarded=int(s['discarded']))
                            emit['stage'](dict(**key,origin=o,stage=t,index=s['shadow_index'],edit=ranks[o]['edit'],used=int(s['used']),
                                discarded=int(s['discarded']),terminal=int(s['terminal']),known_a=s['known_a_count'],held_a=int(hold[t].sum()),
                                held_pos=int((hold[t]*(y[t]&1)).sum()),**vector_fields('gain',gains),**vector_fields('parent_gain',alt)))
                    for e in arm.get('reviews',[]):
                        o,t=e['origin'],e['block_id'];r=ranks[o];kind=e['edit'];ii=e['issued_issue_ids'][:e['panels_used']]
                        g=(used[ii]-trial[ii]).sum(0);pg=(old[ii]-trial[ii]).sum(0) if kind=='split' else None
                        check_gain(g);assert abs(g[0]-e['cumulative_gain'])<1e-8
                        if pg is not None:check_gain(pg);assert abs(pg[0]-e['split_gain_over_parent'])<1e-8
                        add(o,nominations=1);add(t,qualified=int(e['qualified']),terminal_qualified=int(e['qualified'] and e['terminal']),**{e['reason']:1})
                        if e['installed']:
                            eff=e['effective_issue_id'];add(eff,installed=1,confirmed_splits=int(kind=='split'));adopt(eff,kind,e['predicate'])
                        f,fg,fa=first_by_origin.get(o,(None,None,{}));assert (f is not None)==bool(kind=='split' and e['installed'])
                        emit['review'](dict(**key,origin=o,decisive_origin=t,effective_issue=e['effective_issue_id'],edit=kind,predicate=e['predicate'],
                            support_rule=r['support_rule'],incumbent=lookup(e['incumbent_tree']),nominee=lookup(e['nominee_tree']),parent=lookup(e['parent_tree']),
                            history_incumbent_gain=r['incumbent_loss']-r['winner_loss'],history_parent_gain=(r['parent_history_loss']-r['winner_loss'] if kind=='split' else None),
                            issued=len(e['issued_issue_ids']),used=len(ii),discarded=len(e['discarded_issue_ids']),known_a=e['cumulative_known_a'],
                            held_a=int(hold[ii].sum()),held_pos=int((hold[ii]*(y[ii]&1)).sum()),reason=e['reason'],qualified=int(e['qualified']),
                            installed=int(e['installed']),terminal=int(e['terminal']),first_service=f,first_changed_hours=fa.get('changed_a_hours'),
                            **vector_fields('confirmation_gain',g),**vector_fields('confirmation_parent_gain',pg),**vector_fields('first_parent_gain',fg)))
                    discrete=m in native and m!='bank'
                    if discrete:
                        att=np.array([tree_stats(v,t>=56) for t,v in enumerate(ids[ci,mi])]);exact=att[:,-1].astype(bool)
                    elif m=='truth':exact=np.ones(216,bool)
                    else:
                        exact=np.max(abs(a[ci,mi]-true_a),axis=-1)<1e-12
                        assert not exact[24:].any(),(law,scenario,seed,d)
                    joint=exact.copy()
                    if law=='second_only' and m!='truth':joint[56:]=False
                    for window,(lo,hi) in WINDOWS.items():
                        frozen=tally[lo:hi];cnt=Counter()
                        for cc in frozen:cnt.update(cc)
                        dy=att[lo:hi] if discrete else None;cc=exact[lo:hi];jj=joint[lo:hi]
                        k=dict(**key,window=window,issues=hi-lo);grow=dy[:,0]>1 if discrete else None
                        c=lambda n:int(dy[:,n].sum()) if discrete else None
                        emit['service'](dict(**k,multileaf_issues=int(grow.sum()) if discrete else None,never_served_branch=int(not grow.any()) if discrete else None,
                            first_multileaf_delay=first(grow) if discrete else None,leaf_sum=c(0),signal_effective_issues=c(1),nuisance_effective_issues=c(2),
                            signal_named_issues=c(3),nuisance_named_issues=c(4),mean_cube_mse=float(dy[:,5].mean()) if discrete else None,
                            exact_a_issues=int(cc.sum()),first_exact_a_delay=first(cc),a_censored=int(not cc.any()),exact_joint_issues=int(jj.sum()),
                            first_exact_joint_delay=first(jj),joint_censored=int(not jj.any()),no_confirmed_split=int(cnt['confirmed_splits']==0)))
                        emit['search'](dict(**k,**{field:cnt[field] for field in EVENTS}))


def report():
    def rows(name):
        reader=gzip.open if name.endswith('gz') else open
        with reader(OUT/name,'rt') as f:yield from csv.DictReader(f)
    service=defaultdict(list);search=defaultdict(list);split=defaultdict(list);blackout=defaultdict(Counter)
    for k,bag in [('service',service),('search',search)]:
        for r in rows('structure_'+k+'.csv'):
            if r['window']=='changed' and r['delay']=='2':bag[r['law'],r['scenario'],r['policy']].append(r)
    for r in rows('structure_reviews.csv.gz'):
        if r['delay']=='2' and int(r['origin'])>=56 and r['edit']=='split':split[r['law'],r['scenario'],r['policy']].append(r)
    for r in rows('structure_rankings.csv.gz'):
        d=int(r['delay']);t=int(r['issue']);sc=r['scenario']
        if sc=='available' or t<24+d+3 or (sc=='recovery' and t>=120+d):continue
        c=blackout[d,sc,r['policy']];c.update(searches=1,legal=int(r['legal_locations']),a=int(r['eligible_a']),legacy=int(r['eligible_legacy']))
    def count(rr,f):return sum(int(r[f]) for r in rr)
    s1=service['subgroup','permanent','a_support'];s0=service['subgroup','permanent','legacy']
    doc=['# Branch discovery from a single working meter','',
        f"Under persistent subgroup drift and permanent B outage, A-supported growth served the exact A function in {count(s1,'exact_a_issues'):,} of 3,840 post-change issues at the delayed clock. Legacy growth did so in {count(s0,'exact_a_issues'):,}. The number of seeds never serving a branch after onset was {count(s1,'never_served_branch')}/24 and {count(s0,'never_served_branch')}/24, respectively.",'',
        '## Structural service on the permanent outage','',
        'Service counts the actual forecast during each of 160 changed issues on each of 24 seeds at the two-block delay. Effective predicate dependence requires a change in output for at least one pair of the 4,096 feature vectors differing at that coordinate. Full-joint correctness also requires the true conditional B distribution, which changes under second-meter drift.','',
        '| Law | Arm | Seeds never serving a branch | Signal / nuisance issues | Exact A / joint issues | Adopted split / refit / merge |','|---|---|---:|---:|---:|---:|']
    for (law,sc,m),rr in service.items():
        if sc!='permanent' or m not in ('a_support','legacy','root','immediate'):continue
        sr=search[law,sc,m];assert len(rr)==24
        doc.append(f"| {law} | {m} | {count(rr,'never_served_branch')} | {count(rr,'signal_effective_issues')} / {count(rr,'nuisance_effective_issues')} | {count(rr,'exact_a_issues')} / {count(rr,'exact_joint_issues')} | {count(sr,'split_edits')} / {count(sr,'refit_edits')} / {count(sr,'merge_edits')} |")
    doc+=['','## What each supported split added beyond refitting its parent','',
        'The table covers prospective split nominations from block 56 onward under permanent B outage. An accepted split competes with the frozen best unsplit historical parent on the same original issues. Confirmation and first-service gains use nats of parent loss minus split loss. The A audit gains use held-out A observations that supplied no evidence to the learner. Hour replacements and busy-hit differences refer to the two first-service six-hour A schedules.','',
        '| Law | Arm | Nominated / installed | Confirmation known / audit gain | First service known / audit gain | Positive first-service audit gains | First-service replaced hours / busy-hit gain |','|---|---|---:|---:|---:|---:|---:|']
    firstsum=defaultdict(Counter)
    for r in rows('structure_first_service.csv.gz'):
        if r['delay']=='2' and r['source']=='confirmed' and int(r['origin'])>=56 and r['scenario']=='permanent':
            c=firstsum[r['law'],r['policy']];c.update(replaced=int(r['changed_a_hours']),hits=int(r['busy_hits_gain']))
    for law in ('subgroup','uniform','second_only','interaction','stationary'):
        for m in ('a_support','legacy'):
            rr=split[law,'permanent',m];keep=[r for r in rr if int(r['installed'])];gain=lambda k:sum(float(r[k]) for r in keep)
            c=firstsum[law,m];positive=sum(float(r['first_parent_gain_held_a'])>1e-10 for r in keep)
            doc.append(f"| {law} | {m} | {len(rr)} / {len(keep)} | {gain('confirmation_parent_gain_known_a'):.2f} / {gain('confirmation_parent_gain_held_a'):.2f} | {gain('first_parent_gain_known_a'):.2f} / {gain('first_parent_gain_held_a'):.2f} | {positive} | {c['replaced']} / {c['hits']:+} |")
    doc+=['','## Losing all legacy split support','',
        'This comparison starts with the first issue whose four most recent releases all suffered the B outage. It therefore starts at global issue 29 under delay two and 28 under delay one. In recovery it ends immediately before the release of block 120. Counts pool the five laws and all 24 seeds. Each arm is evaluated at its own free search issues and incumbent leaves. Effective locations require positive support in both children.','',
        '| Clock | Scenario | Arm | Searches | Legal leaf–predicate locations | A-eligible / legacy-eligible |','|---:|---|---|---:|---:|---:|']
    for (d,sc,m),c in sorted(blackout.items()):
        if m in ('a_support','legacy'):
            assert c['legacy']==0
            doc.append(f"| {d} | {sc} | {m} | {c['searches']} | {c['legal']} | {c['a']} / {c['legacy']} |")
    doc+=['','The archived rows include warm/adaptive first service, rejected nominations, every issued shadow and terminal and discarded stages. The window-level service archive retains the never-growing paths. Origin dates the proposal; decisive_origin dates the evidence that closed it; effective_issue is the first authorized service. Presenting the three dates separately keeps a terminal qualification from counting as deployment. [Ranked locations and support](structure_rankings.csv.gz) · [Window search totals](structure_search.csv) · [Per-seed service](structure_service.csv) · [Original shadow gains](structure_stages.csv.gz) · [All decisions](structure_reviews.csv.gz) · [First-service gain and selected hours](structure_first_service.csv.gz)']
    (OUT/'structural_report.md').write_text('\n'.join(doc)+'\n')


FILES={'service':'structure_service.csv','search':'structure_search.csv','review':'structure_reviews.csv.gz','first':'structure_first_service.csv.gz',
       'rank':'structure_rankings.csv.gz','stage':'structure_stages.csv.gz'}


def main():
    from contextlib import ExitStack
    manifest=json.loads((OUT/'controlled.json').read_text())
    with ExitStack() as stack:
        emit={k:stack.enter_context(table_writer(OUT/path)) for k,path in FILES.items()}
        for law in manifest['laws']:
            for sc in manifest['scenarios']:
                read_condition(law,sc,manifest,emit);print('checked original branch service',law,sc,flush=True)
    report()


if __name__=='__main__':main()
