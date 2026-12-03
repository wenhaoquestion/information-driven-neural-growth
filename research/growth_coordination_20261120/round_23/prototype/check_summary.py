"""Read-only audit of switch scores, both time windows, paired intervals and native work."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import groupby, product
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import re
import resource
import struct
from time import perf_counter

import numpy as np

HERE=Path(__file__).resolve().parent;OUT=HERE/'results';R22=HERE.parents[1]/'round_22/prototype/results'
STRATA=(('common_subgroup',2),('common_subgroup',1),('persistent',2),('stationary',2))
SEEDS=tuple(range(92200,92224));ORDERS=('G_prefix','U_prefix');MODE=('guarded','unguarded')
WINS=dict(full=(24,216),stable=(24,56),changed=(56,216),phase_one=(56,120),phase_two=(120,216),
          early_phase_one=(56,72),early_phase_two=(120,136),transient_after=(72,216))
MET=tuple(kind+ext for kind in ('held','expected','all','all_expected') for ext in ('_zero','_one',''))
SEGS=('first3','later','total','later_minus_first3')
COST=('issue_blocks','release_blocks','issued_rows','released_rows','rankings','ranked_candidates','candidate_score_rows',
      'nominations','shadow_panels','used_shadow_panels','discarded_shadow_panels','comparison_loss_rows','original_a_score_rows',
      'confirmations','installs','pending_payload_bytes_written')
COMP=('prefix_issue','prefix_release','alternative_release','suffix_issue','suffix_release')
GRID=np.array([-1.5,-1,-.5,-.25,-.125,0,.125,.25,.5,1,1.5])
NULL=[hashlib.sha256(b'search\0'+struct.pack('<i',t)+b'null').hexdigest() for t in range(24,216)]
N=Counter();ERR=Counter()


def rows(filename):
    f=OUT/filename
    with (gzip.open if f.suffix=='.gz' else open)(f,'rt',newline='') as s:yield from csv.DictReader(s)


def index(name,cols):
    out={}
    for r in rows(name):
        k=tuple(r[c] for c in cols);assert k not in out;out[k]=r
    return out


def casekey(r):
    return r['law'],int(r['delay']),int(r['seed']),r['order']


class Groups:
    def __init__(self,name):
        self.src=groupby(rows(name),key=casekey);self.peek=next(self.src,None)
    def get(self,key):
        if self.peek is None or self.peek[0]!=key:return []
        ans=list(self.peek[1]);self.peek=next(self.src,None);return ans


def check(actual,expected,tag,tol=3e-9):
    if isinstance(actual,(int,bool,np.integer)):
        assert float(expected)==actual,(tag,expected,actual)
    else:
        e=abs(float(expected)-actual);assert e<tol,(tag,expected,actual,e);ERR[tag]=max(ERR[tag],float(e))
    N[tag]+=1


def chkdict(actual,r,tag):
    for k,v in actual.items():check(v,r[k],tag)


def tree(x):
    return tuple(tree(v) for v in x) if isinstance(x,list) else x


def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def stats(v):
    mean=math.fsum(v)/len(v);stderr=math.sqrt(math.fsum((x-mean)**2 for x in v)/(len(v)*(len(v)-1)))
    return dict(n=len(v),mean=mean,lo=mean-1.96*stderr,hi=mean+1.96*stderr,
                positive=sum(x>1e-8 for x in v),negative=sum(x< -1e-8 for x in v),tied=sum(abs(x)<=1e-8 for x in v))


class Data:
    def __init__(self,z,seed,d):
        get=lambda k:z[f'seed_{seed}_{k}']
        self.mask=get('assessment_mask').astype(bool);dig=np.array([[hashlib.sha256(f'R22-A|{seed}|{t}|{i}'.encode()).digest()[0]<64
                            for i in range(64)] for t in range(24,216)]);np.testing.assert_array_equal(dig,self.mask[24:])
        self.y=(get('label_states')%2).astype(bool);self.m=get('base_a');self.q=get('bases');self.theta=get('true_a')
        self.x=get('feature_masks');self.seen=get('released_labels');self.known=self.seen[...,0]>=0;self.d=d
        self.R22=get('forecast_hash')[(2,1).index(d),[7,6],24:]
        self.direct=get('a_probabilities')[(2,1).index(d),[7,6],24:]
        self.issued={};self.fit={}
    def scalar(self,t,st):
        m=self.m[t];xx=self.x[t]
        def walk(node):
            if node[0]==0:return node[1]
            return np.where((xx>>node[1])&1,walk(node[3]),walk(node[2]))
        off=np.broadcast_to(walk(st),m.shape);p=m.copy();nz=off!=5
        numer=m[nz]*np.exp(GRID[off[nz]]);p[nz]=numer/(numer+(1.-m[nz]))
        return p
    def price(self,t,st):
        key=t,st
        if key in self.issued:return self.issued[key]
        p=self.scalar(t,st);y=self.y[t];a=self.theta[t];mask=self.mask[t];l0=-np.log1p(-p);l1=-np.log(p);out=[]
        for region in (mask,np.ones(len(mask),bool)):
            for w in (y,a):
                z,o=math.fsum((l0*(1.-w))[region]),math.fsum((l1*w)[region]);out.extend((z,o,z+o))
        # SHA also verifies that the path was issued on this base, in this feature order.
        q=self.q[t];joint=q.copy();new=q[:,1]+q[:,3]!=p
        for u,v,wt in ((0,2,1-p),(1,3,p)):
            for k in (u,v):joint[new,k]=wt[new]*(q[new,k]/(q[new,u]+q[new,v]))
        h=hashlib.sha256(b'forecast\0'+struct.pack('<i',t)+joint.astype('<f8',copy=False).tobytes()+p.astype('<f8',copy=False).tobytes()).hexdigest()
        self.issued[key]=np.array(out),h
        return self.issued[key]
    def candidates(self,t,st):
        key=t,st
        if key in self.fit:return self.fit[key]
        end=t-self.d+1;lo=max(0,end-4);x=self.x[lo:end][self.known[lo:end]]
        def walk(node,ids,used):
            if node[0]==0:
                ks=[j for j in range(12) if j not in used] if len(used)<2 else []
                sup=sum(0<np.count_nonzero((ids>>j)&1)<len(ids) for j in ks)
                return 10+121*sup
            hi=((ids>>node[1])&1).astype(bool);jj=(*used,node[1])
            return walk(node[2],ids[~hi],jj)+walk(node[3],ids[hi],jj)+11*int(node[2][0]==node[3][0]==0)
        n=1+walk(st,x,());self.fit[key]=(n,n*len(x));return self.fit[key]


def summary_cost(data,trees,search,releases,terminal):
    """Recover the 16 charged counts from trees, available cases and original review events."""
    d=data.d
    timeline=[None]*(24-d)+list(releases)+list(terminal)
    assert len(timeline)==216
    reviews={e['review']['origin']:e['review'] for e in timeline if e and e['review']}
    train=np.zeros((192,len(COST)),np.int64);settle=np.zeros((216,len(COST)),np.int64)
    payload=[];has=[]
    for i in range(216):
        st=tree(trees[i-24]) if i>=24 else (0,5);active=timeline[i];step=active['progress'] if active else None
        orig=reviews.get(step['origin']) if step else None
        forecast={st};priced={st}
        if orig:
            trial={tree(orig['nominee_tree'])}
            if orig['parent_tree'] is not None:trial.add(tree(orig['parent_tree']))
            forecast.update(trial)
            if step['used']:priced.update(trial)
        prior=timeline[i-d] if i>=d else None
        choice=prior['review'] if prior else None
        if choice and choice['edit']=='split' and not choice['terminal']:
            group={tree(choice[z+'_tree']) for z in ('incumbent','nominee','parent')}
            forecast.update(group);priced.update(group)
        payload.append(64*(40+12+40*len(forecast)))
        has.append((st,step,choice))
        if i>=24:
            rank=search[i-24]!=NULL[i-24];c,rows=data.candidates(i,st) if rank else (0,0)
            num=int(rank)
            if i==24:
                c+=11;rows+=11*data.known[:25-d].sum();num+=1
            v=dict(issue_blocks=1,issued_rows=64,rankings=num,ranked_candidates=c,candidate_score_rows=rows,
                   nominations=int(step is not None and step['origin']==i),shadow_panels=int(bool(step)),pending_payload_bytes_written=payload[i])
            train[i-24]=[v.get(k,0) for k in COST]
        n=int(data.known[i].sum());cc=int((data.seen[i]>=0).all(axis=1).sum());review=active['review'] if active else None
        v=dict(release_blocks=1,released_rows=64,used_shadow_panels=int(bool(step and step['used'])),
               discarded_shadow_panels=int(bool(step and step['discarded'])),comparison_loss_rows=2*n*int(bool(step and step['used'])),
               original_a_score_rows=cc+n*len(priced),confirmations=int(bool(review)),installs=int(bool(review and review['installed'])))
        settle[i]=[v.get(k,0) for k in COST]
    return train,settle,np.array(payload)


def vecdiff(kind,seq,other):
    return np.array([a!=b for a,b in zip(seq,other,strict=True)],dtype=int)


def signature(record):
    r=record['review'] if record else None
    return (r['origin'],r['edit'],r['decision_role'],tree(r['post_tree']),r['installed'],r['reason']) if r else None


def witness(data,changed,rec,second,src,rawsw,rawhor,choice_map):
    pref=rec['native'];opp=second['native'];key=casekey(rec);l,d,seed,o=key;sign=1 if o==ORDERS[0] else -1
    native_trees=[tree(t) for t in pref['trees']];previous=[tree(t) for t in opp['trees']]
    native_search=pref['search_hashes'];oldsearch=opp['search_hashes'];oldreleases=opp['releases']
    native_work,native_settle,payload=summary_cost(data,native_trees,native_search,pref['releases'],pref['terminal_releases'])
    work=np.zeros((192,5,len(COST)),np.int64);work[:,0]=native_work;work[:,1]=native_settle[24-d:216-d];work[:,2]=work[:,1]
    op=Counter();horizon=np.zeros((192,len(MET)));window=np.zeros((2,len(WINS),2,len(MET)));moves=np.zeros(192,int)
    released=list(pref['releases']);meter=Counter();engine=[];rel_index=COST.index('installs')
    nativeidx=ORDERS.index(o)
    for j,st in enumerate(native_trees):
        p=data.scalar(j+24,st);np.testing.assert_array_equal(p,data.direct[nativeidx,j])
        assert bytes(data.R22[nativeidx,j]).hex()==data.price(j+24,st)[1]==pref['issue_hashes'][j]
    use_horizons=iter(rawhor);choice_stats={z:Counter() for z in ('P','I','unchanged')}
    byrole={z:np.zeros((2,len(MET))) for z in choice_stats}
    assert len(rawsw)==len(rec['switches'])==192
    for j,(e,s) in enumerate(zip(rec['switches'],rawsw,strict=True)):
        t=j+24;assert e['issue_id']==int(s['switch_issue'])==t;move=e['g_state_sha256']!=e['u_state_sha256']
        assert move==e['changed']==bool(int(s['changed']));moves[j]=move
        a=e['alternative_release']['review'];chosen=e['release']['review']
        work[j,2,rel_index]=int(bool(a and a['installed']))
        planned=216-t;op['literal_suffix_visits']+=planned
        zz=np.zeros((planned,len(MET)));c=choice_stats[e['g_role'] if move else 'unchanged'];c['opportunities']+=1
        if move:
            op['actual_suffix_visits']+=planned;op['changed_switches']+=1
            sub=[tree(v) for v in e['suffix_trees']]
            rel=[*pref['releases'][:j],e['release'],*e['suffix_releases'][1:]]
            srch=[*native_search[:j],*e['suffix_search_hashes']]
            complete=native_trees[:j]+sub
            issu,settle,sizes=summary_cost(data,complete,srch,rel,e['terminal_releases'])
            w_i=issu[j:];w_r=settle[t-d:216-d].copy();w_r[0]=0
            work[j:,3]+=w_i;work[j:,4]+=w_r
            for k,val in zip(COST,(w_i+w_r).sum(axis=0)):check(val,s['suffix_'+k],'branch_work')
            flags=[[],[],[],[]]
            for k,tr in enumerate(sub):
                idx=j+k;abs_t=24+idx;v,f=data.price(abs_t,tr);old,oldhash=data.price(abs_t,previous[idx])
                assert f==e['suffix_issue_hashes'][k]
                zz[k]=(old-v)*sign
                gg=next(use_horizons);assert int(gg['switch_issue'])==t and int(gg['target_issue'])==abs_t and int(gg['horizon'])==k+1
                mask=data.mask[abs_t];y=data.y[abs_t]
                chkdict(dict(held_n=int(mask.sum()),held_zero_n=int((mask&~y).sum()),held_one_n=int((mask&y).sum()),all_n=64),gg,'horizon_denoms')
                bits=(f!=oldhash,srch[idx]!=oldsearch[idx],previous[idx]!=tr,signature(rel[idx])!=signature(oldreleases[idx]))
                for z,b,name in zip(flags,bits,('forecast','search','tree','disposition')):
                    z.append(bool(b));check(int(b),gg['changed_'+name],'branch_flags')
                for nm,value in zip(MET,zz[k]):check(value,gg[nm+'_gain'],'individual_scores',2e-11)
                N['horizon_rows']+=1
            for i,(plural,singular) in enumerate((('forecasts','forecast'),('searches','search'),('trees','tree'),('dispositions','disposition'))):
                check(sum(flags[i]),s['changed_'+plural],'changed_counts')
                active=np.flatnonzero(flags[i]);past=active[active>=3]
                if i in (0,1,3):
                    label='first_later_changed_'+singular
                    assert s[label]==(str(t+past[0]) if len(past) else '')
                    if i in (0,1):
                        c['branches_with_later_changed_'+singular]+=int(len(past)>0)
                        if len(past):c[label+'_horizon_sum']+=int(past[0]+1);c[label+'_n']+=1
                if i==0 and len(active):
                    c['last_changed_forecast_horizon_sum']+=int(active[-1]+1);c['last_changed_forecast_n']+=1
            previous=complete;oldsearch=srch;oldreleases=rel
            engine.append((j,sizes))
        else:
            for nm in COST:check(0,s['suffix_'+nm],'branch_work')
        sums=np.array([zz[:3].sum(axis=0),zz[3:].sum(axis=0)])
        near,full=sums[0,2],sums[:,2].sum()
        signum=lambda x:int(x>1e-8)-int(x< -1e-8)
        check(int(signum(near)*signum(full)<0),s['sign_reversed'],'sign_reversal')
        if move:
            role=e['g_role'];assert e['u_role']=='T' and role in ('P','I')
            byrole[role]+=sums
            c['near_positive_full_negative']+=int(signum(near)==1 and signum(full)==-1)
            c['near_negative_full_positive']+=int(signum(near)==-1 and signum(full)==1)
            c['zero_near_nonzero_full']+=int(signum(near)==0 and signum(full)!=0)
            c[['total_worse','total_tied','total_better'][signum(full)+1]]+=1
        for k,nm in enumerate(MET):
            for ix,seg in enumerate(SEGS[:3]):
                check(sums[ix,k] if ix<2 else sums[:,k].sum(),s[seg+'_'+nm+'_gain'],'switch_segments')
        if move:
            horizon[:planned]+=zz
            for wi,(start,end) in enumerate(WINS.values()):
                if start<=t<end:window[0,wi]+=sums
                a,b=max(t,start)-t,min(216,end)-t
                if a<b:
                    window[1,wi,0]+=zz[a:min(3,b)].sum(axis=0) if a<3 else 0
                    window[1,wi,1]+=zz[max(3,a):b].sum(axis=0)
    assert next(use_horizons,None) is None
    for role,stored in choice_map.items():
        for k in stored:
            if k in ('law','delay','seed','order','guarded_choice'):continue
            if k in {s+'_'+m for s,m in product(('first3','later'),MET)}:
                which,metric=k.split('_',1);val=byrole[role][int(which=='later'),MET.index(metric)]
            else:val=choice_stats[role][k]
            check(val,stored[k],'choice_effects')
    assert previous==native_trees and oldsearch==native_search
    return window,horizon,work,moves,engine,payload,choice_stats


def native_bytes(d,payload,t,after_release):
    # Before commission the archive contains all arrived warm rows. Every subsequent
    # history holds four blocks with five floats, twelve flags, two int8 labels/hour.
    arrived=max(0,t-d)+int(after_release and t>=d)
    history=arrived if t<=24 else min(4,arrived)
    return 54*64*history+int(payload[arrived:t].sum())


def reprice_engine(records,curves,d):
    raw=records[0]['engine_work'];assert raw==records[1]['engine_work']
    pieces=[v[4] for v in curves];payloads=[v[5] for v in curves]
    save=peak=peak_saved=total_copied=0
    for o in (0,1):
        p=payloads[o];moves=set(k for k,_ in pieces[o])
        for t in range(216):
            if t<24:
                # After issue t the t-d release has arrived.
                state=54*64*max(t+1-d,0)+int(p[max(t+1-d,0):t+1].sum())
                peak=max(peak,save+state);continue
            pre=native_bytes(d,p,t,False);post=native_bytes(d,p,t,True)
            # After an ordinary release both copies have the same pending payload and history.
            total_copied+=pre;peak=max(peak,save+2*post)
            if t-24 in moves:
                total_copied+=post;save+=post;peak_saved=max(peak_saved,save);peak=max(peak,save+2*post)
            after=4*54*64+int(p[t-d+1:t+1].sum());peak=max(peak,save+after)
    for o in (0,1):
        for j,p in pieces[o]:
            save-=native_bytes(d,payloads[o],24+j,True)
            for t in range(24+j,216):
                state=4*54*64+int(p[t-d+1:t+1].sum());peak=max(peak,save+state)
    assert save==0
    starts=sum(map(len,pieces));steps=sum(192-j for grp in pieces for j,_ in grp);possible=192*193
    exp=dict(native_warm_issues=48,native_ordinary_releases=2*(216-d),native_scored_issues=384,native_terminal_releases=2*d,
             head_clones=384+starts,cloned_numeric_payload_bytes=total_copied,peak_live_head_numeric_bytes=peak,
             peak_saved_head_numeric_bytes=peak_saved,post_release_state_comparisons=384,learning_digests=1152,
             changed_switches=starts,equal_switches=384-starts,alternative_ordinary_releases=384,
             possible_suffix_issues=possible,suffix_issues=steps,skipped_suffix_issues=possible-steps,
             suffix_ordinary_releases=steps-starts,suffix_terminal_releases=starts*d)
    assert set(raw)==set(exp);chkdict(exp,raw,'engine_costs')


def interp(allwins,hors,choices,seeds):
    names={k:v for k,v in [('Common shift then subgroup','common_subgroup'),('Persistent subgroup','persistent'),('Stationary','stationary')]}
    ordernames=dict(zip(('G prefix, then U','U prefix, then G'),ORDERS))
    section='';nrow=ncell=0;primary=json.loads((OUT/'primary.json').read_text())
    def sample(l,d,o,axis,w,s,m):
        return allwins[l,d,o][:,('switch','target').index(axis),list(WINS).index(w),SEGS.index(s),MET.index(m)]
    def cell(raw,v,dec=2):
        nonlocal ncell
        assert abs(float(raw.replace(',','').replace('%',''))-v)<=0.5*10**(-dec)+1e-10,(section,raw,v)
        ncell+=1
    def iv(raw,vs):
        mm=re.fullmatch(r'([+0-9.-]+) \[([+0-9.-]+), ([+0-9.-]+)\]',raw);assert mm,raw
        st=stats(vs)
        for raw,k in zip(mm.groups(),('mean','lo','hi')):cell(raw,st[k])
        return st
    for o,m,s in product(ORDERS,('held','held_zero','held_one','expected','expected_zero','expected_one'),SEGS):
        chkdict(stats(sample('common_subgroup',2,o,'target','full',s,m)),primary[o][m][s],'primary_figures')
    for ln in (OUT/'tables.md').read_text().splitlines():
        if ln.startswith('## '):section=ln[3:];continue
        if not ln.startswith('|'):continue
        r=[x.strip() for x in ln.strip(' |').split('|')]
        if r[0] in ('---','Law','Class','Assignment by'):continue
        if section in ('Withheld A readings','Expected loss on the same withheld hours'):
            l,d,o=names[r[0]],int(r[1]),ordernames[r[2]];m='held' if section.startswith('Withheld') else 'expected'
            for s,raw in zip(SEGS,r[3:7]):st=iv(raw,sample(l,d,o,'target','full',s,m))
            assert list(map(int,r[7].split('/')))==[st[k] for k in ('positive','tied','negative')]
        elif section=='Busy and quiet targets in the delayed primary law':
            m={'Quiet':'held_zero','Busy':'held_one','Expected quiet':'expected_zero','Expected busy':'expected_one'}[r[0]]
            for s,raw in zip(SEGS,r[2:]):iv(raw,sample('common_subgroup',2,ordernames[r[1]],'target','full',s,m))
        elif section=='Origin and target phases of delayed primary gains':
            for s,raw in zip(SEGS,r[3:]):iv(raw,sample('common_subgroup',2,ordernames[r[2]],r[0],r[1],s,'held'))
        elif section=='Switches from splitting to the fitted parent or incumbent':
            l,d,o,role=names[r[0]],int(r[1]),ordernames[r[2]],r[3];c=choices[l,d,o,role]
            cell(r[4],c['opportunities'],0)
            for raw,ks in [(r[5],('total_better','total_tied','total_worse')),(r[6],('near_positive_full_negative','near_negative_full_positive')),(r[8],('branches_with_later_changed_search','branches_with_later_changed_forecast'))]:
                assert list(map(int,raw.split('/')))==[c[k] for k in ks]
            cell(r[7],c['zero_near_nonzero_full'],0);cell(r[9],c['first3_held']/24);cell(r[10],c['later_held']/24)
        elif section=='Work spent replaying future decisions':
            grp=seeds[names[r[0]],int(r[1]),ordernames[r[2]]]
            for k,raw in zip(('changed_switches','unchanged_switches','terminal_disagreements','actual_suffix_visits','literal_suffix_visits'),r[3:8]):
                cell(raw,grp[k],0)
            cell(r[8],100*(1-grp['actual_suffix_visits']/grp['literal_suffix_visits']))
        else:raise AssertionError(section)
        nrow+=1
    assert nrow==16+8+16+16+8
    return nrow,ncell


def main():
    begin=perf_counter();usage=resource.getrusage(resource.RUSAGE_SELF)
    manifest=json.loads((OUT/'controlled.json').read_text());files={name:sha(OUT/name) for name in manifest['files']}
    for name,h in files.items():assert h==manifest['files'][name]['sha256']
    extra=('seed_windows.csv','attribution_intervals.csv','horizon_intervals.csv','choice_effects.csv','tables.md','primary.json','endpoint_verification.json','runtime.json')
    files.update({name:sha(OUT/name) for name in extra});files['controlled.json']=sha(OUT/'controlled.json')
    ck=('law','delay','seed','order')
    sw=Groups('controlled_switches.csv.gz');hz=Groups('controlled_horizons.csv.gz')
    seedfile=index('controlled_seeds.csv',ck);works=index('controlled_work.csv',(*ck,'window'))
    choices=index('choice_effects.csv',(*ck,'guarded_choice'));swin=index('seed_windows.csv',(*ck,'axis','window'))
    curves=defaultdict(list);hprofiles=defaultdict(list);signs=defaultdict(Counter);seed_totals=defaultdict(Counter)
    t0={}
    terminal=Groups('controlled_terminal.csv.gz')
    with gzip.open(OUT/'controlled_paths.jsonl.gz','rb') as pathlines:
        for law,d in STRATA:
            tm=perf_counter()
            with np.load(R22/(law+'_permanent.npz'),allow_pickle=False) as orig:
                for seed in SEEDS:
                    data=Data(orig,seed,d);records=[json.loads(next(pathlines)),json.loads(next(pathlines))];parts=[]
                    for o,name in enumerate(ORDERS):
                        key=(law,d,seed,name);assert casekey(records[o])==key
                        small=tuple(map(str,key));byrole={r:choices.pop((*small,r)) for r in ('P','I','unchanged')}
                        part=witness(data,None,records[o],records[1-o],None,sw.get(key),hz.get(key),byrole);parts.append(part)
                        win,h,work,moves,eng,pending,kind=part
                        for r in byrole:
                            for k,v in byrole[r].items():
                                if k not in (*ck,'guarded_choice'):signs[law,d,name,r][k]+=float(v)
                        allvals=np.concatenate((win,win.sum(axis=2,keepdims=True),np.diff(win,axis=2)),axis=2)
                        curves[law,d,name].append(allvals);hprofiles[law,d,name].append(h)
                        sr=seedfile.pop(small);review_orig=[r['review'] for r in records[o]['native']['releases']]
                        tails=terminal.get(key);terms=records[o]['native']['terminal_releases'];assert len(tails)==len(terms)==d
                        for raw,e in zip(tails,terms,strict=True):
                            assert not e['review'] or not e['review']['installed'];assert raw['installed']=='0'
                            check(0,raw['future_issues'],'terminal_zero');check(0,raw['expected_gain'],'terminal_zero');check(0,raw['held_gain'],'terminal_zero')
                        slots=np.arange(1,193);visits=np.cumsum(moves)
                        sc=dict(held_n=int(data.mask.sum()),held_zero_n=int((data.mask&~data.y).sum()),held_one_n=int((data.mask&data.y).sum()),all_n=192*64,
                            scored_issues=192,changed_switches=int(moves.sum()),unchanged_switches=int(192-moves.sum()),
                            terminal_disagreements=sum(bool(e['review'] and e['review']['dispositions'] and e['review']['dispositions']['guarded']!=e['review']['dispositions']['unguarded']) for e in terms),
                            split_closures=sum(bool(r and r['edit']=='split') for r in review_orig),terminal_releases=len(tails),terminal_split_closures=sum(bool(e['review'] and e['review']['edit']=='split') for e in terms),
                            literal_suffix_visits=int(sum(slots)),actual_suffix_visits=int(sum(visits)),saved_suffix_visits=int(sum(slots-visits)))
                        seed_totals[law,d,name].update(sc)
                        for mode,r in zip(MODE,records):
                            tr=[tree(t) for t in r['native']['trees']]
                            li=np.stack([data.price(24+j,s)[0] for j,s in enumerate(tr)])
                            for m,k in enumerate(MET):sc[mode+'_'+k+'_loss']=li[:,m].sum()
                        for mi,m in enumerate(MET):
                            sc['endpoint_'+m+'_gain']=sc['unguarded_'+m+'_loss']-sc['guarded_'+m+'_loss']
                            for ii,label in enumerate(SEGS):sc[label+'_'+m+'_gain']=allvals[0,0,ii,mi]
                        chkdict(sc,sr,'seed_cost_and_score')
                        for wi,(wn,(a,b)) in enumerate(WINS.items()):
                            ids=slice(a-24,b-24);val=work[ids].sum(axis=0)
                            w=works.pop((*small,wn));cw=dict(lo=a,hi=b,prefix_issues=b-a,changed_switch_starts=int(moves[ids].sum()),
                                actual_suffix_visits=int(visits[ids].sum()),literal_suffix_visits=int(slots[ids].sum()),saved_suffix_visits=int((slots[ids]-visits[ids]).sum()))
                            cw.update({comp+'_'+mn:val[i,j] for i,comp in enumerate(COMP) for j,mn in enumerate(COST)})
                            assert set(cw)==set(w)-set((*ck,'window'));chkdict(cw,w,'window_work')
                            for ai,axis in enumerate(('switch','target')):
                                target=swin.pop((*small,axis,wn))
                                chkdict({s+'_'+m:allvals[ai,wi,i,j] for i,s in enumerate(SEGS) for j,m in enumerate(MET)},target,'seed_windows')
                    reprice_engine(records,parts,d)
            t0[f'{law}_{d}']=perf_counter()-tm;print(law,d,'both orders verified',flush=True)
        assert next(pathlines,None) is None
    assert all(g.peek is None for g in (sw,hz,terminal)) and not any((choices,works,seedfile,swin))
    for k in curves:curves[k]=np.stack(curves[k]);hprofiles[k]=np.stack(hprofiles[k])
    full=index('attribution_intervals.csv',('law','delay','order','axis','window','segment','metric'))
    hp=index('horizon_intervals.csv',('law','delay','order','horizon','metric'))
    main_scores={}
    for l,d in STRATA:
        for o in ORDERS:
            for ai,axis in enumerate(('switch','target')):
                for wi,w in enumerate(WINS):
                    for i,s in enumerate(SEGS):
                        for j,m in enumerate(MET):
                            got=stats(curves[l,d,o][:,ai,wi,i,j])
                            chkdict(got,full.pop((l,str(d),o,axis,w,s,m)),'summary_intervals')
                            if (l,d,axis,w,s,m)==('common_subgroup',2,'target','full','later_minus_first3','held'):main_scores[o]=got
            for k in range(192):
                for j,m in enumerate(MET):
                    chkdict(stats(hprofiles[l,d,o][:,k,j]),hp.pop((l,str(d),o,str(k+1),m)),'horizon_intervals')
    assert not full and not hp
    nrow,ncell=interp(curves,hprofiles,signs,seed_totals)
    now=resource.getrusage(resource.RUSAGE_SELF)
    desc=dict(status='PASS',checker_sha256=sha(Path(__file__)),file_sha256=files,source_R22=manifest['source_sha256'],
            scope='Every original native endpoint and archived counterfactual tree is priced at its original binary64 A input and SHA-held rows. Every signed branch and horizon, both origin and target windows, class and expected scores, paired seed intervals, choice/sign counts, full/factorized executable work and displayed figures are checked from those per-issue records. No native deployment rerun.',
            cohort_streams=96,native_orders=192,ordinary_switches=36864,changed_switch_target_rows=N['horizon_rows'],seed_windows=192*2*8,
            phase_work_rows=192*8,paired_phase_intervals=8*2*8*4*12,individual_horizon_intervals=8*192*12,display_rows=nrow,display_numeric_cells=ncell,
            checked_cells=dict(N),max_absolute_discrepancy_by_check=dict(ERR),mechanism=main_scores,
            verifier_resources=dict(wall_seconds=perf_counter()-begin,user_cpu_seconds=now.ru_utime-usage.ru_utime,system_cpu_seconds=now.ru_stime-usage.ru_stime,
                                    stratum_wall_seconds=t0,scope='One serial read-only audit including all bound file hashes prior to serialization.'))
    (HERE/'summary_verification.json').write_text(json.dumps(desc,indent=2,default=lambda x:x.item())+'\n')
    print(desc['status'],desc['changed_switch_target_rows'],desc['paired_phase_intervals'],desc['individual_horizon_intervals'])

if __name__=='__main__':main()
