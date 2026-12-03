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
WINDOWS={'full':(24,216),'stable':(24,56),'changed':(56,216),'phase_one':(56,120),'phase_two':(120,216),'early_phase_one':(56,72),'early_phase_two':(120,136),'transient_after':(72,216)}
MATCHED=('unguarded','guarded','unguarded_no_fallback','guarded_no_fallback')
GRID = np.array([-1.5,-1,-.5,-.25,-.125,0,.125,.25,.5,1,1.5])
MASKS = np.arange(4096)
X = (MASKS[:, None] >> np.arange(12)) & 1
SCORES=('known_a','held_a','held_a_zero','held_a_one','latent_a','expected_held_a','expected_a','latent_joint','expected_joint','complete_a','held_a_known_b')
EVENTS=('rankings','strict_rankings','candidate_trees','legal_locations','eligible_a','eligible_legacy','blocked_by_legacy',
        'chosen_supported','chosen_unsupported','removed_child_fits','history_known_a','history_complete_discordant','nominations','confirmed_splits',
        'installed','qualified','terminal_qualified','terminal_censored','upper','lower','horizon','shadows','used','discarded',
        'split_reviews','fallbacks','kept_splits','guard_disagreements','same_history_pairings','immediate','warm_splits','split_edits','refit_edits','merge_edits','signal_split_edits','nuisance_split_edits')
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


def regime(t):
    return 0 if t<56 else 1 if t<72 else 2 if t<120 else 3


def truth_offset(law,phase,roles):
    x=roles['X'];sign=2*X[:,x]-1
    if phase and (law=='persistent' or law=='transient' and phase==1):return sign,{x}
    if law=='common_subgroup' and phase==3:return .75+.75*sign,{x}
    return np.full(4096,int(bool(phase) and law in ('common','common_subgroup'))),set()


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
            targets=[truth_offset(law,phase,roles) for phase in range(4)]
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
                        if kind=='split':add(t,**{('signal' if predicate in targets[regime(t)][1] else 'nuisance')+'_split_edits':1})
                    commission=arm.get('commission') or {}
                    for r in commission.get('warm_rankings',[]):
                        if r['strict']:adopt(24,'split',r['predicate']);add(24,warm_splits=1)
                    ranks={r['block_id']:r for r in arm.get('rankings',[])}
                    for t,r in ranks.items():
                        active=r['eligible_splits'];legal=r['legal_split_locations'];e1=r['eligible_a_splits'];e0=r['eligible_legacy_splits']
                        assert 0<=e0<=e1<=legal and r['blocked_by_legacy_locations']==e1-e0
                        assert active==(e0 if r['support_rule']=='complete_discordant' else e1)
                        assert legal-active==r['ineligible_splits'] and 121*(legal-active)==r['ineligible_split_candidates']
                        if t>=24+d+3:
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
                    next_by_origin={}
                    for sc,e in zip(arm.get('service_comparisons',[]),arm.get('split_service',[]),strict=True):
                        t,o=sc['block_id'],sc['origin'];role=sc['decision_role']
                        prices={};actions={}
                        for tag,name in [('I','incumbent'),('P','parent'),('T','nominee')]:
                            ap=np.asarray(sc[name+'_a_probabilities']);jp=np.asarray(sc[name+'_probabilities'])
                            prices[tag]=losses(ap,jp,y[t],theta[t],true_a[t],hold[t],read[t])
                            selected=schedule(t,ap);actions[tag]=selected
                        ti=prices['I']-prices['T'];tp=prices['P']-prices['T'];pi=prices['I']-prices['P']
                        for v in (ti,tp,pi):check_gain(v)
                        assert np.max(abs(ti-tp-pi))<1e-9
                        for n,v in [('ti',ti),('tp',tp),('pi',pi)]:assert abs(v[0]-e['gain_'+n])<1e-8
                        counts={};hits=y[t]&1
                        for (name,left,right) in [('ti','T','I'),('tp','T','P'),('pi','P','I')]:
                            one,two=actions[left],actions[right]
                            counts['replaced_hours_'+name]=len(set(one)-set(two))
                            counts['busy_hits_gain_'+name]=int(hits[one].sum())-int(hits[two].sum())
                            counts['expected_hits_gain_'+name]=float(true_a[t,one].sum()-true_a[t,two].sum())
                        meta=dict(service_issue=t,source=sc['source'],decision_role=role,served_tree=lookup(sc['served_tree']),incumbent=lookup(sc['incumbent_tree']),
                            parent=lookup(sc['parent_tree']),nominee=lookup(sc['nominee_tree']),known_a=e['known_a_count'],held_a=int(hold[t].sum()),
                            held_pos=int((hold[t]*hits).sum()),terminal_release=int(e['terminal']))
                        emit['first'](dict(**key,origin=o,**meta,**vector_fields('ti',ti),**vector_fields('tp',tp),**vector_fields('pi',pi),**counts))
                        if sc['source'] in ('confirmed','fallback','retained'):next_by_origin[o]=(t,prices,counts)
                    if gi is not None:
                        incumbent=losses(a[ci,mi],p[ci,mi],y,theta,true_a,hold,read)
                        trial=losses(sha_a[ci,gi],shadow[ci,gi],y,theta,true_a,hold,read)
                        old=losses(par_a[ci,gi],parent[ci,gi],y,theta,true_a,hold,read)
                        for stage in arm['progress']:
                            t=stage['block_id'];o=stage['origin'];split=ranks[o]['edit']=='split'
                            ti=incumbent[t]-trial[t];tp=old[t]-trial[t] if split else None;pi=incumbent[t]-old[t] if split else None
                            check_gain(ti)
                            if split:check_gain(tp);check_gain(pi);assert np.max(abs(ti-tp-pi))<1e-9
                            if stage['used']:assert abs(ti[0]-stage['gain_ti'])<1e-8
                            add(t,shadows=1,used=int(stage['used']),discarded=int(stage['discarded']))
                            emit['stage'](dict(**key,origin=o,stage=t,index=stage['shadow_index'],edit=ranks[o]['edit'],used=int(stage['used']),
                                discarded=int(stage['discarded']),terminal=int(stage['terminal']),known_a=stage['known_a_count'],held_a=int(hold[t].sum()),
                                held_pos=int((hold[t]*(y[t]&1)).sum()),**vector_fields('ti',ti),**vector_fields('tp',tp),**vector_fields('pi',pi)))
                    for e in arm.get('reviews',[]):
                        o,t=e['origin'],e['block_id'];r=ranks[o];kind=e['edit'];ii=e['issued_issue_ids'][:e['panels_used']];split=kind=='split'
                        ti=(incumbent[ii]-trial[ii]).sum(0);tp=(old[ii]-trial[ii]).sum(0) if split else None;pi=(incumbent[ii]-old[ii]).sum(0) if split else None
                        check_gain(ti);assert abs(ti[0]-e['gain_ti'])<1e-8
                        if split:
                            check_gain(tp);check_gain(pi);assert np.max(abs(ti-tp-pi))<1e-8 and max(abs(tp[0]-e['gain_tp']),abs(pi[0]-e['gain_pi']))<1e-8
                        add(o,nominations=1);add(t,qualified=int(e['qualified']),terminal_qualified=int(e['qualified'] and e['terminal']),**{e['reason']:1})
                        if split:add(t,split_reviews=1)
                        if e['installed']:
                            eff=e['effective_issue_id'];is_t=e['installed_role']=='T'
                            add(eff,installed=1,confirmed_splits=int(split and is_t),fallbacks=int(e['installed_role']=='P'))
                            adopt(eff,kind if is_t else 'refit',e['predicate'] if is_t else None)
                        elif split and not e['terminal']:add(t,kept_splits=1)
                        f,prices,counts=next_by_origin.get(o,(None,None,None));assert (f is not None)==bool(split and not e['terminal'])
                        choices=e['dispositions'] or {};u,g=choices.get('unguarded'),choices.get('guarded')
                        different=u!=g if u in ('I','P','T') else None
                        if different is not None:add(t,same_history_pairings=1,guard_disagreements=int(different))
                        actual=e['decision_role'];fx=prices is not None
                        pair_gain=prices[u]-prices[g] if fx and different is not None else None
                        first_gains=[prices[j]-prices[i] if fx else None for i,j in [('T','I'),('T','P'),('P','I')]]
                        original_stages=original_reason=None
                        if split:
                            for jj,z in enumerate(np.cumsum((incumbent[ii]-trial[ii])[:,0]),1):
                                if abs(z)>=np.log(10):original_stages=jj;original_reason='upper' if z>0 else 'lower';break
                            if original_stages is None:original_stages=len(ii);original_reason='horizon' if len(ii)==4 else 'censored'
                        bits=dict(incumbent=lookup(e['incumbent_tree']),parent=lookup(e['parent_tree']),nominee=lookup(e['nominee_tree']),post=lookup(e['post_tree']))
                        funcs={v:cube(trees[bits[n]]) for v,n in [('I','incumbent'),('P','parent'),('T','nominee')]} if split else {}
                        functions_differ=int(not np.array_equal(funcs[u],funcs[g])) if different is not None else None
                        no_g,no_u=choices.get('guarded_no_fallback'),choices.get('unguarded_no_fallback')
                        no_gain=prices[no_u]-prices[no_g] if fx and different is not None else None
                        g_fb=prices[no_g]-prices[g] if fx and different is not None else None
                        u_fb=prices[no_u]-prices[u] if fx and different is not None else None
                        if split and bits['incumbent']==bits['parent'] and different is not None:assert not different
                        if split and bits['parent']==bits['nominee']:assert abs(tp[0])<1e-10
                        emit['review'](dict(**key,origin=o,decisive_origin=t,effective_issue=e['effective_issue_id'],comparison_issue=f,edit=kind,predicate=e['predicate'],
                            **bits,history_ti=r['incumbent_loss']-r['winner_loss'],history_tp=(r['parent_history_loss']-r['winner_loss'] if split else None),
                            history_pi=(r['incumbent_loss']-r['parent_history_loss'] if split else None),issued=len(e['issued_issue_ids']),used=len(ii),discarded=len(e['discarded_issue_ids']),
                            known_a=e['cumulative_known_a'],held_a=int(hold[ii].sum()),held_pos=int((hold[ii]*(y[ii]&1)).sum()),reason=e['reason'],matched_close_reason=e['matched_close_reason'],
                            same_original_stages=original_stages,same_original_reason=original_reason,qualified=int(e['qualified']),installed=int(e['installed']),terminal=int(e['terminal']),
                            decision_role=actual,installed_role=e['installed_role'],**{arm:choices.get(arm) for arm in MATCHED},
                            same_function_i_p=int(np.array_equal(funcs['I'],funcs['P'])) if split else None,
                            same_function_t_p=int(np.array_equal(funcs['T'],funcs['P'])) if split else None,
                            guard_function_disagreement=functions_differ,guard_disagreement=(int(different) if different is not None else None),
                            **vector_fields('confirmation_ti',ti),**vector_fields('confirmation_tp',tp),**vector_fields('confirmation_pi',pi),
                            **vector_fields('next_ti',first_gains[0]),**vector_fields('next_tp',first_gains[1]),**vector_fields('next_pi',first_gains[2]),
                            **vector_fields('next_gain_guarded_vs_unguarded',pair_gain),**vector_fields('next_gain_no_fallback_guard',no_gain),
                            **vector_fields('next_gain_guarded_fallback',g_fb),**vector_fields('next_gain_unguarded_fallback',u_fb)))
                    discrete=m in native and m!='bank'
                    if discrete:
                        att=np.array([tree_stats(v,regime(t)) for t,v in enumerate(ids[ci,mi])]);exact=att[:,-1].astype(bool)
                    elif m=='truth':exact=np.ones(216,bool)
                    else:
                        exact=np.max(abs(a[ci,mi]-true_a),axis=-1)<1e-12
                        assert not exact[24:].any(),(law,scenario,seed,d)
                    joint=exact.copy()
                    for window,(lo,hi) in WINDOWS.items():
                        frozen=tally[lo:hi];cnt=Counter()
                        for cc in frozen:cnt.update(cc)
                        dy=att[lo:hi] if discrete else None;cc=exact[lo:hi];jj=joint[lo:hi]
                        k=dict(**key,window=window,issues=hi-lo);grow=dy[:,0]>1 if discrete else None
                        c=lambda n:int(dy[:,n].sum()) if discrete else None
                        emit['service'](dict(**k,multileaf_issues=int(grow.sum()) if discrete else None,never_served_branch=int(not grow.any()) if discrete else None,
                            first_multileaf_delay=first(grow) if discrete else None,leaf_sum=c(0),signal_effective_issues=c(1),nuisance_effective_issues=c(2),
                            signal_censored=int(not (dy[:,1]>0).any()) if discrete else None,nuisance_censored=int(not (dy[:,2]>0).any()) if discrete else None,first_signal_delay=first(dy[:,1]>0) if discrete else None,first_nuisance_delay=first(dy[:,2]>0) if discrete else None,signal_named_issues=c(3),nuisance_named_issues=c(4),mean_cube_mse=float(dy[:,5].mean()) if discrete else None,
                            exact_a_issues=int(cc.sum()),first_exact_a_delay=first(cc),a_censored=int(not cc.any()),exact_joint_issues=int(jj.sum()),
                            first_exact_joint_delay=first(jj),joint_censored=int(not jj.any()),no_confirmed_split=int(cnt['confirmed_splits']==0)))
                        emit['search'](dict(**k,**{field:cnt[field] for field in EVENTS}))


FILES={'service':'structure_service.csv','search':'structure_search.csv','review':'structure_reviews.csv.gz','first':'structure_first_service.csv.gz',
       'rank':'structure_rankings.csv.gz','stage':'structure_stages.csv.gz'}


def report():
    def rows(name):
        with (gzip.open if name.endswith('gz') else open)(OUT/name,'rt') as f:yield from csv.DictReader(f)
    def add(bag,key,**values):bag[key].update(values)
    svc=defaultdict(Counter);find=defaultdict(list);work=defaultdict(Counter);same=defaultdict(Counter);nexts=defaultdict(Counter);rare=defaultdict(Counter)
    for r in rows(FILES['service']):
        if r['delay']!='2' or r['window'] not in ('phase_one','phase_two','full'):continue
        k=r['law'],r['window'],r['policy']
        if r['first_signal_delay']!='':find[k].append(int(r['first_signal_delay']))
        add(svc,k,**{f:int(r[f]) for f in ('signal_effective_issues','nuisance_effective_issues','exact_a_issues','never_served_branch') if r[f]!=''})
    for r in rows(FILES['search']):
        if r['delay']=='2' and r['window'] in ('phase_one','phase_two','full'):
            add(work,(r['law'],r['window'],r['policy']),**{f:int(r[f]) for f in ('split_edits','refit_edits','merge_edits','fallbacks','terminal_qualified','terminal_censored','discarded')})
    for r in rows(FILES['review']):
        if r['edit']!='split' or r['delay']!='2':continue
        z=rare[r['policy']];z['n']+=1;z['p_i']+=int(r['same_function_i_p']);z['t_p']+=int(r['same_function_t_p'])
        z['pending']+=r['guarded']=='pending';z['censored']+=r['guarded']=='censored';z['earlier']+=int(r['same_original_stages'])<int(r['used'])
        z['horizon_p']+=r['installed_role']=='P' and r['reason']=='horizon';z['lower_p']+=r['installed_role']=='P' and r['reason']=='lower'
        z['terminal_t']+=r['terminal']=='1' and r['decision_role']=='T';z['terminal_p']+=r['terminal']=='1' and r['decision_role']=='P'
        z['discarded']+=int(r['discarded'])
        if r['policy'] not in ('unguarded','guarded'):continue
        o=int(r['origin'])
        for w in ['full']+[name for name in ('phase_one','phase_two','early_phase_two') if WINDOWS[name][0]<=o<WINDOWS[name][1]]:
            k=r['law'],w,r['policy'];c=same[k];c['reviews']+=1
            if r['guard_disagreement']=='':c['censored']+=1;continue
            c['authoritative']+=1;different=int(r['guard_disagreement']);c['disagree']+=different
            if different:c['function_difference']+=int(r['guard_function_disagreement'])
            if not different or not r['comparison_issue']:continue
            c['assessed']+=1;val=float(r['next_gain_guarded_vs_unguarded_held_a']);c['advantage']+=val
            c['better']+=int(val>1e-10);c['worse']+=int(val< -1e-10);c['tied']+=int(abs(val)<=1e-10)
            c['true_advantage']+=float(r['next_gain_guarded_vs_unguarded_expected_held_a'])
            c['guard_i']+=int(r['guarded']=='I');c['guard_p']+=int(r['guarded']=='P')
    for r in rows(FILES['first']):
        if r['delay']!='2' or r['source'] not in ('confirmed','fallback','retained') or r['policy'] not in ('unguarded','guarded'):continue
        k=r['law'],r['policy'],r['source'];c=nexts[k];c['n']+=1
        for met in ('ti','tp','pi'):
            c[met]+=float(r[met+'_held_a']);c['known_'+met]+=float(r[met+'_known_a'])
            c['hits_'+met]+=int(r['busy_hits_gain_'+met]);c['swaps_'+met]+=int(r['replaced_hours_'+met])
    labels=('common_subgroup','common','persistent','transient','stationary')
    lines=['# Testing a split against its fitted parent','',
        'Service is the original issued forecast. A fallback is a refit of the existing leaf to P, and counts as a refit in the first table. All 24 seeds enter the denominators. The primary law has a common correction in phase one and a subgroup correction in phase two. A signal predicate counts only if changing it actually changes the fitted function.','',
        '## Service under the primary alternating law, delayed clock','',
        '| Phase | Actual policy | New split / refit / merge | Parent fallbacks | Effective signal / nuisance issues | Exact A issues | First signal delay, attained mean (seeds) |','|---|---|---:|---:|---:|---:|---:|']
    for w in ('phase_one','phase_two'):
        for m in ('unguarded','guarded','unguarded_no_fallback','guarded_no_fallback','original','root','bank'):
            k='common_subgroup',w,m;s=svc[k];a=work[k];v=find[k];avg=f'{np.mean(v):.2f} ({len(v)}/24)' if v else '— (0/24)'
            sig=f"{s['signal_effective_issues']} / {s['nuisance_effective_issues']}" if m!='bank' else '—'
            lines.append(f"| {w} | {m} | {a['split_edits']} / {a['refit_edits']} / {a['merge_edits']} | {a['fallbacks']} | {sig} | {s['exact_a_issues']} | {avg} |")
    lines+=['','The first signal delay counts from the start of the phase and is conditional on attaining a function that depends effectively on X. The generating function has no varying predicate in phase one. The window CSV also records nuisance-branch delays and censored seed paths. The bank has no single served tree.','',
        '## Alternate decisions on identical confirmation evidence','',
        'Each row begins at an actual split nomination. A difference compares the guarded and unguarded fallback-enabled roles at the same authoritative matched closure. The next-panel comparison uses identical original q, m, features and held-out A readings for both roles. Positive nats favor the extra hurdle. A negative result means the whole-nominee winner was better on that single next panel. Changing the policy can also change later nominations, so these totals describe only the matched decisions.','',
        '| Law | Actual history | Split reviews | Authoritative | Different roles / functions | Next panel | Guard better / tied / worse | Held-out gain, nats | Expected held-out gain |','|---|---|---:|---:|---:|---:|---:|---:|---:|']
    for l in labels:
        for m in ('unguarded','guarded'):
            c=same[l,'full',m];lines.append(f"| {l} | {m} | {c['reviews']} | {c['authoritative']} | {c['disagree']} / {c['function_difference']} | {c['assessed']} | {c['better']} / {c['tied']} / {c['worse']} | {c['advantage']:+.2f} | {c['true_advantage']:+.2f} |")
    lines+=['','## Early cost during the primary change','',
        'Group by nomination origin. The early part of phase two is also included in the full phase-two line. Among differing roles, a switch to P retains a historical recalibration and a switch to I leaves the coefficient in place. The observed comparison is paired on the same first eligible next panel.','',
        '| Origin phase | Actual history | Assessed differences | Guard chooses P / I | Avoided worse split / lost better split / tied | Guarded next held-out gain | Expected gain |','|---|---|---:|---:|---:|---:|---:|']
    for w in ('phase_one','early_phase_two','phase_two'):
        for m in ('unguarded','guarded'):
            c=same['common_subgroup',w,m]
            lines.append(f"| {w} | {m} | {c['assessed']} | {c['guard_p']} / {c['guard_i']} | {c['better']} / {c['worse']} / {c['tied']} | {c['advantage']:+.2f} | {c['true_advantage']:+.2f} |")
    lines+=['','## Coincident alternatives, fallback and censoring','',
        'These are all delayed split reviews from the five laws. Equality means identical predictions over the entire feature cube. An earlier original stop uses the actually consumed evidence and the old log(10) boundary. Pending means an original closure did not yet authorize a matched disposition; censored means the administrative tail ended comparison. Terminal T/P qualifications yield zero future service.','',
        '| Actual policy | Split reviews | P=I / T=P functions | Matched pending / censored | Earlier original stop | Fallback on horizon / lower close | Terminal T / P | Discarded shadow panels |','|---|---:|---:|---:|---:|---:|---:|---:|']
    for m in ('original',*MATCHED):
        c=rare[m];lines.append(f"| {m} | {c['n']} | {c['p_i']} / {c['t_p']} | {c['pending']} / {c['censored']} | {c['earlier']} | {c['horizon_p']} / {c['lower_p']} | {c['terminal_t']} / {c['terminal_p']} | {c['discarded']} |")
    lines+=['','## What was ready to serve after closure','',
        'The columns compare the historical incumbent I, fitted parent P and split T on the next original panel. The next label release cannot alter this comparison. Each gain is the indicated contender’s improvement over its comparator. For retained and fallback decisions, T is an assessor-only alternative. Terminal decisions have no such panel.','',
        '| Law | Actual policy | Served role | Panels | T over I, audit nats | P over I | T over P | T vs P replaced hours / busy-hit gain |','|---|---|---|---:|---:|---:|---:|---:|']
    for l in labels:
        for m in ('unguarded','guarded'):
            for role,source in [('T','confirmed'),('P','fallback'),('I','retained')]:
                c=nexts[l,m,source]
                lines.append(f"| {l} | {m} | {role} | {c['n']} | {c['ti']:+.2f} | {c['pi']:+.2f} | {c['tp']:+.2f} | {c['swaps_tp']} / {c['hits_tp']:+} |")
    lines+=['','The two clocks, eight windows, four matched deployment paths, original gate and controls are in the CSV archives. All three gains are available on known, held-out positive, held-out negative, all A, expected and full joint outcomes. Decisions on incomplete terminal reviews are censored. A threshold-matched rule can still be pending when the original log(10) gate closes. [Window service](structure_service.csv) · [Search and deployed edits](structure_search.csv) · [All rankings](structure_rankings.csv.gz) · [Every shadow stage](structure_stages.csv.gz) · [All decisions and matched next-panel role contrasts](structure_reviews.csv.gz) · [All actual next-panel triplets](structure_first_service.csv.gz)']
    (OUT/'structural_report.md').write_text('\n'.join(lines)+'\n')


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
