"""Check published estimates, display cells and standalone accounting without executing any forecast."""
from collections import Counter,defaultdict
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path

import numpy as np

HERE=Path(__file__).resolve().parent
OUT=HERE/'results'
OLD=HERE.parents[1]/'round_25/prototype/results'
PAIRS={'primary':('casewise','uniform'),'secondary':('common_subset','common_hour')}
METRICS=('a_loss','zero_loss','one_loss','expected_a_loss','expected_zero_loss','expected_one_loss','joint_loss','expected_joint_loss')
SPANS={'whole':(0,216),'warm':(0,24),'scored':(24,216),'stable':(24,56),'early_changed':(56,72),'post_early':(72,216),'late':(120,216)}
NAMES={'uniform':'Uniform mixture','casewise':'Casewise cap','common_hour':'Common hourly','common_subset':'Common subset','guarded':'Guarded tree',
       'band':'Informed band','domain_direct':'Fully served growth','bank':'Bare bank','truth':'Generating law'}
counts=Counter()
errors=defaultdict(float)


def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def load(p):return json.loads(p.read_bytes())


def rows(p):
    with (gzip.open(p,'rt',newline='') if p.suffix=='.gz' else p.open(newline='')) as f:yield from csv.DictReader(f)


def key(r,*cols):return tuple(r[k] for k in ('law','delay',*cols))


def eq(name,actual,want,rtol=1e-12,atol=1e-10):
    a,b=float(actual),float(want)
    assert math.isclose(a,b,rel_tol=rtol,abs_tol=atol),(name,a,b)
    errors[name]=max(errors[name],abs(a-b));counts[name]+=1


def paired(x):
    v=np.array(x,float);assert len(v)==24
    n=len(v);mean=v.sum()/n;sd=np.sqrt(np.sum((v-mean)**2)/(n-1))
    half=1.96*sd/np.sqrt(n)
    return dict(n=n,mean=mean,sd=sd,low=mean-half,high=mean+half,minimum=v.min(),maximum=v.max(),
                wins=int((v>1e-8).sum()),ties=int((np.abs(v)<=1e-8).sum()),losses=int((v< -1e-8).sum()))


def compare_summary(name,published,expected):
    assert set(published)==set(expected),name
    for k,want in expected.items():eq(name,published[k],want)


def format_ci(r):return f"{r['mean']:.3f} [{r['low']:.3f}, {r['high']:.3f}]"


def table_rows(path):
    return [tuple(s.strip() for s in line.strip().strip('|').split('|')) for line in path.read_text().splitlines()
            if line.startswith('|') and not line.startswith('|---') and any(c.isdigit() for c in line.split('|',3)[-1])
            and line.split('|')[1].strip() not in ('Stratum','Arm','Law / delay','Phase')]


def samples(x):
    x=np.asarray(x,float);ordered=np.sort(x)
    def quantile(f):
        pos=(len(x)-1)*f;lo=math.floor(pos);hi=math.ceil(pos)
        return ordered[lo]+(pos-lo)*(ordered[hi]-ordered[lo])
    return dict(n=len(x),mean=x.sum()/len(x),sd=x.std(),q05=quantile(.05),median=quantile(.5),q95=quantile(.95),minimum=ordered[0],maximum=ordered[-1])


def main():
    manifest=load(OUT/'issuance.json');sealed=load(OUT/'controlled.json');primary=load(OUT/'primary.json');disp=load(OUT/'gain_dispersion.json')
    assert sealed['issuance_sha256']==disp['issuance_sha256']==sha(OUT/'issuance.json')
    for nm in ('seed_scores','seed_contrasts','paired_intervals'):
        p=OUT/(nm+'.csv.gz');assert sha(p)==sealed['assessed_exports'][p.name]
    seeds=tuple(map(str,manifest['seeds']))
    selected=lambda r:r['frame']=='held' and (r['policy'],r['reference']) in PAIRS.values()
    diff={key(r,'policy','reference','window','seed'):r for r in rows(OUT/'seed_contrasts.csv.gz') if selected(r)}
    intervals={key(r,'policy','reference','window','metric'):r for r in rows(OUT/'paired_intervals.csv.gz') if selected(r)}
    raw={key(r,'policy','seed'):r for r in rows(OUT/'seed_scores.csv.gz') if r['frame']=='held' and r['window']=='full'}
    details={key(r,'comparison','seed'):r for r in rows(OUT/'primary_seeds.csv')}
    assert len(diff)==4*2*6*24 and len(details)==192 and len(raw)==4*22*24 and len(intervals)==4*2*6*14
    native_absolute={key(r,'policy','seed'):r for r in rows(OLD/'seed_scores.csv') if r['frame']=='held' and r['window']=='full'}
    primary_table=[];arm_rows=[];disp_top=[];disp_class=[]
    for stem,info in manifest['stems'].items():
        cond=info['law'],str(info['delay']);pub=primary[stem]
        section=[]
        for arm,outputs in pub['arms'].items():
            series=[raw[(*cond,arm,s)] for s in seeds]
            for name,v in outputs.items():
                if name.endswith('_minus_arm'):
                    ref=name.removesuffix('_minus_arm')
                    vals=[float(raw[*cond,ref,s]['a_loss'])-float(r['a_loss']) for s,r in zip(seeds,series)]
                    compare_summary('native_gain_summary',v,paired(vals))
                else:
                    eq('absolute_arm_means',v,np.mean([float(r[name]) for r in series]))
                    if arm in manifest['native'] and name!='prediction_sd':
                        for s,r in zip(seeds,series):eq('prior_absolute_scores',r[name],native_absolute[*cond,arm,s][name])
            section.append((NAMES.get(arm,arm),f"{outputs['a_loss']:.3f}",f"{outputs['expected_a_loss']:.3f}",f"{outputs['zero_loss']:.3f} / {outputs['one_loss']:.3f}",
                            format_ci(outputs['bank_minus_arm']),f"{outputs['domain_direct_minus_arm']['mean']:.3f}",f"{outputs['brier']:.5f}"))
        for label,(policy,reference) in PAIRS.items():
            prefix=(*cond,policy,reference)
            info0=pub[label];assert (info0['policy'],info0['reference'])==(policy,reference)
            series=[diff[*prefix,'full',s] for s in seeds];n=sum(int(r['n']) for r in series);assert n==info0['held_targets']
            for s,r in zip(seeds,series):
                dd=details[*cond,label,s];assert (dd['policy'],dd['reference'],dd['n'])==(policy,reference,r['n'])
                for m in METRICS:eq('published_seed',dd[m],r[m])
            for w,phase_summary in pub['phases'].items():
                it=intervals[*prefix,w,'a_loss'];expected=paired([float(diff[*prefix,w,s]['a_loss']) for s in seeds])
                compare_summary('phase_paired_estimates',phase_summary[label],expected)
                for m in ('mean','sd','low','high','wins','ties','losses'):eq('phase_existing_interval',it[m],expected[m])
            for m in METRICS:
                vals=[float(r[m]) for r in series];expected=paired(vals);it=intervals[*prefix,'full',m]
                compare_summary('full_paired_estimates',info0[m],expected)
                assert int(it['seeds'])==24 and int(it['n'])==n
                for k in ('mean','sd','low','high','wins','ties','losses'):eq('full_existing_interval',it[k],expected[k])
                eq('pooled_rate',it['per_target'],math.fsum(vals)/n)
            eq('pooled_rate',info0['per_target'],sum(float(r['a_loss']) for r in series)/n)
            eq('pooled_rate',info0['expected_per_target'],sum(float(r['expected_a_loss']) for r in series)/n)
            a=info0['a_loss'];e=info0['expected_a_loss']
            primary_table.append((stem,f"{NAMES[reference]} minus {NAMES[policy]}",format_ci(a),format_ci(e),f"{info0['per_target']:.5f}",f"{a['wins']} / {a['ties']} / {a['losses']}"))
        for w,o in pub['phases'].items():section.append((w,format_ci(o['primary']),format_ci(o['secondary'])))
        arm_rows.extend(section)
        # Read the existing two feasible label gains and original target memberships. No numerical model call.
        with np.load(OUT/info['file']) as z,np.load(OLD/(stem+'.npz')) as source:
            c0=z['excess_zero'];c1=z['excess_one']
            holds=[];ys=[];ts=[]
            for s in seeds:
                held=source[f'seed_{s}_assessment_mask'][24:];holds.append(held)
                ys.append(source[f'seed_{s}_labels'][24:,:,0][held].astype(bool));ts.append(source[f'seed_{s}_true_a'][24:][held])
            y=np.concatenate(ys);t=np.concatenate(ts);mask=np.stack(holds);n=len(y)
            for name,(policy,reference) in PAIRS.items():
                k=reference+'_minus_'+policy;dp=disp['results'][stem][k];old,new=[manifest['arms'].index(v) for v in (reference,policy)]
                quiet=(c0[:,old,24:]-c0[:,new,24:])[mask];busy=(c1[:,old,24:]-c1[:,new,24:])[mask]
                empirical=np.where(y,busy,quiet);em=quiet+t*(busy-quiet);var=np.average((1-t)*(quiet-em)**2+t*(busy-em)**2)
                compare_summary('gain_distribution',dp['realized'],samples(empirical));compare_summary('gain_distribution',dp['generating_expected_gain'],samples(em))
                eq('law_variance',dp['between_target_expectation_sd'],em.std());eq('law_variance',dp['within_target_label_rms_sd'],np.sqrt(var))
                eq('law_variance',dp['mixture_sd'],np.sqrt(np.average((1-t)*(quiet-em.mean())**2+t*(busy-em.mean())**2)))
                for nm,idx in (('helped',empirical>0),('harmed',empirical<0),('tied',empirical==0)):
                    assert dp['targets_'+nm]==int(idx.sum())
                eq('dispersion_vs_sealed_means',dp['realized']['mean'],pub[name]['per_target'],atol=1e-13)
                eq('dispersion_vs_sealed_means',dp['generating_expected_gain']['mean'],pub[name]['expected_per_target'],atol=1e-13)
                disp_top.append((stem,k.replace('_',' '),*(f"{v:.6f}" for v in (dp['realized']['mean'],dp['realized']['sd'],dp['generating_expected_gain']['mean'],
                                                                                  dp['mixture_sd'],dp['between_target_expectation_sd'],dp['within_target_label_rms_sd']))))
                for label,delta,selector,mass,col in (('quiet',quiet,~y,1-t,'zero_loss'),('busy',busy,y,t,'one_loss')):
                    cl=dp['conditional'][label];sub=delta[selector];total=float(np.dot(delta,mass));den=float(mass.sum())
                    compare_summary('conditional_actual_distribution',cl['realized'],samples(sub))
                    val=total/den;eq('class_mass',cl['true_class_probability_mass'],den)
                    eq('conditional_law',cl['law_conditional_mean'],val);eq('conditional_law',cl['law_conditional_sd'],np.sqrt(np.dot((delta-val)**2,mass)/den))
                    eq('conditional_contribution',cl['law_unconditional_contribution'],total/n);eq('conditional_contribution',cl['realized_unconditional_contribution'],sub.sum()/n)
                    for m,actual in ((col,sub.sum()),('expected_'+col,total)):eq('sealed_class_sum',pub[name][m]['mean']*24,actual,atol=2e-9)
                    disp_class.append((stem,k.replace('_',' '),label,f"{len(sub):,}",*(f"{v:.6f}" for v in
                        (cl['realized']['mean'],cl['realized']['sd'],cl['law_conditional_mean'],cl['law_conditional_sd']))))
    assert table_rows(OUT/'tables.md')==primary_table+arm_rows
    assert table_rows(HERE/'dispersion.md')==disp_top+disp_class
    tables_cost=[]
    cost={key(r,'seed','policy'):r for r in rows(OUT/'resource_costs.csv.gz')}
    phases={key(r,'seed','policy','phase'):r for r in rows(OUT/'resource_phases.csv.gz')}
    original={key(r,'seed','policy'):r for r in rows(OLD/'seed_resources.csv')}
    rt=load(OUT/'issue_runtime.json');assert rt['issuance_sha256']==sha(OUT/'issuance.json')
    for tm in rt['streams']:
        ck=tm['law'],str(tm['delay']),str(tm['seed']);bank=int(original[*ck,'bank']['standalone_call_ns']);native=original[*ck,'domain_direct'];increment=int(native['own_call_ns'])
        for arm,v in tm['policies'].items():
            r=cost[*ck,arm];wall,cpu=v['issue_time_ns'],v['cpu_time_ns']
            assert len(wall)==len(cpu)==216 and int(r['original_bank_ns'])==bank==int(native['bank_charge_ns'])
            assert int(r['original_proposal_increment_ns'])==increment and int(r['original_standalone_ns'])==bank+increment==int(native['standalone_call_ns'])
            assert int(r['transform_cpu_ns'])==sum(cpu) and int(r['transform_ns'])==sum(wall)
            assert int(r['combined_standalone_ns'])==bank+increment+sum(wall)
            for phase,(lo,hi) in SPANS.items():
                row=phases[*ck,arm,phase]
                assert (int(row['issues']),int(row['wall_ns']),int(row['cpu_ns']))==(hi-lo,sum(wall[lo:hi]),sum(cpu[lo:hi]))
    assert len(cost)==384 and len(phases)==2688
    for info in manifest['cohort']:
        pair=info['law'],str(info['delay']);label=' / '.join(pair);all_seeds=defaultdict(int)
        for arm in manifest['arms']:
            ss=[cost[*pair,s,arm] for s in seeds]
            for s,r in zip(seeds,ss):all_seeds[s]+=int(r['transform_ns'])
            cols=('original_bank_ns','original_proposal_increment_ns','transform_ns','transform_cpu_ns','combined_standalone_ns')
            tables_cost.append((label,arm,*(f"{sum(int(r[c]) for r in ss)/24e6:.2f}" for c in cols),
                *(f"{max(int(r[c]) for r in ss):,}" for c in ('transform_shared_input_array_bytes','transform_returned_array_bytes'))))
        fleet=sum(all_seeds[s]+int(original[*pair,s,'domain_direct']['standalone_call_ns']) for s in seeds)/24e6
        tables_cost.append((label,'All four sharing bank and proposal','','','','',f'{fleet:.2f}','',''))
    assert table_rows(HERE/'costs.md')==tables_cost
    paths=[OUT/k for k in ('primary.json','primary_seeds.csv','gain_dispersion.json','resource_costs.csv.gz','resource_phases.csv.gz','issue_runtime.json',
        'paired_intervals.csv.gz','seed_contrasts.csv.gz','seed_scores.csv.gz','tables.md','controlled.json','issuance.json')]
    paths+=[HERE/'dispersion.md',HERE/'costs.md',OLD/'seed_resources.csv',OLD/'seed_scores.csv']
    receipt=dict(status='PASS',controlled_sha256=sha(OUT/'controlled.json'),issue_archive_sha256={s:i['sha256'] for s,i in manifest['stems'].items()},
        primary_and_secondary_seed_rows=len(details),cohort_contrasts=8,checked_arms=4*22,full_paired_metrics=8*len(METRICS),phase_contrasts=48,
        gain_distributions=8,conditional_classes=16,standalone_paths=len(cost),phase_resources=len(phases),
        displayed_rows=dict(scores=len(primary_table+arm_rows),dispersion=len(disp_top+disp_class),costs=len(tables_cost)),
        comparisons=dict(counts),maximum_absolute_discrepancy=dict(errors),inputs={str(p.relative_to(HERE.parents[1])):sha(p) for p in paths},
        audit_code_sha256=sha(Path(__file__)),new_issuances=0,new_model_fits=0)
    (HERE/'reports_verification.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(receipt['displayed_rows'],receipt['primary_and_secondary_seed_rows'],receipt['phase_resources'])


if __name__=='__main__':main()
