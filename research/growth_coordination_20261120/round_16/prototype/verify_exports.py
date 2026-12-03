"""Recompute the six published synthetic CSVs from original cases, states and review receipts."""
from collections import Counter, defaultdict
from itertools import combinations, groupby
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import statistics

import numpy as np

HERE=Path(__file__).resolve().parent
OUT=HERE/'results'
POLICIES=('base','warm_anchor','warm_two','warm_child','warm_flat','immediate','served_parent','flat','shifted_parent','ranked_generator','pair_residual','named','bayes')
LAWS=('shared','one_overlap','disjoint','pair','stationary')
RANGES={'full':(24,216),'stable':(24,56),'changed':(56,216)}
PHYSICAL=tuple(combinations(range(12),2))+tuple(combinations(range(12),3))
CATALOG=[((),0.)]+[(p,d) for p in PHYSICAL for d in (-1.,-.5,.5,1.)]
KEYS={'seed_scores':('law','seed','delay','window','policy'),'seed_service':('law','seed','delay','window','policy'),
      'seed_contrasts':('law','seed','delay','window','left','right'),'paired_intervals':('law','delay','window','left','right','metric'),
      'population':('law','seed','delay','phase','policy'),'seed_generators':('law','seed','delay','policy'),
      'population_strata':('law','delay','phase','policy','anchor_stratum'),'review_summary':('law','delay','phase','policy')}
SIGNS=np.where(np.arange(4096)[:,None]&(1<<np.arange(12)),1,-1).astype(np.int8)
MONOMIALS=np.array([SIGNS[:,t].prod(axis=1) for t in PHYSICAL],dtype='f8')


def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


class Check:
    def __init__(self):
        self.tables={};self.counts=Counter();self.errors=Counter();self.pops=defaultdict(list);self.trial_totals=defaultdict(Counter)
        self.scores=defaultdict(list);self.exact=defaultdict(list);self.intervals={}
        for file,columns in KEYS.items():
            with (OUT/(file+'.csv')).open(newline='') as f:r=list(csv.DictReader(f))
            self.tables[file]={tuple(entry[k] for k in columns):entry for entry in r}
            assert len(self.tables[file])==len(r)
        self.file=(OUT/'review_service.csv').open(newline='');self.reviews=csv.DictReader(self.file)
    def row(self,table,fields):
        if table=='review_service':r=next(self.reviews)
        else:r=self.tables[table].pop(tuple(str(fields[k]) for k in KEYS[table]))
        assert set(r)==set(fields),(table,set(r)^set(fields))
        for k,v in fields.items():
            if isinstance(v,(float,np.floating)):
                error=abs(float(r[k])-float(v))
                assert error<=3e-9,(table,k,r[k],v,fields)
                self.errors[table]=max(self.errors[table],error)
            else:assert r[k]==('' if v is None else str(v)),(table,k,r[k],v,fields)
        self.counts[table]+=1
        x=fields
        modekey=x['law'],str(x['delay']),x.get('policy')
        if table=='population':self.pops[*modekey,x['phase'],x['anchor_stratum']].append(x)
        if table=='review_service':
            bucket=self.trial_totals[*modekey,x['phase']]
            bucket['n']+=1
            for k in ('historical_rows','historical_gain','fresh_cases','fresh_gain','fresh_conditional_expected_gain','qualified','installed','terminal','nominee_includes_false','nominee_exact'):bucket[k]+=x[k]
            if x['installed']:
                for k in ('subsequent_cases','subsequent_exact_cases'):bucket[k]+=x[k]
        if table=='seed_scores' and x['window']=='full':self.scores[modekey].append(x['observed_nats'])
        if table=='seed_service' and x['window']=='changed':self.exact[modekey].append(x)
        if table=='paired_intervals' and x['left']=='served_parent' and x['right']=='flat' and x['window']=='full':
            self.intervals[x['law'],str(x['delay']),x['metric']]=x
    def finish(self):
        assert next(self.reviews,None) is None and all(not t for t in self.tables.values())
        self.file.close()


def termset(row):return frozenset(int(i) for i in row if i>0)

def risk(p,theta):return -theta*np.log(p)-(1-theta)*np.log1p(-p)

def correction(z,i):
    if i==0:return 0.
    ids,weight=CATALOG[i]
    val=z[...,ids[0]]*z[...,ids[1]]
    if len(ids)==3:val=val*z[...,ids[2]]
    return weight*val


def service(states,truth,n,lo,hi):
    actual=states[lo:hi];want=truth[lo:hi]
    exact=np.array([a==w for a,w in zip(actual,want,strict=True)])
    runs=[(flag,len(list(x))) for flag,x in groupby(exact)]
    episodes=[count for flag,count in runs if flag]
    first=next((j for j,flag in enumerate(exact) if flag),None)
    deltas=zip(actual,want,states[lo-1:hi-1],strict=True)
    false=miss=miss_count=wrong=unrelated=false_count=insert=0
    for j,(a,w,prev) in enumerate(deltas):
        m=int(n[lo+j]);bad=a-w;gone=w-a;physical={CATALOG[e][0] for e in w}
        false+=m*bool(bad);false_count+=m*len(bad);miss+=m*bool(gone);miss_count+=m*len(gone)
        wrong+=m*any(CATALOG[e][0] in physical for e in bad);unrelated+=m*any(CATALOG[e][0] not in physical for e in bad)
        insert+=len((a-prev)-w)
    cases=int(n[lo:hi][exact].sum());total=int(n[lo:hi].sum())
    return dict(exact_cases=cases,denominator=total,exact_fraction=cases/total,first_exact_lag=first,censored=int(first is None),
        end_exact=int(exact[-1]),exact_episodes=len(episodes),first_exact_duration=episodes[0] if episodes else 0,
        longest_exact_duration=max(episodes,default=0),false_signed_cases=false,false_term_cases=false_count,wrong_coefficient_cases=wrong,
        unrelated_tuple_cases=unrelated,missing_signed_cases=miss,missing_term_cases=miss_count,false_signed_entries_introduced=insert)


def independent_cube(main,u,v,a):
    # Explicit positive/negative monomial domains. Evaluate probability-domain cross-entropies;
    # sum over both independent exogenous signs and all 4096 sign vectors.
    h=.65*SIGNS[:,main]+np.array([[-.4],[.4]])
    true=h+correction(SIGNS,u)+correction(SIGNS,v);theta=1/(1+np.exp(-true));base=h+correction(SIGNS,a)
    p=1/(1+np.exp(-base))
    losses=np.empty(len(CATALOG));losses[0]=risk(p,theta).mean()
    for j,w in enumerate((-1.,-.5,.5,1.)):
        yes=risk(1/(1+np.exp(-(base+w))),theta).mean(axis=0)
        no=risk(1/(1+np.exp(-(base-w))),theta).mean(axis=0)
        losses[1+j::4]=((yes+no).sum()+MONOMIALS@(yes-no))/(2*len(yes))
    return losses,float(risk(theta,theta).mean())


def population(c,cache,r,phase,mode,a,rank,states,path,exact,seed,law,delay,lo,hi):
    u=r['U'];v=r['V'] if phase=='changed' else 0;held=a if mode!='base' else 0
    key=v,held
    if key not in cache:cache[key]=independent_cube(r['coordinates']['main'],u,v,held)
    losses,bayes=cache[key];active=[]
    for state in states[lo:hi]:
        rem=state-{held};assert len(rem)<=1;active.append(next(iter(rem),0))
    fixed=mode in ('base','warm_anchor','warm_two','warm_child','warm_flat')
    ids=[active[0]] if fixed else path['eligible_residual_ids']
    assert set(active)<=set(ids)
    representable=any(frozenset(i for i in (held,e) if i)==frozenset(i for i in (u,v) if i) for e in ids)
    best=min(losses[ids]);ties=[i for i in ids if losses[i]<best+1e-13];average=float(np.mean(losses[active]))
    anchor_type='correct' if a==u else 'empty' if not a else 'wrong_coefficient' if CATALOG[a][0]==CATALOG[u][0] else 'wrong_pair'
    c.row('population',dict(law=law,seed=seed,delay=delay,phase=phase,policy=mode,actual_anchor=a,ranked_pair=rank,anchor_stratum=anchor_type,
        physical_target_reachable=int(v==0 or any(CATALOG[i][0]==CATALOG[v][0] for i in ids)),signed_residual_reachable=int(v in ids),
        exact_function_representable=int(representable),library_size=len(ids),bayes=bayes,best_residual=min(ties),tied_best=len(ties),
        best_risk=best,excess_above_bayes=best-bayes,exact_issued_blocks=sum(exact[lo:hi]),denominator_blocks=hi-lo,
        mean_issued_population_risk=average,excess_over_library_optimum=average-best))


def trials(c,record,law,seed,d,mode,path,states,truth,ex,obs,exloss,p,shadow,q,z,yy,v,theta):
    ranks={e['block_id']:e for e in path['rankings']};counts=v.sum(axis=1);logq=np.log(q)-np.log1p(-q)
    next_edit=sorted(t for t in range(25,216) if states[t-1]!=states[t])
    eps=3e-10
    for e in path['reviews']:
        t=e['block_id'];due=t+d;r=ranks[t]
        a,s,f=e['anchor_id'],e['incumbent_id'],e['nominee_id']
        hist=np.array([i for i in range(max(0,t-d-3),t-d+1)]);assert hist.tolist()==r['history_block_ids']
        logits=logq[hist]+correction(z[hist],a)
        es=logits+correction(z[hist],s);et=logits+correction(z[hist],f);hym=yy[hist];mark=v[hist]
        # log(1+exp(eta))-y*eta is the original Bernoulli loss from the issued base logits.
        gains=np.logaddexp(0.,es)-np.logaddexp(0.,et)-hym*(es-et)
        old=float(gains[mark].sum());ins=bool(e['installed']);terminal=due>=216
        valid=v[t];a1=p[t,valid];b1=shadow[t,valid];y1=yy[t,valid];t1=theta[t,valid]
        fresh=float(np.log(np.where(y1,b1/a1,(1-b1)/(1-a1))).sum())
        expected=float((risk(a1,t1)-risk(b1,t1)).sum());qualified=bool(valid.any() and fresh>=math.log(10))
        assert abs(old-r['incumbent_loss']+r['winner_loss'])<eps and abs(fresh-e['gain'])<eps
        assert ins==(qualified and not terminal) and (due in next_edit)==ins
        lo=min(due,216);hi=next((j for j in next_edit if j>lo),216)
        current=states[lo] if lo<216 else set();candidate={x for x in (a,f) if x}
        w=truth[t];n=int(valid.sum());rn=int(mark.sum());false=miss=0
        for b in range(lo,hi):
            assert states[b]==current
            false+=int(counts[b])*bool(current-truth[b]);miss+=int(counts[b])*bool(truth[b]-current)
        c.row('review_service',dict(law=law,seed=seed,delay=d,policy=mode,phase='changed' if t>=56 else 'stable',origin=t,
            release_before_issue=None if terminal else due,A=a,incumbent=s,nominee=f,incumbent_exact=int(states[t]==w),
            nominee_exact=int(candidate==w),nominee_includes_false=int(bool(candidate-w)),added_false_terms=len((candidate-states[t])-w),
            historical_rows=rn,historical_gain=old,historical_gain_per_row=old/rn if rn else None,
            fresh_cases=n,fresh_gain=fresh,fresh_gain_per_case=fresh/n if n else None,fresh_conditional_expected_gain=expected,
            qualified=int(qualified),installed=int(ins),terminal=int(terminal),effective_issue=due if ins else None,
            actual_next_state=' '.join(map(str,sorted(current))),through_issue_exclusive=hi,subsequent_cases=int(counts[lo:hi].sum()),
            subsequent_exact_cases=int(counts[lo:hi][ex[lo:hi]].sum()),subsequent_false_cases=false,subsequent_missing_true_cases=miss,
            subsequent_observed_loss=float(obs[lo:hi].sum()),subsequent_expected_loss=float(exloss[lo:hi].sum())))


def generator(c,rec,policy,law,seed,d,parent,rank,aliases,path):
    actual=None if policy=='base' else parent;p=None if policy=='base' else rank
    g=tuple((path['commission'] or {}).get('generator_pair') or ())
    old=CATALOG[rec['U']][0];new=CATALOG[rec['V']][0];ids=path['eligible_residual_ids'];n=len(ids)
    c.row('seed_generators',dict(law=law,seed=seed,delay=d,policy=policy,true_warm=rec['U'],true_added=rec['V'],anchor=actual,
        ranked_parent=p,anchor_correct=int(actual==rec['U']),generator=' '.join(map(str,g)),generator_index_overlap_with_warm=len(set(old)&set(g)),
        generator_index_overlap_with_added=len(set(new)&set(g)),generator_contained_in_new_triple=int(bool(g) and len(new)==3 and set(g)<=set(new)),
        changed_residual_eligible=int(rec['V'] in ids),generated_physical=len({CATALOG[i][0] for i in ids if i}),
        signed_candidates=n-1,distinct_full_cube_functions=n,issued_panels=len(aliases),panels_with_aliases=sum(aliases<n),
        minimum_distinct_panel=int(min(aliases)),mean_distinct_panel=float(aliases.mean()),maximum_distinct_panel=int(max(aliases))))


def check_groups(c):
    for law in LAWS:
        for d in ('2','1'):
            for ph in ('stable','changed'):
                for m in POLICIES[:-1]:
                    for stratum in ('correct','wrong_coefficient','wrong_pair','empty'):
                        rows=c.pops[law,d,m,ph,stratum]
                        keys=('physical_target_reachable','exact_function_representable','best_risk','excess_above_bayes','mean_issued_population_risk','excess_over_library_optimum')
                        c.row('population_strata',dict(law=law,delay=d,phase=ph,policy=m,anchor_stratum=stratum,seeds=len(rows),
                            **{k:float(statistics.mean(r[k] for r in rows)) if rows else None for k in keys}))
                    if m not in POLICIES[6:-1]:continue
                    g=c.trial_totals[law,d,m,ph];n,h,f=g['n'],g['historical_rows'],g['fresh_cases']
                    c.row('review_summary',dict(law=law,delay=d,phase=ph,policy=m,reviews=n,historical_rows=h,mean_fit_gain_per_row=g['historical_gain']/h if h else None,
                        fresh_rows=f,mean_fresh_gain_per_row=g['fresh_gain']/f if f else None,mean_fresh_expected_gain_per_row=g['fresh_conditional_expected_gain']/f if f else None,
                        qualified=g['qualified'],installed=g['installed'],terminal_openings=g['terminal'],false_nominees=g['nominee_includes_false'],exact_nominees=g['nominee_exact'],
                        installed_later_cases=g['subsequent_cases'],installed_later_exact_cases=g['subsequent_exact_cases']))


def check_markdown(c):
    modes=dict(zip(('Base q','Fixed warm anchor','Two fixed warm pairs','Fixed warm child','Fixed warm flat triple','Immediate flat','Served parent',
                    'Flat triples','Shifted parent','Ranked generator','Pair residual','Named-term gate','Bayes forecast'),POLICIES,strict=True))
    laws=dict(zip(('Shared pair','One shared coordinate','Disjoint triple','Added pair','Stationary'),LAWS,strict=True))
    d=kind=None;total=0
    for line in (OUT/'tables.md').read_text().splitlines():
        if line.startswith('## '):d=line[3];assert d in ('1','2')
        if not line.startswith('|'):continue
        v=[val.strip() for val in line.strip('|').split('|')]
        if v[0] in ('Policy','Served parent minus flat','Changed-phase service'):kind=v[0];continue
        if v[0]=='---':continue
        if kind=='Policy':expected=[f'{statistics.mean(c.scores[law,d,modes[v[0]]]):,.2f}' for law in LAWS]
        elif kind=='Served parent minus flat':
            law=laws[v[0]]
            vals=[c.intervals[law,d,k] for k in ('observed','expected')]
            expected=[f"{r['mean']:+.2f} [{r['lo']:+.2f}, {r['hi']:+.2f}]" for r in vals]
            expected+=[' / '.join(str(vals[0][k]) for k in ('negative','tied','positive'))]
            expected+=[f"{statistics.mean(r['exact_fraction'] for r in c.exact[law,d,m]):.2%}" for m in ('served_parent','flat')]
        else:
            gr=[c.exact[laws[v[0]],d,m] for m in ('served_parent','flat')]
            ls=[[r['first_exact_lag'] for r in g if not r['censored']] for g in gr]
            pair=lambda nums:' / '.join(str(n) for n in nums)
            expected=[pair(map(len,ls)),pair((f'{statistics.median(x):g}' if x else '—') for x in ls),
                      pair(sum(r['end_exact'] for r in g) for g in gr),pair(sum(r['false_signed_cases'] for r in g) for g in gr)]
        assert v[1:]==expected,(kind,v,expected)
        total+=len(expected)
    assert total==220,total
    return total


def main():
    c=Check();pool=defaultdict(list);manifest=json.loads((OUT/'controlled.json').read_text())
    assert manifest['freeze_sha256']==sha(HERE/'freeze.json')
    hashes={};native_reviews=0
    for law in LAWS:
        ar=OUT/(law+'.npz');ev=OUT/(law+'.jsonl.gz')
        assert sha(ar)==manifest['ledgers'][ar.name] and sha(ev)==manifest['event_ledgers'][ev.name]
        hashes[law]=[sha(ar),sha(ev)]
        with np.load(ar,allow_pickle=False) as pack,gzip.open(ev,'rt') as trace:
            for seed,line in zip(range(91600,91624),trace,strict=True):
                r=json.loads(line);assert r['seed']==seed
                get=lambda k:pack[f'seed_{seed}_{k}']
                q,y,v,theta,masks=(get(k) for k in ('bases','labels','valid','true_probabilities','feature_masks'))
                z=np.where((masks[:,:,None]&(1<<np.arange(12)))>0,1,-1).astype(np.int8)
                truth=list(map(termset,get('true_entry_ids')))
                arrays=lambda name:(get(name),get('oracle_'+name))
                pp,op=arrays('probabilities');ss,os=arrays('active_ids');sh,osh=arrays('shadow_probabilities')
                alias,oalias=arrays('panel_unique_counts');rr,orr=arrays('expected_losses');ex,oe=arrays('function_match')
                a_path,rank_path=get('anchor_ids'),get('ranked_parent_ids');cache={};byclock={}
                for ci,d in enumerate((2,1)):
                    clk=r['clocks'][str(d)];a=int(a_path[ci,1,24]);rank=int(rank_path[ci,1,24])
                    totals={};byclock[d]=totals
                    for mi,mode in enumerate(POLICIES):
                        named=mode=='named';bayes=mode=='bayes'
                        state=truth if bayes else list(map(termset,os[ci] if named else ss[ci,mi]))
                        p=theta if bayes else op[ci] if named else pp[ci,mi]
                        obs=-np.log(np.where(y==1,p,1-p))*v;er=risk(p,theta)*v
                        eq=np.array([a==b for a,b in zip(state,truth,strict=True)])
                        if not bayes:
                            assert np.array_equal(eq,oe[ci] if named else ex[ci,mi]) and np.max(abs(er-(orr[ci] if named else rr[ci,mi])))<2e-14
                            path=clk['oracle'] if named else clk['policies'][mode]
                            generator(c,r,mode,law,seed,d,a,rank,(oalias[ci] if named else alias[ci,mi])[24:],path)
                        for win,(lo,hi) in RANGES.items():
                            base=dict(law=law,seed=seed,delay=d,policy=mode,window=win)
                            n=int(v[lo:hi].sum());l=float(obs[lo:hi].sum());e=float(er[lo:hi].sum())
                            c.row('seed_scores',dict(**base,cases=n,observed_nats=l,expected_nats=e,observed_nats_per_case=l/n,expected_nats_per_case=e/n))
                            service_data=service(state,truth,v.sum(axis=1),lo,hi)
                            c.row('seed_service',dict(**base,**service_data));totals[win,mode]=(l,e,service_data['exact_fraction'])
                            if win!='full' and not bayes:population(c,cache,r,win,mode,a,rank,state,path,eq,seed,law,d,lo,hi)
                        if mode in POLICIES[6:-1]:
                            trials(c,r,law,seed,d,mode,path,state,truth,eq,obs,er,p,osh[ci] if named else sh[ci,mi-6],q,z,y,v,theta)
                            native_reviews+=len(path['reviews'])
                    for left,right in combinations(POLICIES,2):
                        if right=='served_parent':left,right=right,left
                        for w in RANGES:
                            ds=np.subtract(totals[w,left],totals[w,right]);pool[law,d,w,left,right].append(ds)
                            c.row('seed_contrasts',dict(law=law,seed=seed,delay=d,window=w,left=left,right=right,observed=ds[0],expected=ds[1],exact_fraction=ds[2]))
                for w in RANGES:
                    for m in POLICIES:
                        ds=np.subtract(byclock[2][w,m],byclock[1][w,m]);pool[law,'2-minus-1',w,m,m].append(ds)
                        c.row('seed_contrasts',dict(law=law,seed=seed,delay='2-minus-1',window=w,left=m,right=m,observed=ds[0],expected=ds[1],exact_fraction=ds[2]))
    for (l,d,w,a,b),vectors in pool.items():
        for j,metric in enumerate(('observed','expected','exact_fraction')):
            vals=[float(u[j]) for u in vectors];assert len(vals)==24;mean=statistics.mean(vals);margin=1.96*statistics.stdev(vals)/math.sqrt(24)
            tol=1e-12 if metric=='exact_fraction' else 1e-8
            c.row('paired_intervals',dict(law=l,delay=d,window=w,left=a,right=b,metric=metric,n=24,mean=mean,lo=mean-margin,hi=mean+margin,
                negative=sum(x< -tol for x in vals),positive=sum(x>tol for x in vals),tied=sum(abs(x)<=tol for x in vals)))
    check_groups(c);cells=check_markdown(c);c.finish()
    reviewed=sorted([*(k+'.csv' for k in KEYS),'review_service.csv','tables.md'])
    receipt=dict(status='PASS',freeze_sha256=sha(HERE/'freeze.json'),controlled_sha256=sha(OUT/'controlled.json'),source_sha256=sha(Path(__file__)),
        original_file_sha256=hashes,export_sha256={n:sha(OUT/n) for n in reviewed},rows_checked=dict(c.counts),raw_reviews=native_reviews,
        coefficients_per_cube=1145,uniform_cube_support=8192,paired_seeds=24,markdown_numeric_cells=cells,maximum_absolute_error=dict(c.errors))
    (OUT/'exports_verification.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
    print('PASS',dict(c.counts),flush=True)


if __name__=='__main__':main()
