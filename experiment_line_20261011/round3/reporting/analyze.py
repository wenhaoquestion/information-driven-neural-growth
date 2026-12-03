"""Saved-result exploration; never trains or selects a configuration."""
from pathlib import Path
import os,sys
ROOT=Path(__file__).resolve().parents[1];OLD=ROOT.parent/'round2'
os.environ['MPLCONFIGDIR']=str(ROOT/'mplcache');os.environ['XDG_CACHE_HOME']=str(ROOT/'mplcache')
import json,csv,math
import numpy as np
from scipy.stats import t
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
def read(p):return json.loads(Path(p).read_text())
def write(p,v):Path(p).write_text(json.dumps(v,indent=2))
def interval(v):
    x=np.array(v,float);m=float(x.mean());half=float(t.ppf(.975,len(x)-1)*x.std(ddof=1)/math.sqrt(len(x)))
    return {'mean':m,'ci95':[m-half,m+half],'values':x.tolist(),'n':len(x)}
def main():
    selection=read(ROOT/'selections.json');pilot=ROOT/'results/pilot';new={r['stem']:r for r in read(pilot/'test_metrics.json')};aliases=read(pilot/'freeze.json')['requests']
    groups={};records=[]
    for label in sorted(set(a['label'] for a in aliases)):
        groups[label]=[new[a['stem']] for a in sorted([a for a in aliases if a['label']==label],key=lambda a:a['seed'])]
    for arm in ['cached','screened','grow_only','fixed32']:
        rs=sorted([r for r in read(OLD/'results/transfer_pilot/test_metrics.json') if r['arm']==arm],key=lambda r:r['seed'])
        for r in rs:
            old=read(OLD/'results/transfer_pilot'/(r['stem']+'.json'));r['work']+=old['development_evaluation']['work']
            r['learner_seconds']+=old['development_evaluation']['seconds'];r['end_epoch']=60
        groups[arm]=rs
    result={'classification':'exposed Pendigits, one split, eight coupled optimization seeds, descriptive only','groups':{},'contrasts':{}}
    for label,rs in groups.items():
        assert len(rs)==8
        result['groups'][label]={k:interval([r[k] for r in rs]) for k in ['width','allocated_params','nonzero_params','work','learner_seconds','dense_forward_proxy_per_row','inference_seconds_full_test','end_epoch']}
        result['groups'][label].update({k:interval([r['test'][k] for r in rs]) for k in ['ce','accuracy']})
        for r in rs:records.append({'label':label,'seed':r['seed'],'stem':r['stem'],'test_ce':r['test']['ce'],'test_accuracy':r['test']['accuracy'],**{k:r[k] for k in ['width','allocated_params','nonzero_params','work','learner_seconds','end_epoch','dense_forward_proxy_per_row']}})
    contrasts=[('scratch_'+a,a) for a in ['cached','screened','grow_only']]+[(a,'screened') for a in ['fixed16','grid_primary','grid_secondary']]
    for arm,base in contrasts:
        x,y=groups[arm],groups[base];assert [r['seed'] for r in x]==[r['seed'] for r in y]
        z=interval([r['test']['ce']-s['test']['ce'] for r,s in zip(x,y)])
        z.update({k+'_ratio':result['groups'][arm][k]['mean']/result['groups'][base][k]['mean'] for k in ['work','width','dense_forward_proxy_per_row','learner_seconds']})
        z['upper_below_ce_margin']=z['ci95'][1]<.005;z['mean_within_ce_margin']=z['mean']<=.005
        z['compact_size_pass']=z['width_ratio']<=1.1 and z['dense_forward_proxy_per_row_ratio']<=1.1
        result['contrasts'][arm+'_minus_'+base]=z
    archived_tuning={}
    for stage in ['transfer_development','transfer_development_extension']:
        for r in read(OLD/'results'/stage/'summary.json'):archived_tuning[r['arm']]=archived_tuning.get(r['arm'],0)+r['work']+r['development_evaluation']['work']
    optical_development=0;old_add={(r['stage'],r['run']):r['development_evaluation_work'] for r in read(OLD/'development_eval_accounting_addendum.json')['runs']}
    for r in read(OLD/'results/development/summary.json'):optical_development+=r['work']+old_add['development',r['stem']]
    grid_cost=read(ROOT/'results/budget_search/completion.json')['executed_work']
    select_cost=selection['scratch_tuning_selection_work'];per_width={h:v['tuning_work']+select_cost/6 for h,v in selection['same_width'].items()}
    scenarios={}
    def scenario(name,search,fit,assumption,method_dev=0,discovery=0):
        scenarios[name]={'task_search_work':search,'historical_method_development_work':method_dev,'once_discovery_work':discovery,'mean_fit_work':fit,'assumption':assumption,
                         'costs':{str(m):{'total':search+method_dev+discovery+m*fit,'per_model':(search+method_dev+discovery)/m+fit} for m in [1,10,100]}}
    for arm in ['cached','screened','grow_only']:
        fit=result['groups'][arm]['work']['mean'];method=optical_development if arm=='screened' else 0
        scenario(arm,archived_tuning[arm],fit,'Reuse method/rate; rediscover width during each training run.',method)
        widths=[r['width'] for r in groups[arm]];cw=float(np.mean([per_width[str(h)] for h in widths]));sf=result['groups']['scratch_'+arm]['work']['mean']
        scenario('discover_once_then_scratch_'+arm,archived_tuning[arm]+cw,sf,'Conditional mean: discover one width, tune it on demand, reuse it for M fresh fits.',method,fit)
        scenario('rediscover_then_scratch_'+arm,archived_tuning[arm]+sum(per_width[str(h)] for h in set(widths)),sf+fit,'Tune the observed width union once; run dynamic discovery before every scratch fit.',method)
    scenario('grid_primary',grid_cost,result['groups']['grid_primary']['work']['mean'],'Reuse development-selected width/config; all grid trials charged.')
    scenario('fixed16',per_width['16'],result['groups']['fixed16']['work']['mean'],'Post-hoc-motivated width16 is given; this is not autonomous width discovery.')
    scenario('screened_task_only',archived_tuning['screened'],result['groups']['screened']['work']['mean'],
             'Method q1 is given and its historical selection is sunk; task-specific rate tuning and each rediscovery are charged.')
    result['accounting']={'historical_pendigits_tuning_by_arm':archived_tuning,'historical_all_56_tuning_work':sum(archived_tuning.values()),
        'screen_development_conservative_all_8_optical_trials':optical_development,'width_conditional_tuning_including_selection':per_width,
        'full_six_width_tuning_suite':sum(per_width.values()),'budget_grid_cost':grid_cost,'scenarios':scenarios}
    stages={p.parent.name:read(p) for p in sorted((ROOT/'results').glob('*/completion.json'))}
    evalcost=read(pilot/'evaluation_timing.json')
    result['execution']={'stages':stages,'new_executed_work':sum(v['executed_work'] for v in stages.values())+select_cost+evalcost['work'],
        'new_training_and_selection_work':sum(v['executed_work'] for v in stages.values())+select_cost,'evaluation':evalcost,
        'new_stage_wall_seconds':sum(v['seconds'] for v in stages.values()),'process_peak_rss_bytes':max(v['process_peak_rss_bytes'] for v in stages.values()),
        'unique_pilot_models':len(new),'pilot_aliases':len(aliases),'failure_records':[str(p.relative_to(ROOT)) for p in sorted((ROOT/'results').glob('failure_*.json'))]}
    result['selected_configurations']={h:v['selected'] for h,v in selection['same_width'].items()}
    result['grid_selected']=selection['grid_primary'];result['primary_q1']=result['contrasts']['scratch_screened_minus_screened'];result['primary_q2']=result['contrasts']['grid_primary_minus_screened']
    write(ROOT/'RESULTS.json',result)
    with (ROOT/'all_seed_results.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
    figdir=ROOT/'figures';figdir.mkdir(exist_ok=True);plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':160,'savefig.bbox':'tight'})
    fig,ax=plt.subplots(2,2,figsize=(12,8.8),gridspec_kw={'hspace':.48,'wspace':.3})
    cols={'screened':'#435d86','scratch_screened':'#267b70','fixed16':'#c78835','grid_primary':'#ac5366','cached':'#9cabc1','grow_only':'#999'}
    labels={'screened':'Dynamic screen','scratch_screened':'Same-width scratch','fixed16':'Fixed16 (motivated)','grid_primary':'Budget grid → 24','cached':'Cached full','grow_only':'Grow only'}
    for a,xoff in [('scratch_screened',-.22),('fixed16',0),('grid_primary',.22)]:
        v=result['contrasts'][a+'_minus_screened']['values'];ax[0,0].scatter(np.arange(8)+xoff,v,color=cols[a],s=25,label=labels[a])
    ax[0,0].axhline(.005,color='#a55',ls='--',lw=1);ax[0,0].axhline(0,color='#999',lw=.7);ax[0,0].set_xticks(range(8),[f'{i:02}' for i in range(8)])
    ax[0,0].set_xlabel('Paired seed suffix');ax[0,0].set_ylabel('Fixed minus dynamic-screen test CE');ax[0,0].legend(fontsize=8)
    ax[0,0].set_title('A  Quality: same width and independent search',loc='left',fontweight='bold')
    order=['cached','grow_only','screened','scratch_screened','fixed16','grid_primary']
    positions={'cached':(11.5,.204),'grow_only':(18,.211),'screened':(11.5,.197),'scratch_screened':(11.5,.219),'fixed16':(18,.238),'grid_primary':(22,.230)}
    for a in order:
        m=result['groups'][a];ax[0,1].scatter(m['width']['mean'],m['ce']['mean'],color=cols[a],s=45)
        ax[0,1].annotate(labels[a],(m['width']['mean'],m['ce']['mean']),xytext=positions[a],textcoords='data',fontsize=8,arrowprops={'arrowstyle':'-','color':'#aaa','lw':.7})
    ax[0,1].set_xlabel('Mean hidden width');ax[0,1].set_ylabel('Mean test CE');ax[0,1].set_xlim(10.5,28);ax[0,1].set_ylim(.192,.247)
    ax[0,1].set_title('B  The budget search chose a wider model',loc='left',fontweight='bold')
    x=np.arange(4);compare=['screened','scratch_screened','fixed16','grid_primary']
    ax[1,0].bar(x,[result['groups'][a]['work']['mean']/1e9 for a in compare],color=[cols[a] for a in compare]);ax[1,0].set_xticks(x,['Dynamic\nscreen','Same-width\nscratch','Fixed16','Grid → 24'])
    ax[1,0].set_ylabel('Mean fit + checkpoint work (billion units)');ax[1,0].set_title('C  Fitting only; search is additional',loc='left',fontweight='bold')
    for a in ['screened_task_only','fixed16','grid_primary']:
        s=scenarios[a];ms=np.array([1,10,100]);y=[s['costs'][str(m)]['per_model']/1e9 for m in ms]
        color=cols['screened'] if a=='screened_task_only' else cols[a];label='Screen: task-only search' if a=='screened_task_only' else labels[a]
        ax[1,1].plot(ms,y,'o-',color=color,label=label)
    s=scenarios['screened'];ax[1,1].plot([1,10,100],[s['costs'][str(m)]['per_model']/1e9 for m in [1,10,100]],'o--',color=cols['screened'],label='Screen: + historical q search')
    ax[1,1].set_xscale('log');ax[1,1].set_xticks([1,10,100],['1','10','100']);ax[1,1].set_xlabel('M retrainings reusing frozen discovery/config');ax[1,1].set_ylabel('Total charged work / M (billion units)');ax[1,1].legend(fontsize=8)
    ax[1,1].set_title('D  Explicit discovery and amortization',loc='left',fontweight='bold')
    fig.suptitle('Compact controls on exposed Pendigits: eight fixed optimization seeds',fontsize=14,y=.98)
    fig.text(.05,.005,'Exploratory only. Panel D separates task-only and historical method-development charges. Fixed16 assumes a given width.',fontsize=8.5,color='#555')
    for ext in ['png','pdf']:fig.savefig(figdir/f'compact_controls.{ext}')
    plt.close(fig)
    print(json.dumps({'primary_q1':result['primary_q1'],'primary_q2':result['primary_q2'],'fixed16':result['contrasts']['fixed16_minus_screened'],'execution':result['execution']},indent=2))
if __name__=='__main__':main()
