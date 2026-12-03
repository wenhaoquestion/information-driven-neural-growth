"""Read observed and conditional loss, service and fresh decisions from issued forecasts."""
import csv
from itertools import combinations
import json
from pathlib import Path
from statistics import median
import math
import random

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / 'results'
WARM, CHANGE, END = 24, 56, 216
MODES = ('base', 'warm_anchor', 'warm_two', 'immediate', 'bank', 'single', 'protected')
CLOCKS = (2, 1)
NAMES = {'add_cd': 'Add −CD', 'replace_cd': 'Replace with −CD', 'reverse_ab': 'Reverse AB',
         'remove_ab': 'Remove AB', 'stationary': 'Keep +AB'}
PAIRS = list(combinations(range(12), 2))
WINDOWS = {'full': slice(WARM, END), 'before_change': slice(WARM, CHANGE), 'after_change': slice(CHANGE, END)}


def write_csv(name, rows):
    with (OUT / name).open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)


def table(header, rows):
    return '\n'.join('| ' + ' | '.join(map(str, r)) + ' |' for r in [header, ['---']*len(header), *rows])


def pair(values):
    v = np.asarray(values)
    delta = float(np.mean(v))
    radius = float(1.96 * np.std(v, ddof=1) / math.sqrt(len(v)))
    return dict(mean=delta, lower=delta-radius, upper=delta+radius,
                lower_loss=int((v < -1e-8).sum()), tied=int((abs(v) <= 1e-8).sum()),
                higher_loss=int((v > 1e-8).sum()))


def terms(seed, law):
    order = list(range(12))
    random.Random(seed + 1_000_000).shuffle(order)
    ab = PAIRS.index(tuple(sorted(order[1:3]))) * 4
    cd = PAIRS.index(tuple(sorted(order[3:5]))) * 4
    future = {'add_cd': (ab+4, cd+1), 'replace_cd': (cd+1,), 'reverse_ab': (ab+1,),
              'remove_ab': (), 'stationary': (ab+4,)}
    return ab+4, future[law]


def block_metrics(v):
    hits = np.flatnonzero(v)
    return len(hits), int(hits[0]) if len(hits) else None


def structural(seed, law, delay, mode, a, active):
    ab, target = terms(seed, law)
    states = [set(map(int, row[row > 0])) for row in active]
    after = states[CHANGE:]
    both = np.array([r == set(target) for r in after])
    components = list(target)
    full_n, first_full = block_metrics(both)
    row = dict(law=law, delay=delay, seed=seed, policy=mode, common_A=a, true_warm_id=ab,
               anchor_correct=a == ab, changed_true_ids=','.join(map(str,target)),
               warm_law_blocks=sum(v == {ab} for v in states[WARM:CHANGE]),
               complete_law_blocks=full_n, changed_blocks=len(after), lag_to_complete=first_full,
               complete_censored=first_full is None, complete_at_end=bool(both[-1]),
               mean_active_postchange=np.mean([len(v) for v in after]),
               first_case_scored_block=1, change_scored_block=CHANGE-WARM+1)
    for i in (0, 1):
        term = components[i] if i < len(components) else None
        n, lag = block_metrics(np.array([term in v for v in after]))
        prefix = 'term_' + str(i+1) + '_'
        row.update({prefix+'id':term, prefix+'blocks':n if term is not None else None,
                    prefix+'lag':lag, prefix+'censored':(lag is None) if term is not None else None})
    return row


def review_rows(law, delay, seed, mode, a, p, shadow, nominee, occupant, valid, y):
    installed = {}
    reviews = []
    for t in range(WARM, END):
        n = int(nominee[t])
        if n < 0:
            continue
        good = valid[t]
        served, trial, labels = p[t,good], shadow[t,good], y[t,good]
        inc_loss = -float(np.log(np.where(labels == 1, served, 1-served)).sum())
        sub_loss = -float(np.log(np.where(labels == 1, trial, 1-trial)).sum())
        gain = inc_loss-sub_loss
        qualifies = bool(good.any() and gain >= math.log(10))
        r = t+delay
        before = int(occupant[t])
        after = qualifies and r < END
        if after:
            installed[r] = n
            assert before != n and int(occupant[r-1]) == before
        action = ('fill' if before == 0 else 'delete' if n == 0 else 'swap') if after else None
        full_tie = bool(np.max(np.abs(p[t]-shadow[t]), initial=0) <= 1e-12)
        reviews.append(dict(law=law, delay=delay, seed=seed, policy=mode, common_A=a, origin=t,
            due=r, served_occupant=before, nominee=n, valid_cases=int(good.sum()), incumbent_loss=inc_loss,
            challenger_loss=sub_loss, improvement=gain, same_forecast_at_1e_12=full_tie,
            qualified=qualifies, terminal=r>=END, installed=after, action=action))
    actual = {t:int(occupant[t]) for t in range(WARM+1, END) if occupant[t] != occupant[t-1]}
    assert installed == actual, (law, seed, delay, mode, installed, actual)
    return reviews


def main():
    loss_rows, contrast_rows, occupancy, reviews, actions = [], [], [], [], []
    summary = {}
    for law in NAMES:
        totals = {d:[] for d in CLOCKS}
        with np.load(OUT / (law+'.npz'), allow_pickle=False) as pack:
            for seed in range(91300,91324):
                def field(name):
                    return pack[f'seed_{seed}_{name}']
                p, y, valid = field('probabilities'), field('labels'), field('valid').astype(bool)
                true_p = field('true_probabilities')
                ids, occupants = field('active_ids'), field('occupant_ids')
                a_ids = field('anchor_ids')
                nominees, shadow = field('nominee_ids'), field('shadow_probabilities')
                assert p.shape == (2,len(MODES),END,64) and valid[WARM:].sum() == 12288
                assert np.all((p>0)&(p<1)) and (true_p.shape == valid.shape)
                cond = -(true_p*np.log(p)+(1-true_p)*np.log1p(-p))
                np.testing.assert_allclose(cond,field('expected_losses'),atol=1e-12,rtol=0)
                actual = -np.where(y==1,np.log(p),np.log1p(-p))
                for k, delay in enumerate(CLOCKS):
                    a = int(a_ids[k,MODES.index('protected'),WARM])
                    block_loss = np.stack([np.where(valid,v[k],0).sum(axis=-1) for v in (actual,cond)],axis=-1)
                    full = block_loss[:,WARM:].sum(axis=1)
                    totals[delay].append(full)
                    for m,mode in enumerate(MODES):
                        for window,sl in WINDOWS.items():
                            score = block_loss[m,sl].sum(axis=0)
                            loss_rows.append(dict(law=law,delay=delay,seed=seed,policy=mode,window=window,
                                blocks=sl.stop-sl.start,valid_cases=int(valid[sl].sum()),observed_loss=score[0],expected_loss=score[1]))
                        if mode != 'protected':
                            v=full[-1]-full[m]
                            contrast_rows.append(dict(law=law,delay=delay,seed=seed,comparator=mode,
                                observed_protected_minus_comparator=v[0],expected_protected_minus_comparator=v[1]))
                        if mode != 'bank':
                            occupancy.append(structural(seed,law,delay,mode,a,ids[k,m]))
                        for thr in (.2,.5,.8):
                            mask=valid[WARM:]; pos=y[WARM:]==1; pred=p[k,m,WARM:]>=thr
                            actions.append(dict(law=law,delay=delay,seed=seed,policy=mode,threshold=thr,
                                valid=int(mask.sum()),positives=int((pos&mask).sum()),negatives=int((~pos&mask).sum()),
                                hits=int((pred&pos&mask).sum()),misses=int((~pred&pos&mask).sum()),
                                false_alarms=int((pred&~pos&mask).sum()),correct_negatives=int((~pred&~pos&mask).sum())))
                    for j,mode in enumerate(('single','protected')):
                        m=MODES.index(mode)
                        reviews.extend(review_rows(law,delay,seed,mode,a,p[k,m],shadow[k,j],nominees[k,j],occupants[k,m],valid,y))
        group = {}
        for delay in CLOCKS:
            ar = np.stack(totals[delay])
            estimates = {}
            for h,name in enumerate(('observed','expected')):
                estimates[name] = dict(mean_loss={mode:float(ar[:,m,h].mean()) for m,mode in enumerate(MODES)},
                    protected_minus={mode:pair(ar[:,-1,h]-ar[:,m,h]) for m,mode in enumerate(MODES[:-1])})
            estimates['occupancy'] = {}
            for mode in (m for m in MODES if m!='bank'):
                rows = [r for r in occupancy if (r['law'],r['delay'],r['policy']) == (law,delay,mode)]
                reached = [r['lag_to_complete'] for r in rows if r['lag_to_complete'] is not None]
                estimates['occupancy'][mode] = dict(correct_A=sum(r['anchor_correct'] for r in rows),reached=len(reached),
                    censored=len(rows)-len(reached),median_lag=median(reached) if reached else None,
                    blocks_complete=sum(r['complete_law_blocks'] for r in rows),at_end=sum(r['complete_at_end'] for r in rows))
            group[str(delay)] = estimates
        summary[law]=group
    write_csv('seed_outcomes.csv',loss_rows)
    write_csv('seed_contrasts.csv',contrast_rows)
    write_csv('seed_occupancy.csv',occupancy)
    write_csv('seed_actions.csv',actions)
    write_csv('reviews.csv',reviews)
    (OUT/'ledger_summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
    parts=['# Controlled scores and time to service',
           'All scores are cumulative nats per seed over 192 blocks (12,288 valid cases). Each law uses the same 24 seeds. Intervals use the paired mean difference ± 1.96 seed standard errors. Conditional expected loss averages over the possible labels given the actual issued inputs and model history.']
    for d,clock in ((2,'Delayed'),(1,'Prompt')):
        parts.append('## '+clock+' release')
        for typ in ('observed','expected'):
            parts += ['### '+('Observed loss' if typ=='observed' else 'Conditional expected loss'),
                table(['Arm',*NAMES.values()],[[m,*[f"{summary[l][str(d)][typ]['mean_loss'][m]:.2f}" for l in NAMES]] for m in MODES]),
                table(['Protected minus',*NAMES.values()],[[m,*[format_contrast(summary[l][str(d)][typ]['protected_minus'][m]) for l in NAMES]] for m in MODES[:-1]])]
        rows=[]
        for l in NAMES:
            for m,r in summary[l][str(d)]['occupancy'].items():
                rows.append([NAMES[l],m,r['reached'],r['censored'],r['median_lag'] if r['reached'] else '—',r['blocks_complete'],r['at_end']])
        parts += ['### Exact post-change law in service',table(['Law','Arm','Reached / 24','Censored','Median lag among hits','Exact blocks / 3,840','Exact at end / 24'],rows)]
    parts += ['Term IDs preserve the original full dictionary. Structural recovery requires exactly the signed coefficients of the changed law. Recovery of an empty law requires serving the uncorrected base alone. Lag zero denotes service on the first changed issue. Censored seeds retain all their exposure. The bank serves a mixture on every scored issue and its predictive loss appears alongside all other policies. The structural table covers policies with a discrete served path.']
    (OUT/'tables.md').write_text('\n\n'.join(parts)+'\n')
    print(len(loss_rows),'loss rows;',len(occupancy),'structural rows;',len(reviews),'fresh reviews;',len(actions),'action rows')


def format_contrast(out):
    return f"{out['mean']:+.2f} [{out['lower']:+.2f}, {out['upper']:+.2f}]"


if __name__=='__main__':
    main()
