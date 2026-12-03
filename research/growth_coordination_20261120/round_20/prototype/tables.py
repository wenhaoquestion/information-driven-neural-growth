"""All policies, timing scenarios, telemetry comparisons and complete-outcome scoring."""
import csv
from collections import defaultdict
from statistics import mean
from itertools import product

from analysis_common import *


def index(name,fields):
    result=defaultdict(list)
    with (OUT/name).open() as f:
        for row in csv.DictReader(f):result[tuple(row[k] for k in fields)].append(row)
    return result


def tab(cols,rows):
    return ['| '+' | '.join(cols)+' |','| '+' | '.join('---' for _ in cols)+' |',*('| '+' | '.join(map(str,row))+' |' for row in rows),'']


def avg(rows,key):
    return mean(float(r[key]) for r in rows)


def iv(r):
    return f"{float(r['mean']):+.2f} [{float(r['lo']):+.2f}, {float(r['hi']):+.2f}]"


def main():
    e=index('paired_intervals.csv',('law','scenario','delay','window','left','right','metric'))
    s=index('seed_scores.csv',('law','scenario','delay','window','policy'))
    h=index('seed_decisions.csv',('law','scenario','delay','window','policy','schedule'))
    f=index('factorial_intervals.csv',('law','scenario','delay','window','contrast','metric'))
    av=index('availability_comparisons.csv',('law','scenario','delay','window','policy','metric'))
    b=index('feedback_bounds.csv',('law','scenario','delay','window','metric','support'))
    lines=['# Results under paired direction outages','',
        'Each mean uses 24 seeds and all 12,288 scored physical hours per seed. Each model allocated six shifts on every panel, giving 1,152 scored assignments. Positive hit differences and negative log-loss differences favor the left policy. Intervals use 1.96 paired seed standard errors. All results here use latent assessment unless labelled feedback.','',
        '## Observed-reading tree minus complete-only tree','']
    for d in ('2','1'):
        rows=[]
        for l,z in product(LAWS,SCENARIOS):
            get=lambda met:e[l,z,d,'full','oo','cc',met][0]
            a=get('exclusive_hits');g=get('joint')
            rows.append((TITLES[LAWS.index(l)],MASK_LABELS[SCENARIOS.index(z)],iv(a),f"{a['higher']}/{a['tied']}/{a['lower']}",
                         iv(get('exclusive_expected_hits')),iv(get('busy_hits')),iv(g),iv(get('coarsened'))))
        lines+=['### '+d+'-block feedback','']+tab(('Law','Telemetry','Exclusive hit gain','Win/tie/loss','Expected hit gain','Busy hit gain','Joint NLL difference','Feedback NLL difference'),rows)
    lines+=['## Ranking and confirmation on single readings','',
        'These differences change one objective while matching the other. The interaction is the extra effect of changing the gate when ranking already uses single readings.','']
    for d in ('2','1'):
        rows=[]
        for l in LAWS:
            for label in ('observed_rank_complete_gate','observed_rank_observed_gate','observed_gate_complete_rank','observed_gate_observed_rank','interaction'):
                rows.append((TITLES[LAWS.index(l)],label.replace('_',' '),*(iv(f[l,'random',d,'full',label,k][0]) for k in ('exclusive_hits','exclusive_expected_hits','joint'))))
        lines+=['### Random outages, '+d+'-block feedback','']+tab(('Law','Change','Exclusive hits','Expected exclusive hits','Joint loss'),rows)
    lines+=['## Per-policy performance','']
    for l,z in product(LAWS,SCENARIOS):
        rows=[]
        for m,label in zip(MODES,LABELS):
            vals=[]
            for d in ('2','1'):
                sc=s[l,z,d,'full',m];dec=h[l,z,d,'full',m,'exclusive']
                vals.extend((f"{avg(dec,'hits'):.2f}",f"{avg(dec,'expected_hits'):.2f}",f"{avg(sc,'joint_per_hour'):.4f}",f"{avg(sc,'conditional_per_discordant'):.4f}",f"{avg(sc,'coarsened_per_hour'):.4f}"))
            rows.append((label,*vals))
        lines+=['### '+TITLES[LAWS.index(l)]+', '+MASK_LABELS[SCENARIOS.index(z)].lower(),'']+tab(('Policy','Hits d2','Expected hits d2','Joint / hour d2','Cond. / discordant d2','Feedback / hour d2','Hits d1','Expected hits d1','Joint / hour d1','Cond. / discordant d1','Feedback / hour d1'),rows)
    lines+=['## Heterogeneous law, random outages','']
    rows=[]
    for d in ('2','1'):
        for w in ('stable','early','late','full'):
            dec=h['hetero','random',d,w,'oo','exclusive'];vals=[]
            for k in ('common_assignment','flipped_direction','different_selected_hours','hits_shared_switch','hits_added_hour','hits_removed_hour'):vals.append(f'{avg(dec,k):.2f}')
            rows.append((d,w,iv(e['hetero','random',d,w,'oo','cc','exclusive_hits'][0]),*vals))
    lines+=tab(('Delay','Window','Exclusive hit gain','Same assignments','Flipped directions','New hours','Gain on shared hours','Hits on new hours','Hits on dropped hours'),rows)
    rows=[]
    for l,z in product(LAWS,SCENARIOS):
        v=b[l,z,'2','full','exclusive_hits','released_bits'];w=b[l,z,'2','full','exclusive_hits','known_mask_rule']
        rows.append((TITLES[LAWS.index(l)],MASK_LABELS[SCENARIOS.index(z)],f"{avg(v,'latent'):.2f}",
                     f"[{avg(v,'low'):.2f}, {avg(v,'high'):.2f}]",f"[{avg(w,'low'):.2f}, {avg(w,'high'):.2f}]"))
    lines+=['## Which hit differences can the feedback identify?','',
        'The latent contrast is known in the simulation. The next two columns are means of sharp per-seed endpoints for fixed schedules, first using only the reported bits and then also the deterministic mask rule and its hash. These are completion bounds.','']+tab(('Law','Feedback','Latent difference','From released readings','Also using mask rule'),rows)
    rows=[]
    for l,z in product(LAWS,[v for v in SCENARIOS if v!='complete']):
        rows.append((TITLES[LAWS.index(l)],MASK_LABELS[SCENARIOS.index(z)],*(iv(av[l,z,'2','full',m,'exclusive_hits'][0]) for m in ('cc','oo','bank_cc','bank_oo'))))
    lines+=['## Losing a meter under two-block feedback','',
        'Each difference compares a policy under the named outage with the same policy under complete feedback on identical latent hours.','']+tab(('Law','Outage','Complete tree','Observed tree','Complete bank','Observed bank'),rows)
    lines+=['[All within-scenario paired comparisons](paired_intervals.csv) · [Latent and coarsened scores](seed_scores.csv) · [Mask strata](mask_strata.csv.gz) · [Availability comparisons](availability_comparisons.csv) · [Selected directions and hours](issued_schedules.npz)']
    (OUT/'tables.md').write_text('\n'.join(lines)+'\n')


if __name__=='__main__':main()
