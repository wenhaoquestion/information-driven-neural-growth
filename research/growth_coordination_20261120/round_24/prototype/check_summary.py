"""Independent read-only check of the R24 forecasts, original-case prices, calibration and workload."""
import csv
from collections import Counter,defaultdict
import gzip
import hashlib
from itertools import combinations,groupby,product
import json
import math
from pathlib import Path
import re
import resource
from time import perf_counter
from zipfile import ZipFile

import numpy as np

HERE=Path(__file__).resolve().parent;OUT=HERE/'results'
STRATA=(('interaction',2),('interaction',1),('main_effect',2),('stationary',2))
MODES=('direct','staged','bank','global','fixed_pair','fixed_stump','guarded','unguarded','immediate','root','base','pooled','rolling','truth')
RES=('global','staged','direct','fixed_stump','fixed_pair')
NAMES=('Direct pair','Staged','Bare bank','Global refit','Immediate fixed pair','Immediate fixed stump','Prior guarded tree','Prior unguarded tree','Prior immediate tree','Prior refitted root','Constant calendar','Pooled A rate','Four-release A rate','Generating law')
SEEDS=tuple(range(92400,92424));FRAMES=('held','all','released_a');WINDOWS=dict(full=(24,216),stable=(24,56),changed=(56,216),
                    early_changed=(56,72),post_early=(72,216),late=(120,216))
MET=('a_loss','zero_loss','one_loss','expected_a_loss','expected_zero_loss','expected_one_loss','joint_loss','expected_joint_loss',
     'mean_loss','brier','expected_brier','binned_absolute_error','true_binned_absolute_error','absolute_probability_error')
BLOCK=('a_loss','zero_loss','one_loss','expected_a_loss','joint_loss','sum_predicted','sum_true','brier_sum')
PHASES=('warm_by_issue_time','first_scored_issue','stable_remainder','early_changed','post_early_to_late','late','terminal')
SNAP=('before_warm','before_first_scored','after_first_scored','before_change','before_post_early','before_late','before_terminal','final')
TIMES=('construct_ns','warm_issue_ns','scored_issue_ns','warm_release_ns','scored_release_ns','terminal_release_ns')
NUM=Counter();ERROR=Counter()


def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def read(name):
    p=OUT/name
    with (gzip.open if p.suffix=='.gz' else open)(p,'rt',newline='') as f:yield from csv.DictReader(f)


def ident(r):return r['law'],int(r['delay']),int(r['seed'])


class Groups:
    def __init__(self,name):self.handle=groupby(read(name),key=ident)
    def take(self,key,fields):
        group,g=next(self.handle);assert group==key
        out={}
        for row in g:
            k=tuple(row[col] for col in fields);assert k not in out
            out[k]=row
        return out
    def end(self):assert next(self.handle,None) is None


def check(x,y,tag,tol=3e-9):
    if x is None:assert y is None or y=='',(tag,x,y)
    elif isinstance(x,(int,np.integer,bool)):assert float(y)==x,(tag,x,y)
    else:
        e=abs(float(x)-float(y));assert e<=tol,(tag,x,y,e);ERROR[tag]=max(ERROR[tag],float(e))
    NUM[tag]+=1


def checked(vals,r,tag):
    for k,v in vals.items():check(v,r[k],tag)


def interval(x):
    m=math.fsum(x)/len(x);d=1.96*math.sqrt(math.fsum((v-m)**2 for v in x)/(len(x)*(len(x)-1)))
    return dict(seeds=len(x),mean=m,low=m-d,high=m+d,wins=int((x>1e-8).sum()),ties=int((abs(x)<=1e-8).sum()),losses=int((x< -1e-8).sum()))


def true_mask(seed):
    out=np.zeros((216,64),bool)
    for t in range(24,216):out[t]=[hashlib.sha256(f'R24-A|{seed}|{t}|{i}'.encode()).digest()[0]<64 for i in range(64)]
    return out


def field_prices(a,joint,y,states,true,true_quads):
    neg=-np.log1p(-a);pos=-np.log(a)
    actual0=np.where(y,0.,neg);actual1=np.where(y,pos,0.)
    true0=(1.-true)*neg;true1=true*pos
    t=np.arange(len(y))[:,None];i=np.arange(y.shape[1])[None,:]
    return dict(zero_loss=actual0,one_loss=actual1,a_loss=actual0+actual1,expected_zero_loss=true0,expected_one_loss=true1,
                expected_a_loss=true0+true1,joint_loss=-np.log(joint[t,i,states]),expected_joint_loss=sum(-true_quads[...,k]*np.log(joint[...,k]) for k in range(4)),
                sum_predicted=a,sum_true=true,brier_sum=np.where(y,(1-a)**2,a**2),expected_brier_sum=true*(1-a)**2+(1-true)*a**2,
                sum_abs_true=np.abs(true-a))


def score_path(model,a,p,y,states,m,q,hold,features,ss,bb,cal,cells,acc):
    # Group the row contributions independently within each original issue.
    terms=field_prices(a,p,y,states,m,q);block={k:np.where(hold,v,0.).sum(axis=1) for k,v in terms.items()}
    for j in range(192):
        n=int(hold[j].sum());bus=int(y[j,hold[j]].sum())
        actual=dict(n=n,busy=bus,quiet=n-bus,**{k:block[k][j] for k in BLOCK})
        checked(actual,bb.pop((model,str(j+24))),'held_block')
    code=np.zeros(a.shape,np.uint8)
    for cutoff in range(1,10):code+=(a>=cutoff/10)
    result=np.empty((3,len(WINDOWS),len(MET)));full=None
    for wi,(win,(lo,hi)) in enumerate(WINDOWS.items()):
        ts=slice(lo-24,hi-24)
        for f,frame in enumerate(FRAMES):
            included=hold[ts] if f==0 else ~hold[ts] if f==2 else np.ones_like(hold[ts])
            y0=y[ts][included];a0=a[ts][included];m0=m[ts][included];n=len(a0);busy=int(y0.sum())
            idx=code[ts][included]
            stats=np.stack([[len(y0[idx==k]),int(y0[idx==k].sum()),a0[idx==k].sum(),m0[idx==k].sum()] for k in range(10)])
            raw={k:float(v[ts][included].sum()) for k,v in terms.items()}
            den,pos,pred,expect=stats.T
            raw.update(n=n,busy=busy,quiet=n-busy,mean_loss=raw['a_loss']/n,brier=raw['brier_sum']/n,
                       expected_brier=raw['expected_brier_sum']/n,mean_prediction=a0.mean(),observed_rate=busy/n,
                       generating_rate=m0.mean(),signed_calibration=(busy-a0.sum())/n,binned_absolute_error=np.linalg.norm(pos-pred,ord=1)/n,
                       true_binned_absolute_error=np.linalg.norm(expect-pred,ord=1)/n,absolute_probability_error=raw['sum_abs_true']/n)
            stored=ss.pop((model,frame,win));assert set(raw)==set(stored)-{'law','delay','seed','policy','window','frame'}
            checked(raw,stored,'seed_score');result[f,wi]=[raw[k] for k in MET]
            if f:continue
            for k,(nn,yy,pp,tt) in enumerate(stats):
                r=cal.pop((model,win,str(k)))
                actual=dict(n=int(nn),ones=int(yy),lower=k/10,upper=(k+1)/10,predicted_sum=pp,generating_sum=tt,
                        mean_prediction=pp/nn if nn else None,observed_rate=yy/nn if nn else None,generating_rate=tt/nn if nn else None)
                checked(actual,r,'calibration_bins')
            if win=='full':
                full=raw;acc['bins']+=stats
            if win in ('changed','late'):
                cell=(features[ts]&1)*2+((features[ts]>>1)&1)
                for k,(x,z) in enumerate(product((-1,1),repeat=2)):
                    i=included&(cell==k)
                    actual=dict(n=int(i.sum()),busy=int(y[ts][i].sum()),predicted_sum=float(a[ts][i].sum()),
                                true_sum=float(m[ts][i].sum()),a_loss=float(terms['a_loss'][ts][i].sum()))
                    checked(actual,cells.pop((model,win,str(x),str(z))),'signal_cells')
                    if win=='changed':acc['cell'][k]+=[actual[n] for n in ('n','busy','predicted_sum','true_sum')]
    return result,full


def close_sizes(w):
    return {k:Counter(w[k]) for k in ('warm','scored','cut_work','work') if k in w}


def aggregate(phases):
    out=Counter()
    for v in phases.values():out.update(v)
    return out


def work_for_residual(name,entry,fy,features,role_ids,states,served,d):
    """Enumerate admissible leaves directly from case features and released A; count routed and priced roles."""
    w=Counter();gated=name in RES[:3];kn=(fy[...,0]>=0).sum(axis=1);opens=entry['openings']
    assert [v['block_id'] for v in opens]==list(range(24,216,3+d))
    w['openings']=len(opens)
    for op in opens:
        start=op['block_id'];ids=list(range(start-d-3,start-d+1));assert ids==op['history_block_ids']
        src=features[ids][fy[ids,:,0]>=0];rows=len(src);assert op['known_a_count']==rows
        w['historical_grid_values']+=11*rows;w['history_bytes_read']+=len(ids)*64*(8+12+1)
        current=tuple(op['incumbent_state'][0]);allpairs=tuple(combinations(range(12),2));stumps={(i,) for i in range(12)}
        choices=set()
        if name=='fixed_stump' or (name in ('staged','direct') and not current):choices.update(stumps)
        if name=='fixed_pair' or (name=='direct' and not current):choices.update(allpairs)
        if gated and len(current)==1:choices.update(p for p in allpairs if current[0] in p)
        assert {tuple(r['features']) for r in op['candidates']}==choices
        fitted=set()
        for r in op['candidates']:
            fs=tuple(r['features']);cell=(src>>fs[0])&1
            if len(fs)==2:cell=2*cell+((src>>fs[1])&1)
            expected=np.bincount(cell,minlength=2**len(fs))
            np.testing.assert_array_equal(expected,r['cell_counts']);ok=expected.min()>=8;assert bool(ok)==r['eligible']
            w['structural_candidates']+=1;w['eligible_candidates' if ok else 'ineligible_candidates']+=1
            if ok:fitted.add(fs)
        if op['refit'] is not None:fitted.add(tuple(op['refit']['features']))
        for fs in fitted:
            w[('global_fits','stump_fits','pair_fits')[len(fs)]]+=1
            w['grouped_loss_row_offsets']+=rows*11;w['scored_leaf_offset_options']+=11*2**len(fs)
            w['candidate_objective_rows']+=rows;w['penalty_terms']+=2**len(fs)
    w['immediate_selections']=0 if gated else len(opens)
    stages={r['block_id']:r for r in entry['stages']}
    for t in range(216):
        present=[id_ for id_ in (role_ids[:,t] if gated else [served[t]]) if id_>=0];unique=set(int(v) for v in present)
        w['distinct_a_forecast_rows']+=64*len(unique);w['role_reference_rows']+=64*len(present);w['shadow_role_rows']+=64*(len(present)-1)
        stage=gated and t>=24 and (t-24)%(3+d)<4
        assert bool(stage)==(t in stages)
        if not stage:continue
        w['used_review_blocks']+=1;w['review_loss_slots']+=kn[t]*len(present)
        out=set()
        for k in unique:
            fs,ix=states[k];cell=np.zeros(64,int)
            for j in fs:cell=2*cell+((features[t]>>j)&1)
            out.add(k if np.any(np.asarray(ix)[cell]!=5) else -1)
        w['distinct_shadow_score_rows']+=kn[t]*(len(out)-1)
    w['pending_wait_issues']=sum((i-24)%(3+d)==4 for i in range(24,216)) if gated else 0
    for r in entry['reviews']:
        w['completed_reviews' if r['reason']=='four_releases' else 'terminal_censored']+=1
        w['terminal_qualified_uninstalled']+=int(r['terminal'] and r['qualified'])
        w['structural_installs']+=int(r['installed_role']=='T');w['refit_installs']+=int(r['installed_role']=='R')
    return w


def cost_path(record,d,archive,rawcost,phasecsv,timings,seed):
    entries=record['policies'];bank=entries['bank']['work'];bw=aggregate(close_sizes(bank));dur=lambda item:sum(item[k] for k in TIMES)
    ba=dur(timings['bank']);bankpeak=bank['peak_state_array_bytes']
    get=lambda k:archive[f'seed_{seed}_{k}']
    feedback,feature,roles,state_ids=(get(k) for k in ('released_labels','feature_masks','role_state_ids','residual_state_ids'))
    assert bw['bank_expert_rows_issued']==192*64*1331 and bw['bank_expert_rows_scored']==int((feedback[...,0]>=0).sum())*1331
    billed=standalone=0;primary={}
    for m,entry in entries.items():
        w=entry['work'];fields=close_sizes(w);combined=aggregate(fields);mon=entry['work_snapshots']
        for ix,period in enumerate(PHASES):
            left=close_sizes(mon[SNAP[ix]]);right=close_sizes(w if ix==6 else mon[SNAP[ix+1]])
            for orig_phase,group in right.items():
                for k,v in group.items():
                    value=v-left[orig_phase][k]
                    if value:check(value,phasecsv.pop((m,period,orig_phase,k))['units'],'nonzero_phase_work')
        t=timings[m];own=dur(t);need=m in RES
        vals=dict(own_call_ns=own,bank_charge_ns=ba*need,standalone_call_ns=own+ba*need,
                own_peak_state_bytes=w.get('peak_state_array_bytes',w.get('peak_numeric_payload_bytes',0)),
                own_peak_fit_workspace_bytes=w.get('peak_group_workspace_bytes',0),own_peak_returned_ranking_metadata_bytes=w.get('peak_returned_ranking_metadata_bytes',0),
                bank_expert_forecast_equivalents=bw['bank_expert_rows_issued'] if m=='bank' or need else 0,
                bank_expert_training_equivalents=bw['bank_expert_rows_scored'] if m=='bank' or need else 0,**t)
        vals['standalone_sum_of_buffer_peaks_bytes']=vals['own_peak_state_bytes']+bankpeak*need
        native=rawcost.pop((m,));other=set(native)-set(vals)-{'law','delay','seed','policy'}
        for k in other:vals[k]=combined[k]
        checked(vals,native,'seed_resources')
        if need:
            i=RES.index(m);reconstructed=work_for_residual(m,entry,feedback,feature,roles[i] if i<3 else None,record['residual_states'],state_ids[i],d)
            for k in other:check(reconstructed[k],combined[k],'independent_residual_work')
            billed+=own;standalone+=own+ba
        primary[m]={**vals,'candidate_score_rows':combined['candidate_score_rows'],'known_a_rows':combined['known_a_rows']}
    assert not phasecsv and not rawcost
    checked_extra=standalone-(ba+billed);assert checked_extra==4*ba
    return primary,dict(shared_bank_and_five_residuals_ns=ba+billed,five_standalone_residuals_ns=standalone,duplicate_bank_ns_avoided=checked_extra)

def verify_original(events,packed_a,packed_p,modes,digests,labels,read_a):
    for i,mode in enumerate(modes):
        p,a=packed_p[i],packed_a[i]
        assert np.all((a>0)&(a<1)) and np.max(abs(p[...,1]+p[...,3]-a))<=3e-15
        assert np.max(abs(p.sum(axis=-1)-1))<3e-15
        for t in range(216):
            hd=hashlib.sha256(b'forecast\0'+t.to_bytes(4,'little',signed=True))
            hd.update(p[t].astype('<f8',copy=False).tobytes());hd.update(a[t].astype('<f8',copy=False).tobytes())
            assert hd.digest()==bytes(digests[i,t]);NUM['original_issue_commitments']+=1
        if mode=='truth':continue
        receipts=events['policies'][mode]['release_receipts'];assert len(receipts)==216
        y=read_a[...,0];known=y>=0;both=known&(read_a[...,1]>=0);tidx=np.arange(216)[:,None];hh=np.arange(64)[None,:]
        one=np.where(y==1,-np.log(a),0);zero=np.where(y==0,-np.log1p(-a),0)
        raw={'a_loss':(one+zero).sum(axis=1),'a_one_loss':one.sum(axis=1),'a_zero_loss':zero.sum(axis=1),
             'complete_a_loss':((one+zero)*both).sum(axis=1),
             'complete_joint_loss':(np.where(both,-np.log(p[tidx,hh,labels[...,0]+2*labels[...,1]]),0.)).sum(axis=1)}
        for t,r in enumerate(receipts):
            assert r['block_id']==t and r['known_a_count']==int(known[t].sum())
            if 'served_scores' in r:
                for field in r['served_scores']:check(raw[field][t],r['served_scores'][field],'first_release',5e-12)


def compare_tables(values,bins,totals,stored_primary,pcost,timing):
    def v(l,d,m,f,w,k):return values[l,d][:,MODES.index(m),FRAMES.index(f),list(WINDOWS).index(w),MET.index(k)]
    def diff(l,d,m,k,w='full'):return v(l,d,m,'held',w,k)-v(l,d,'direct','held',w,k)
    def display(cell,x,dec=2):
        assert abs(float(cell.replace(',',''))-x)<=0.5*10**(-dec)+3e-10,(cell,x,dec)
        NUM['printed_numeric_cells']+=1
    def iv(raw,x):
        m=re.fullmatch(r'([+0-9.-]+) \[([+0-9.-]+), ([+0-9.-]+)\]',raw);assert m,raw
        info=interval(x)
        for cell,k in zip(m.groups(),('mean','low','high')):display(cell,info[k])
        return info
    section=sub='';nrow=0
    for line in (OUT/'tables.md').read_text().splitlines():
        if line.startswith('## '):section=line[3:];continue
        if line.startswith('### '):sub=line[4:];continue
        if not line.startswith('|'):continue
        r=[x.strip() for x in line.strip(' |').split('|')]
        if r[0] in ('---','Law','Policy','Window','X'):continue
        if section=='Direct pair versus staged admission':
            l,d=r[0],int(r[1]);vraw=stored_primary[f'{l}_d{d}']['a_loss']
            for f,k,dec in ((2,'held',0),(3,'direct_loss',2),(4,'staged_loss',2),(6,'gain_per_reading',6)):display(r[f],vraw[k],dec)
            stats=iv(r[5],diff(l,d,'staged','a_loss'));assert list(map(int,r[7].split('/')))==[stats[k] for k in ('wins','ties','losses')]
            iv(r[8],diff(l,d,'staged','expected_a_loss'))
        elif section=='Absolute loss and rank under every law':
            l,d=sub.split(', ');d=int(d[0]);m=MODES[NAMES.index(r[0])];fs=totals[l,d,m]
            costs={n:sum(a['a_loss'] for a in totals[l,d,n]) for n in MODES};nn=sum(x['n'] for x in fs)
            display(r[1],1+sum(s<costs[m] for s in costs.values()),0);display(r[2],costs[m]/24);display(r[3],costs[m]/nn,6)
            if m=='direct':assert r[4]=='—'
            else:iv(r[4],diff(l,d,m,'a_loss'))
            counts,ys,pred,truth=bins[l,d,m]['bins'].T
            for cell,z in zip(r[5:],(sum(x['brier_sum'] for x in fs),np.abs(ys-pred).sum(),np.abs(truth-pred).sum(),pred.sum(),ys.sum())):display(cell,z/nn,5)
        elif section=='Phases and classes on the delayed interaction law':
            for cell,k in zip(r[2:],('a_loss','zero_loss','one_loss','expected_a_loss')):iv(cell,diff('interaction',2,MODES[NAMES.index(r[1])],k,r[0]))
        elif section=='Remaining calibration error across the four signal cells':
            x,z=int(r[0]),int(r[1]);index=int(x>0)*2+int(z>0)
            a,obs,_,truth=bins['interaction',2,'bank']['cell'][index]
            display(r[2],a,0);display(r[3],obs/a,4);display(r[4],truth/a,4)
            for c,m in zip(r[5:],('bank','global','staged','direct','fixed_pair')):display(c,bins['interaction',2,m]['cell'][index,2]/a,4)
        else:raise AssertionError(section)
        nrow+=1
    assert nrow==88,nrow
    costs_rows=0
    for line in (HERE/'costs.md').read_text().splitlines():
        if line.startswith('## '):section=line[3:];continue
        if not line.startswith('|'):continue
        r=[x.strip() for x in line.strip(' |').split('|')]
        if r[0] in ('Policy','---') or r[0].startswith('---'):continue
        if section=='Standalone timing on a separate fixed tape':
            mode=r[0];d=int(r[1]);rec=next(t for t in timing['arms'] if t['mode']==mode and t['delay']==d)
            for cell,k in zip(r[2:6],('opening_issue','other_scored_issue','scored_release','terminal_release')):display(cell,rec['stages'][k]['median_full_us'])
            display(r[6],rec['process_peak_rss_bytes']/2**20)
        elif section=='Historical alternatives':
            m=MODES[NAMES.index(r[0])];avg=lambda k:sum(x[k] for x in pcost[m])/len(pcost[m])
            for ct,k,dec in zip(r[1:4],('ranked_candidates','candidate_score_rows','known_a_rows'),(1,0,1)):display(ct,avg(k),dec)
            display(r[4],avg('own_call_ns')/1e6);display(r[5],max(v['own_peak_state_bytes'] for v in pcost[m]),0)
        elif section=='Residual buffers and terminal work':
            m=MODES[NAMES.index(r[0])]
            for c,k in zip(r[1:5],('own_peak_state_bytes','standalone_sum_of_buffer_peaks_bytes','own_peak_fit_workspace_bytes','own_peak_returned_ranking_metadata_bytes')):display(c,max(z[k] for z in pcost[m]),0)
            ns=sum(z['terminal_release_ns'] for z in pcost[m])/24+(sum(z['terminal_release_ns'] for z in pcost['bank'])/24 if m in RES else 0)
            display(r[5],ns/1e3)
        else:
            m=MODES[NAMES.index(r[0])];avg=lambda k:sum(x[k] for x in pcost[m])/len(pcost[m])
            display(r[1],avg('structural_candidates'),1)
            for c,k in zip(r[2].split(' / '),('global_fits','stump_fits','pair_fits')):display(c,avg(k),1)
            for c,k in zip(r[3:5],('historical_grid_values','review_loss_slots')):display(c,avg(k),0)
            display(r[5],avg('own_call_ns')/1e6);display(r[6],avg('standalone_call_ns')/1e6)
        costs_rows+=1
    assert costs_rows==31,costs_rows
    return nrow,costs_rows


def main():
    tic=perf_counter();cpu=resource.getrusage(resource.RUSAGE_SELF);source={};measure={}
    manifest=json.loads((OUT/'controlled.json').read_text());modes=manifest['policies'];assert set(modes)==set(MODES)
    runtime=json.loads((OUT/'runtime.json').read_text());native_time={(r['law'],r['delay'],r['seed']):r['policies'] for r in runtime['streams']}
    rc=json.loads((OUT/'resource_verification.json').read_text());assert rc['controlled_sha256']==sha(OUT/'controlled.json')
    storage=json.loads((OUT/'storage.json').read_text());cal_time=json.loads((HERE/'timing.json').read_text())
    names=('seed_scores.csv','block_scores.csv.gz','calibration_bins.csv.gz','cell_calibration.csv','seed_resources.csv','phase_costs.csv.gz')
    readers=[Groups(n) for n in names]
    pkey=[('policy','frame','window'),('policy','issue'),('policy','window','bin'),('policy','window','x','z'),('policy',),('policy','by_issue_time','original_model_phase','counter')]
    values={};bins=defaultdict(lambda:{'bins':np.zeros((10,4)),'cell':np.zeros((4,4))});totals=defaultdict(list);masks={s:true_mask(s) for s in SEEDS}
    fleets=defaultdict(Counter);pcost=defaultdict(list);phase_count=0
    for l,d in STRATA:
        start=perf_counter();stem=f'{l}_d{d}';est=[];meta=manifest['conditions'][stem];arc=OUT/meta['archive'];ev=OUT/meta['events']
        for k,f in (('ledgers',arc),('event_ledgers',ev)):
            source[f.name]=sha(f);assert source[f.name]==manifest[k][f.name]
        stored=next(r for r in storage['archives'] if r['law']==l and r['delay']==d)
        assert stored['case_bytes']==arc.stat().st_size and stored['event_bytes']==ev.stat().st_size
        with ZipFile(arc) as zp:
            sizes=defaultdict(Counter)
            for obj in zp.infolist():
                field=obj.filename.split('_',2)[-1][:-4];sizes[field].update(members=1,npy_bytes=obj.file_size,compressed_bytes=obj.compress_size)
            assert sizes==stored['npy_members']
        with np.load(arc,allow_pickle=False) as orig,gzip.open(ev,'rb') as events:
            for seed,line in zip(SEEDS,events,strict=True):
                key=(l,d,seed);rec=json.loads(line);assert ident(rec)==key
                ss,bb,cal,cc,ww,hh=[reader.take(key,k) for reader,k in zip(readers,pkey)];phase_count+=len(hh)
                get=lambda col:orig[f'seed_{seed}_{col}'];y2=get('labels').astype(int);y=y2[...,0].astype(bool);state=y2[...,0]+2*y2[...,1]
                m=get('true_a');q=get('true_probabilities');a=get('a_probabilities');p=get('probabilities');x=get('feature_masks')
                held=get('assessment_mask').astype(bool);read_a=get('released_labels');np.testing.assert_array_equal(held,masks[seed])
                np.testing.assert_array_equal(a[modes.index('bank')],get('bank_a'));assert get('native_valid').all()
                assert (read_a[:24]==y2[:24]).all() and (read_a[24:,:,1]==-1).all()
                np.testing.assert_array_equal(read_a[24:,:,0],np.where(held,-1,y2[...,0])[24:])
                np.testing.assert_array_equal(y2[...,0],get('a_uniforms')<m);np.testing.assert_array_equal(y2[...,1],get('b_uniforms')<.5)
                verify_original(rec,a,p,modes,get('forecast_hash'),y2,read_a)
                metrics=[]
                for name in MODES:
                    i=modes.index(name);v,full=score_path(name,a[i,24:],p[i,24:],y[24:],state[24:],m[24:],q[24:],held[24:],x[24:],
                                                           ss,bb,cal,cc,bins[l,d,name])
                    metrics.append(v);totals[l,d,name].append(full)
                assert not any((ss,bb,cal,cc))
                costs,fleet=cost_path(rec,d,orig,ww,hh,native_time[key],seed);fleets[l,d].update(fleet)
                if (l,d)==STRATA[0]:
                    for nm,r in costs.items():pcost[nm].append(r)
                est.append(np.stack(metrics))
        values[l,d]=np.stack(est);measure[stem]=perf_counter()-start
        print(stem,'original scores, calibration and resource counts verified',flush=True)
    for rr in readers:rr.end()
    assert phase_count==rc['nonzero_phase_counters'] and rc['paths']==96*13
    assert sum(r['case_bytes'] for r in storage['archives'])==storage['case_bytes'] and sum(r['event_bytes'] for r in storage['archives'])==storage['event_bytes']
    pairs=set()
    for r in read('paired_intervals.csv'):
        l,d,fr,w,m,ref,k=r['law'],int(r['delay']),r['frame'],r['window'],r['policy'],r['reference'],r['metric']
        key=(l,d,fr,w,m,ref,k);assert key not in pairs;pairs.add(key)
        v=values[l,d][:,:,FRAMES.index(fr),list(WINDOWS).index(w),MET.index(k)]
        checked(interval(v[:,MODES.index(ref)]-v[:,MODES.index(m)]),r,'paired_interval')
    assert len(pairs)==len(STRATA)*len(FRAMES)*len(WINDOWS)*91*len(MET)
    assert all((l,d,f,w,a,b,k) in pairs for (l,d),f,w,(a,b),k in product(STRATA,FRAMES,WINDOWS,combinations(MODES,2),MET))
    primary=json.loads((OUT/'primary.json').read_text());num_primary=0;signs={}
    for r in read('primary_seeds.csv'):
        l,d,seed=ident(r);i=SEEDS.index(seed);a=totals[l,d,'direct'][i];s=totals[l,d,'staged'][i]
        v=dict(held=a['n'],busy=a['busy'],quiet=a['quiet'])
        for k in ('a_loss','one_loss','zero_loss','expected_a_loss'):
            v.update({f'direct_{k}':a[k],f'staged_{k}':s[k],f'gain_{k}':s[k]-a[k]})
        v['gain_per_held']=v['gain_a_loss']/v['held'];checked(v,r,'original_primary_seed');num_primary+=1
    assert num_primary==96
    for l,d in STRATA:
        a=totals[l,d,'direct'];s=totals[l,d,'staged'];one={}
        for k,den in (('a_loss','n'),('zero_loss','quiet'),('one_loss','busy'),('expected_a_loss','n')):
            target=primary[f'{l}_d{d}'][k];v=np.array([q[k]-p[k] for q,p in zip(s,a)])
            n=sum(z[den] for z in a);lhs=math.fsum(z[k] for z in a);rhs=math.fsum(z[k] for z in s)
            actual=dict(held=n,direct_loss=lhs,staged_loss=rhs,gain=rhs-lhs,gain_per_reading=(rhs-lhs)/n)
            checked(actual,target,'primary_pooled');st=interval(v);checked(st,target['estimate'],'primary_estimate')
            one[k]={**actual,'per_seed':st}
        signs[f'{l}_d{d}']=one
    nt,ncost=compare_tables(values,bins,totals,primary,pcost,cal_time)
    names=(*names,'paired_intervals.csv','primary.json','primary_seeds.csv','tables.md','resource_verification.json','storage.json','runtime.json','controlled.json')
    source.update({f:sha(OUT/f) for f in names})
    now=resource.getrusage(resource.RUSAGE_SELF)
    out=dict(status='PASS',checker_sha256=sha(Path(__file__)),source_sha256=source,
             scope='All 96 original streams and 14 issued policies. Independent original A/joint loss, predicted/observed/true calibration in every target frame, oracle Brier, SHA assessment and forecast commitments. Original phase changes, physical eligible topology fits, prospective labels and shared vs standalone resource charges.',
             verified_streams=96,held_block_rows=96*14*192,calibration_bin_rows=96*14*len(WINDOWS)*10,signal_cell_rows=96*14*2*4,
             seed_score_rows=96*14*3*len(WINDOWS),paired_intervals=len(pairs),operating_seed_rows=96*13,nonzero_phase_rows=phase_count,
             printed_score_rows=nt,printed_cost_rows=ncost,scalar_checks=dict(NUM),max_absolute_discrepancy_by_check=dict(ERROR),primary=signs,
             original_fleet_costs_by_stratum={f'{l}_d{d}':dict(v) for (l,d),v in fleets.items()},
             audit_cost=dict(wall_seconds=perf_counter()-tic,user_cpu_seconds=now.ru_utime-cpu.ru_utime,system_cpu_seconds=now.ru_stime-cpu.ru_stime,
                             stratum_wall_seconds=measure,scope='Serial read-only audit including I/O and original file hashing, before receipt serialization.'))
    (HERE/'summary_verification.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out['status'],out['paired_intervals'],out['nonzero_phase_rows'])

if __name__=='__main__':main()
