"""Score the predeclared R11 state decomposition from sealed probabilities and gate records."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path
import statistics

import numpy as np


HERE = Path(__file__).resolve().parent
RELEASE = HERE.parent/'prototype'/'results'
PLAN_SHA = '9e627c6511e5ae52407ba2a6e8a7697ed8e8455a6237f28d85b81dbf0452ce73'
SEEDS = list(range(91100, 91124))
LAWS = ('strong_disjoint', 'weak_disjoint', 'linear_c', 'reverse_ab', 'stationary')
COMPARATORS = ('rank2', 'blind', 'explicit', 'rank1')


def digest(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def partition(visit, horizon):
    """One-based closing label. An end-of-horizon birth has zero installed exposure."""
    if visit is None:
        pre, after, never = slice(0, 0), slice(0, 0), slice(0, horizon)
    else:
        assert 1 <= visit <= horizon
        pre, after, never = slice(0, visit), slice(visit, horizon), slice(0, 0)
    return dict(whole=slice(0, horizon), uninstalled=slice(0, horizon if visit is None else visit),
                through_birth=pre, installed=after, never_born=never)


def boundary_check():
    for birth, expected in [(None, (0, 0, 4)), (1, (1, 3, 0)), (4, (4, 0, 0))]:
        parts = partition(birth, 4)
        for key,n in zip(('through_birth', 'installed', 'never_born'), expected, strict=True):
            assert len(range(4)[parts[key]]) == n
        assert expected[0]+expected[1]+expected[2] == 4


def summarize(parts):
    deltas = [p['delta_nats'] for p in parts]
    rows = sum(p['visits'] for p in parts)
    active = sum(p['visits'] > 0 for p in parts)
    mean = statistics.mean(deltas)
    margin = 1.96 * statistics.stdev(deltas) / len(deltas)**.5 if len(deltas)>1 else None
    return dict(total_seeds=len(parts), exposed_seeds=active, visits=rows, pooled_nats=sum(deltas),
                mean_per_seed_nats=mean, mc95_all_seeds=[mean-margin,mean+margin] if margin is not None else None,
                mean_per_exposed_seed_nats=sum(deltas)/active if active else None,
                nats_per_1000_exposed_visits=1000*sum(deltas)/rows if rows else None,
                wins_ties_losses=[sum(d<-1e-8 for d in deltas),sum(abs(d)<=1e-8 for d in deltas),
                                  sum(d>1e-8 for d in deltas)])


def audit_seed(ledger, row, modes, law, warm, horizon, onset):
    prefix = f"seed_{row['seed']}_"
    y = ledger[prefix+'labels'][warm:].astype(bool)
    forecasts = ledger[prefix+'probabilities']
    assert forecasts.shape == (len(modes), horizon) and len(y) == horizon
    assert np.all((forecasts>0)&(forecasts<1))
    selected = forecasts[modes.index('selected')]
    self_loss = np.where(y, -np.log(selected), -np.log1p(-selected))
    event = row['search']['selected']['birth']
    b = event['route_visit'] if event else None
    event_pair = sorted(event['pair']) if event else None
    ids = row['coordinates']
    is_ab = event_pair == sorted([ids['A'], ids['B']])
    is_cd = event_pair == sorted([ids['C'], ids['D']])
    pre_onset = b is not None and b < onset
    qualifies = b is not None and b >= onset and law in LAWS[:2] and is_cd
    segments = partition(b, horizon)
    out = {}
    for comparator in COMPARATORS:
        ref = forecasts[modes.index(comparator)]
        diff = self_loss - np.where(y,-np.log(ref),-np.log1p(-ref))
        part = {}
        for stage,span in segments.items():
            if comparator!='rank2' and stage not in ('whole','uninstalled','installed'):
                continue
            part[stage] = dict(visits=len(y[span]),delta_nats=float(diff[span].sum()))
        assert abs(part['whole']['delta_nats']-part['installed']['delta_nats']-part['uninstalled']['delta_nats'])<1e-9
        reference = row['contrasts'][f'selected_minus_{comparator}']['loss']['all']
        assert abs(part['whole']['delta_nats']-reference)<1e-8
        if comparator=='rank2':
            assert abs(part['uninstalled']['delta_nats']-part['through_birth']['delta_nats']-part['never_born']['delta_nats'])<1e-9
        else:
            prefix_rows = min(horizon,b+1) if b is not None else horizon
            assert np.array_equal(selected[:prefix_rows], ref[:prefix_rows])
            assert part['uninstalled']['delta_nats']==0
        out[comparator] = part
    return dict(seed=row['seed'],birth_visit=b,pair=event_pair,pair_is_ab=is_ab,pair_is_cd=is_cd,
                pre_onset_birth=pre_onset,post_onset_new_cd=qualifies,contrasts=out)


def main():
    boundary_check()
    assert digest(HERE/'attribution_protocol.md') == PLAN_SHA
    path = RELEASE/'controlled.json'
    raw = json.loads(path.read_text())
    assert raw['seeds']==SEEDS and tuple(raw['laws'])==LAWS
    assert (raw['warm'], raw['visits'], raw['onset']) == (384, 12288, 2049)
    summary, seed_results = {}, {}
    pre_events = None
    for law in LAWS:
        member = law+'.npz'
        assert digest(RELEASE/member) == raw['ledgers'][member]
        with np.load(RELEASE/member, allow_pickle=False) as ledger:
            rows = [audit_seed(ledger,row,raw['policies'],law,raw['warm'],raw['visits'],raw['onset'])
                    for row in raw['conditions'][law]['seeds']]
        assert [r['seed'] for r in rows]==SEEDS
        prefix = [(r['seed'],r['birth_visit'],r['pair']) for r in rows if r['pre_onset_birth']]
        assert pre_events is None or pre_events==prefix
        pre_events=prefix
        n = len(rows)
        born = sum(r['birth_visit'] is not None for r in rows)
        out = dict(seeds=n,born=born,never_born=n-born,pre_onset_births=len(prefix),
                   pre_onset_births_per_seeds=[len(prefix),n],pre_onset_births_per_births=[len(prefix),born],
                   pre_onset_confirmed_old_AB=sum(r['pre_onset_birth'] and r['pair_is_ab'] for r in rows),
                   qualifying_post_onset_cd=sum(r['post_onset_new_cd'] for r in rows),
                   at_risk_at_onset=n-len(prefix),births_with_no_followup=sum(r['birth_visit']==raw['visits'] for r in rows),
                   contrasts={})
        for comparator in COMPARATORS:
            stages = rows[0]['contrasts'][comparator]
            out['contrasts'][comparator]={key:summarize([r['contrasts'][comparator][key] for r in rows]) for key in stages}
        if law in LAWS[:2]:
            groups = {
                'pre_onset': [r for r in rows if r['pre_onset_birth']],
                'post_onset_cd': [r for r in rows if r['post_onset_new_cd']],
                'other_post_onset': [r for r in rows if r['birth_visit'] is not None
                                     and not r['pre_onset_birth'] and not r['post_onset_new_cd']],
            }
            out['posthoc_installed_by_observed_gate']={
                name:{m:summarize([r['contrasts'][m]['installed'] for r in group])
                      for m in ('blind','explicit')} for name,group in groups.items() if group}
        summary[law], seed_results[law] = out,rows
    report = dict(protocol_sha256=PLAN_SHA,release_sha256=digest(path),ledger_sha256=raw['ledgers'],
                  methods='All differences are selected minus comparator in natural log loss. Installed starts after the trigger label. Eventual-birth grouping is retrospective. Zero-exposure seeds contribute zero to per-seed means.',
                  unique_pre_onset_births=dict(n=len(pre_events),independent_seeds=len(SEEDS),records=pre_events),
                  laws=summary,seeds=seed_results)
    (HERE/'attribution_results.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    for law,d in summary.items():
        print(law, 'born', d['born'], 'pre-onset',d['pre_onset_births'], 'targeted-minus-dense stage means',
              {k:round(d['contrasts']['rank2'][k]['mean_per_seed_nats'],3) for k in ('through_birth','installed','never_born','whole')},
              'other installed means', {m:round(d['contrasts'][m]['installed']['mean_per_seed_nats'],3) for m in COMPARATORS[1:]})


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-boundaries',action='store_true')
    if parser.parse_args().check_boundaries:
        boundary_check()
        print('Verified no birth, first-label birth, and horizon-closing birth.')
    else:
        main()
