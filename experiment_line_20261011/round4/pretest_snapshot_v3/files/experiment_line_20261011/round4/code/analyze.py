"""Frozen R04 analysis of an already locked/evaluated pilot.

No raw test-file reader exists here. `self-check` uses only synthetic arrays.
`run --evaluation-authorized` must be invoked only after the parent authorizes
analysis of the completed, single-pass evaluator outputs. Analysis source must
appear in the theory-reviewed signature and evaluation lock before that pass.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import resource
import sys
import time

for _key in ('OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[_key]='1'
sys.dont_write_bytecode=True
import numpy as np
from scipy.stats import t as student_t

ROOT=Path(__file__).resolve().parents[1]
PROJECT=ROOT.parents[1]
CONTROL=PROJECT/'research/continuous_20261012'
SEEDS=list(range(20114200,20114208))
LABELS=['screened','cached','grow_only','scratch_same_width','fixed16','grid_compact','grid_best']
STAGES=['tune_cached','tune_screened','tune_grow_only','tune_fixed','select_dynamic',
        'pilot_dynamic','tune_conditional','select_fixed','pilot_fixed']
CE_MARGIN=.005
SCRATCH_WORK_RATIO_MAX=.85
DYNAMIC_WORK_RATIO_MAX=1.15
ECE_EDGES=np.linspace(0.,1.,11)
CONDITIONAL_NOTICE=('Intervals describe eight optimizer randomizations conditional on one fixed dataset/split/test; '
                    'they are not independent dataset replication or iid-example population intervals.')


def safe_path(path):
    path=Path(path)
    if path.suffix in ('.tst','.tes') or path.name=='test_metrics.json':
        raise ValueError(f'Raw/exposed test access is outside this analyzer: {path.name}')
    return path


def read(path):
    return json.loads(safe_path(path).read_text())


def write(path,value):
    Path(path).write_text(json.dumps(value,indent=2,allow_nan=False))


def sha(path):
    return hashlib.sha256(safe_path(path).read_bytes()).hexdigest()


def guard():
    if (CONTROL/'STOP.json').exists():
        raise RuntimeError('Human STOP override: no new analysis batch.')
    ctl=read(CONTROL/'CONTROL.json')
    if ctl.get('mode')!='active' or ctl.get('round')!='round04':
        raise RuntimeError('Round 4 research control is not active.')


def paired_interval(values):
    """Mean and two-sided 95% t interval, keeping the independent seed unit."""
    values=np.asarray(values,dtype=np.float64)
    if values.ndim!=1 or len(values)<2 or not np.isfinite(values).all():
        raise ValueError('At least two finite seed-level differences are required.')
    n=len(values);mean=float(values.mean());sd=float(values.std(ddof=1));se=sd/math.sqrt(n)
    critical=float(student_t.ppf(.975,n-1));half=critical*se
    return dict(n=n,df=n-1,mean=mean,sd=sd,se=se,critical=critical,lower=mean-half,upper=mean+half,
                confidence=.95,side='two-sided',method='Student-t',seed_values=values.tolist())


def confidence_bins(confidence):
    confidence=np.asarray(confidence,dtype=np.float64)
    if not np.isfinite(confidence).all() or np.any(confidence<0) or np.any(confidence>1):
        raise ValueError('Confidence must be finite and in [0,1].')
    return np.minimum(np.floor(10*confidence).astype(np.int64),9)


def probability_metrics(probability,labels,losses):
    """Brier is a class sum, then an example mean; fixed ten-bin ECE."""
    p=np.asarray(probability,dtype=np.float64);y=np.asarray(labels,dtype=np.int64)
    loss=np.asarray(losses,dtype=np.float64)
    if p.ndim!=2 or len(p)!=len(y) or loss.shape!=y.shape or len(y)==0:
        raise ValueError('Probability, label and loss dimensions differ.')
    n,c=p.shape
    if not np.isfinite(p).all() or not np.isfinite(loss).all() or np.any(p<0) or np.any(p>1):
        raise ValueError('Nonfinite/invalid probabilities or loss.')
    if np.any(y<0) or np.any(y>=c) or not np.allclose(p.sum(1),1,rtol=0,atol=1e-12):
        raise ValueError('Invalid labels or probability row sums.')
    target=p[np.arange(n),y];positive=target>0
    if positive.any() and not np.allclose(-np.log(target[positive]),loss[positive],rtol=1e-11,atol=1e-11):
        raise ValueError('Stored CE does not match stored positive class probabilities.')
    # A finite stable-logit CE can coexist with underflowed true-class p=0.
    if np.any(loss< -1e-12):
        raise ValueError('Negative cross entropy.')
    correct=p.argmax(1)==y;confidence=p.max(1);bins=confidence_bins(confidence)
    brier=(p*p).sum(1)-2*target+1
    rows=[]
    for index in range(10):
        mask=bins==index;count=int(mask.sum())
        rows.append(dict(bin=index,lower=float(ECE_EDGES[index]),upper=float(ECE_EDGES[index+1]),
                         right_endpoint_inclusive=index==9,count=count,
                         confidence=float(confidence[mask].mean()) if count else None,
                         accuracy=float(correct[mask].mean()) if count else None,
                         ce=float(loss[mask].mean()) if count else None))
    result=dict(n=n,classes=c,ce=float(loss.mean()),accuracy=float(correct.mean()),brier=float(brier.mean()),
                confidence=float(confidence.mean()),
                ece10=sum(r['count']/n*abs(r['accuracy']-r['confidence']) for r in rows if r['count']),
                reliability=rows,underflowed_true_class_probabilities=int((~positive).sum()))
    for name,mask in [('correct',correct),('error',~correct)]:
        count=int(mask.sum())
        result[name]=dict(count=count,ce=float(loss[mask].mean()) if count else None,
                          confidence=float(confidence[mask].mean()) if count else None,
                          contribution_to_total_ce=float(loss[mask].sum()/n))
    return result


def primary_classification(interval,scratch_mean_work,screened_mean_work,valid=True):
    """Protocol v1: ratios of mean full fitting work, never mean paired ratios."""
    scratch_ratio=scratch_mean_work/screened_mean_work
    dynamic_ratio=screened_mean_work/scratch_mean_work
    if not valid:
        outcome='not_classified_due_to_retained_failure_records'
    elif interval['upper']<=CE_MARGIN and scratch_ratio<=SCRATCH_WORK_RATIO_MAX:
        outcome='useful_conditional_scratch_alternative'
    elif interval['lower']>CE_MARGIN:
        outcome=('useful_dynamic_path_on_this_task' if dynamic_ratio<=DYNAMIC_WORK_RATIO_MAX
                 else 'path_associated_quality_advantage_with_work_tradeoff')
    else:
        outcome='unresolved_or_quality_cost_tradeoff'
    return dict(outcome=outcome,ce_margin=CE_MARGIN,scratch_work_ratio_of_means=scratch_ratio,
                screened_work_ratio_of_means=dynamic_ratio,scratch_work_limit=SCRATCH_WORK_RATIO_MAX,
                screened_work_limit=DYNAMIC_WORK_RATIO_MAX,
                numerical_failure_free_required=True,
                conclusion_scope='Conditional on this task and fixed pilot seeds; no broad superiority claim.')


def self_check():
    """Synthetic-only checks; this never reads training/evaluation/model files."""
    constant=paired_interval(np.ones(8));assert constant['df']==7
    assert constant['lower']==constant['upper']==1
    assert abs(constant['critical']-2.3646242515927844)<1e-10
    interval=paired_interval(np.arange(8.));assert interval['mean']==3.5
    assert abs(interval['se']-math.sqrt(.75))<1e-12
    assert np.array_equal(confidence_bins([0,.099999,.1,.2,.899999,.9,.999999,1]),[0,0,1,2,8,9,9,9])
    p=np.array([[1.,0.],[.25,.75]]);y=np.array([0,0]);loss=np.array([0.,math.log(4)])
    metrics=probability_metrics(p,y,loss)
    assert abs(metrics['brier']-.5625)<1e-12 and metrics['accuracy']==.5
    assert abs(metrics['ece10']-.375)<1e-12 and metrics['error']['count']==1
    perfect=probability_metrics(np.array([[1.,0.]]),np.array([0]),np.array([0.]))
    assert perfect['error']['ce'] is None and perfect['reliability'][9]['count']==1
    assert primary_classification({'lower':-.001,'upper':.005},85,100)['outcome']=='useful_conditional_scratch_alternative'
    assert primary_classification({'lower':.006,'upper':.01},100,110)['outcome']=='useful_dynamic_path_on_this_task'
    assert primary_classification({'lower':.006,'upper':.01},100,200)['outcome']=='path_associated_quality_advantage_with_work_tradeoff'
    assert primary_classification({'lower':.005,'upper':.01},100,110)['outcome']=='unresolved_or_quality_cost_tradeoff'
    assert primary_classification({'lower':-.001,'upper':.001},50,100,False)['outcome']=='not_classified_due_to_retained_failure_records'
    # Standalone conditional tuning includes reused fixed-width trials;
    # incremental accounting excludes only work explicitly already paid.
    grid=[8,12,16,24,32];stages={'select_dynamic':{'selection_work':648},
        'select_fixed':{'selection_work':6*216+1800},
        **{'tune_'+arm:{'executed_work':200} for arm in ['cached','screened','grow_only']}}
    trials={'tune_fixed':[{'request':{'width':h},'segment_work':100} for h in grid],
        'tune_conditional':[{'request':{'width':13},'segment_work':80}],
        'pilot_dynamic':[{'request':{'arm':'screened'},'width':h} for h in [12,13]]}
    methods={label:{'means':{'fit_work':50 if label=='scratch_same_width' else 100}} for label in LABELS}
    costs=cost_scenarios(stages,trials,methods)
    assert costs['conditional_hpo_all_requested']==612
    assert costs['conditional_hpo_incremental_new']==296
    assert costs['conditional_hpo_borrowed_fixed_trials']==316
    conservative=next(r for r in costs['scenarios'] if r['label']=='scratch_conservative_independent_discovery' and r['delivered_fits']==1)
    assert conservative['total_work']==1178
    return dict(status='passed',data='synthetic only',checks=['t7_interval','paired_seed_sd',
                'fixed_bin_boundaries_including_one','class_sum_brier','empty_error_subset',
                'exact_primary_margin_and_work_boundaries','failure_suppression','architecture_dependency_cost_reuse'])


def verify_lock():
    guard();lock_path=ROOT/'EVALUATION_LOCK.json';lock=read(lock_path);clearance=read(ROOT/'REVIEW_CLEARANCE.json')
    if clearance.get('decision')!='cleared' or clearance['signature']!=lock['signature']:
        raise AssertionError('Evaluation lock lacks matching review clearance.')
    if sha(ROOT/'REVIEW_CLEARANCE.json')!=lock['clearance_sha256']:
        raise AssertionError('Review clearance changed after evaluation lock.')
    own=str(Path(__file__).resolve().relative_to(PROJECT))
    if lock['signature']['sources'].get(own)!=sha(__file__):
        raise AssertionError('This analyzer must be hashed in the reviewed/evaluation signature.')
    for name,h in lock['signature']['sources'].items():
        assert sha(PROJECT/name)==h,('locked source changed',name)
    assert sha(ROOT/'PROTOCOL.md')==lock['signature']['protocol_sha256']
    assert sha(ROOT/'configs/satellite_split.json')==lock['signature']['split_sha256']
    for name,h in lock['files'].items():
        assert sha(ROOT/name)==h,('locked training artifact changed',name)
    completion=read(ROOT/'results/evaluation/completion.json')
    assert completion['lock_sha256']==sha(lock_path)
    return lock,completion


def stage_accounting():
    stages={};all_trials={};failure_files=sorted((ROOT/'results').glob('failure_*.json'))
    failures=[{'path':str(p.relative_to(ROOT)),'record':read(p)} for p in failure_files]
    for stage in STAGES:
        directory=ROOT/'results'/stage;completion=read(directory/'completion.json');trials=read(directory/'summary.json')
        assert completion['trials']==len(trials)
        selection=completion.get('selection_work',0)
        actual=sum(r['segment_work'] for r in trials)+selection
        assert actual==completion['executed_work'],('stage ledger mismatch',stage)
        if completion.get('failures'):
            failures.extend({'path':str((directory/'completion.json').relative_to(ROOT)),'record':v} for v in completion['failures'])
        if stage.startswith('tune_') and stage not in ['tune_fixed','tune_conditional']:assert len(trials)==12
        if stage=='tune_fixed':assert len(trials)==60
        if stage=='pilot_dynamic':assert len(trials)==24
        if stage=='tune_conditional':
            metadata=read(directory/'freeze.json')['metadata'];assert len(trials)==12*len(metadata['new_widths'])
        stages[stage]={'completion':completion,'trial_count':len(trials),
            'learner_work':sum(r['result']['cost']['total_work'] for r in trials),
            'outer_development_work':sum(r['development_work'] for r in trials),
            'selection_work':selection,'executed_work':actual,
            'learner_seconds_sum':sum(r['result']['learner_seconds'] for r in trials),
            'whole_trial_seconds_sum':sum(r['seconds'] for r in trials),
            'gate_calls_sum':sum(r['result']['gate_queries']['calls'] for r in trials),
            'gate_rows_sum':sum(r['result']['gate_queries']['rows'] for r in trials)}
        for r in trials:
            assert r['segment_work']==r['result']['cost']['total_work']+r['development_work']
            assert sum(r['result']['cost']['work'].values())==r['result']['cost']['total_work']
            assert r['result']['terminal_epoch']==120
        all_trials[stage]=trials
    aliases=read(ROOT/'results/pilot_fixed/freeze.json')['metadata']['aliases']
    assert len(aliases)==32 and len({a['stem'] for a in aliases})==len(all_trials['pilot_fixed'])
    return stages,all_trials,aliases,failures


def method_summary(rows):
    probability_keys=['ce','accuracy','brier','ece10','confidence']
    scalar_keys=['width','params','nonzero_params','fit_work','learner_work','outer_development_work',
        'learner_seconds','whole_trial_seconds','selected_epoch','terminal_epoch','terminal_width','terminal_params',
        'terminal_nonzero_params','gate_calls','gate_rows','gate_forward_calls','gate_forward_rows',
        'dense_forward_work_per_row','inference_seconds_full_test','selected_state_bytes','terminal_state_bytes',
        'peak_branch_state_bytes','checkpoint_state_bytes','rank_working_array_upper_bytes','structural_work']
    result={'seeds':[r['seed'] for r in rows],
            'means':{key:float(np.mean([r[key] for r in rows])) for key in scalar_keys},
            'probability_means':{key:float(np.mean([r['probability'][key] for r in rows])) for key in probability_keys},
            'descriptive_metric_intervals':{key:paired_interval([r['probability'][key] for r in rows]) for key in ['ce','accuracy']},
            'selected_epochs':[r['selected_epoch'] for r in rows],
            'selected_at_terminal_count':sum(r['selected_epoch']==r['terminal_epoch'] for r in rows),
            'allocated_equals_nonzero_count':sum(r['params']==r['nonzero_params'] for r in rows),
            'models':[r['stem'] for r in rows]}
    for subset in ['correct','error']:
        n=sum(r['probability'][subset]['count'] for r in rows)
        result['pooled_'+subset]={'count':n,'ce':sum(r['probability'][subset]['count']*(r['probability'][subset]['ce'] or 0) for r in rows)/n if n else None,
            'confidence':sum(r['probability'][subset]['count']*(r['probability'][subset]['confidence'] or 0) for r in rows)/n if n else None}
    categories=sorted({k for r in rows for k in r['work_by_category']})
    result['mean_work_by_category']={k:float(np.mean([r['work_by_category'].get(k,0) for r in rows])) for k in categories}
    result['gate_queries_by_purpose_mean']={purpose:{k:float(np.mean([r['gate_queries_by_purpose'].get(purpose,{}).get(k,0) for r in rows]))
        for k in ['calls','rows','forward_calls','forward_rows']} for purpose in sorted({p for r in rows for p in r['gate_queries_by_purpose']})}
    return result


def cost_scenarios(stages,trials,methods):
    """Separate procedure scenarios from actual study work (never add both)."""
    dynamic_selection=stages['select_dynamic']['selection_work'];assert dynamic_selection%3==0
    dynamic_hpo={a:stages['tune_'+a]['executed_work']+dynamic_selection//3 for a in ['cached','screened','grow_only']}
    fixed_trials=trials['tune_fixed']+trials['tune_conditional'];widths=sorted({r['request']['width'] for r in fixed_trials})
    width_selection_charge=12*6*3
    bywidth={h:sum(r['segment_work'] for r in fixed_trials if r['request']['width']==h)+width_selection_charge for h in widths}
    grid=[8,12,16,24,32];grid_options=len(grid)*6
    grid_selection_charge=12*grid_options*math.ceil(math.log2(grid_options))
    assert stages['select_fixed']['selection_work']==len(widths)*width_selection_charge+grid_selection_charge
    grid_hpo=sum(bywidth[h] for h in grid)+grid_selection_charge
    requested=sorted({r['width'] for r in trials['pilot_dynamic'] if r['request']['arm']=='screened'})
    new=sorted(set(requested)-set(grid));reused=sorted(set(requested)&set(grid))
    conditional_all=sum(bywidth[h] for h in requested);conditional_incremental=sum(bywidth[h] for h in new)
    conditional_borrowed=sum(bywidth[h] for h in reused)
    scenarios=[]
    for m in [1,10,100]:
        for label in ['screened','cached','grow_only','fixed16','grid_compact','grid_best']:
            hpo=dynamic_hpo[label] if label in dynamic_hpo else bywidth[16] if label=='fixed16' else grid_hpo
            fit=methods[label]['means']['fit_work']
            scenarios.append(dict(label=label,delivered_fits=m,hpo_work=hpo,mean_complete_fit_work=fit,
                total_work=hpo+m*fit,scope='Same-task HPO reused; complete selected-model fitting and post-selected-epoch work charged.'))
        scratch_fit=methods['scratch_same_width']['means']['fit_work'];discovery=methods['screened']['means']['fit_work']
        scenarios.append(dict(label='scratch_supplied_architecture',delivered_fits=m,hpo_work=conditional_all,
            mean_complete_fit_work=scratch_fit,total_work=conditional_all+m*scratch_fit,
            scope='Conditional scenario: supplied widths; excludes dynamic discovery and is not end-to-end.'))
        scenarios.append(dict(label='scratch_conservative_independent_discovery',delivered_fits=m,
            dynamic_tuning_work=dynamic_hpo['screened'],conditional_width_hpo_work=conditional_all,
            mean_dynamic_width_discovery_work=discovery,mean_scratch_fit_work=scratch_fit,
            total_work=dynamic_hpo['screened']+conditional_all+m*(discovery+scratch_fit),
            scope='Dynamic tuning + M complete width-discovery fits + all requested-width tuning + M scratch fits; no free architecture.'))
        scenarios.append(dict(label='scratch_incremental_given_paid_shared_search',delivered_fits=m,
            incremental_conditional_width_hpo_work=conditional_incremental,mean_scratch_fit_work=scratch_fit,
            total_work=conditional_incremental+m*scratch_fit,
            already_paid_dynamic_tuning_work=dynamic_hpo['screened'],already_paid_width_discovery_per_fit=discovery,
            already_paid_reused_width_tuning_work=conditional_borrowed,
            scope='Incremental only: dynamic architectures and fixed-search evidence assumed already paid; not standalone cost.'))
    return dict(scenarios=scenarios,dynamic_hpo_by_arm=dynamic_hpo,fixed_hpo_by_width=bywidth,
        grid_hpo=grid_hpo,requested_conditional_widths=requested,new_conditional_widths=new,reused_conditional_widths=reused,
        conditional_hpo_all_requested=conditional_all,conditional_hpo_incremental_new=conditional_incremental,
        conditional_hpo_borrowed_fixed_trials=conditional_borrowed,
        scope=('Scenarios reuse the observed requested-width pool and eight-seed mean costs. M=1,10,100 are arithmetic accounting scenarios, '
               'not executed future trainings. Shared trial costs appear once in actual study totals; do not sum per-procedure scenarios.'))


def plot_results(output,methods,bylabel,trials,secondary):
    os.environ['MPLCONFIGDIR']=str(output/'mplcache');os.environ['XDG_CACHE_HOME']=str(output/'cache')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size':9,'figure.dpi':145})
    colors=dict(zip(LABELS,['#167c9a','#8274b3','#c47432','#3a8a55','#d56470','#4c4c4c','#9a9a9a']))
    fig,ax=plt.subplots(1,2,figsize=(11,4),layout='constrained')
    for label in LABELS:
        m=methods[label];ce=m['probability_means']['ce'];interval=m['descriptive_metric_intervals']['ce']
        for a,x in [(ax[0],m['means']['width']),(ax[1],m['means']['fit_work']/1e9)]:
            a.errorbar(x,ce,yerr=[[ce-interval['lower']],[interval['upper']-ce]],fmt='o',label=label,color=colors[label],capsize=2)
    ax[0].set_xlabel('Mean selected width');ax[1].set_xlabel('Mean full fitting work (billions of proxy units)')
    for a in ax:a.set_ylabel('Test CE; descriptive optimizer-seed 95% interval')
    ax[0].legend(frameon=False,fontsize=7);fig.suptitle('Frozen single-task pilot; selection/HPO costs reported separately')
    fig.savefig(output/'quality_size_cost.png');fig.savefig(output/'quality_size_cost.pdf');plt.close(fig)
    fig,ax=plt.subplots(1,2,figsize=(11,4),layout='constrained')
    for label in ['screened','cached','grow_only']:
        rows=[r for r in trials['pilot_dynamic'] if r['request']['arm']==label]
        epochs=[h['epoch'] for h in rows[0]['result']['history']]
        width=np.array([[h['width'] for h in r['result']['history']] for r in rows])
        ax[0].plot(epochs,width.mean(0),label=label,color=colors[label])
    ax[0].axhline(methods['scratch_same_width']['means']['width'],color=colors['scratch_same_width'],ls='--',label='mean scratch width')
    ax[0].set_xlabel('Full-horizon epoch');ax[0].set_ylabel('Mean trajectory width');ax[0].legend(frameon=False,fontsize=8)
    names=list(secondary)
    for i,name in enumerate(names):
        q=secondary[name]['ce'];ax[1].errorbar(q['mean'],i,xerr=[[q['mean']-q['lower']],[q['upper']-q['mean']]],fmt='o',color='#167c9a',capsize=3)
    ax[1].axvline(0,color='#888888',lw=1);ax[1].set_yticks(range(len(names)),names,fontsize=7)
    ax[1].set_xlabel('Paired CE difference; descriptive 95% t interval')
    fig.suptitle('Full training trajectories and prespecified secondary comparisons')
    fig.savefig(output/'size_and_ablations.png');fig.savefig(output/'size_and_ablations.pdf');plt.close(fig)


def analyze(output_name='analysis',make_plots=True):
    started=time.perf_counter();guard();self_check();lock,evaluation_completion=verify_lock()
    if not output_name or '/' in output_name or output_name in ('.','..'):
        raise ValueError('Output name must be one new child of results/.')
    output=ROOT/'results'/output_name
    if output.exists():raise FileExistsError('Preserve previous analysis output; choose a new versioned name.')
    stages,trials,aliases,failures=stage_accounting()
    metrics=read(ROOT/'results/evaluation/metrics.json');bystem={r['stem']:r for r in metrics}
    assert len(bystem)==len(metrics)==evaluation_completion['unique_models']
    source={r['stem']:r for stage in ['pilot_dynamic','pilot_fixed'] for r in trials[stage]}
    assert set(source)==set(bystem)
    alias_by_stem={stem:[] for stem in source}
    for alias in aliases:alias_by_stem[alias['stem']].append(alias['label'])
    for stem,r in source.items():
        if r['request']['arm']!='fixed':alias_by_stem[stem].append(r['request']['arm'])
    records=[];analysis_proxy=0
    with np.load(ROOT/'results/evaluation/per_example.npz') as arrays:
        labels=arrays['labels'];assert len(labels)==evaluation_completion['test_rows']
        for stem,r in sorted(source.items()):
            guard();m=bystem[stem];res=r['result'];probability=probability_metrics(arrays[stem+'_prob'],labels,arrays[stem+'_ce'])
            assert probability['classes']==6
            assert abs(probability['ce']-m['test']['ce'])<1e-12 and abs(probability['accuracy']-m['test']['accuracy'])<1e-12
            assert m['model_sha256']==r['model_sha256']==res['selected']['model_sha256']
            assert m['fit_work']==r['segment_work'] and m['width']==res['selected']['width']
            selected=res['selected'];terminal=res['terminal'];g=res['gate_queries']
            record=dict(stem=stem,seed=r['seed'],labels=alias_by_stem[stem],request=r['request'],probability=probability,
                width=r['width'],params=r['params'],nonzero_params=r['nonzero_params'],fit_work=r['segment_work'],
                learner_work=res['cost']['total_work'],outer_development_work=r['development_work'],
                structural_work=res['structural_work'],work_by_category=res['cost']['work'],
                learner_seconds=res['learner_seconds'],whole_trial_seconds=r['seconds'],
                selected_epoch=res['selected_epoch'],terminal_epoch=res['terminal_epoch'],terminal_width=terminal['width'],
                terminal_params=terminal['params'],terminal_nonzero_params=terminal['nonzero_params'],
                gate_calls=g['calls'],gate_rows=g['rows'],gate_forward_calls=g['forward_calls'],gate_forward_rows=g['forward_rows'],
                gate_queries_by_purpose=g['by_purpose'],selected_state_bytes=selected['state_bytes'],terminal_state_bytes=terminal['state_bytes'],
                peak_branch_state_bytes=res['peak_branch_state_bytes'],checkpoint_state_bytes=res['checkpoint_state_bytes'],
                rank_working_array_upper_bytes=res['rank_working_array_upper_bytes'],dense_forward_work_per_row=m['dense_forward_work_per_row'],
                inference_seconds_full_test=m['inference_seconds_full_test'],model_sha256=r['model_sha256'])
            records.append(record);n,c=arrays[stem+'_prob'].shape
            analysis_proxy+=n*(12*c+4*c*math.ceil(math.log2(c))+50)
    bylabel={label:sorted([r for r in records if label in r['labels']],key=lambda r:r['seed']) for label in LABELS}
    for label,rows in bylabel.items():assert [r['seed'] for r in rows]==SEEDS,(label,'missing/duplicate seed')
    for scratch,screened in zip(bylabel['scratch_same_width'],bylabel['screened']):
        assert scratch['width']==screened['width'] and scratch['params']==screened['params']
    methods={label:method_summary(rows) for label,rows in bylabel.items()}
    def comparison(left,right):
        l=bylabel[left];r=bylabel[right]
        return {'left':left,'right':right,'ce':paired_interval([a['probability']['ce']-b['probability']['ce'] for a,b in zip(l,r)]),
            'accuracy':paired_interval([a['probability']['accuracy']-b['probability']['accuracy'] for a,b in zip(l,r)]),
            'work_ratio_of_means':methods[left]['means']['fit_work']/methods[right]['means']['fit_work'],
            'mean_paired_work_ratio':float(np.mean([a['fit_work']/b['fit_work'] for a,b in zip(l,r)]))}
    primary=comparison('scratch_same_width','screened');assert primary['ce']['df']==7
    primary['classification']=primary_classification(primary['ce'],methods['scratch_same_width']['means']['fit_work'],methods['screened']['means']['fit_work'],not failures)
    primary['conditional_cost_warning']='Scratch receives screened-selected width; use the independent-discovery scenario for end-to-end cost.'
    secondary={f'screened_minus_{other}':comparison('screened',other) for other in ['cached','grow_only','fixed16','grid_compact','grid_best']}
    secondary['screened_minus_cached']['descriptive_reference']={'ce_tolerance':.005,'desired_work_reduction':.15,'confirmatory_success_claim':False}
    costs=cost_scenarios(stages,trials,methods)
    actual=sum(s['executed_work'] for s in stages.values());assert actual==lock['all_pretest_work']
    tuning_stages=['tune_cached','tune_screened','tune_grow_only','tune_fixed','tune_conditional','select_dynamic','select_fixed']
    historical_path=ROOT/'historical_diagnostics/summary.json'
    historical=(read(historical_path)['corrected_total_work'] if historical_path.exists() else None)
    warnings=['All secondary intervals are descriptive; no multiplicity-adjusted or best-comparator claim.',
        'Same gate labels do not equalize gate-query counts or adaptivity.',
        'Class-count birth adaptation and common wrapper are not a bitwise transfer of the old 60-epoch study.',
        'Earlier research and screen-selection overhead is not zero; complete accumulated historical overhead is unknown.',
        'No independence of neighboring satellite patches or generalization to new scenes is established.']
    boundaries=[]
    for r in records:
        boundaries.append({'stem':r['stem'],'lr_boundary':r['request']['lr'] in [.003,.03],
                           'gate_selected_horizon_boundary':r['selected_epoch']==120,'gate_selected_initial_checkpoint':r['selected_epoch']==0})
    summary={'primary':primary,'secondary':secondary,'methods':methods,'stages':stages,'failures':failures,
        'complete_failure_free_primary_cohort':not failures,'unique_evaluated_models':len(records),'labelled_seed_records':sum(len(r['labels']) for r in records),
        'seeds':SEEDS,'selected_configuration_boundaries':boundaries,'conditional_inference_notice':CONDITIONAL_NOTICE,'warnings':warnings,
        'actual_costs':{'pretest_training_search_work':actual,'hpo_and_selection_work':sum(stages[s]['executed_work'] for s in tuning_stages),
            'pilot_complete_fit_work':stages['pilot_dynamic']['executed_work']+stages['pilot_fixed']['executed_work'],
            'single_locked_evaluation_work':evaluation_completion['executed_work'],'historical_diagnostics_work':historical,
            'previous_research_design_work':None,'previous_research_design_work_status':'Unknown complete accumulated cost; not assumed zero.',
            'new_study_auditing_work':None,'new_study_auditing_work_status':'Report independent audit separately when available.',
            'analysis_probability_statistics_proxy':analysis_proxy,
            'analysis_proxy_scope':'Declared probability-summary operations only; hashing, IO, CI library arithmetic and plotting excluded and timed.'},
        'evaluation_completion':evaluation_completion,'scenario_costs':costs,'evaluation_lock_sha256':sha(ROOT/'EVALUATION_LOCK.json'),
        'analyzer_sha256':sha(__file__),'formal_interface':'Definitions/accounting are deterministic interfaces; empirical metrics, intervals and timings are not theorems.'}
    # Avoid *_s*.json analysis names: the inherited study all_work() matcher
    # reserves that filename pattern for scientific trial records.
    output.mkdir();write(output/'summary.json',summary);write(output/'seed_records.json',records);write(output/'scenarios.json',costs)
    flat=[]
    for label in LABELS:
        for r in bylabel[label]:flat.append({'label':label,'seed':r['seed'],'stem':r['stem'],
            **{k:r['probability'][k] for k in ['ce','accuracy','brier','ece10','confidence']},
            **{k:r[k] for k in ['width','params','nonzero_params','fit_work','selected_epoch','terminal_epoch','terminal_width','gate_calls','gate_rows']}})
    with (output/'seed_metrics.csv').open('w',newline='') as handle:
        writer=csv.DictWriter(handle,fieldnames=list(flat[0]));writer.writeheader();writer.writerows(flat)
    if make_plots:plot_results(output,methods,bylabel,trials,secondary)
    write(output/'completion.json',{'seconds':time.perf_counter()-started,'peak_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        'unique_models':len(records),'labelled_records':len(flat),'raw_test_files_loaded':0,
        'analyzer_sha256':sha(__file__),'failures':[],'analysis_probability_statistics_proxy':analysis_proxy})
    print(json.dumps({'primary':primary,'actual_costs':summary['actual_costs'],'output':str(output)},indent=2))
    return summary


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=['self-check','run'])
    parser.add_argument('--evaluation-authorized',action='store_true',help='Parent has authorized analysis after completed locked evaluation.')
    parser.add_argument('--output-name',default='analysis')
    parser.add_argument('--no-plots',action='store_true')
    args=parser.parse_args()
    if args.stage=='self-check':
        guard();print(json.dumps(self_check(),indent=2))
    else:
        if not args.evaluation_authorized:parser.error('Do not analyze held-out outputs before parent authorization.')
        analyze(args.output_name,not args.no_plots)
