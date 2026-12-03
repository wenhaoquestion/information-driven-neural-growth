"""Descriptive summaries of the frozen historical diagnostics; no training/test access."""
import os,pathlib,json,math,time,resource
ANALYSIS_START=time.perf_counter()
ROOT=pathlib.Path(__file__).resolve().parents[1]
os.environ['MPLCONFIGDIR']=str(ROOT/'mplcache')
os.environ['XDG_CACHE_HOME']=str(ROOT/'cache')
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from diagnostics import guard,read,save,verified_freeze,RAW
guard();freeze=verified_freeze();forward=read(RAW/'forward_records.json');recovery=read(RAW/'recovery_records.json')
labels=['screened','cached','grow_only','scratch_screened','scratch_cached','scratch_grow_only','fixed16','grid_primary']
summary={};byid={r['id']:r for r in forward}
for label in labels:
    rows=[r for r in forward if label in r['labels']];assert len(rows)==8
    units=[u for r in rows for u in r['unit_ablations']]
    quality={split:{k:float(np.mean([r[split][k] for r in rows])) for k in ['ce','accuracy','brier','ece_10','confidence','predicted_logit_margin','true_logit_margin']} for split in ['fit','development']}
    errors=[r['development']['error'] for r in rows];correct=[r['development']['correct'] for r in rows];n=sum(r['development']['n'] for r in rows)
    def pooled(rs,key):
        cnt=sum(r['count'] for r in rs)
        return sum(r['count']*r[key] for r in rs if r['count'])/cnt if cnt else None
    def pearson(r):
        age=np.array([u['final_age_events'] for u in r['unit_ablations']]);delta=np.array([u['delta_ce'] for u in r['unit_ablations']])
        return float(np.corrcoef(age,delta)[0,1]) if np.std(age)>0 and np.std(delta)>0 else None
    correlations=[{'seed':r['seed'],'age_delta_ce_pearson':pearson(r)} for r in rows]
    summary[label]={'model_ids':[r['id'] for r in rows],'mean_width':float(np.mean([r['width'] for r in rows])),
        'mean_allocated_params':float(np.mean([r['allocated_params'] for r in rows])),
        'quality':quality,'dev_minus_fit_ce':quality['development']['ce']-quality['fit']['ce'],
        'errors_across_seed_predictions':sum(r['count'] for r in errors),'pooled_error_ce':pooled(errors,'ce'),
        'pooled_error_confidence':pooled(errors,'confidence'),'pooled_correct_ce':pooled(correct,'ce'),
        'pooled_correct_confidence':pooled(correct,'confidence'),
        'error_contribution_to_overall_ce':sum(r['count']*r['ce'] for r in errors if r['count'])/n,
        'unit_count':len(units),'immediate_nonharmful_count':sum(u['delta_ce']<=0 for u in units),
        'immediate_within_002_count':sum(u['delta_ce']<=.002 for u in units),
        'immediate_delta_ce_quantiles':{str(q):float(np.quantile([u['delta_ce'] for u in units],q)) for q in [0,.1,.5,.9,1]},
        'accepted_births':sum(r['life_history']['accepted_new_units'] for r in rows),
        'deaths':sum(r['life_history']['deleted_units'] for r in rows),
        'final_surviving_initial_units':sum(u['survives'] and u['born_event']==0 for r in rows for u in r['life_history']['units']),
        'final_surviving_born_units':sum(u['survives'] and u['born_event']>0 for r in rows for u in r['life_history']['units']),
        'within_model_age_associations':correlations}

recovery_summary=[];corrections=[]
for r in recovery:
    units=[b for b in r['branches'] if b['unit_index'] is not None];cont=r['branches'][0];source=byid[r['id']]
    for b in units:
        assert abs(b['immediate_delta_ce']-source['unit_ablations'][b['unit_index']]['delta_ce'])<1e-12
    correction=len(r['branches'])*(2*source['development']['n']+1)
    corrections.append({'id':r['id'],'branches':len(r['branches']),'missing_immediate_difference_reduction':correction,
        'raw_work':r['cost']['total_work'],'corrected_work':r['cost']['total_work']+correction})
    recovery_summary.append({'id':r['id'],'seed':r['seed'],'labels':r['labels'],'width':r['width'],
        'source_ce':r['source']['ce'],'continuation_ce':cont['after']['ce'],'continuation_accuracy':cont['after']['accuracy'],
        'terminal_lr':r['terminal_lr'],'absolute_epoch_streams':r['absolute_epoch_streams'],
        'updates_per_branch':cont['updates'],'immediate_within_002_count':sum(b['immediate_delta_ce']<=.002 for b in units),
        'recovered_within_002_count':sum(b['recovered_delta_ce']<=.002 for b in units),
        'recovered_nonharmful_count':sum(b['recovered_delta_ce']<=0 for b in units),
        'recovered_delta_ce_quantiles':{str(q):float(np.quantile([b['recovered_delta_ce'] for b in units],q)) for q in [0,.1,.5,.9,1]},
        'worst_unit':max(units,key=lambda b:b['recovered_delta_ce'])['unit_id']})

fc=read(RAW/'forward_completion.json');rc=read(RAW/'recovery_completion.json');correction=sum(c['missing_immediate_difference_reduction'] for c in corrections)
save(RAW/'accounting_addendum.json',{'source_corrections':corrections,'missing_work':correction,
    'raw_recovery_work':rc['cost']['total_work'],'corrected_recovery_work':rc['cost']['total_work']+correction,
    'corrected_combined_work':fc['cost']['total_work']+rc['cost']['total_work']+correction,
    'frozen_sources_and_raw_ledgers_preserved':True})
save(ROOT/'summary.json',{'methods':summary,'recovery':recovery_summary,'unique_models':len(forward),
     'unit_interventions':sum(len(r['unit_ablations']) for r in forward),'forward_completion':fc,'recovery_completion_raw':rc,
     'recovery_work_correction':correction,'corrected_total_work':fc['cost']['total_work']+rc['cost']['total_work']+correction,
     'new_independent_training_replicates':0,'test_files_accessed':0})

plt.rcParams.update({'font.size':9,'figure.dpi':145})
colors={'screened':'#1b789b','cached':'#776cad','grow_only':'#c76e2c','scratch_screened':'#348756','scratch_cached':'#88a735','scratch_grow_only':'#a29460','fixed16':'#db5e68','grid_primary':'#4e4e4e'}
fig,ax=plt.subplots(1,2,figsize=(11,4),layout='constrained')
for label in labels:
    s=summary[label];ax[0].scatter(s['mean_width'],s['quality']['development']['ce'],label=label,color=colors[label],s=40)
ax[0].set_xlabel('Mean final hidden width');ax[0].set_ylabel('Development CE');ax[0].legend(fontsize=7,frameon=False)
for label in ['screened','scratch_screened','fixed16','grid_primary']:
    rows=[r for r in forward if label in r['labels']];cs=[];acc=[];sizes=[]
    for i in range(10):
        bins=[r['development']['reliability'][i] for r in rows];n=sum(b['count'] for b in bins)
        if n:
            cs.append(sum(b['count']*b['confidence'] for b in bins if b['count'])/n);acc.append(sum(b['count']*b['accuracy'] for b in bins if b['count'])/n);sizes.append(n)
    ax[1].plot(cs,acc,'o-',label=label,color=colors[label],ms=3)
ax[1].plot([0,1],[0,1],color='#999999',ls='--',lw=1);ax[1].set_xlim(0,1.01);ax[1].set_ylim(0,1.01)
ax[1].set_title('Bin counts vary; retain sparse-bin uncertainty')
ax[1].set_xlabel('Pooled bin confidence');ax[1].set_ylabel('Pooled bin accuracy');ax[1].legend(frameon=False,fontsize=8)
fig.suptitle('Historical development diagnostics — reused split, no new test evidence')
fig.savefig(ROOT/'figures/probability_quality.png');fig.savefig(ROOT/'figures/probability_quality.pdf');plt.close(fig)
fig,ax=plt.subplots(1,2,figsize=(11,4),layout='constrained')
values=[[u['delta_ce'] for r in forward if label in r['labels'] for u in r['unit_ablations']] for label in labels]
ax[0].boxplot(values,tick_labels=labels,showfliers=True,flierprops={'markersize':2});ax[0].tick_params(axis='x',labelrotation=45);ax[0].set_yscale('symlog',linthresh=.002)
ax[0].axhline(.002,color='#777777',ls='--');ax[0].set_ylabel('Immediate development CE increase');ax[0].set_title('All final units; boxes show dependent unit distributions')
for r in recovery:
    label='screened' if 'screened' in r['labels'] else 'scratch_screened';units=[b for b in r['branches'] if b['unit_index'] is not None]
    ax[1].scatter([u['immediate_delta_ce'] for u in units],[u['recovered_delta_ce'] for u in units],label=f'{label} / {r["seed"]}',
                  color=colors[label],marker='o' if r['seed']==20112200 else '^',alpha=.75,s=22)
ax[1].axhline(.002,color='#777777',ls='--');ax[1].axhline(0,color='#999999',lw=.8)
ax[1].set_xscale('symlog',linthresh=.002);ax[1].set_yscale('symlog',linthresh=.002)
ax[1].set_xlim(left=.8*min(b['immediate_delta_ce'] for r in recovery for b in r['branches'] if b['unit_index'] is not None))
ax[1].set_xlabel('Immediate CE increase');ax[1].set_ylabel('CE increase after two common refit epochs');ax[1].legend(fontsize=7,frameon=False)
fig.suptitle('Single-unit physical removal — recovery is controlled within each source checkpoint')
fig.savefig(ROOT/'figures/unit_contributions.png');fig.savefig(ROOT/'figures/unit_contributions.pdf');plt.close(fig)
print(json.dumps({'recovery':recovery_summary,'corrected_total_work':fc['cost']['total_work']+rc['cost']['total_work']+correction},indent=2))
save(RAW/'analysis_completion.json',{'seconds':time.perf_counter()-ANALYSIS_START,
    'peak_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    'artifact_bytes_including_caches':sum(p.stat().st_size for p in ROOT.rglob('*') if p.is_file()),
    'note':'Latest deterministic summary/figure regeneration; earlier font-cache startup and authoring time excluded.'})
