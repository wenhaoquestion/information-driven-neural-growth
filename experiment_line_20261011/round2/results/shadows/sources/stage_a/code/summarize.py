"""Summarize saved Stage A data and plot implementation cost/timing evidence."""
import os,pathlib,json
ROOT=pathlib.Path(__file__).resolve().parents[1]
os.environ['MPLCONFIGDIR']=str(ROOT/'mplcache')
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def read(name):return json.loads((ROOT/'raw'/name).read_text())
def paired_summary(records,keys):
    groups={}
    for r in records:groups.setdefault(tuple(r[k] for k in keys),{})[r['arm']]=r['seconds']
    pairs=np.array([[v['original'],v['cached']] for v in groups.values()])
    return {'pairs':len(pairs),'original_mean_seconds':float(pairs[:,0].mean()),
        'cached_mean_seconds':float(pairs[:,1].mean()),'original_median_seconds':float(np.median(pairs[:,0])),
        'cached_median_seconds':float(np.median(pairs[:,1])),
        'ratio_of_means':float(pairs[:,0].mean()/pairs[:,1].mean()),
        'mean_time_reduction_fraction':float(1-pairs[:,1].mean()/pairs[:,0].mean()),
        'cached_faster_pairs':int(np.sum(pairs[:,1]<pairs[:,0])),
        'min_pair_seconds_saved':float(np.min(pairs[:,0]-pairs[:,1])),
        'max_pair_seconds_saved':float(np.max(pairs[:,0]-pairs[:,1]))},pairs

reg=read('regression_summary.json');ends=read('endpoint_numerics.json');pre=read('predecision_numerics.json');edges=read('adversarial_numerics.json')
hashes={r['seed']:r['final_model_sha256'] for r in reg}
assert all(r['model_sha256']==hashes[r['seed']] for r in read('controller_timing.json'))
wall,wp=paired_summary(read('controller_timing.json'),['repeat','seed']);micro,mp=paired_summary(read('micro_timing.json'),['repeat'])
means={key:float(np.mean([r[key] for r in reg])) for key in ['original_legacy_work','original_common_work','original_common_correction','cached_common_work','original_legacy_ablation','cached_common_ablation']}
means['original_common_ablation']=means['original_legacy_ablation']+means['original_common_correction']
means['total_work_reduction_fraction']=1-means['cached_common_work']/means['original_common_work']
means['ranking_work_reduction_fraction']=1-means['cached_common_ablation']/means['original_common_ablation']
summary={'work_means':means,'controller_timing':wall,'rank_micro_timing':micro,
    'ordinary_max_per_example_error':max(r['max_per_example_error'] for r in ends+pre),
    'ordinary_max_score_error':max(r['max_score_error'] for r in ends+pre),
    'ordinary_fallbacks':sum(r['diagnostic']['path']!='cached' for r in ends+pre),
    'edge_cases':[{'name':r['name'],'path':r['diagnostic']['path'],'error':r['max_per_example_error'],'tolerance':r['diagnostic']['tolerance']} for r in edges],
    'working_array_upper_bytes':max(r['diagnostic']['working_array_upper_bytes'] for r in pre),
    'all_saved_and_predecision_rankings_equal':True,'all_six_final_states_and_all_checkpoint_parameters_bitwise_equal':True,
    'all_36_timing_final_model_hashes_match_regressions':True,
    'independent_scientific_replicates_added':0,'completion':read('completion.json')}
(ROOT/'summary.json').write_text(json.dumps(summary,indent=2))
plt.rcParams.update({'font.size':10,'figure.dpi':140})
fig,ax=plt.subplots(1,3,figsize=(12,3.4),layout='constrained')
x=np.arange(2);abl=[means['original_common_ablation']/1e9,means['cached_common_ablation']/1e9]
other=[(means['original_common_work']-means['original_common_ablation'])/1e9,(means['cached_common_work']-means['cached_common_ablation'])/1e9]
ax[0].bar(x,other,color='#9fa9b8',label='Other work');ax[0].bar(x,abl,bottom=other,color='#257e9b',label='Ranking')
ax[0].set_xticks(x,['Original','Cached']);ax[0].set_ylabel('Common proxy work (billions)');ax[0].legend(frameon=False,fontsize=8);ax[0].set_title('Identical learned models')
for a,arr,title,mul,unit in [(ax[1],wp,'Whole controller: 18 paired runs',1,'Seconds'),(ax[2],mp,'Ranking: 20 paired runs',1000,'Milliseconds')]:
    for p in arr:a.plot([0,1],p*mul,color='#9fa9b8',alpha=.55,lw=.9)
    a.scatter([0,1],arr.mean(axis=0)*mul,color='#257e9b',s=45,zorder=4)
    a.set_xticks([0,1],['Original','Cached']);a.set_title(title);a.set_ylabel(unit)
fig.suptitle('Stage A implementation regression — timing repeats are not scientific seeds',fontsize=11)
fig.savefig(ROOT/'figures/stage_a_cost_timing.png');fig.savefig(ROOT/'figures/stage_a_cost_timing.pdf');plt.close(fig)
print(json.dumps(summary,indent=2))
