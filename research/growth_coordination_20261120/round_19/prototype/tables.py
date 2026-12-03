"""Human-readable original hit and loss results for every model, law and feedback clock."""
import csv
from collections import defaultdict
from statistics import mean

from analysis_common import *


def index(name,fields):
    result=defaultdict(list)
    with (OUT/name).open() as f:
        for row in csv.DictReader(f):result[tuple(row[k] for k in fields)].append(row)
    return result


def table(header,rows):
    return ['| '+' | '.join(header)+' |','| '+' | '.join('---' for _ in header)+' |',
            *('| '+' | '.join(map(str,row))+' |' for row in rows),'']


def avg(rows,key):
    return mean(float(r[key]) for r in rows)


def interval(row):
    return f"{float(row['mean']):+.2f} [{float(row['lo']):+.2f}, {float(row['hi']):+.2f}]"


def main():
    e=index('paired_intervals.csv',('law','delay','window','left','right','metric'))
    a=index('seed_decisions.csv',('law','delay','window','policy','schedule'));s=index('seed_scores.csv',('law','delay','window','policy'))
    lines=['# Exclusive-direction assignments and joint forecasts','',
        'Means use all 24 paired seeds. Each scored window contains 12,288 physical hours per seed and 1,152 assignments. Hit gains above zero and loss changes below zero favor the policy on the left. Intervals use 1.96 sample standard errors of the per-seed difference.','',
        '## Growing conditional tree minus conditional root refitting','']
    rows=[]
    for law,title in zip(LAWS,TITLES):
        for d in ('2','1'):
            def get(metric):return e[law,d,'full','conditional','root',metric][0]
            h=get('exclusive_hits')
            rows.append((title,d,interval(h),f"{h['higher']}/{h['tied']}/{h['lower']}",interval(get('exclusive_expected_hits')),
                         interval(get('base_hours_hits')),interval(get('busy_hits')),interval(get('joint'))))
    lines+=table(('Law','Delay','Exclusive hits','Gain / tie / loss','Expected exclusive hits','Hits on base hours','Busy hits','Joint NLL change'),rows)
    lines+=['## Primary change by phase','']
    for d in ('2','1'):
        rows=[]
        for w in ('full','stable','early','late','changed'):
            dec=a['hetero',d,w,'conditional','exclusive']
            rows.append((w,*(interval(e['hetero',d,w,'conditional','root',met][0]) for met in ['exclusive_hits','exclusive_expected_hits']),
                *(f'{avg(dec,c):.2f}' for c in ('common_assignment','flipped_direction','different_selected_hours','hits_shared_switch','hits_added_hour','hits_removed_hour'))))
        lines+=['### '+d+'-block feedback','']+table(('Window','Exclusive gain','Expected gain','Same assignments','Switched direction','New hours','Flip gain','Hits on new','Hits on dropped'),rows)
    for d in ('2','1'):
        lines+=['## All policy scores with '+d+'-block feedback','']
        for heading,typ,col in [('Realized exclusive hits','exclusive','hits'),('Expected exclusive hits','exclusive','expected_hits'),
                ('Realized hits on fixed base hours','base_hours','hits'),('Old busy-direction hits','busy','hits'),
                ('Joint loss, nats per intended hour',None,'joint_per_hour'),('Marginal loss, nats per intended hour',None,'marginal_per_hour'),
                ('Conditional loss, nats per discordant pair',None,'conditional_per_discordant')]:
            rows=[]
            for m,label in zip(MODES,LABELS):
                digits=2 if typ else 5
                rows.append((label,*(f'{avg(a[l,d,"full",m,typ] if typ else s[l,d,"full",m],col):.{digits}f}' for l in LAWS)))
            lines+=['### '+heading,'']+table(('Policy',*TITLES),rows)
    lines+=['## Outcome frequencies, coverage and feasible ceiling','',
        'Each state column is the mean number of physical hours per seed. The ceiling sums, per panel, the smaller of six and the actual number of discordant hours. Both-quiet and both-busy selected hours are misses for the exclusive objective. The opposite-only column counts selected misses where reversing the assigned direction would have succeeded.','']
    rows=[]
    for l,title in zip(LAWS,TITLES):
        sc=s[l,'2','full','conditional'];ac=a[l,'2','full','conditional','exclusive']
        rows.append((title,*(f'{avg(sc,col):,.1f}' for col in ('quiet','north_only','south_only','both')),
                    *(f'{avg(ac,col):,.1f}' for col in ('hits','hindsight_hits','opposite_only','both_busy','both_quiet','north'))))
    lines+=table(('Law','00','10','01','11','Hits','Ceiling','Opposite only','Both busy','Both quiet','N assignments'),rows)
    lines+=['[All paired endpoints](paired_intervals.csv) · [Seed scores](seed_scores.csv) · [Coverage, ties and attribution](seed_decisions.csv) · [Original selections](issued_schedules.npz)']
    (OUT/'tables.md').write_text('\n'.join(lines).replace('Each scored window contains','The full scored window contains')+'\n')


if __name__=='__main__':main()
