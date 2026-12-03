"""Independent R20 schedule, first-release likelihood, mask stratum and paired export audit."""
from contextlib import ExitStack
import csv
import gzip
import hashlib
import importlib.util
from itertools import combinations,groupby,product
import json
import re
from pathlib import Path

import numpy as np

HERE=Path(__file__).resolve().parent;OUT=HERE/'results'
HIST=HERE.parents[1]/'round_19/prototype/check_schedules.py'
spec=importlib.util.spec_from_file_location('prior_independent_schedules',HIST)
prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
LAW=('hetero','stationary','volume');MASK=('random','complete','observed_north','hidden_south')
SEEDS=range(92000,92024);DELAY=(2,1);WIN=prior.WIN;SCHED=prior.SCHED
MODES=('base','warm_root','warm_tree','cc','co','oc','oo','root_cc','root_oo','bank_cc','bank_oo','immediate_oo','truth')
PRIORITY=('oo','cc','co','oc','root_oo','root_cc','bank_oo','bank_cc','immediate_oo','warm_tree','warm_root','base','truth')
MET=(*prior.LOSS,'coarsened',*(s+'_'+k for s in SCHED for k in ('hits','expected_hits')))
STATES=np.array([[0,0],[1,0],[0,1],[1,1]])
STRATA=('neither','north_only','south_only','both')
TOL=2.e-9


def div_rows(file,stack):
    path=OUT/file
    handle=stack.enter_context(gzip.open(path,'rt') if file.endswith('.gz') else path.open())
    return iter(groupby(csv.DictReader(handle),key=lambda v:(v['law'],v['scenario'],int(v['seed']))))


def keyrows(source,expected,keys):
    group,it=next(source);assert group==expected,(group,expected)
    rows={}
    for d in it:
        key=tuple(d[k] for k in keys)
        assert key not in rows
        rows[key]={k:float(v) if v else None for k,v in d.items() if k not in ('law','scenario','seed',*keys)}
    return rows


def compatible(readings):
    return ((readings[...,None,:]<0)|(STATES==readings[...,None,:])).all(axis=-1)


def prices(p,theta,y,supported):
    joint=-np.log(p);log_cond=np.zeros_like(p)
    d=np.log(p[...,1]+p[...,2])
    log_cond[...,1]=d-np.log(p[...,1]);log_cond[...,2]=d-np.log(p[...,2])
    # Each possible four-state outcome implies one north and one south binary score.
    marg=[];nn=p[...,1]+p[...,3];ss=p[...,2]+p[...,3]
    for n,s in STATES:
        marg.append(-.5*(np.log(nn if n else 1-nn)+np.log(ss if s else 1-ss)))
    marginal=np.stack(marg,axis=-1)
    scores=[joint,log_cond,marginal];state=y[...,None]
    costs={k:np.take_along_axis(c,state,axis=-1)[...,0] for k,c in zip(prior.LOSS[:3],scores)}
    costs.update({k:(theta*c).sum(axis=-1) for k,c in zip(prior.LOSS[3:],scores)})
    # All four compatible means nothing arrived, whose probability is exactly one.
    mass=np.where(supported.all(axis=-1),1.,np.where(supported,p,0.).sum(axis=-1))
    costs['coarsened']=-np.log(mass)
    return costs


def one(law,scenario,seed,case,sched,row,orders,ss,ds,ms,hash_uniforms):
    key=f'seed_{seed}_'
    p=case[key+'probabilities'];theta=case[key+'true_probabilities'];labels=case[key+'labels'];read=case[key+'released_labels']
    assessment=case[key+'native_valid'];mask=case[key+'experiment_mask'];vis=case[key+'visible_mask']
    if scenario=='complete':
        trees=case[key+'tree_ids'];weights=case[key+'bank_weights']
        for left,right in (('cc','co'),('cc','oc'),('cc','oo'),('root_cc','root_oo'),('bank_cc','bank_oo')):
            li=MODES.index(left);ri=MODES.index(right)
            np.testing.assert_array_equal(trees[:,li],trees[:,ri]);np.testing.assert_array_equal(p[:,li],p[:,ri])
        np.testing.assert_array_equal(weights[:,0],weights[:,1])
    assert assessment.all() and np.array_equal(mask,vis) and np.array_equal(np.where(vis,labels.astype(np.int8),np.int8(-1)),read)
    assert vis[:24].all()
    ua,ub=hash_uniforms;expected=np.ones_like(mask)
    if scenario=='random':
        expected[24:,:,0]=(ua<2**62)|(ub<2**63)
        expected[24:,:,1]=(ua<2**62)|(ub>=2**63)
    elif scenario!='complete':
        thresholds=np.where(labels[24:,:,int(scenario=='hidden_south')],np.uint64(7*2**61),np.uint64(2**61))
        expected[24:,:,1]=ua<thresholds
    np.testing.assert_array_equal(mask,expected)
    y=labels[...,0].astype(int)+2*labels[...,1];np.testing.assert_array_equal(y,case[key+'label_states'])
    supported=compatible(read);assert np.take_along_axis(supported,y[...,None],axis=-1).all()
    stratum=vis[...,0].astype(int)+2*vis[...,1].astype(int);freq=np.stack([(y==k).sum(axis=1) for k in range(4)],axis=1)
    theta_dis=theta[...,1]+theta[...,2];both=stratum==3;partial=(stratum==1)|(stratum==2);anybit=stratum!=0
    hsh=[hashlib.sha256(np.ascontiguousarray(b,dtype=np.int8)).hexdigest() for b in read]
    groups={}
    for w,(lo,hi) in WIN.items():
        sl=slice(lo+24,hi+24);total=(hi-lo)*64
        fr=freq[sl].sum(axis=0);di=int(fr[1]+fr[2]);expect=float(theta_dis[sl].sum());avail=int(anybit[sl].sum())
        meta=dict(hours=total,assessment_complete=total,feedback_complete=int(both[sl].sum()),feedback_discordant=int(((y[sl]==1)|(y[sl]==2))[both[sl]].sum()),
                  feedback_any=avail,quiet=fr[0],north_only=fr[1],south_only=fr[2],both=fr[3],discordant=di,expected_discordant=expect)
        mstats={}
        for code,stratum_name in enumerate(STRATA):
            hit=stratum[sl]==code;cut=read[sl][hit];status=labels[sl][hit];ff=np.bincount(y[sl][hit],minlength=4)
            mstats[stratum_name]=(hit,dict(hours=int(hit.sum()),latent_quiet=ff[0],latent_north_only=ff[1],latent_south_only=ff[2],latent_both=ff[3],
                released_zeros=np.count_nonzero(cut==0),released_ones=np.count_nonzero(cut==1),withheld_bits=np.count_nonzero(cut<0),latent_withheld_ones=status[cut<0].sum()))
        groups[w]=sl,meta,mstats
    v={k:sched[f'{law}_{scenario}_{seed}_{k}'] for k in ('assignments','hits','expected_hits','selected_probability')}
    metric=np.zeros((2,len(WIN),len(MODES),len(MET)));first_releases=0
    for ci,d in enumerate(DELAY):
        for mi,m in enumerate(MODES):
            prob=p[ci,mi];ll=prices(prob,theta,y,supported);lpanel={k:z.sum(axis=1) for k,z in ll.items()}
            if m!='truth':
                rec=row['clocks'][str(d)]['policies'][m]['first_releases']
                assert len(rec)==216 and [r['feedback_sha256'] for r in rec]==hsh
                orig={'complete_loss':(ll['conditional']*both).sum(axis=1),'single_loss':(ll['coarsened']*partial).sum(axis=1),
                      'complete_joint_loss':(ll['joint']*both).sum(axis=1),'observed_loss':lpanel['coarsened']}
                for k,z in orig.items():np.testing.assert_allclose(z,[r['served_scores'][k] for r in rec],atol=4e-12,rtol=2e-14)
                first_releases+=len(rec)
            active=prob[24:];ex,dirs,tie,dt=prior.choices(prior.as_pairs(active,'exclusive'),orders)
            bu,_,bt,db=prior.choices(prior.as_pairs(active,'busy'),orders)
            if mi==0:fixed=ex//2;basetie=tie
            ids=np.stack((ex,np.take_along_axis(dirs,fixed,axis=1),bu));np.testing.assert_array_equal(ids,v['assignments'][ci,mi])
            actions={}
            for si,s in enumerate(SCHED):
                a={k:z[ci,mi,si] for k,z in v.items()};control={k:z[ci,MODES.index('cc'),si] for k,z in v.items()}
                actions[s]=prior.action_fields(a,control,y[24:],theta[24:],active,ids[si],control['assignments'],s,db if si==2 else dt,(tie,basetie,bt)[si])
            sel=np.take_along_axis(stratum[24:],ids[0]//2,axis=1)
            for wi,w in enumerate(WIN):
                sl,meta,strats=groups[w];online=slice(*WIN[w]);pt={k:float(z[sl].sum()) for k,z in lpanel.items()}
                sk=(str(d),w,m);n=meta['hours'];ed=meta['expected_discordant'];dc=meta['discordant']
                out=dict(**meta,**pt,**{k+'_per_hour':val/n for k,val in pt.items()},
                    conditional_per_discordant=pt['conditional']/dc if dc else None,expected_conditional_per_discordant=pt['expected_conditional']/ed if ed else None,
                    coarsened_per_observed=pt['coarsened']/max(1,meta['feedback_any']))
                prior.compare(out,ss[sk],sk)
                for s,pans in actions.items():
                    out={k:float(z[online].sum()) for k,z in pans.items()};prior.compare(out,ds[sk+(s,)],sk+(s,))
                    pt[s+'_hits']=out['hits'];pt[s+'_expected_hits']=out['expected_hits']
                metric[ci,wi,mi]=[pt[k] for k in MET]
                for code,sname in enumerate(STRATA):
                    keep,fields=strats[sname];slots=sel[online]==code
                    output=dict(**fields,selected=int(slots.sum()),exclusive_hits=int(v['hits'][ci,mi,0,online][slots].sum()),
                        expected_exclusive_hits=float(v['expected_hits'][ci,mi,0,online][slots].sum()),**{k:float(z[sl][keep].sum()) for k,z in ll.items()})
                    prior.compare(output,ms[sk+(sname,)],sk+(sname,))
    return metric,first_releases


def check_pairs(metric,contrast,intervals,law,mask):
    mi={m:i for i,m in enumerate(MODES)};wid={w:i for i,w in enumerate(WIN)};ki={k:i for i,k in enumerate(MET)}
    groups=iter((str(d),l,r) for d in DELAY for l,r in combinations(PRIORITY,2))
    arms=[*groups,*(('2-minus-1',m,m) for m in MODES)]
    vals={};checked=0;errmax=0.
    for (d,l,r),(w,wi) in product(arms,wid.items()):
        left,right=(0,1) if d=='2-minus-1' else (DELAY.index(int(d)),)*2
        vals[d,w,l,r]=metric[:,left,wi,mi[l]]-metric[:,right,wi,mi[r]]
    # Production groups by seed, window, and arm pair. Check a full set for each seed.
    for si,seed in enumerate(SEEDS):
        g,rows=next(contrast);assert g==(law,mask,seed)
        seen=set();curr=None
        for row in rows:
            key=(row['delay'],row['window'],row['left'],row['right']);k=row['metric'];kk=key+(k,)
            assert kk not in seen;seen.add(kk)
            if key!=curr:vv=vals[key][si];curr=key
            n=vv[ki[k]];err=abs(n-float(row['difference']));assert err<TOL,(g,kk,err);errmax=max(err,errmax)
            if 'expected' in k:assert not row['completion_low'] and not row['completion_high']
            else:assert abs(float(row['completion_low'])-n)<TOL and abs(float(row['completion_high'])-n)<TOL
        assert len(seen)==len(arms)*len(WIN)*len(MET);checked+=len(seen)
    group,rows=next(intervals);assert group==(law,mask)
    seen=set()
    for row in rows:
        k=row['metric'];key=tuple(row[c] for c in ('delay','window','left','right'));kk=key+(k,)
        assert kk not in seen;seen.add(kk);obs=vals[key][:,ki[k]];a=obs.mean()
        hw=1.96*np.sqrt(((obs-a)**2).sum()/(len(obs)*(len(obs)-1)))
        target=dict(mean=a,lo=a-hw,hi=a+hw,n=len(SEEDS),higher=(obs>1e-8).sum(),lower=(obs< -1e-8).sum(),tied=(abs(obs)<=1e-8).sum())
        for col,value in target.items():assert abs(value-float(row[col]))<TOL,(group,kk,col,value,row[col])
    assert len(seen)*24==checked
    return checked,len(seen),errmax


def mask_uniforms(seed):
    pairs=np.frombuffer(b''.join(hashlib.sha256(f'R20-mask|{seed}|{t}|{h}'.encode()).digest()[:16] for t in range(24,216) for h in range(64)),
                        dtype='>u8').reshape(192,64,2)
    return pairs[...,0],pairs[...,1]



def displayed(references,paired):
    titles=dict(zip(('Heterogeneous direction','Stationary','Shared volume'),LAW))
    names=dict(zip(('Random outage','Complete telemetry','Report depends on observed north','Report depends on hidden south'),MASK))
    models=dict(zip(('Unedited joint base','Fixed warm root','Fixed warm tree','Complete / complete','Complete / observed','Observed / complete',
        'Observed / observed','Complete-only root','Observed-reading root','Complete-only stump bank','Observed-reading stump bank','Immediate observed tree','Generating law'),MODES))
    checked=ignored=cells=0;section=sub=''
    def num(raw,val,digits):
        nonlocal cells
        assert abs(float(raw.replace(',',''))-val)<=.5*10**(-digits)+TOL,(section,sub,raw,val)
        cells+=1
    def ci(raw,obs):
        parsed=re.fullmatch(r'([+-]?[.0-9]+) \[([+-]?[.0-9]+), ([+-]?[.0-9]+)\]',raw)
        assert parsed,(raw,section)
        val=np.mean(obs);delta=np.std(obs,ddof=1)*1.96/np.sqrt(24)
        for s,v in zip(parsed.groups(),(val,val-delta,val+delta)):num(s,v,2)
    def difference(law,mask,d,w,metric):
        a=paired[law,mask][:,DELAY.index(d),list(WIN).index(w),:,MET.index(metric)]
        return a[:,MODES.index('oo')]-a[:,MODES.index('cc')]
    for line in (OUT/'tables.md').read_text().splitlines():
        if line.startswith('## '):section=line[3:];continue
        if line.startswith('### '):sub=line[4:];continue
        if not line.startswith('|'):continue
        row=[v.strip() for v in line.strip(' |').split('|')]
        if row[0] in {'---','Law','Policy','Delay'}:continue
        if section=='Observed-reading tree minus complete-only tree':
            law,mask=titles[row[0]],names[row[1]];d=int(sub[0]);hits=difference(law,mask,d,'full','exclusive_hits')
            ci(row[2],hits);assert list(map(int,row[3].split('/')))==[(hits>1e-8).sum(),(abs(hits)<=1e-8).sum(),(hits< -1e-8).sum()]
            for v,k in zip(row[4:],('exclusive_expected_hits','busy_hits','joint','coarsened'),strict=True):ci(v,difference(law,mask,d,'full',k))
        elif section=='Per-policy performance':
            title,scenario=sub.split(', ',1);law=titles[title];mask={k.lower():v for k,v in names.items()}[scenario];m=models[row[0]]
            for ci0,d in enumerate(DELAY):
                for ix,(k,digits) in enumerate((('hits',2),('expected_hits',2),('joint_per_hour',4),('conditional_per_discordant',4),('coarsened_per_hour',4))):
                    num(row[1+5*ci0+ix],np.mean(references[law,mask,d,'full',m,k]),digits)
        elif section=='Heterogeneous law, random outages':
            d=int(row[0]);w=row[1];ci(row[2],difference('hetero','random',d,w,'exclusive_hits'))
            keys=('common_assignment','flipped_direction','different_selected_hours','hits_shared_switch','hits_added_hour','hits_removed_hour')
            for v,k in zip(row[3:],keys,strict=True):num(v,np.mean(references['hetero','random',d,w,'oo',k]),2)
        else:
            ignored+=1;continue
        checked+=1
    assert checked==24+156+8
    return dict(score_schedule_rows=checked,verified_display_numeric_cells=cells,supplementary_mechanism_rows_outside_this_reader=ignored)

def run():
    manifest=json.loads((OUT/'controlled.json').read_text());orders=prior.tie_order();hashes={};pairs=intervalcount=settled=score_count=actions_count=strata_count=0;errmax=0.
    mask_values={seed:mask_uniforms(seed) for seed in SEEDS};display_facts={};paired={}
    outputs=('seed_scores.csv','seed_decisions.csv','mask_strata.csv.gz','seed_contrasts.csv.gz','paired_intervals.csv','issued_schedules.npz')
    with ExitStack() as stack:
        scores,actions,strata,contrast=[div_rows(f,stack) for f in outputs[:4]]
        intf=stack.enter_context((OUT/outputs[4]).open());intervals=iter(groupby(csv.DictReader(intf),key=lambda r:(r['law'],r['scenario'])))
        saved=stack.enter_context(np.load(OUT/'issued_schedules.npz',allow_pickle=False))
        assert len(saved.files)==len(LAW)*len(MASK)*len(SEEDS)*4
        for law,mask in product(LAW,MASK):
            stem=law+'_'+mask;case=OUT/(stem+'.npz');event=OUT/(stem+'.jsonl.gz')
            for path,group in ((case,'ledgers'),(event,'event_ledgers')):
                hashes[path.name]=prior.SHA(path);assert hashes[path.name]==manifest[group][path.name]
            metrics=[]
            with np.load(case,allow_pickle=False) as arr,gzip.open(event,'rb') as evidence:
                for seed,line in zip(SEEDS,evidence,strict=True):
                    group=law,mask,seed;row=json.loads(line);assert row['seed']==seed and row['law']==law and row['scenario']==mask
                    indices=('delay','window','policy')
                    ss=keyrows(scores,group,indices);aa=keyrows(actions,group,indices+('schedule',));mm=keyrows(strata,group,indices+('mask',))
                    assert len(ss)==len(DELAY)*len(WIN)*len(MODES) and len(aa)==3*len(ss) and len(mm)==4*len(ss)
                    metric,releases=one(law,mask,seed,arr,saved,row,orders,ss,aa,mm,mask_values[seed]);metrics.append(metric);settled+=releases
                    score_count+=len(ss);actions_count+=len(aa);strata_count+=len(mm)
                    for (d,w,m),sc in ss.items():
                        if w=='full' or (law=='hetero' and mask=='random' and m=='oo'):
                            ac=aa[d,w,m,'exclusive']
                            for k in ('hits','expected_hits','joint_per_hour','conditional_per_discordant','coarsened_per_hour','common_assignment',
                                      'flipped_direction','different_selected_hours','hits_shared_switch','hits_added_hour','hits_removed_hour'):
                                display_facts.setdefault((law,mask,int(d),w,m,k),[]).append(sc[k] if k in sc else ac[k])
            paired[law,mask]=np.stack(metrics)
            nn,ic,ee=check_pairs(np.stack(metrics),contrast,intervals,law,mask);pairs+=nn;intervalcount+=ic;errmax=max(ee,errmax)
            print(f'{stem}: all 24 seeds, two clocks and thirteen policies reconciled',flush=True)
        for it in (scores,actions,strata,contrast,intervals):assert next(it,None) is None
    blocks=len(LAW)*len(MASK)*len(SEEDS)*len(DELAY)*len(MODES)*192;hashes.update({n:prior.SHA(OUT/n) for n in ('controlled.json','tables.md',*outputs)})
    doc=dict(status='PASS',scope='Independent physical-hour/direction sorting, SHA-256 tie keys, six unique hours per issue, all three schedules, original success probabilities, observed and expected hits. Direct four-state enumeration for all available feedback; latent expectations, CC overlap, mask-stratum costs, within-mask clock and all registered policy contrasts. Assessment pairs are complete and point-identify latent endpoints. Extra released-bit-only bounds and availability/factorial comparisons have separate receipts.',
        checker_sha256=prior.SHA(Path(__file__)),inherited_independent_schedule_reader_sha256=prior.SHA(HIST),sha256=hashes,
        tie_order_sha256=hashlib.sha256(orders.astype('u1').tobytes()).hexdigest(),law_mask_seed_paths=len(LAW)*len(MASK)*len(SEEDS),
        clocks=2,operational_policies=12,truth_diagnostic=1,scored_panels_per_path=192,intended_hours_per_panel=64,distinct_selected_hours_per_panel=6,
        scored_policy_panels=blocks,schedule_panels=3*blocks,directed_assignments=18*blocks,native_first_releases_repriced=settled,
        fully_observed_mode_comparisons_bit_identical=3*24*2*5,fully_observed_bank_weight_vectors_bit_identical=3*24*2*192,
        window_score_rows=score_count,window_decision_rows=actions_count,window_stratum_rows=strata_count,paired_seed_contrasts=pairs,
        paired_intervals=intervalcount,max_abs_error_seed_contrast=errmax,display_tables=displayed(display_facts,paired))
    (HERE/'schedule_verification.json').write_text(json.dumps(doc,indent=2)+'\n')
    print(json.dumps({k:doc[k] for k in ('status','directed_assignments','paired_seed_contrasts','paired_intervals','native_first_releases_repriced')}))


if __name__=='__main__':run()
