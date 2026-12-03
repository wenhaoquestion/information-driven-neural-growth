"""Summarize paired per-target gain and decompose variation under original Bernoulli probabilities."""
from collections import defaultdict
import math
import numpy as np
from release import HERE,OLD,doc,dump,sha
from study import verify_issuance

OUT=HERE/'results'


def values(x):
    return dict(n=x.size,mean=float(x.mean()),sd=float(x.std()),q05=float(np.quantile(x,.05)),
                median=float(np.median(x)),q95=float(np.quantile(x,.95)),minimum=float(x.min()),maximum=float(x.max()))


def main():
    cfg=verify_issuance(OUT);results={}
    pairs=(('uniform','casewise'),('common_hour','common_subset'))
    for name,info in cfg['stems'].items():
        samples=defaultdict(list)
        with np.load(OUT/info['file']) as z,np.load(OLD/'results'/(name+'.npz')) as original:
            c0=z['excess_zero'][:,:,24:];c1=z['excess_one'][:,:,24:]
            for si,s in enumerate(cfg['seeds']):
                lab=original[f'seed_{s}_labels'][24:,:,0].astype(bool)
                held=original[f'seed_{s}_assessment_mask'][24:].astype(bool)
                theta=original[f'seed_{s}_true_a'][24:]
                for fr,to in pairs:
                    i,j=cfg['arms'].index(fr),cfg['arms'].index(to)
                    h0=(c0[si,i]-c0[si,j])[held];h1=(c1[si,i]-c1[si,j])[held]
                    samples[fr+'_minus_'+to].append((h0,h1,lab[held],theta[held]))
        results[name]={}
        for key,chunks in samples.items():
            z,o,y,t=[np.concatenate(parts) for parts in zip(*chunks)]
            actual=np.where(y,o,z)
            pred=(1-t)*z+t*o
            noise=(t*(1-t)*(o-z)**2).mean()
            v_between=pred.var();lawvar=float(noise+v_between)
            alternative=((1-t)*z*z+t*o*o).mean()-pred.mean()**2
            assert math.isclose(lawvar,alternative,rel_tol=2e-13,abs_tol=1e-17)
            conditional={}
            for label,h,observed,mass in [('quiet',z,~y,1-t),('busy',o,y,t)]:
                weighted=float((mass*h).sum()/mass.sum())
                conditional[label]=dict(realized=values(h[observed]),true_class_probability_mass=float(mass.sum()),
                    law_conditional_mean=weighted,law_conditional_sd=float(np.sqrt((mass*(h-weighted)**2).sum()/mass.sum())),
                    realized_unconditional_contribution=float(h[observed].sum()/len(z)),
                    law_unconditional_contribution=float((mass*h).mean()))
            results[name][key]=dict(realized=values(actual),generating_expected_gain=values(pred),
                    mixture_sd=math.sqrt(lawvar),between_target_expectation_sd=float(np.sqrt(v_between)),
                    within_target_label_rms_sd=float(np.sqrt(noise)),conditional=conditional,
                    targets_helped=int((actual>0).sum()),targets_harmed=int((actual<0).sum()),targets_tied=int((actual==0).sum()))
    dump(OUT/'gain_dispersion.json',dict(status='PASS',issuance_sha256=sha(OUT/'issuance.json'),results=results,code_sha256=sha(HERE/'dispersion.py')))
    lines=['# Variation of paired loss gains','',
           'Choose one original withheld target uniformly across all seeds in a stratum. The observed SD uses its measured label. The known-law SD draws a fresh Bernoulli label at its original generating probability and fixes its original forecasts. The between-target component is the SD of the conditional expected gain. The within-target component is the root mean conditional variance. Their variances add. All figures have units of nats per target. Paired seed intervals for total gains are reported separately.','',
           '| Stratum | Gain | Observed mean | Observed SD | Known-law mean | Known-law SD | Between-target SD | Within-target RMS SD |',
           '|---|---|---:|---:|---:|---:|---:|---:|']
    for st,items in results.items():
        for key,r in items.items():
            items2=[r['realized']['mean'],r['realized']['sd'],r['generating_expected_gain']['mean'],r['mixture_sd'],r['between_target_expectation_sd'],r['within_target_label_rms_sd']]
            lines.append('| '+st+' | '+key.replace('_',' ')+' | '+' | '.join(f'{x:.6f}' for x in items2)+' |')
    lines+=['','The next table conditions on the label. Each known-law figure weights targets by their probability of that label. The JSON retains weight totals, class contributions on the unconditional denominator, empirical quantiles and counts of helped, tied and harmed targets.','',
            '| Stratum | Gain | Class | Observed count | Observed mean | Observed SD | Known-law mean | Known-law SD |',
            '|---|---|---|---:|---:|---:|---:|---:|']
    for st,items in results.items():
        for key,r in items.items():
            for label,cl in r['conditional'].items():
                v=cl['realized']
                lines.append(f"| {st} | {key.replace('_',' ')} | {label} | {v['n']:,} | {v['mean']:.6f} | {v['sd']:.6f} | {cl['law_conditional_mean']:.6f} | {cl['law_conditional_sd']:.6f} |")
    lines+=['','[Unrounded results and conditional denominators](results/gain_dispersion.json) · [Paired seed results](results/primary_seeds.csv)']
    (HERE/'dispersion.md').write_text('\n'.join(lines)+'\n')


if __name__=='__main__':
    main()
