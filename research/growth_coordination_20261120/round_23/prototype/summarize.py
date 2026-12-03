"""Reprice the original endpoints and summarize contributions from all archived switches."""
from collections import Counter, defaultdict
import gzip
import hashlib
import json

import numpy as np

from analysis_common import CONDITIONS, ORIGINAL, OUT, SEEDS, WINDOWS, estimate, rows, write

ORDERS = ('G_prefix', 'U_prefix')
METRICS = ('held_zero', 'held_one', 'held', 'expected_zero', 'expected_one', 'expected',
           'all_zero', 'all_one', 'all', 'all_expected_zero', 'all_expected_one', 'all_expected')
SEGMENTS = ('first3', 'later', 'total', 'later_minus_first3')
HEADS = ('unguarded', 'guarded')
N = 192


def key(row):
    return row['law'], int(row['delay']), int(row['seed']), row['order']


def label(key):
    law, delay, seed, order = key
    return dict(law=law, delay=delay, seed=seed, order=order)


def sign(value):
    return int(value > 1e-8) - int(value < -1e-8)


def read_endpoints():
    """Direct class pricing and endpoint digests from R22, with no switched model imports."""
    manifest = json.loads((ORIGINAL/'results/controlled.json').read_text())
    endpoints = {}
    for law, delay in CONDITIONS:
        path = ORIGINAL/'results'/manifest['conditions'][law+'_permanent']['archive']
        ci = manifest['delays'].index(delay)
        with np.load(path) as archive:
            for seed in SEEDS:
                prefix = f'seed_{seed}_'
                extract = lambda name: archive[prefix+name]
                y = extract('labels')[24:, :, 0].astype(bool)
                true = extract('true_a')[24:]
                held = extract('assessment_mask')[24:].astype(bool)
                mode_ids = [manifest['policies'].index(name) for name in HEADS]
                probs = extract('a_probabilities')[ci, mode_ids, 24:]
                digests = extract('forecast_hash')[ci, mode_ids, 24:]
                loss0 = -np.log1p(-probs)
                loss1 = -np.log(probs)
                components = []
                for mask in (held, np.ones_like(held)):
                    for pos, neg in ((y, ~y), (true, 1-true)):
                        zeros = (loss0*(neg*mask)).sum(axis=-1)
                        ones = (loss1*(pos*mask)).sum(axis=-1)
                        components.extend((zeros, ones, zeros+ones))
                losses = np.stack(components, axis=-1)
                frame = dict(held_n=int(held.sum()), held_zero_n=int((held & ~y).sum()),
                             held_one_n=int((held & y).sum()), all_n=int(y.size))
                dig = [hashlib.sha256(np.ascontiguousarray(v)).hexdigest() for v in digests]
                endpoints[law, delay, seed] = losses, frame, dig
    return endpoints


def main():
    endpoints = read_endpoints()
    seeds = {key(row): row for row in rows(OUT/'controlled_seeds.csv')}
    all_keys = [(l,d,s,o) for l,d in CONDITIONS for s in SEEDS for o in ORDERS]
    assert set(all_keys) == set(seeds)
    switch_entries = defaultdict(dict)
    kinds = defaultdict(Counter)
    effects = defaultdict(lambda: np.zeros((2, len(METRICS))))
    later_actions = defaultdict(list)
    for row in rows(OUT/'controlled_switches.csv.gz'):
        k = key(row)
        t = int(row['switch_issue'])
        assert t not in switch_entries[k] and 24 <= t < 216
        changed = int(row['changed']) if row['changed'] not in ('True','False') else int(row['changed']=='True')
        switch_entries[k][t] = changed
        role = row['g_role'] if changed else 'unchanged'
        group = (*k,role)
        count = kinds[group]
        count['opportunities'] += 1
        if changed:
            assert row['u_role'] == 'T' and role in ('P','I')
            for m, field in enumerate(METRICS):
                effects[group][0,m] += float(row['first3_'+field+'_gain'])
                effects[group][1,m] += float(row['later_'+field+'_gain'])
            near = sign(float(row['first3_held_gain']))
            full = sign(float(row['total_held_gain']))
            count['near_positive_full_negative'] += int(near==1 and full==-1)
            count['near_negative_full_positive'] += int(near==-1 and full==1)
            count['zero_near_nonzero_full'] += int(near==0 and full!=0)
            count['total_better'] += int(full==1)
            count['total_worse'] += int(full==-1)
            count['total_tied'] += int(full==0)
            count['branches_with_later_changed_search'] += int(bool(row['first_later_changed_search']))
            count['branches_with_later_changed_forecast'] += int(bool(row['first_later_changed_forecast']))
            for name in ('first_later_changed_search','first_later_changed_forecast','last_changed_forecast'):
                if row[name]:later_actions[group,name].append(int(row[name])-t+1)
        else:
            assert abs(float(row['total_held_gain'])) < 1e-10
    shape=(N,2,len(METRICS))
    target = {k: np.zeros(shape) for k in all_keys}
    source = {k: np.zeros(shape) for k in all_keys}
    horizon = {k: np.zeros((N,len(METRICS))) for k in all_keys}
    seen = Counter()
    for row in rows(OUT/'controlled_horizons.csv.gz'):
        k=key(row);t=int(row['switch_issue']);j=int(row['target_issue']);h=int(row['horizon'])
        assert switch_entries[k][t] and 24 <= t <= j < 216 and h == j-t+1
        assert seen[k,t] == h-1
        seen[k,t]+=1
        gain=np.array([float(row[m+'_gain']) for m in METRICS])
        assert np.allclose(gain[2::3],gain[0::3]+gain[1::3],atol=1e-9,rtol=0)
        later=int(h>3)
        target[k][j-24,later]+=gain
        source[k][t-24,later]+=gain
        horizon[k][h-1]+=gain
    phases=[];summaries=[];profiles=[];role_totals=[];max_target_error=0.;max_native_error=0.
    phase_values=defaultdict(list);sample_count=0
    for k in all_keys:
        row=seeds[k];loss,frame,dig=endpoints[k[:3]]
        assert switch_entries[k].keys()==set(range(24,216))
        for t,changed in switch_entries[k].items():assert seen[k,t]==(216-t if changed else 0)
        assert [row[x+'_sha256'] for x in HEADS]==dig
        assert all(int(row[field])==v for field,v in frame.items())
        native=loss[0]-loss[1];sample_count+=N
        err=float(abs(target[k].sum(axis=1)-native).max());max_target_error=max(max_target_error,err)
        assert err<1e-8,(k,err)
        for mi,metric in enumerate(METRICS):
            for i,model in enumerate(HEADS):
                e=abs(float(row[f'{model}_{metric}_loss'])-loss[i,:,mi].sum())
                max_native_error=max(max_native_error,float(e))
                assert e<1e-8,(k,metric,e)
        for axis, data in (('target',target[k]),('switch',source[k])):
            for window,(a,b) in WINDOWS.items():
                s=data[a-24:b-24].sum(axis=0)
                parts=np.stack((s[0],s[1],s[0]+s[1],s[1]-s[0]))
                case=dict(**label(k),axis=axis,window=window)
                for ei,name in enumerate(SEGMENTS):
                    for mi,met in enumerate(METRICS):
                        case[name+'_'+met]=parts[ei,mi]
                        if window=='full':
                            assert abs(parts[ei,mi]-float(row[name+'_'+met+'_gain']))<1e-8
                phases.append(case)
                phase_values[k[:2]+(k[3],axis,window)].append(parts)
        for role in ('P','I','unchanged'):
            group=(*k,role);c=kinds[group];es=effects[group]
            item=dict(**label(k),guarded_choice=role)
            for f in ('opportunities','near_positive_full_negative','near_negative_full_positive','zero_near_nonzero_full',
                      'total_better','total_worse','total_tied','branches_with_later_changed_search','branches_with_later_changed_forecast'):
                item[f]=c[f]
            for name in ('first_later_changed_search','first_later_changed_forecast','last_changed_forecast'):
                obs=later_actions[group,name];item[name+'_horizon_sum']=sum(obs);item[name+'_n']=len(obs)
            for ei,seg in enumerate(('first3','later')):
                for mi,met in enumerate(METRICS):item[seg+'_'+met]=es[ei,mi]
            role_totals.append(item)
    for (l,d,o,axis,window),values in phase_values.items():
        arr=np.array(values)
        for ei,seg in enumerate(SEGMENTS):
            for mi,met in enumerate(METRICS):
                summaries.append(dict(law=l,delay=d,order=o,axis=axis,window=window,segment=seg,metric=met,
                                      **estimate(arr[:,ei,mi])))
    for l,d in CONDITIONS:
        for o in ORDERS:
            arr=np.stack([horizon[l,d,s,o] for s in SEEDS])
            for j in range(N):
                for mi,metric in enumerate(METRICS):
                    profiles.append(dict(law=l,delay=d,order=o,horizon=j+1,metric=metric,
                                         **estimate(arr[:,j,mi])))
    write(OUT/'seed_windows.csv',phases);write(OUT/'attribution_intervals.csv',summaries)
    write(OUT/'horizon_intervals.csv',profiles);write(OUT/'choice_effects.csv',role_totals)
    check=dict(status='PASS',original_curve_hashes_checked=len(endpoints)*2,issue_by_order_targets=sample_count,
               compared_metrics_per_issue=len(METRICS),maximum_target_telescope_error=max_target_error,
               maximum_original_absolute_seed_loss_error=max_native_error,seed_window_rows=len(phases),
               horizon_interval_rows=len(profiles),phase_interval_rows=len(summaries))
    (OUT/'endpoint_verification.json').write_text(json.dumps(check,indent=2)+'\n')


if __name__=='__main__':main()
