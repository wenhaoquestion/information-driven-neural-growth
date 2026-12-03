"""Tabulate false-term occupancy and subsequent actual service for every fresh gate review."""
import csv
import json
from pathlib import Path
from collections import defaultdict
from statistics import mean
import numpy as np
from read_ledgers import CLOCKS,GATED,LAWS,MODES,OUT,PERIODS,paired,write_csv


def unpack(s):
    return tuple(int(x) for x in s.split(',') if x)


def status(inc,truth):
    pairs={int((e-1)//4) for e in truth}
    return (inc==truth, bool(set(inc)&set(truth)),bool({(e-1)//4 for e in inc}&pairs),
            any(e not in truth for e in inc),any((e-1)//4 not in pairs for e in inc),
            any((e-1)//4 in pairs and e not in truth for e in inc))


def summarize(group):
    rep=[r for r in group if r['proposed_action']=='replace']
    retirement=[r for r in rep if r['removal_pass']=='True']
    return dict(all_open=len(group),replacements=len(rep),removal_qualified=len(retirement),
        incremental_gains_given_removal=[float(r['gain_KT']) for r in retirement],
        addition_pass_given_removal=sum(r['addition_pass']=='True' for r in retirement),
        joint20_pass_given_removal=sum(r['joint20_pass']=='True' for r in retirement),
        candidate_installs=sum(r['installed']=='True' and r['decision']=='T' for r in rep),
        fallback_installs=sum(r['installed']=='True' and r['decision']=='K' for r in rep),
        retained_incumbent=sum(r['decision']=='S' for r in rep),
        terminal_noninstall=sum(r['qualified']=='True' and r['terminal']=='True' for r in rep))


def exact_difference(deltas):
    out=paired(deltas)
    return dict(mean=out['mean'],lower=out['lower'],upper=out['upper'],
                more_exact=int((deltas>1e-12).sum()),tied=int((abs(deltas)<=1e-12).sum()),
                less_exact=int((deltas< -1e-12).sum()))


def main():
    bypath=defaultdict(list)
    with (OUT/'reviews.csv').open() as f:
        for r in csv.DictReader(f):bypath[r['law'],int(r['seed']),int(r['delay']),r['arm']].append(r)
    exposures=[];episodes=[];strata=[];result={}
    for law in LAWS:
        groups=defaultdict(list)
        with np.load(OUT/(law+'.npz'),allow_pickle=False) as ar:
            for seed in range(91500,91524):
                def get(k):return ar[f'seed_{seed}_{k}']
                ids=get('active_ids'); truths=[tuple(sorted(int(v) for v in row if v>0)) for row in get('true_entry_ids')]
                valid=get('valid').astype(bool).sum(axis=1); exact=get('function_match')
                for k,d in enumerate(CLOCKS):
                    for m,mode in enumerate(MODES):
                        states=[tuple(int(v) for v in row if v>0) for row in ids[k,m]]
                        is_mix=mode=='mixture'
                        metrics=np.array([status(s,t) for s,t in zip(states,truths,strict=True)])
                        if not is_mix:assert np.array_equal(metrics[:,0],exact[k,m])
                        for phase,(lo,hi) in PERIODS.items():
                            counts=(metrics[lo:hi]*valid[lo:hi,None]).sum(axis=0)
                            n=int(valid[lo:hi].sum());nhit=int(exact[k,m,lo:hi]@valid[lo:hi])
                            ex=dict(law=law,seed=seed,delay=d,arm=mode,phase=phase,valid=n,exact_cases=nhit,exact_fraction=nhit/n)
                            for col,j in enumerate(('exact','any_true_signed_entry','any_true_physical_pair','any_false_signed_entry','unrelated_pair','wrong_coefficient_on_true_pair')):
                                if col:ex[j+'_cases']=int(counts[col]) if not is_mix else None
                            exposures.append(ex)
                        if mode not in GATED:continue
                        path=bypath[law,seed,d,mode]
                        installed=[int(r['due']) for r in path if r['installed']=='True']
                        if len(installed)>1:assert all(a<b for a,b in zip(installed[:-1],installed[1:]))
                        next_change={t:stop for t,stop in zip(installed,installed[1:]+[216])}
                        for phase,(lo,hi) in PERIODS.items():
                            group=[r for r in path if lo<=int(r['issue'])<hi];summary=summarize(group)
                            gains=summary.pop('incremental_gains_given_removal')
                            strata.append(dict(law=law,seed=seed,delay=d,arm=mode,phase=phase,**summary,
                                mean_gain_KT_given_removal=mean(gains) if gains else None,
                                sum_gain_KT_given_removal=sum(gains)))
                            groups[d,mode,phase].extend(group)
                        for r in path:
                            begin=int(r['due']); did=r['installed']=='True'
                            end=next_change[begin] if did else begin
                            cases=int(valid[begin:end].sum()) if did else 0
                            true_n=int(exact[k,m,begin:end]@valid[begin:end]) if did else 0
                            false_n=int(metrics[begin:end,3]@valid[begin:end]) if did else 0
                            unrelated=int(metrics[begin:end,4]@valid[begin:end]) if did else 0
                            if did:assert all(s==unpack(r['actual_state']) for s in states[begin:end])
                            episodes.append(dict(law=law,seed=seed,delay=d,arm=mode,issue=r['issue'],due=begin,
                                proposed=r['proposed_action'],branch=r['decision'],qualified=r['qualified'],installed=did,
                                terminal=r['terminal'],S=r['incumbent'],K=r['cut'],T=r['challenger'],result_state=r['actual_state'],
                                gain_SK=r['gain_SK'],gain_KT=r['gain_KT'],gain_ST=r['gain_ST'],
                                service_stop_exclusive=end if did else None,installed_service_blocks=end-begin if did else 0,
                                installed_service_valid=cases,installed_exact_service_cases=true_n,
                                installed_false_signed_term_cases=false_n,installed_unrelated_pair_cases=unrelated))
        result[law]={}
        for d in CLOCKS:
            stats={}
            for mode in MODES:
                rows=[v for v in exposures if (v['law'],v['delay'],v['arm'],v['phase'])==(law,d,mode,'final')]
                fractions=[r['exact_fraction'] for r in rows]
                assert len(rows)==24 and all(r['valid']==6144 for r in rows)
                primary=[r['exact_fraction'] for r in exposures if (r['law'],r['delay'],r['arm'],r['phase'])==(law,d,'separate','final')]
                stats[mode]=dict(exact_fraction=mean(fractions),exact_cases=sum(r['exact_cases'] for r in rows),
                    denominator=sum(r['valid'] for r in rows),exact_fraction_separate_minus_arm=exact_difference(np.array(primary)-fractions),
                    false_signed_term_cases=sum(r['any_false_signed_entry_cases'] for r in rows) if mode!='mixture' else None)
                if mode in GATED:
                    for phase in PERIODS:
                        v=summarize(groups[d,mode,phase]); g=v.pop('incremental_gains_given_removal')
                        v.update(KT_given_removal_mean=mean(g) if g else None,
                                 KT_given_removal_median=float(np.median(g)) if g else None, KT_given_removal_negative=sum(a<0 for a in g))
                        stats[mode][phase+'_reviews']=v
            result[law][str(d)]=stats
    write_csv('seed_exposure.csv',exposures);write_csv('installed_service.csv',episodes);write_csv('seed_gate_strata.csv',strata)
    (OUT/'mechanism.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(len(exposures),'exposures',len(episodes),'gate episodes',len(strata),'seed and phase strata')


if __name__=='__main__':main()
