"""Check the exported scores, all gate reviews and later service against the original case arrays and native audit."""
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
MODES=('base','warm_anchor','warm_two','immediate','mixture','mutable_one','protected_two','joint','strict_joint','separate_no_fallback','separate')
WINDOWS={'full':('all',24,216),'stable':('stable',24,56),'middle':('middle',56,120),'final':('final',120,216)}
SEEDS=tuple(range(91500,91524));DELAYS=(2,1);PARTS=('protected_two','mutable_one')
KEYS={'seed_scores':('law','seed','delay','arm','window'),'seed_contrasts':('law','seed','delay','window','comparator'),
      'seed_actions':('law','seed','delay','arm','threshold'),'seed_recovery':('law','delay','seed','arm','phase'),'seed_transitions':('law','delay','seed','arm')}


STREAM_KEYS={'reviews','installed_service','seed_gate_strata','seed_exposure'}
GATED=MODES[5:]
PHASES={'full':(24,216),'stable':(24,56),'middle':(56,120),'final':(120,216)}


def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


class Audit:
    def __init__(self):
        self.rows={};self.errors=Counter();self.fields=Counter();self.counts={}
        self.streams={}
        for name in STREAM_KEYS:
            f=(OUT/(name+'.csv')).open(newline='')
            self.streams[name]=(f,csv.DictReader(f));self.counts[name]=0
        for name,key in KEYS.items():
            with (OUT/(name+'.csv')).open(newline='') as f: src=list(csv.DictReader(f))
            self.rows[name]={tuple(r[k] for k in key):r for r in src};self.counts[name]=len(src);assert len(src)==len(self.rows[name])
    def close(self,a,b,field):
        d=abs(float(a)-float(b));assert math.isfinite(d) and d<=2e-9,(field,a,b,d)
        self.errors[field]=max(self.errors[field],d);self.fields[field]+=1
    def row(self,name,expected):
        if name in self.streams:
            r=next(self.streams[name][1]);key=tuple(r.get(k) for k in ('law','seed','delay','arm','issue'));self.counts[name]+=1
        else:
            key=tuple(str(expected[k]) for k in KEYS[name]);r=self.rows[name].pop(key)
        assert set(r)==set(expected),(name,key,set(r)^set(expected))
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
        if cols[0] in ('Policy','Separate minus'):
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
    assert counts=={'Policy':220,'Separate minus':200,'service':110};return dict(counts)


def exposure(states,truth,lo,hi,valid):
    signed_true=physical_true=false_entry=unrelated=wrong_coeff=0
    for block in range(lo,hi):
        current=set(states[block]);want=set(truth[block]);n=int(valid[block].sum())
        true_pairs={(i-1)//4 for i in want};present_pairs={(i-1)//4 for i in current}
        false_ids=current-want
        signed_true+=n*bool(current&want);physical_true+=n*bool(present_pairs&true_pairs)
        false_entry+=n*bool(false_ids)
        unrelated+=n*any((e-1)//4 not in true_pairs for e in false_ids)
        wrong_coeff+=n*any((e-1)//4 in true_pairs for e in false_ids)
    return dict(any_true_signed_entry_cases=signed_true,any_true_physical_pair_cases=physical_true,
        any_false_signed_entry_cases=false_entry,unrelated_pair_cases=unrelated,wrong_coefficient_on_true_pair_cases=wrong_coeff)


def verify_exposure(audit,base,states,truth,exact,valid,native,phase_rows):
    mix=base['arm']=='mixture'
    for w,(lo,hi) in PHASES.items():
        n=int(valid[lo:hi].sum());correct=int(valid[lo:hi][exact[lo:hi]].sum())
        occ=exposure(states,truth,lo,hi,valid)
        if mix:occ=dict.fromkeys(occ)
        values=dict(**base,phase=w,valid=n,exact_cases=correct,exact_fraction=correct/n,**occ)
        audit.row('seed_exposure',values)
        if w=='final':phase_rows[base['law'],base['delay'],base['arm']].append(values)
        if w=='full':continue
        official=native['mechanism']['phases'][w]
        assert correct==official['exact_cases'] and n==official['valid'] and (not correct)==official['never_exact']
        audit.close(correct/n,official['fraction'],'official_exact_fraction')
        if not mix:
            for key,target in (('any_true_physical_pair_cases','physical_true_pair_present_cases'),('any_false_signed_entry_cases','any_false_signed_entry_cases'),('unrelated_pair_cases','unrelated_pair_cases'),('wrong_coefficient_on_true_pair_cases','wrong_coefficient_cases')):
                assert occ[key]==official[target]


def summarize_gates(native):
    replacements=[e for e in native if e['proposed_action']=='replace']
    subset=[e for e in replacements if e['removal_pass20']]
    values=dict(all_open=len(native),replacements=len(replacements),removal_qualified=len(subset),
        addition_pass_given_removal=sum(e['incremental_pass10'] for e in subset),joint20_pass_given_removal=sum(e['joint_pass20'] for e in subset),
        candidate_installs=sum(e['installed'] and e['decision_branch']=='T' for e in replacements),
        fallback_installs=sum(e['installed'] and e['decision_branch']=='K' for e in replacements),
        retained_incumbent=sum(e['decision_branch']=='S' for e in replacements),
        terminal_noninstall=sum(e['qualified'] and e['terminal'] for e in replacements))
    return values,[e['gain_kt'] for e in subset]


def verify_gate(audit,base,states,truth,exact,valid,search,pooled):
    reviews=search['reviews']; edits={e['effective_issue_id']:e for e in search['edits']}; d=base['delay']
    for e in reviews:
        t=e['block_id'];due=t+d;S=state(e['incumbent_state']);K=state(e['cut_state']);T=state(e['challenger_state']);installed=e['installed']
        removed=set(S)-set(K);added=set(T)-set(K);post=state(e['result_state']);branch=e['decision_branch']
        row=dict(**base,issue=t,due=due,incumbent=formatted(S),cut=formatted(K),challenger=formatted(T),
            proposed_action=e['proposed_action'],same_pair=bool(added and removed and (next(iter(added))-1)//4==(next(iter(removed))-1)//4),
            valid_cases=e['valid_count'],loss_S=e['incumbent_loss'],loss_K=e['cut_loss'],loss_T=e['challenger_loss'],
            gain_ST=e['gain_st'],gain_SK=e['gain_sk'],gain_KT=e['gain_kt'],removal_pass=e['removal_pass20'],addition_pass=e['incremental_pass10'],joint20_pass=e['joint_pass20'],
            decision=branch,qualified=e['qualified'],installed=installed,actual_state=formatted(post),actual_edit=e['action'],terminal=e['terminal'],
            numerically_equal_ST=e['numerically_equal_test_forecasts'])
        audit.row('reviews',row)
        stop=edits[due]['through_global']+1 if installed else None;service=correct=false=foreign=0
        if installed:
            assert tuple(edits[due]['after'])==post and all(states[i]==post for i in range(due,stop))
            service=int(valid[due:stop].sum());correct=int(valid[due:stop][exact[due:stop]].sum())
            stats=exposure(states,truth,due,stop,valid);false=stats['any_false_signed_entry_cases'];foreign=stats['unrelated_pair_cases']
        audit.row('installed_service',dict(**base,issue=t,due=due,proposed=e['proposed_action'],branch=branch,qualified=e['qualified'],installed=installed,
            terminal=e['terminal'],S=formatted(S),K=formatted(K),T=formatted(T),result_state=formatted(post),
            gain_SK=e['gain_sk'],gain_KT=e['gain_kt'],gain_ST=e['gain_st'],
            service_stop_exclusive=stop,installed_service_blocks=stop-due if installed else 0,installed_service_valid=service,
            installed_exact_service_cases=correct,installed_false_signed_term_cases=false,installed_unrelated_pair_cases=foreign))
    for phase,(lo,hi) in PHASES.items():
        group=[e for e in reviews if lo<=e['block_id']<hi];pooled[base['law'],d,base['arm'],phase].extend(group)
        data,g=summarize_gates(group)
        audit.row('seed_gate_strata',dict(**base,phase=phase,**data,mean_gain_KT_given_removal=statistics.mean(g) if g else None,sum_gain_KT_given_removal=float(sum(g))))
        if phase=='full':
            check=search['replacement_gains']['given_removal_pass20']
            assert check['reviews']==len(g)
            audit.close(sum(g),check['gain_kt'],'official_conditional_gain')


def verify_mechanisms(audit,exposure_rows,events,external,official):
    for law in LAWS:
        for d in DELAYS:
            clock=official['conditions'][law]['summary']['clocks'][str(d)]
            for arm in MODES:
                rows=exposure_rows[law,d,arm];ref=external[law][str(d)][arm];native=clock['policies'][arm]['mechanism']
                fractions=[r['exact_fraction'] for r in rows];main=[r['exact_fraction'] for r in exposure_rows[law,d,'separate']]
                assert [r['seed'] for r in rows]==list(SEEDS) and all(r['valid']==6144 for r in rows)
                num=sum(r['exact_cases'] for r in rows)
                assert ref['denominator']==147456 and ref['exact_cases']==num and native['never_final']==sum(v==0 for v in fractions)
                audit.close(ref['exact_fraction'],statistics.mean(fractions),'external_fraction_all_seeds')
                audit.close(native['final_exact_fraction']['mean'],num/147456,'official_fraction_all_seeds')
                assert ref['false_signed_term_cases']==(None if arm=='mixture' else sum(r['any_false_signed_entry_cases'] for r in rows))
                ds=[a-b for a,b in zip(main,fractions,strict=True)];mu=statistics.mean(ds);radius=1.96*statistics.stdev(ds)/math.sqrt(24)
                pe=ref['exact_fraction_separate_minus_arm']
                for k,val in [('mean',mu),('lower',mu-radius),('upper',mu+radius)]:audit.close(pe[k],val,'mechanism_interval')
                counts=[sum(v< -1e-12 for v in ds),sum(abs(v)<=1e-12 for v in ds),sum(v>1e-12 for v in ds)]
                assert [pe['more_exact'],pe['tied'],pe['less_exact']]==counts[::-1]
                if arm!='separate':
                    nn=clock['contrasts']['separate_minus_'+arm]['final_exact_fraction_delta']
                    for a,b in zip((mu,mu-radius,mu+radius),(nn['mean'],*nn['approx_95']),strict=True):audit.close(a,b,'official_mechanism_interval')
                    assert ds==nn['seed_ordered'] and counts[::-1]==nn['more_equal_less_exact']
                if arm not in GATED:continue
                for ph in PHASES:
                    counts,g=summarize_gates(events[law,d,arm,ph]);gr=ref[ph+'_reviews']
                    for key,value in counts.items():assert value==gr[key]
                    assert gr['KT_given_removal_negative']==sum(v<0 for v in g)
                    for k,value in [('KT_given_removal_mean',statistics.mean(g) if g else None),('KT_given_removal_median',statistics.median(g) if g else None)]:
                        if value is None:assert gr[k] is None
                        else:audit.close(value,gr[k],'pooled_conditional_gain')


def main():
    audit=Audit();reported=json.loads((OUT/'controlled.json').read_text());source=json.loads((OUT/'summary.json').read_text())
    assert reported['freeze_sha256']==sha(HERE/'freeze.json') and list(MODES)==reported['policies']
    mechanisms=json.loads((OUT/'mechanism.json').read_text())
    vectors=defaultdict(list);occ=defaultdict(list);ledger_sha={};phase_rows=defaultdict(list);pooled_reviews=defaultdict(list)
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
                        verify_exposure(audit,base,states,truth,eq,v,rec,phase_rows)
                        if m in GATED:
                            verify_gate(audit,base,states,truth,eq,v,clock['search'][m],pooled_reviews)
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
                            v1,v2=np.subtract(totals['separate',window],totals[target,window]);rr=clock['contrasts']['separate_minus_'+target]
                            audit.close(v1,rr['loss'][phase],'official_delta_loss');audit.close(v2,rr['risk'][phase],'official_delta_risk')
                            audit.row('seed_contrasts',dict(law=law,seed=seed,delay=d,window=window,comparator=target,separate_minus_observed=v1,separate_minus_expected=v2))
    assert all(not v for v in audit.rows.values())
    for f,reader in audit.streams.values():
        assert next(reader,None) is None;f.close()
    verify_mechanisms(audit,phase_rows,pooled_reviews,mechanisms,reported)
    folded={};recovery={}
    for law in LAWS:
        for d in DELAYS:
            dr=str(d);s=source[law][dr];official=reported['conditions'][law]['summary']['clocks'][dr]
            for m in MODES:
                for w,(phase,lo,hi) in WINDOWS.items():
                    for j,typ in enumerate(('observed','expected')):
                        vals=[a[j] for a in vectors[law,dr,w,m]];assert len(vals)==24
                        est=statistics.mean(vals);audit.close(est,s[w][typ]['absolute'][m],'summary_absolute');r={'absolute':est};folded[law,dr,w,typ,m]=r
                        if m=='separate':continue
                        deltas=[a[j]-b for a,b in zip(vectors[law,dr,w,'separate'],vals,strict=True)];mean=statistics.mean(deltas);margin=1.96*statistics.stdev(deltas)/math.sqrt(24)
                        r.update(mean=mean,lower=mean-margin,upper=mean+margin);ref=s[w][typ]['contrasts'][m];native=official['contrasts']['separate_minus_'+m][phase]['loss' if j==0 else 'risk']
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
        ledger_sha256=ledger_sha,export_sha256={f:sha(OUT/f) for f in [*(n+'.csv' for n in sorted(set(KEYS)|STREAM_KEYS)),'summary.json','mechanism.json','tables.md']},
        csv_rows=audit.counts,paired_intervals_all_four_windows=800,common_seed_denominator=24,middle_and_final_blocks_per_seed=[64,96],
        scored_valid_cases_per_seed=12288,markdown_numeric_cells_or_rows=md,checks=dict(audit.fields),maximum_absolute_errors=dict(audit.errors),float_tolerance_nats=2e-9)
    (OUT/'exports_verification.json').write_text(json.dumps(doc,indent=2,allow_nan=False)+'\n');print('PASS',audit.counts)


if __name__=='__main__':main()
