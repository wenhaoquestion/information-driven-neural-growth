"""Cross-check released scientific exports against original panel forecasts and native events."""
from collections import Counter,defaultdict
from itertools import combinations,groupby
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import statistics

import numpy as np

HERE=Path(__file__).resolve().parent;OUT=HERE/'results'
ARMS=('base','warm_anchor','warm_fitted','immediate_fitted','bank','coarse_h1','coarse_h8','fitted_h1','fitted_h8','fine_h8','pair_fitted_h8','named_h1','named_h8','bayes')
PRIORITY=('fitted_h8','coarse_h8','fitted_h1','coarse_h1','fine_h8','immediate_fitted','bank','warm_fitted','warm_anchor','base','pair_fitted_h8','named_h8','named_h1','bayes')
GATED=ARMS[5:-1];LAWS=('weak','medium','strong','pulse','stationary')
RANGES={'full':(24,216),'stable':(24,56),'changed':(56,216),'early':(56,72),'late':(72,216)}
OFF=np.array([-1.,-.5,-.25,-.125,.125,.25,.5,1.]);COARSE=(-1.,-.5,.5,1.)
KEYS={'seed_scores':('law','seed','delay','window','policy'),'seed_service':('law','seed','delay','window','policy'),
      'paired_service_intervals':('law','delay','window','left','right','metric'),'seed_reviews':('law','seed','delay','window','policy'),'seed_contrasts':('law','seed','delay','window','left','right'),'paired_intervals':('law','delay','window','left','right','metric')}


def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


class Audit:
    def __init__(self):
        self.tables={};self.counts=Counter();self.errors=Counter();self.streams={};self.present=defaultdict(list);self.pairs={};self.service_vectors=defaultdict(list)
        for name,key in KEYS.items():
            with (OUT/(name+'.csv')).open(newline='') as f:r=list(csv.DictReader(f))
            self.tables[name]={tuple(e[k] for k in key):e for e in r};assert len(self.tables[name])==len(r)
    def row(self,name,x):
        r=next(self.streams[name][1]) if name in self.streams else self.tables[name].pop(tuple(str(x[k]) for k in KEYS[name]))
        assert set(x)==set(r),(name,set(r)^set(x))
        for k,v in x.items():
            if isinstance(v,(float,np.floating)):
                err=abs(float(v)-float(r[k]));assert err<3e-9,(name,k,r[k],v,x);self.errors[name]=max(self.errors[name],err)
            else:assert r[k]==('' if v is None else str(v)),(name,k,r[k],v,x)
        self.counts[name]+=1
        if name in ('seed_scores','seed_service','seed_reviews') and (x['window']=='full' or (x['law']=='weak' and x['window']=='changed')):
            self.present[name,x['law'],str(x['delay']),x['window'],x['policy']].append(x)
        if name=='seed_service' and x['policy']!='bank':
            n=x['denominator']
            self.service_vectors[x['law'],x['delay'],x['window'],x['policy']].append((x['seed'],(x['named_cases']/n,x['false_physical_cases']/n,
                x['missed_active_cases']/n,x['mean_abs_ABC_error'],x['mean_squared_ABC_error'],x['mean_squared_full_cube_logit_error'],1-x['censored'])))
        if name=='paired_intervals' and x['window']=='full' and x['delay'] in (1,2):
            self.pairs[x['law'],str(x['delay']),x['left'],x['right'],x['metric']]=x
    def stream(self,name):
        f=(OUT/(name+'.csv')).open(newline='');self.streams[name]=(f,csv.DictReader(f))
    def finish(self):
        assert all(not r for r in self.tables.values())
        for f,r in self.streams.values():assert next(r,None) is None;f.close()


def risk(p,y):return -y*np.log(p)-(1-y)*np.log1p(-p)


def service(mode,a,t,b,u,b0,x,n,lo,hi,w):
    weight=n[lo:hi];den=int(weight.sum());truth=b0[lo:hi]
    r=dict(denominator=den,active_signal_cases=int(weight[truth!=0].sum()))
    keys=('named_cases','true_active_tuple_served_cases','missed_active_cases','false_physical_cases','obsolete_named_cases','active_right_sign_cases',
          'exact_amplitude_and_tuple_cases','mean_abs_ABC_error','mean_squared_ABC_error','conditional_mean_abs_ABC_error_on_active_hits','mean_squared_full_cube_logit_error',
          'false_entries_introduced','first_named_lag','censored','end_named','named_service_episodes','first_named_duration','longest_named_duration',
          'mean_bank_weight_ABC','mean_bank_weight_empty','bank_mass_weighted_ABC_coefficient')
    r.update(dict.fromkeys(keys))
    if mode=='bank':
        cols=1+8*(x-67)+np.arange(8);bw=w[lo-24:hi-24]
        r.update(mean_bank_weight_ABC=float(np.average(bw[:,cols].sum(axis=1),weights=weight)),
              mean_bank_weight_empty=float(np.average(bw[:,0],weights=weight)),
              bank_mass_weighted_ABC_coefficient=float(sum(np.average(bw[:,j],weights=weight)*v for j,v in zip(cols,OFF,strict=True))))
        return r
    vals=[];named=[];errors=[];hit_abs=[];hit_weights=[]
    hits=misses=false=obsolete=correct_sign=correct_value=edits=0;up=1+(u-1)//4
    for j in range(lo,hi):
        true=float(b0[j]);ncase=int(n[j]);idx=int(t[j]);c=float(b[j]);ai=int(a[j])
        is_named=idx==x and c!=0;named.append(is_named);occupied=idx>0 and c!=0;active=true!=0;hit=active and is_named
        hits+=ncase*hit;misses+=ncase*(active and not is_named);bad=occupied and (not active or not is_named);false+=ncase*bad
        edits+=int(bad and (idx!=t[j-1] or c!=b[j-1]));obsolete+=ncase*(is_named and not active)
        correct_sign+=ncase*(hit and np.sign(c)==np.sign(true));correct_value+=ncase*(hit and c==true)
        err=(c if is_named else 0.)-true;errors.append(err)
        if hit:hit_abs.append(abs(err));hit_weights.append(ncase)
        deltas=defaultdict(float);deltas[up]-=1;deltas[x]-=true
        if ai>0:deltas[1+(ai-1)//4]+=COARSE[(ai-1)%4]
        if idx>0:deltas[idx]+=c
        vals.append(sum(v*v for v in deltas.values()))
    lengths=[len(list(part)) for val,part in groupby(named) if val];first=next((i for i,v in enumerate(named) if v),None)
    r.update(named_cases=int(weight[named].sum()),true_active_tuple_served_cases=hits,missed_active_cases=misses,false_physical_cases=false,
        obsolete_named_cases=obsolete,active_right_sign_cases=correct_sign,exact_amplitude_and_tuple_cases=correct_value,
        mean_abs_ABC_error=float(np.average(np.abs(errors),weights=weight)),mean_squared_ABC_error=float(np.average(np.square(errors),weights=weight)),
        conditional_mean_abs_ABC_error_on_active_hits=float(np.average(hit_abs,weights=hit_weights)) if hit_abs else None,
        mean_squared_full_cube_logit_error=float(np.average(vals,weights=weight)),false_entries_introduced=edits,first_named_lag=first,censored=int(first is None),
        end_named=int(named[-1]),named_service_episodes=len(lengths),first_named_duration=lengths[0] if lengths else 0,longest_named_duration=max(lengths,default=0))
    return r


PHYSICAL=(None,*combinations(range(12),2),*combinations(range(12),3))
COUNTERS=('reviews','rankings','history_valid_rows','historical_gain','issued_shadows','used_shadows','discarded_shadows','valid_used','valid_discarded',
    'fresh_gain','fresh_expected_gain','discarded_diagnostic_gain','discarded_diagnostic_expected_gain','upper','lower','horizon','terminal_censored',
    'terminal_decisions','terminal_qualified','installed','fill','refit','swap','delete','nominee_named','installed_named','installed_false','service_cases',
    'true_tuple_service_cases','completed_wait_blocks')
FLOATS={'historical_gain','fresh_gain','fresh_expected_gain','discarded_diagnostic_gain','discarded_diagnostic_expected_gain'}


def dot_term(z,i,b):
    if not i or not b:return 0.
    js=PHYSICAL[i];h=z[...,js[0]]*z[...,js[1]]
    if len(js)==3:h=h*z[...,js[2]]
    return b*h


def review_check(audit,meta,law,seed,d,j,mode,path,base,z,q,y,v,theta,target,truth,tu,co,orig,ind,shadow_id,shadow_b,inc,nom):
    key=dict(law=law,seed=seed,delay=d,policy=mode);counts=v.sum(axis=1);horizon=1 if mode.endswith('_h1') else 8
    group={w:Counter({k:(0. if k in FLOATS else 0) for k in COUNTERS}) for w in RANGES}
    events={e['origin']:e for e in path['reviews']};rank={r['block_id']:r for r in path['rankings']}
    for w,(lo,hi) in RANGES.items():group[w]['rankings']=sum(lo<=t<hi for t in rank)
    changes=list((np.flatnonzero((tu[25:]!=tu[24:-1])|(co[25:]!=co[24:-1]))+25))
    is_open=np.flatnonzero(ind==1)
    assert list(events)==is_open.tolist()
    for t in is_open:
        t=int(t);blocks=np.flatnonzero(orig==t)
        sid,sc,nid,nc=int(tu[t]),float(co[t]),int(shadow_id[t]),float(shadow_b[t])
        hist=np.arange(max(0,t-d-3),t-d+1);hmask=v[hist]
        ls=base[hist]+dot_term(z[hist],sid,sc);lt=base[hist]+dot_term(z[hist],nid,nc)
        hg=float((np.logaddexp(0.,ls)-np.logaddexp(0.,lt)-y[hist]*(ls-lt))[hmask].sum());hn=int(hmask.sum())
        used=discarded=nu=nd=0;gain=expected=dg=de=0.;reason=None;decisive=None
        for stage,k in enumerate(blocks,1):
            k=int(k);mask=v[k];n=int(mask.sum());pp=inc[k][mask];pt=nom[k][mask];yy=y[k][mask]
            rg=float(np.log(np.where(yy,pt/pp,(1-pt)/(1-pp))).sum())
            eg=float((risk(pp,theta[k][mask])-risk(pt,theta[k][mask])).sum())
            assert (shadow_id[k],shadow_b[k])==(nid,nc) and (tu[k],co[k])==(sid,sc)
            authority=reason is None
            if authority:
                used+=1;nu+=n;gain+=rg;expected+=eg
                if nu and gain>=math.log(10):reason='upper'
                elif nu and gain<=-math.log(10):reason='lower'
                elif used==horizon:reason='horizon'
                elif k+d>=216 and k==blocks[-1]:reason='terminal_censored'
                if reason:decisive=k
            else:discarded+=1;nd+=n;dg+=rg;de+=eg
            audit.row('stages',dict(**key,origin=t,issue=k,stage=stage,used=int(authority),discarded=int(not authority),valid=n,terminal=int(k+d>=216),
                stage_gain_used=rg if authority else None,cumulative_gain_used=gain if authority else None,original_panel_observed_gain=rg,
                original_panel_expected_gain=eg,incumbent_tuple=sid,incumbent_coef=sc,nominee_tuple=nid,nominee_coef=nc))
        assert reason is not None and decisive is not None
        terminal=decisive+d>=216;ok=reason=='upper';installed=ok and not terminal;effective=decisive+d if installed else None
        assert (decisive+d in changes)==installed and events[t]['reason']==reason
        end=next((int(x) for x in changes if x>effective),216) if installed else None
        ns=int(counts[effective:end].sum()) if installed else 0
        active=int(counts[effective:end][(truth[effective:end]!=0)&(nid==target)].sum()) if installed else 0
        wrong=int(nid!=0 and (nid!=target or truth[effective]==0)) if installed else None
        action=('fill' if sid==0 else 'delete' if nid==0 else 'refit' if sid==nid else 'swap') if installed else None
        delay=decisive+d-t;ph='stable' if t<56 else 'early' if t<72 else 'late'
        audit.row('reviews',dict(**key,origin=t,origin_phase=ph,incumbent_tuple=sid,incumbent_coef=sc,nominee_tuple=nid,nominee_coef=nc,
            nominee_is_ABC=int(nid==target),producing_coef_on_origin=truth[t],historical_rows=hn,historical_gain=hg,used_stages=used,
            discarded_stages=discarded,used_valid=nu,discarded_valid=nd,cumulative_gain=gain,fresh_expected_gain=expected,
            discarded_diagnostic_gain=dg,discarded_diagnostic_expected_gain=de,last_evidence_issue=decisive,decision_wait_blocks=delay,
            reason=reason,qualified=int(ok),installed=int(installed),terminal=int(terminal),action=action,effective_issue=effective,
            producing_coef_on_install=truth[effective] if installed else None,false_on_install=wrong,service_end_exclusive=end,
            subsequent_installed_cases=ns,subsequent_true_tuple_service_cases=active))
        vals=dict(reviews=1,history_valid_rows=hn,historical_gain=hg,issued_shadows=len(blocks),used_shadows=used,discarded_shadows=discarded,
            valid_used=nu,valid_discarded=nd,fresh_gain=gain,fresh_expected_gain=expected,discarded_diagnostic_gain=dg,discarded_diagnostic_expected_gain=de,
            terminal_decisions=int(terminal),terminal_qualified=int(terminal and ok),installed=int(installed),nominee_named=int(nid==target),
            installed_named=int(installed and nid==target),installed_false=wrong or 0,service_cases=ns,true_tuple_service_cases=active,completed_wait_blocks=delay)
        vals[reason]=1
        if action:vals[action]=1
        for w,(lo,hi) in RANGES.items():
            if lo<=t<hi:group[w].update(vals)
    for w,g in group.items():audit.row('seed_reviews',dict(**key,window=w,**g))


LABELS=('Base q','Fixed warm pair','Fixed warm fitted triple','Immediate fitted','Fixed structural bank','Coarse H=1','Coarse H=8',
        'Fitted H=1','Fitted H=8','Fine grid H=8','Fitted pair H=8','Named H=1','Named H=8','Bayes')
TITLES=('Weak −0.25','Medium −0.625','Strong −1','16-block pulse','Stationary')


def crosscheck_tables(audit):
    section=delay=None;cells=0
    def ci(r):return f"{r['mean']:+.2f} [{r['lo']:+.2f}, {r['hi']:+.2f}]"
    def kin(l,a,b,k):return audit.pairs[l,str(delay),a,b,k]
    for line in (OUT/'tables.md').read_text().splitlines():
        if line.startswith('## '):delay=line.split()[1].replace('-block','');assert delay in ('1','2')
        if not line.startswith('|'):continue
        values=[c.strip() for c in line.strip('|').split('|')];title=values.pop(0)
        if title=='---':continue
        if title in ('Policy','Fitted H=8 minus coarse H=8','Horizon H=8 minus H=1, realized nats','Weak law, 160 changed blocks','Weak law, full window, all 24 seeds'):
            section=title;continue
        if section=='Policy':
            m=ARMS[LABELS.index(title)]
            calc=[f"{statistics.mean(v['observed_nats'] for v in audit.present['seed_scores',l,delay,'full',m]):,.2f}" for l in LAWS]
        elif section=='Fitted H=8 minus coarse H=8':
            l=LAWS[TITLES.index(title)];r=[kin(l,'fitted_h8','coarse_h8',k) for k in ('observed','expected')]
            calc=[ci(r[0]),ci(r[1]),' / '.join(str(r[0][k]) for k in ('lower','tied','higher'))]
        elif section=='Horizon H=8 minus H=1, realized nats':
            l=LAWS[TITLES.index(title)];calc=[ci(kin(l,m+'_h8',m+'_h1','observed')) for m in ('fitted','coarse')]
        elif section=='Weak law, 160 changed blocks':
            m=ARMS[LABELS.index(title)];rows=audit.present['seed_service','weak',delay,'changed',m]
            regrets=statistics.mean(v['expected_regret'] for v in audit.present['seed_scores','weak',delay,'changed',m])
            if m=='bank':calc=[f"{statistics.mean(r['mean_bank_weight_ABC'] for r in rows):.2%} weight",'—','—','—',f'{regrets:,.2f}']
            else:
                lags=[v['first_named_lag'] for v in rows if v['first_named_lag'] is not None]
                share=sum(v['named_cases'] for v in rows)/sum(v['denominator'] for v in rows)
                calc=[f'{share:.2%}',str(len(lags)),f'{statistics.median(lags):g}' if lags else '—',
                    f"{statistics.mean(v['mean_abs_ABC_error'] for v in rows):.4f}",f'{regrets:,.2f}']
        elif section=='Weak law, full window, all 24 seeds':
            m=ARMS[LABELS.index(title)];rows=audit.present['seed_reviews','weak',delay,'full',m]
            get=lambda k:sum(r[k] for r in rows)
            ratio=lambda k,v:get(k)/get(v) if get(v) else 0.
            calc=[str(get('reviews')),f"{get('used_shadows')} / {get('discarded_shadows')}",' / '.join(str(get(k)) for k in ('upper','lower','horizon','terminal_censored')),
                str(get('installed')),f"{ratio('historical_gain','history_valid_rows'):+.5f}",f"{ratio('fresh_gain','valid_used'):+.5f}"]
        else:raise RuntimeError(section)
        assert calc==values,(title,section,calc,values)
        cells+=len(calc)
    assert cells==426,cells
    return cells


def main():
    audit=Audit();audit.stream('reviews');audit.stream('stages');groups=defaultdict(list)
    manifest=json.loads((OUT/'controlled.json').read_text());assert manifest['freeze_sha256']==sha(HERE/'freeze.json')
    refs={}
    for law in LAWS:
        ap=OUT/(law+'.npz');ep=OUT/(law+'.jsonl.gz');refs[law]=[sha(ap),sha(ep)]
        assert refs[law]==[manifest['ledgers'][ap.name],manifest['event_ledgers'][ep.name]]
        with np.load(ap,allow_pickle=False) as pack,gzip.open(ep,'rt') as f:
            for seed,line in zip(range(91700,91724),f,strict=True):
                rec=json.loads(line);assert rec['seed']==seed
                get=lambda k:pack[f'seed_{seed}_{k}']
                q,y,v,theta=(get(k) for k in ('bases','labels','valid','true_probabilities'))
                p,actual_risk=get('probabilities'),get('expected_losses')
                aid,tu,coef=(get(k) for k in ('anchor_ids','residual_tuple_ids','residual_coefficients'))
                x,u=rec['named_tuple_id'],rec['U'];tr=get('true_residual_tuple_ids');beta=get('true_residual_coefficients')
                assert np.array_equal(tr,np.where(beta==0,0,x))
                n=v.sum(axis=1);bw=get('bank_weights');assert np.max(abs(bw.sum(axis=2)-1))<1e-12
                z=np.where(get('feature_masks')[:,:,None]&(1<<np.arange(12)),1,-1).astype(np.int8)
                orig,ind,sti,sc,inc,nom=(get(k) for k in ('review_origins','shadow_indices','shadow_tuple_ids','shadow_coefficients','shadow_incumbent_probabilities','shadow_probabilities'))
                oracle_obs=-np.log(np.where(y,theta,1-theta));oracle_er=risk(theta,theta)
                totals={}
                for ci,d in enumerate((2,1)):
                    for i,m in enumerate(ARMS):
                        bayes=m=='bayes';pred=theta if bayes else p[ci,i]
                        A=np.full(216,u) if bayes else aid[ci,i];T=tr if bayes else tu[ci,i];B=beta if bayes else coef[ci,i]
                        observed=-np.log(np.where(y,pred,1-pred));expected=risk(pred,theta)
                        assert bayes or np.max(abs(expected-actual_risk[ci,i]))<2e-14
                        for w,(lo,hi) in RANGES.items():
                            valid=v[lo:hi];den=int(valid.sum());ell=float(observed[lo:hi][valid].sum());er=float(expected[lo:hi][valid].sum())
                            key=dict(law=law,seed=seed,delay=d,window=w,policy=m)
                            audit.row('seed_scores',dict(**key,cases=den,observed_nats=ell,expected_nats=er,observed_per_case=ell/den,expected_per_case=er/den,
                                realized_regret=ell-float(oracle_obs[lo:hi][valid].sum()),expected_regret=er-float(oracle_er[lo:hi][valid].sum())))
                            audit.row('seed_service',dict(**key,**service(m,A,T,B,u,beta,x,n,lo,hi,bw[ci])))
                            totals[d,m,w]=(ell,er)
                    anchor=int(aid[ci,1,24]);base=np.log(q)-np.log1p(-q)
                    if anchor:base+=dot_term(z,1+(anchor-1)//4,COARSE[(anchor-1)%4])
                    for gj,mm in enumerate(GATED):
                        mi=ARMS.index(mm);path=rec['clocks'][str(d)]['policies'][mm]
                        review_check(audit,rec,law,seed,d,gj,mm,path,base,z,q,y,v,theta,x,beta,tu[ci,mi],coef[ci,mi],orig[ci,gj],ind[ci,gj],sti[ci,gj],sc[ci,gj],inc[ci,gj],nom[ci,gj])
                    for w in RANGES:
                        for left,right in combinations(PRIORITY,2):
                            delta=np.subtract(totals[d,left,w],totals[d,right,w])
                            key=dict(law=law,seed=seed,delay=d,window=w,left=left,right=right)
                            audit.row('seed_contrasts',dict(**key,observed=delta[0],expected=delta[1]));groups[law,d,w,left,right].append(delta)
                for w in RANGES:
                    for m in ARMS:
                        delta=np.subtract(totals[2,m,w],totals[1,m,w]);groups[law,'2-minus-1',w,m,m].append(delta)
                        audit.row('seed_contrasts',dict(law=law,seed=seed,delay='2-minus-1',window=w,left=m,right=m,observed=delta[0],expected=delta[1]))
    for (law,d,w,a,b),rows in groups.items():
        assert len(rows)==24
        for j,metric in enumerate(('observed','expected')):
            vals=[float(row[j]) for row in rows];m=statistics.mean(vals);half=1.96*statistics.stdev(vals)/math.sqrt(24)
            audit.row('paired_intervals',dict(law=law,delay=d,window=w,left=a,right=b,metric=metric,n=24,mean=m,lo=m-half,hi=m+half,
                lower=sum(v< -1e-8 for v in vals),tied=sum(abs(v)<=1e-8 for v in vals),higher=sum(v>1e-8 for v in vals)))
    metrics=('named_case_fraction','false_physical_fraction','missed_active_fraction_of_window','mean_abs_ABC_error','mean_squared_ABC_error','mean_squared_full_cube_logit_error','ever_served_ABC')
    for law in LAWS:
        for d in (2,1):
            for w in RANGES:
                for a,b in combinations([m for m in PRIORITY if m!='bank'],2):
                    lhs=audit.service_vectors[law,d,w,a];rhs=audit.service_vectors[law,d,w,b]
                    assert [r[0] for r in lhs]==[r[0] for r in rhs]==list(range(91700,91724))
                    for j,metric in enumerate(metrics):
                        vals=[x[1][j]-y[1][j] for x,y in zip(lhs,rhs,strict=True)]
                        m=float(statistics.mean(vals));h=1.96*statistics.stdev(vals)/math.sqrt(24)
                        audit.row('paired_service_intervals',dict(law=law,delay=d,window=w,left=a,right=b,metric=metric,n=24,mean=m,lo=m-h,hi=m+h,
                            lower=sum(v< -1e-12 for v in vals),tied=sum(abs(v)<=1e-12 for v in vals),higher=sum(v>1e-12 for v in vals)))
    cells=crosscheck_tables(audit);audit.finish()
    names=sorted([*(k+'.csv' for k in (*KEYS,*audit.streams)),'tables.md'])
    receipt=dict(status='PASS',freeze_sha256=sha(HERE/'freeze.json'),controlled_sha256=sha(OUT/'controlled.json'),script_sha256=sha(Path(__file__)),
        original_sha256=refs,export_sha256={name:sha(OUT/name) for name in names},rows=dict(audit.counts),maximum_absolute_error=dict(audit.errors),
        cases_per_scored_seed=12288,paired_seeds=24,markdown_cells=cells)
    (OUT/'exports_verification.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print('PASS',audit.counts,flush=True)


if __name__=='__main__':main()
