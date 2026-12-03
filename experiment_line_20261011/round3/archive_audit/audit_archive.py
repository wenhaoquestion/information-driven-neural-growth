"""Read-only archive audit; hashes test artifacts without parsing predictions.

Run from any working directory with the project's existing Python environment.
Writes only beside this script. No model module is imported and no training or
predictive evaluation is performed. Metric values are deliberately not exported.
"""
from pathlib import Path
import collections
import csv
import hashlib
import json
import numpy as np

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def read(rel):
    return json.loads((ROOT / rel).read_text())


def verify_manifest(rel):
    path = ROOT / rel
    raw = read(rel)
    matches, missing, mismatch = [], [], []
    for name, expected in raw.items():
        target = path.parent / name
        if not target.is_file():
            missing.append(name)
        elif sha(target) == expected:
            matches.append(name)
        else:
            mismatch.append(name)
    return dict(path=rel, sha256=sha(path), entries=len(raw),
                matched=len(matches), missing=missing, mismatched=mismatch)


def common_metric_cost(width, d, n, c=10):
    forward = 2*n*(d*width+width*c)+n*(5*width+5*c)
    return 2*forward+n*(4*c+3)


def trials(folder):
    for path in sorted((ROOT / folder).glob('*.json')):
        # Reading summary/test/contributions would reveal unnecessary outcomes.
        if path.name in ['summary.json', 'freeze.json', 'completion.json',
                         'evaluation_lock.json', 'analysis_summary.json',
                         'contributions.json', 'test_metrics.json']:
            continue
        data = json.loads(path.read_text())
        if not isinstance(data, dict) or 'cost' not in data or 'seed' not in data:
            continue
        yield path, data


def extract(path, r, d, ndev, legacy=False):
    assert r['cost']['total_work'] == sum(r['cost']['work'].values())
    with np.load(path.with_suffix('.npz')) as arrays:
        assert arrays['p_w'].shape == (d,r['width'])
        assert arrays['p_b'].shape == (r['width'],)
        assert arrays['p_v'].shape == (r['width'],10)
        assert arrays['p_c'].shape == (10,)
        assert sum(arrays['p_'+k].size for k in ['b','c','v','w']) == r['params']
        assert sum(int(np.count_nonzero(arrays['p_'+k])) for k in ['b','c','v','w']) == r['nonzero_params']
        model_hash=hashlib.sha256(b''.join(np.ascontiguousarray(arrays['p_'+k]).tobytes()
                                         for k in ['b','c','v','w'])).hexdigest()
        assert model_hash == r['final_model_sha256']
    arm = r.get('arm', r['method'])
    if 'development_evaluation' in r:
        evaluation = r['development_evaluation']
        eval_work = evaluation['work']
        eval_seconds = evaluation.get('seconds')
        status = 'recorded'
    else:
        eval_work = common_metric_cost(r['width'], d, ndev)
        eval_seconds = None
        status = 'retrospective common-formula reconstruction; original run unchanged'
    common_ce = common_metric_cost(r['width'], d, ndev)
    assert eval_work == common_ce, (path, eval_work, common_ce)
    rec = dict(path=str(path.relative_to(ROOT)), arm=arm,
               seed=r['seed'], learning_rate=r['lr'], width=r['width'],
               allocated_parameters=r['params'], nonzero_parameters=r['nonzero_params'],
               learner_work=r['cost']['total_work'],
               structural_work=r.get('structural_work', sum(v for k,v in r['cost']['work'].items()
                   if k not in ['fit','initialization','monitor'])),
               development_scoring_work=eval_work,
               learner_plus_development_scoring_work=r['cost']['total_work']+eval_work,
               learner_seconds=r['learner_seconds'], development_scoring_seconds=eval_seconds,
               development_scoring_status=status,
               basis='round1 legacy training proxy' if legacy else 'round2 Stage B common training proxy',
               final_model_sha256=r['final_model_sha256'], raw_sha256=sha(path))
    assert r['params'] == (d+1)*r['width'] + (r['width']+1)*10
    return rec


def aggregate(rows):
    result = []
    for arm in sorted(set(x['arm'] for x in rows)):
        a = [x for x in rows if x['arm'] == arm]
        result.append(dict(arm=arm, trials=len(a), seeds=sorted(set(x['seed'] for x in a)),
            learning_rates=sorted(set(x['learning_rate'] for x in a)),
            learner_work=sum(x['learner_work'] for x in a),
            structural_work=sum(x['structural_work'] for x in a),
            development_scoring_work=sum(x['development_scoring_work'] for x in a),
            total_selection_work=sum(x['learner_plus_development_scoring_work'] for x in a),
            learner_seconds=sum(x['learner_seconds'] for x in a),
            development_scoring_seconds=(sum(x['development_scoring_seconds'] for x in a)
                if all(x['development_scoring_seconds'] is not None for x in a) else None),
            min_width=min(x['width'] for x in a),max_width=max(x['width'] for x in a)))
    return result


def main():
    manifests = [verify_manifest('SHA256SUMS.json'),
                 verify_manifest('round2/SHA256SUMS.json')]
    assert all(not m['missing'] and not m['mismatched'] for m in manifests)
    pend = []
    for seed in range(20112200, 20112208):
        for arm in ['cached','screened','grow_only']:
            p=ROOT/f'round2/results/transfer_pilot/{arm}_{seed}_lr0.01.json'
            pend.append(extract(p,json.loads(p.read_text()),16,1132))
    tuning=[]
    for folder in ['round2/results/transfer_development','round2/results/transfer_development_extension']:
        tuning.extend(extract(p,r,16,1132) for p,r in trials(folder))
    assert len(tuning)==56
    assert all(x['trials']==8 and x['learning_rates']==[.001,.003,.01,.03]
               and x['seeds']==[20112100,20112101] for x in aggregate(tuning))
    optical=[]
    for seed in range(10112000,10112006):
        for arm in ['adaptive_full','adaptive_grow','fixed_final','fixed_final_cost','fixed32']:
            p=ROOT/f'results/pilot/{arm}_{seed}.json'
            optical.append(extract(p,json.loads(p.read_text()),64,580,legacy=True))
    optical_tuning=[]
    for folder in ['results/development','results/development_low']:
        optical_tuning.extend(extract(p,r,64,580,legacy=True) for p,r in trials(folder))
    assert len(optical_tuning)==70
    assert all(x['trials']==10 and x['learning_rates']==[.0003,.001,.003,.01,.03]
               and x['seeds']==[10111000,10111001] for x in aggregate(optical_tuning))
    round2_optical=[]
    for p,r in trials('round2/results/development'):
        round2_optical.append(extract(p,r,64,580))
    split1=read('data/split.json');split2=read('round2/configs/optical_split.json')
    assert split2['parts']==[split1[k] for k in ['fit_ids','structure_ids','development_ids']]
    stage_a=[]
    for seed in range(10112000,10112006):
        legacy=read(f'results/pilot/adaptive_full_{seed}.json')
        for mode in ['original','cached']:
            rel=f'round2/stage_a/raw/adaptive_full_{seed}_{mode}_regression.json';r=read(rel)
            assert r['final_model_sha256']==legacy['final_model_sha256']
            stage_a.append(dict(path=rel,seed=seed,mode=mode,width=r['width'],
                work=r['cost']['total_work'],learner_seconds=r['learner_seconds'],
                hash_matches_round1=True,basis='Stage A basis; excludes Stage B candidate-validation/monitor corrections'))
    widths_by_arm={a:sorted(set(x['width']for x in pend if x['arm']==a))
                   for a in ['cached','screened','grow_only']}
    dependencies=[]
    for seed in range(20112200,20112208):
        same=[x for x in pend if x['seed']==seed]
        for w in sorted(set(x['width']for x in same)):
            dependencies.append(dict(seed=seed,width=w,
                dynamic_sources=[x['arm']for x in same if x['width']==w]))
    results=dict(scope='Archive metadata, shapes and costs only; no new training, predictions, or test-outcome selection.',
        manifests=manifests,pendigits_pilot=pend,pendigits_tuning_trials=tuning,
        pendigits_tuning_totals_by_arm=aggregate(tuning),
        pendigits_widths_by_arm=widths_by_arm,
        pendigits_distinct_widths=sorted(set(x['width']for x in pend)),
        pendigits_unique_seed_width_scratch_dependencies=dependencies,
        optical_round1_pilot=optical,optical_round1_tuning_trials=optical_tuning,
        optical_round1_tuning_totals_by_arm=aggregate(optical_tuning),
        optical_round2_development=round2_optical,
        optical_stage_a_reproduction=stage_a,
        optical_split_ids_exactly_equal_round1_round2=True,
        selected_pendigits_rates={k:v['lr']for k,v in read('round2/configs/selected_transfer_rates.json').items()},
        selected_optical_rates={k:v['lr']for k,v in read('configs/selected_learning_rates.json').items()})
    scratch_estimates=[]
    for w in results['pendigits_distinct_widths']:
        # Exact affine proxy for unchanged fixed model,60epochs,5242fit,
        # 1120structure,1132development,128batch; no parameters trained.
        train=57435576*w+51256240
        dev=129048*w+161876
        scratch_estimates.append(dict(width=w,sixty_epoch_learner_work=train,
            development_score_work=dev,one_trial_total=train+dev,
            eight_trial_total=8*(train+dev)))
    # Verify the affine formula against all archived fixed8/fixed32 trials.
    assert all(x['learner_work']==57435576*x['width']+51256240
               for x in tuning if x['arm'] in ['fixed8','fixed32'])
    single={x['width']:x['one_trial_total']for x in scratch_estimates}
    results['analytical_scratch_cost_scenarios']={
        'status':'Resource arithmetic only; not executed experiments or selected settings. Assumes unchanged round2 fixed-model implementation, split and60epochs.',
        'training_proxy_formula':'57435576*width + 51256240',
        'development_metric_proxy_formula':'129048*width + 161876',
        'per_width':scratch_estimates,
        'six_widths_times_four_rates_times_two_seeds_trials':48,
        'six_widths_times_eight_trials_work':sum(x['eight_trial_total']for x in scratch_estimates),
        'sixteen_unique_seed_width_final_fits_work':sum(single[x['width']]for x in dependencies)}
    couplings=[]
    for seed in range(10112000,10112006):
        full=next(x for x in optical if x['arm']=='adaptive_full'and x['seed']==seed)
        grow=next(x for x in optical if x['arm']=='adaptive_grow'and x['seed']==seed)
        scratch=next(x for x in optical if x['arm']=='fixed_final'and x['seed']==seed)
        assert full['width']==scratch['width']
        couplings.append(dict(seed=seed,full_width=full['width'],grow_width=grow['width'],
            existing_fixed_final_width=scratch['width'],
            grow_pair_already_same_width=full['width']==grow['width']))
    results['optical_existing_scratch_couplings']=couplings
    results['array_integrity']='For all188 extracted runs: model hash, dense tensor shapes, allocated and nonzero counts checked directly against NPZ arrays.'
    (OUT/'ARCHIVE_AUDIT.json').write_text(json.dumps(results,indent=2)+'\n')
    for name,rows in [('pendigits_pilot_width_costs.csv',pend),
                      ('pendigits_tuning_costs.csv',tuning),
                      ('pendigits_tuning_totals.csv',aggregate(tuning)),
                      ('optical_pilot_width_costs.csv',optical),
                      ('optical_tuning_totals.csv',aggregate(optical_tuning))]:
        with (OUT/name).open('w',newline='')as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    print(json.dumps(dict(manifests=manifests,pendigits_widths=widths_by_arm,
        all_widths=results['pendigits_distinct_widths'],unique_seed_width_runs=len(dependencies),
        tuning=results['pendigits_tuning_totals_by_arm'],
        optical_tuning=results['optical_round1_tuning_totals_by_arm'],
        optical_widths={a:sorted(set(x['width']for x in optical if x['arm']==a))
                        for a in ['adaptive_full','adaptive_grow']}),indent=2))


if __name__=='__main__':
    main()
