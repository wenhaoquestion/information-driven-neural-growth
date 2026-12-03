"""Generate the readout from the frozen intervention rows and paired-seed summaries."""
from collections import Counter,defaultdict
import json
import numpy as np

from analysis_common import CONDITIONS, LABELS, OUT, SEEDS, estimate, rows
from summarize import ORDERS


def table(headers, data):
    return ['| '+' | '.join(headers)+' |', '| '+' | '.join(['---']*len(headers))+' |',
            *['| '+' | '.join(map(str,r))+' |' for r in data], '']


def iv(item):
    return f"{float(item['mean']):+.2f} [{float(item['lo']):+.2f}, {float(item['hi']):+.2f}]"


def main():
    idx = {(r['law'],int(r['delay']),r['order'],r['axis'],r['window'],r['segment'],r['metric']):r
           for r in rows(OUT/'attribution_intervals.csv')}
    seeds=defaultdict(list)
    for r in rows(OUT/'controlled_seeds.csv'):seeds[r['law'],int(r['delay']),r['order']].append(r)
    choices=defaultdict(Counter)
    for r in rows(OUT/'choice_effects.csv'):
        c=choices[r['law'],int(r['delay']),r['order'],r['guarded_choice']]
        for k,v in r.items():
            if k not in ('law','delay','order','seed','guarded_choice'):c[k]+=float(v)
    def at(l,d,o,seg,metric='held',axis='target',win='full'):
        return idx[l,d,o,axis,win,seg,metric]
    title={'G_prefix':'G prefix, then U','U_prefix':'U prefix, then G'}
    lines=['# When a decision changes future loss','',
           'Positive gain favors testing the split against the best refitted parent. Both rules allow parent fallback. The first three issues begin at the issue affected by a disposition. The later column includes every subsequent scored issue on that same stream. Each mean and interval uses the 24 registered seeds, including every zero path.','']
    for metric,desc in [('held','Withheld A readings'),('expected','Expected loss on the same withheld hours')]:
        data=[]
        for l,d in CONDITIONS:
            for o in ORDERS:
                e=at(l,d,o,'later_minus_first3',metric)
                data.append((LABELS[l],d,title[o],*(iv(at(l,d,o,s,metric)) for s in ('first3','later','total')),
                          iv(e),f"{e['positive']}/{e['tied']}/{e['negative']}"))
        lines+=['## '+desc,'']+table(['Law','Delay','Order','First three','Later','Full native gain','Later minus first three',
                                      'Later larger / tied / smaller'],data)
    lines+=['## Busy and quiet targets in the delayed primary law','']
    data=[]
    for metric,desc in [('held_zero','Quiet'),('held_one','Busy'),('expected_zero','Expected quiet'),('expected_one','Expected busy')]:
        for o in ORDERS:
            data.append((desc,title[o],*(iv(at('common_subgroup',2,o,s,metric)) for s in ('first3','later','total','later_minus_first3'))))
    lines+=table(['Class', 'Order','First three','Later','Total','Later minus first three'],data)
    lines+=['## Origin and target phases of delayed primary gains','',
            'A switch is assigned to its origin phase by the block at which its decision can first serve. Its contribution to a target phase counts only losses on target issues in that phase. A choice before the target phase can still affect its outcomes. Phase totals are nats per seed.','']
    data=[]
    for axis in ('switch','target'):
        for w in ('stable','phase_one','early_phase_two','phase_two'):
            for o in ORDERS:
                data.append((axis,w,title[o],*(iv(at('common_subgroup',2,o,s,axis=axis,win=w)) for s in ('first3','later','total'))))
    lines+=table(['Assignment by','Window','Order','First three','Later','Total'],data)
    lines+=['## Switches from splitting to the fitted parent or incumbent','',
            'Counts below sum over all 24 native prefix paths in each row. The two orders can revisit the same hours. A next-three versus total sign reversal requires two strictly opposed gains. The later search and forecast columns count changed switches with at least one changed search or forecast from the fourth eligible issue onward.','']
    data=[]
    for l,d in CONDITIONS:
        for o in ORDERS:
            for role in ('P','I'):
                c=choices[l,d,o,role]
                val=lambda name:int(c[name])
                data.append((LABELS[l],d,title[o],role,val('opportunities'),
                             f"{val('total_better')}/{val('total_tied')}/{val('total_worse')}",
                             f"{val('near_positive_full_negative')}/{val('near_negative_full_positive')}",
                             val('zero_near_nonzero_full'),f"{val('branches_with_later_changed_search')}/{val('branches_with_later_changed_forecast')}",
                             f"{c['first3_held']/24:+.2f}",f"{c['later_held']/24:+.2f}"))
    lines+=table(['Law','Delay','Order','Guard chooses','Changed','Total positive / zero / negative',
                  'Near + to − / − to +','Zero near then nonzero','Later search / forecast changed',
                  'First three per seed','Later per seed'],data)
    lines+=['## Work spent replaying future decisions','',
            'Each order has 4,608 scored opportunities. Literal visits here count one issue at a time in every possible suffix, assuming the prefix has already been cached. Actual visits count issues in suffixes that needed replay. Native prefixes, alternate releases, state copies, comparisons and assessor work incur additional costs.','']
    data=[]
    for l,d in CONDITIONS:
        for o in ORDERS:
            v=seeds[l,d,o];assert sorted(int(a['seed']) for a in v)==list(SEEDS)
            total=lambda k:sum(int(a[k]) for a in v)
            n=total('literal_suffix_visits');x=total('actual_suffix_visits')
            data.append((LABELS[l],d,title[o],total('changed_switches'),total('unchanged_switches'),
                         total('terminal_disagreements'),f"{x:,}",f"{n:,}",f"{100*(n-x)/n:.2f}%"))
    lines+=table(['Law','Delay','Order','Changed','Equal','Terminal disagreements','Suffix visits executed',
                  'All suffix visits','Visits avoided'],data)
    lines+=['[Paired intervals](attribution_intervals.csv) · [Each seed and phase](seed_windows.csv) · [Each horizon](horizon_intervals.csv) · [Every ordinary transition](controlled_switches.csv.gz) · [Terminal releases](controlled_terminal.csv.gz) · [Per-seed and phase work](controlled_work.csv) · [Observed runtime](runtime.json)']
    (OUT/'tables.md').write_text('\n'.join(lines)+'\n')
    primary={o:{m:{s:at('common_subgroup',2,o,s,m) for s in ('first3','later','total','later_minus_first3')}
                for m in ('held','held_zero','held_one','expected','expected_zero','expected_one')} for o in ORDERS}
    (OUT/'primary.json').write_text(json.dumps(primary,indent=2)+'\n')


if __name__=='__main__':main()
