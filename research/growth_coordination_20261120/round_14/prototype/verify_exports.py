"""Audit all fields in the five seed CSVs and check the phase summaries and report."""
from collections import Counter,defaultdict
import csv
import hashlib
import json
import math
from pathlib import Path
import statistics

import numpy as np

HERE=Path(__file__).resolve().parent;OUT=HERE/'results'
LAWS={'add_retire_old':'Retire original','add_retire_new':'Retire newer','persistent_add':'Both persist','replace':'Replace immediately','stationary':'Keep original'}
MODES=('base','warm_anchor','warm_two','immediate','mixture','mutable_one','protected_two','mutable_two')
WINDOWS={'full':('all',24,216),'stable':('stable',24,56),'middle':('middle',56,120),'final':('final',120,216)}
SEEDS=tuple(range(91400,91424));DELAYS=(2,1);PARTS=('protected_two','mutable_one')
KEYS={'seed_scores':('law','seed','delay','arm','window'),'seed_contrasts':('law','seed','delay','window','comparator'),
      'seed_actions':('law','seed','delay','arm','threshold'),'seed_recovery':('law','delay','seed','arm','phase'),'seed_transitions':('law','delay','seed','arm')}


def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


class Audit:
    def __init__(self):
        self.rows={};self.errors=Counter();self.fields=Counter();self.counts={}
        for name,key in KEYS.items():
            with (OUT/(name+'.csv')).open(newline='') as f: src=list(csv.DictReader(f))
            self.rows[name]={tuple(r[k] for k in key):r for r in src};self.counts[name]=len(src);assert len(src)==len(self.rows[name])
    def close(self,a,b,field):
        d=abs(float(a)-float(b));assert math.isfinite(d) and d<=2e-9,(field,a,b,d)
        self.errors[field]=max(self.errors[field],d);self.fields[field]+=1
    def row(self,name,expected):
        key=tuple(str(expected[k]) for k in KEYS[name]);r=self.rows[name].pop(key);assert set(r)==set(expected),(name,key,set(r)^set(expected))
        for k,v in expected.items():
            if isinstance(v,(float,np.floating)):self.close(r[k],v,name)
            else:assert r[k]==('' if v is None else str(v)),(name,key,k,r[k],v)
        self.fields[name+'_rows']+=1


def formatted(s):return ','.join(map(str,s))

def state(s):return tuple(sorted(int(v) for v in s if v>0))


def check_markdown(folded,recovery):
    delay=typ=kind=None;law_name={v:k for k,v in LAWS.items()};counts=Counter();seen=set()
    for line in (OUT/'tables.md').read_text().splitlines():
        if line.startswith('## '):delay={'## Two-block delay':'2','## One-block delay':'1'}[line];continue
        if line.startswith('### '):typ={'### Observed loss':'observed','### Conditional expected loss':'expected'}[line];continue
        if not line.startswith('|'):continue
        cols=[s.strip() for s in line.strip('|').split('|')]
        if cols[0]=='---':continue
        if cols[0] in ('Policy','Mutable two minus'):
            kind=cols[0];assert cols[1:]==list(LAWS.values());continue
        if cols[0]=='Law':
            kind='service';assert cols==['Law','Arm','Exact middle / 24','Median lag if reached','Exact final / 24','Median lag if reached','Exact in sequence / 24','Direct middle-to-final edit / 24'];continue
        if kind=='service':
            law=law_name[cols[0]];m=cols[1];r=recovery[law,delay,m]
            values=[r['middle']['hit'],r['middle']['median_lag'],r['final']['hit'],r['final']['median_lag'],r['successive'],r['direct']]
            for text,v in zip(cols[2:],values,strict=True):
                assert (text=='—') if v is None else float(text)==float(v),(text,v)
            key=(delay,kind,law,m);assert key not in seen;seen.add(key);counts[kind]+=1
        else:
            m=cols[0]
            for law,cell in zip(LAWS,cols[1:],strict=True):
                ref=folded[law,delay,'full',typ,m]
                fmt=f"{ref['absolute']:.2f}" if kind=='Policy' else f"{ref['mean']:+.2f} [{ref['lower']:+.2f}, {ref['upper']:+.2f}]"
                assert cell==fmt,(law,delay,typ,m,cell,fmt);key=(delay,kind,law,typ,m);assert key not in seen;seen.add(key);counts[kind]+=1
    assert counts=={'Policy':160,'Mutable two minus':140,'service':80};return dict(counts)


def main():
    audit=Audit();reported=json.loads((OUT/'controlled.json').read_text());source=json.loads((OUT/'summary.json').read_text())
    assert reported['freeze_sha256']==sha(HERE/'freeze.json') and list(MODES)==reported['policies']
    vectors=defaultdict(list);occ=defaultdict(list);ledger_sha={}
    for law in LAWS:
        archive=OUT/(law+'.npz');ledger_sha[law]=sha(archive);assert ledger_sha[law]==reported['ledgers'][archive.name]
        with np.load(archive,allow_pickle=False) as data:
            for seed,ref in zip(SEEDS,reported['conditions'][law]['seeds'],strict=True):
                assert ref['seed']==seed and ref['law']==law
                def arr(k):return data[f'seed_{seed}_{k}']
                yy=arr('labels').astype(bool);v=arr('valid');p=arr('probabilities');theta=arr('true_probabilities');ss=arr('active_ids')
                truth=list(map(state,arr('true_entry_ids')));exact=arr('function_match');mix=arr('mixture_components');stored_risk=arr('expected_losses');mix_states=arr('mixture_component_states')
                assert np.all(v) and (216,64)==v.shape
                for ci,d in enumerate(DELAYS):
                    dr=str(d);clock=ref['clocks'][dr];totals={}
                    for j,part in enumerate(PARTS):
                        assert np.array_equal(p[ci,MODES.index(part)],mix[ci,j]) and np.array_equal(ss[ci,MODES.index(part)],mix_states[ci,j])
                    assert np.array_equal(p[ci,MODES.index('mixture')],.5*(mix[ci,0]+mix[ci,1]))
                    for mi,m in enumerate(MODES):
                        rec=clock['policies'][m];base=dict(law=law,seed=seed,delay=d,arm=m);probs=p[ci,mi];states=list(map(state,ss[ci,mi]))
                        obs=-np.log(np.where(yy,probs,1-probs));risk=-theta*np.log(probs)-(1-theta)*np.log1p(-probs)
                        assert np.max(abs(risk-stored_risk[ci,mi]))<2e-14
                        eq=np.array([s==t for s,t in zip(states,truth,strict=True)]) if m!='mixture' else np.logical_and.reduce([
                            np.array([s==t for s,t in zip(map(state,mix_states[ci,j]),truth,strict=True)]) for j in (0,1)])
                        assert np.array_equal(exact[ci,mi],eq)
                        for window,(phase,lo,hi) in WINDOWS.items():
                            mark=v[lo:hi];loss=float(obs[lo:hi][mark].sum());er=float(risk[lo:hi][mark].sum());n=int(mark.sum());b=hi-lo
                            audit.close(loss,rec['loss'][phase],'official_seed_loss');audit.close(er,rec['risk'][phase],'official_seed_risk')
                            audit.row('seed_scores',dict(**base,window=window,blocks=b,valid_cases=n,observed=loss,expected=er))
                            vectors[law,dr,window,m].append((loss,er));totals[m,window]=(loss,er)
                            if window=='full':continue
                            h=rec['discovery']['phases'][phase];hits=np.flatnonzero(eq[lo:hi]);exact_count=len(hits)
                            assert h['full_function']['serving_blocks']==exact_count and h['full_function']['denominator_valid']==n
                            orig=[set(s) for s in states[lo:hi]];wanted=set(truth[lo]);panel_eq=int(np.sum(np.max(abs(probs[lo:hi]-theta[lo:hi]),axis=1)<=1e-12))
                            audit.row('seed_recovery',dict(**base,phase=phase,required=formatted(truth[lo]),blocks=b,exact_blocks=exact_count,
                                lag=int(hits[0]) if len(hits) else None,censored=not len(hits),exact_at_start=bool(eq[lo]),exact_at_end=bool(eq[hi-1]),
                                exact_fraction=exact_count/b,observed_panel_equal=panel_eq,valid_cases=n,cases_issued_exactly=int(mark[eq[lo:hi]].sum()),
                                canonical_id_equal_blocks=sum(s==wanted for s in orig) if m!='mixture' else None,
                                any_required_term_blocks=sum(bool(s&wanted) for s in orig) if m!='mixture' else None,
                                active_term_blocks=sum(len(s) for s in orig) if m!='mixture' else None))
                        for th in (.2,.5,.8):
                            y=yy[24:][v[24:]];alarms=probs[24:][v[24:]]>=th
                            tn,fp,fn,tp=map(int,np.bincount(2*y.astype(int)+alarms,minlength=4));a=rec['alarms']['all'][f'{th:.2f}']
                            assert (a['visits'],a['hits'],a['misses'],a['false_alarms'],a['correct_rejections'])==(len(y),tp,fn,fp,tn)
                            audit.row('seed_actions',dict(**base,threshold=th,valid=len(y),event=fn+tp,nonevent=tn+fp,hit=tp,missed=fn,false_alarm=fp,correct_rejection=tn))
                        mid=np.flatnonzero(eq[56:120]);final=np.flatnonzero(eq[120:]);mid_ok=bool(len(mid));final_ok=bool(len(final));
                        direct=[] if m=='mixture' or truth[56]==truth[120] else [t for t in range(120,216) if states[t-1]==truth[56] and states[t]==truth[120]]
                        tr=dict(**base,U=ref['U'],middle_truth=formatted(truth[56]),final_truth=formatted(truth[120]),middle_hit=mid_ok,middle_lag=int(mid[0]) if mid_ok else None,
                            final_hit=final_ok,final_lag=int(final[0]) if final_ok else None,exact_in_both_phases=mid_ok and final_ok,
                            final_state_directly_from_middle=bool(direct) if m!='mixture' else None,first_direct_edit=direct[0] if direct else None)
                        assert tr['exact_in_both_phases']==rec['discovery']['sequential']['both_phases'];audit.row('seed_transitions',tr);occ[law,dr,m].append(tr)
                    for target in MODES[:-1]:
                        for window,(phase,lo,hi) in WINDOWS.items():
                            v1,v2=np.subtract(totals['mutable_two',window],totals[target,window]);rr=clock['contrasts']['mutable_two_minus_'+target]
                            audit.close(v1,rr['loss'][phase],'official_delta_loss');audit.close(v2,rr['risk'][phase],'official_delta_risk')
                            audit.row('seed_contrasts',dict(law=law,seed=seed,delay=d,window=window,comparator=target,mutable_two_minus_observed=v1,mutable_two_minus_expected=v2))
    assert all(not v for v in audit.rows.values())
    folded={};recovery={}
    for law in LAWS:
        for d in DELAYS:
            dr=str(d);s=source[law][dr];official=reported['conditions'][law]['summary']['clocks'][dr]
            for m in MODES:
                for w,(phase,lo,hi) in WINDOWS.items():
                    for j,typ in enumerate(('observed','expected')):
                        vals=[a[j] for a in vectors[law,dr,w,m]];assert len(vals)==24
                        est=statistics.mean(vals);audit.close(est,s[w][typ]['absolute'][m],'summary_absolute');r={'absolute':est};folded[law,dr,w,typ,m]=r
                        if m=='mutable_two':continue
                        deltas=[a[j]-b for a,b in zip(vectors[law,dr,w,'mutable_two'],vals,strict=True)];mean=statistics.mean(deltas);margin=1.96*statistics.stdev(deltas)/math.sqrt(24)
                        r.update(mean=mean,lower=mean-margin,upper=mean+margin);ref=s[w][typ]['contrasts'][m];native=official['contrasts']['mutable_two_minus_'+m][phase]['loss' if j==0 else 'risk']
                        for k,nv in zip(('mean','lower','upper'),(native['mean'],*native['approx_95']),strict=True):audit.close(r[k],ref[k],'summary_interval');audit.close(r[k],nv,'official_interval')
                        wtl=[sum(a< -1e-8 for a in deltas),sum(abs(a)<=1e-8 for a in deltas),sum(a>1e-8 for a in deltas)]
                        assert wtl==[ref[k] for k in ('better','tied','worse')]==native['wins_ties_losses']
                rec=occ[law,dr,m];g={}
                for phase in ('middle','final'):
                    ls=[a[phase+'_lag'] for a in rec if a[phase+'_hit']];g[phase]=dict(hit=len(ls),median_lag=statistics.median(ls) if ls else None)
                g.update(successive=sum(a['exact_in_both_phases'] for a in rec),direct=None if m=='mixture' else sum(a['final_state_directly_from_middle'] for a in rec));recovery[law,dr,m]=g
                assert g==s['attainment'][m]
    md=check_markdown(folded,recovery)
    doc=dict(status='PASS',source_sha256=sha(Path(__file__)),freeze_sha256=reported['freeze_sha256'],controlled_sha256=sha(OUT/'controlled.json'),
        ledger_sha256=ledger_sha,export_sha256={f:sha(OUT/f) for f in [*(n+'.csv' for n in KEYS),'summary.json','tables.md']},
        csv_rows=audit.counts,paired_intervals_all_four_windows=560,common_seed_denominator=24,middle_and_final_blocks_per_seed=[64,96],
        scored_valid_cases_per_seed=12288,markdown_numeric_cells_or_rows=md,checks=dict(audit.fields),maximum_absolute_errors=dict(audit.errors),float_tolerance_nats=2e-9)
    (OUT/'exports_verification.json').write_text(json.dumps(doc,indent=2,allow_nan=False)+'\n');print('PASS',audit.counts)


if __name__=='__main__':main()
