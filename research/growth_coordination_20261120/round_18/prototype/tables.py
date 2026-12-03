"""Publish full-window scores, budget sensitivity, endpoint service and allocation summaries."""
import csv
import gzip
import json
from collections import defaultdict
from statistics import mean

from scores import ARMS,BUDGETS,LABELS,LAWS,OUT,TITLES,WRAPS


def entries(file):
    with (OUT/(file+'.csv')).open() as f:yield from csv.DictReader(f)


def index(file,keys):
    groups=defaultdict(list)
    for row in entries(file):groups[tuple(row[k] for k in keys.split())].append(row)
    return groups


def table(header,rows):
    return ['| '+' | '.join(header)+' |','| '+' | '.join('---' for _ in header)+' |',
            *('| '+' | '.join(map(str,row))+' |' for row in rows),'']


def avg(rows,col):
    return mean(float(r[col]) for r in rows)


def num(value):
    return f'{float(value):,.2f}'


def interval(row):
    return f"{float(row['mean']):+.2f} [{float(row['lo']):+.2f}, {float(row['hi']):+.2f}]"


def main():
    scores=index('seed_scores','law delay window policy');est=index('paired_intervals','law delay window left right metric')
    ex=index('exposure','law delay window policy');capital=index('seed_frontier','law delay policy')
    ac=index('shift_intervals','law clock window policy metric');srv=index('endpoint_service','law delay window policy')
    parts=index('gain_support','law delay window policy partition');gates=index('seed_reviews','law delay window policy')
    lines=['# Controlled results','',
           'Each cell averages the same 24 seeds. The full scored window has 12,288 cases per seed. Intervals use 1.96 paired standard errors. Full-window loss contrasts below zero favor the policy on the left. Coverage differences above zero favor that policy.','','## Loss on the full held-out window','']
    for d in ('2','1'):
        for name in ('observed_loss','expected_loss'):
            lines += [f'### Delay {d}, '+('realized' if name=='observed_loss' else 'conditional expected')+' cumulative log loss','']
            lines+=table(('Model',*TITLES),[(LABELS[m],*(num(avg(scores[l,d,'full',m],name)) for l in LAWS)) for m in ARMS])
    lines+=['## Protected forecast against the fixed warm fitted reference','']
    rows=[]
    for l,title in zip(LAWS,TITLES):
        for d in ('2','1'):
            a,b=[est[l,d,'full','protected','reference',s][0] for s in ('observed','expected')]
            rows.append((title,d,interval(a),f"{a['lower']}/{a['tied']}/{a['higher']}",interval(b)))
    lines+=table(('Law','Delay','Realized difference [95% interval]','Lower / tied / higher','Expected difference [95% interval]'),rows)
    for d in ('2','1'):
        lines+= [f'### Replacement by phase, delay {d}','']
        lines+=table(('Scored phase','Realized protected − reference','Expected protected − reference'),
            [(w,*(interval(est['replace',d,w,'protected','reference',s][0]) for s in ('observed','expected'))) for w in ('stable','early','late','changed','full')])
    lines+=['## Exposure and funding','',
        'The average exposure on divergent panels pools materially different original panel pairs across seeds. Minimum free capital and maximum excess are extrema over individual paths. Maximum excess includes observed and still-possible adverse outcomes on pending rows. Final gain is fixed-reference loss minus protected loss.','']
    for d in ('2','1'):
        lines += [f'### Delay {d}','']
        rows=[]
        for l,title in zip(LAWS,TITLES):
            for m,B in BUDGETS.items():
                e=ex[l,d,'full',m];c=capital[l,d,m];den=sum(int(v['divergent']) for v in e)
                val=sum(float(v['lambda_sum_divergent']) for v in e)/den if den else 1
                rows.append((title,LABELS[m],f'{val:.4f}',num(avg(c,'cumulative_valid_gain')),
                    f"{min(float(v['minimum_free_capital']) for v in c):.3g}",num(max(B-float(v['minimum_guarantee_margin']) for v in c)),
                    num(avg(c,'discarded_gains'))))
        lines+=table(('Law','Policy','Mean λ on divergence','Mean terminal gain','Lowest free capital','Largest all-completion excess','Mean gains discarded'),rows)
    lines+=['## Endpoint fit, reviews and service','',
        'Proposal and reference share their initial warm state at both clocks. True residual service here requires physical identity. Signed amplitude and full-cube squared logit error are recorded per seed. Gate counts below are totals across all 24 seeds.','']
    rows=[]
    for l,title in zip(LAWS,TITLES):
        for d in ('2','1'):
            r,p=(srv[l,d,'changed',m] for m in ('reference','proposal'))
            g=gates[l,d,'full','proposal']
            rows.append((title,d,f"{avg(r,'target_matched_cases')/10240:.1%}",f"{avg(p,'target_matched_cases')/10240:.1%}",
                *(sum(int(v[k]) for v in g) for k in ('reviews','installed','installed_false','terminal_qualified','discarded_shadows'))))
    lines+=table(('Law','Delay','Fixed match after change','Proposal match after change','Nominations','Installs','False nonempty on install','Terminal crossings','Discarded shadow panels'),rows)
    lines+=['## Where the replacement gain came from','',
        'Within each of the three partitions the row counts sum to 12,288 and the gain sums to fixed minus protected. Support means the correct physical residual identity on the issued panel.','']
    rows=[]
    for d in ('2','1'):
        for part in ('proposal_above','proposal_below','equal_probability','equal_function','different_function','both_match_target',
                    'reference_only_matches','proposal_only_matches','neither_matches'):
            v=parts['replace',d,'full','protected',part]
            rows.append((d,part.replace('_',' '),num(avg(v,'cases')),num(avg(v,'observed_gain')),num(avg(v,'expected_gain'))))
    lines+=table(('Delay','Subset','Cases per seed','Observed gain','Expected gain'),rows)
    lines+=['## Consequences for the synthetic schedule','',
        'Every method selected three rows per 64-case panel, one row at most per two-row slot. Each seed therefore selected 576 rows during the scored window. The schedule comparison shares the initial tie order across methods.','']
    rows=[]
    for l,title in zip(LAWS,TITLES):
        for d in ('2','1'):
            for m in ('protected','proposal','bayes'):
                rows.append((title,d,LABELS[m],*(interval(ac[l,d,'full',m,k][0]) for k in ('different_schedules','covered_minus_reference','expected_minus_reference'))))
    lines+=table(('Law','Delay','Policy','Panels with changed selections','Additional covered events','Expected additional events'),rows)
    lines+=['[Original case archives](controlled.json) · [All paired intervals](paired_intervals.csv) · [Every protection prefix](capital_prefixes.csv.gz) · [Per-seed exposure](exposure.csv) · [Endpoint fit](endpoint_service.csv) · [Decisions and subsequent service](reviews.csv) · [Complete schedules](shift_schedules.npz)']
    (OUT/'tables.md').write_text('\n'.join(lines)+'\n')


if __name__=='__main__':main()
