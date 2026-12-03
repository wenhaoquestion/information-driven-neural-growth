"""Descriptive analysis of frozen round-2 artifacts. Never trains or tunes."""
import os
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
os.environ['MPLCONFIGDIR'] = str(ROOT / 'mplcache')
os.environ['XDG_CACHE_HOME'] = str(ROOT / 'mplcache')
import csv, json
from collections import Counter
import numpy as np
from scipy.stats import t
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def read(p): return json.loads(p.read_text())
def save(p, x): p.write_text(json.dumps(x, indent=2))
def interval(x):
    x = np.asarray(x, float)
    mean = float(x.mean())
    half = float(t.ppf(.975, len(x)-1) * x.std(ddof=1) / np.sqrt(len(x)))
    return {'n': len(x), 'mean': mean, 'ci95': [mean-half, mean+half], 'values': x.tolist()}

def main():
    rows = read(ROOT/'results/transfer_pilot/test_metrics.json')
    arms = ['original','cached','screened','fixed8','fixed32','fixed32_cost','grow_only','gradmax']
    labels = ['Original','Cached','Screen q1','Fixed 8','Fixed 32','Fixed 32 / budget','Grow only','Scheduled GradMax']
    grouped = {a: sorted([r for r in rows if r['arm']==a], key=lambda r:r['seed']) for a in arms}
    seeds = [r['seed'] for r in grouped['cached']]
    assert len(seeds)==8 and all([r['seed'] for r in grouped[a]]==seeds for a in arms)
    report = {'classification':'one-task, one-split, eight-optimization-seed exploratory pilot', 'arms':{}, 'contrasts':{}}
    for a, rs in grouped.items():
        report['arms'][a] = {k: interval([r[k] for r in rs]) for k in ['work','structural_work','learner_seconds','width','allocated_params','nonzero_params','inference_seconds_full_test','dense_forward_proxy_per_row']}
        report['arms'][a].update({k:interval([r['test'][k] for r in rs]) for k in ['ce','accuracy']})
    for control in ['cached','original','fixed32','fixed32_cost','fixed8','grow_only','gradmax']:
        s,c = grouped['screened'],grouped[control]
        x = interval([r['test']['ce']-v['test']['ce'] for r,v in zip(s,c)])
        x.update({k+'_ratio_of_means':float(np.mean([r[k] for r in s])/np.mean([r[k] for r in c])) for k in ['work','learner_seconds','width']})
        if any(v['structural_work'] for v in c): x['structural_work_ratio_of_means']=float(np.mean([r['structural_work'] for r in s])/np.mean([r['structural_work'] for r in c]))
        report['contrasts']['screened_minus_'+control] = x
    primary = report['contrasts']['screened_minus_cached']
    report['primary'] = {'ce_margin':.005,'resource_target':.85,'quality_upper_below_margin':primary['ci95'][1]<.005,
                         'structural_resource_pass':primary['structural_work_ratio_of_means']<=.85,**primary}
    report['original_cached_equal_test'] = all(a['test']==b['test'] for a,b in zip(grouped['original'],grouped['cached']))
    misses=[]; events=0; dropped=0; beneficial=Counter(); all_beneficial=Counter(); regrets=[]; ce_gaps=[]; divergences=[]
    for r in grouped['screened']:
        shadow=read(ROOT/'results/transfer_shadows'/(r['stem']+'.json'))
        prod=read(ROOT/'results/transfer_pilot'/(r['stem']+'.json'))
        assert shadow['cost']==prod['cost'] and shadow['final_model_sha256']==prod['final_model_sha256']
        for e in shadow['events']:
            sr=e['screen']; rows_full=sr['shadow_all_final']; events+=1; dropped+=len(sr['screened_out_orders'])
            byorder={v['order']:v for v in rows_full}; selected=byorder[e['selected_order']]; full=byorder[sr['shadow_full_winner_order']]
            regret=selected['score']-full['score']; regrets.append(regret)
            ce_gaps.append(min(v['ce'] for v in e['candidates'])-min(v['ce'] for v in rows_full))
            for v in rows_full:
                if v['order'] and v['eligible'] and v['score']<byorder[0]['score']:all_beneficial[v['kind']]+=1
            for order in sr['excluded_beneficial_orders']:beneficial[byorder[order]['kind']]+=1
            if sr['missed_full_winner']:
                misses.append({'seed':r['seed'],'event':e['event'],'full_kind':full['kind'],'selected_kind':selected['kind'],
                               'objective_regret':regret,'selected_ce_minus_full_ce':selected['ce']-full['ce']})
        cached=read(ROOT/'results/transfer_pilot'/f"cached_{r['seed']}_lr0.01.json")
        diverged=[e['event'] for e,c in zip(prod['events'],cached['events']) if e['action']!=c['action'] or e['width_after']!=c['width_after'] or e['start_model_sha256']!=c['start_model_sha256']]
        divergences.append({'seed':r['seed'],'first_event_difference':min(diverged) if diverged else None,'same_final_hash':prod['final_model_sha256']==cached['final_model_sha256']})
    report['shadows']={'events':events,'dropped_candidates':dropped,'missed_full_winners':len(misses),'misses':misses,
                       'excluded_beneficial':dict(beneficial),'all_beneficial':dict(all_beneficial),
                       'mean_conditional_objective_regret':float(np.mean(regrets)), 'max_conditional_objective_regret':float(max(regrets)),
                       'positive_minimum_ce_gap_events':sum(g>1e-14 for g in ce_gaps),'max_minimum_ce_gap':float(max(ce_gaps)),
                       'screen_vs_cached_trajectories':divergences}
    costs=[]
    addendum=read(ROOT/'development_eval_accounting_addendum.json')['runs']
    extra={(r['stage'],r['run']):r['development_evaluation_work'] for r in addendum}
    for folder in sorted((ROOT/'results').iterdir()):
        if not folder.is_dir() or not (folder/'completion.json').exists():continue
        summary=read(folder/'summary.json'); comp=read(folder/'completion.json')
        production=sum(r['work'] for r in summary); shadow=sum(r['shadow_work'] for r in summary)
        dev=sum(r.get('development_evaluation',{}).get('work',extra.get((folder.name,r['stem']),0)) for r in summary)
        costs.append({'stage':folder.name,'trajectories':len(summary),'production_work':production,'shadow_work':shadow,
                      'development_metric_work':dev,'inclusive_work':production+shadow+dev,**comp})
    report['resource_stages']=costs
    report['total_staged_work']=sum(c['inclusive_work'] for c in costs)
    report['staged_trajectories']=sum(c['trajectories'] for c in costs)
    report['staged_wall_seconds']=sum(c['seconds'] for c in costs)
    report['maximum_stage_process_rss_bytes']=max(c['process_peak_rss_bytes'] for c in costs)
    timing=read(ROOT/'results/screen_timing/timings.json')
    report['screen_timing_replay_work']=sum(r['work'] for r in timing)
    # ce_work(n, 10) is reconstructed explicitly below from its frozen helper.
    import sys
    sys.path.insert(0,str(ROOT/'stage_a/code'))
    from cached_rank import ce_work
    report['test_evaluation_work']=sum(3498*32*r['dense_forward_proxy_per_row']+ce_work(3498,10) for r in rows)
    (ROOT/'figures').mkdir(exist_ok=True)
    save(ROOT/'RESULTS.json',report)
    with (ROOT/'paired_seeds.csv').open('w') as f:
        writer=csv.writer(f);writer.writerow(['seed','arm','test_ce','test_accuracy','width','allocated_params','nonzero_params','total_work','structural_work','learner_seconds'])
        for a in arms:
            for r in grouped[a]:writer.writerow([r['seed'],a,r['test']['ce'],r['test']['accuracy'],r['width'],r['allocated_params'],r['nonzero_params'],r['work'],r['structural_work'],r['learner_seconds']])
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':160,'savefig.bbox':'tight'})
    fig,ax=plt.subplots(2,2,figsize=(12,8.6),gridspec_kw={'wspace':.3,'hspace':.48})
    vals=np.array(primary['values']); xx=np.arange(8)
    ax[0,0].bar(xx,vals,color=['#237c78' if v<=.005 else '#c46645' for v in vals]);ax[0,0].axhline(.005,color='#c46645',ls='--',label='Frozen +0.005 margin')
    ax[0,0].axhline(0,color='#888',lw=.8);ax[0,0].set_xticks(xx,[str(s)[-2:] for s in seeds]);ax[0,0].set_xlabel('Optimization seed suffix');ax[0,0].set_ylabel('Screened minus cached test CE')
    ax[0,0].set_title('A  Primary paired quality comparison',loc='left',fontweight='bold');ax[0,0].legend(fontsize=8)
    ci=primary['ci95'];ax[0,0].text(.02,.87,f"Mean {primary['mean']:+.5f}\n95% paired t interval [{ci[0]:+.5f}, {ci[1]:+.5f}]",transform=ax[0,0].transAxes,va='top',fontsize=8.5,bbox={'facecolor':'white','edgecolor':'none','alpha':.9})
    base=report['arms']['cached']; keys=['structural_work','work','learner_seconds'];names=['Structural\nwork','Total\nwork','Run\ntime']
    for offset,a,col in [(-.24,'original','#94999f'),(0,'cached','#465f86'),(.24,'screened','#237c78')]:
        ys=[report['arms'][a][k]['mean']/base[k]['mean'] for k in keys];ax[0,1].bar(np.arange(3)+offset,ys,width=.24,label=a,color=col)
    ax[0,1].axhline(1,color='#999',lw=.8);ax[0,1].set_xticks(np.arange(3),names);ax[0,1].set_ylabel('Ratio to cached mean');ax[0,1].legend(fontsize=8)
    ax[0,1].set_title('B  Work and measured time stay separate',loc='left',fontweight='bold')
    positions={'fixed8':(.58,.278),'fixed32':(.75,.173),'fixed32_cost':(2.35,.174),'gradmax':(.45,.194),
               'grow_only':(.9,.224),'screened':(2.12,.233),'cached':(2.95,.218),'original':(3.56,.195)}
    for a,label in zip(arms,labels):
        m=report['arms'][a]; color='#237c78' if a=='screened' else ('#465f86' if a=='cached' else '#999999')
        ax[1,0].scatter(m['work']['mean']/1e9,m['ce']['mean'],s=20+2*m['width']['mean'],c=color,alpha=.85)
        ax[1,0].annotate(label,(m['work']['mean']/1e9,m['ce']['mean']),xytext=positions[a],textcoords='data',fontsize=8,
                         arrowprops={'arrowstyle':'-','color':'#aaa','lw':.7})
    ax[1,0].set_xlabel('Mean total production work (billion proxy units)');ax[1,0].set_ylabel('Mean official-test CE (lower is better)');ax[1,0].margins(.18)
    ax[1,0].set_title('C  Controls at their actual quality/work points',loc='left',fontweight='bold')
    for a,col in [('cached','#465f86'),('screened','#237c78'),('fixed32','#94999f')]:
        histories=[read(ROOT/'results/transfer_pilot'/(r['stem']+'.json'))['history'] for r in grouped[a]]
        widths=np.array([[h['width'] for h in hs] for hs in histories]);epochs=[h['epoch'] for h in histories[0]]
        ax[1,1].plot(epochs,widths.mean(0),label=a,color=col);ax[1,1].fill_between(epochs,widths.min(0),widths.max(0),color=col,alpha=.12)
    ax[1,1].set_xlabel('Selected-path epochs');ax[1,1].set_ylabel('Dense hidden width (band: seed range)');ax[1,1].legend(fontsize=8)
    ax[1,1].set_title('D  Compactness is a separate outcome',loc='left',fontweight='bold')
    fig.suptitle('Pendigits: frozen transfer pilot, one fixed split and eight optimization seeds',fontsize=14,y=.98)
    fig.text(.05,.005,'Analytical work is not FLOPs. Shadow and development costs are disclosed separately. No task-population inference.',fontsize=8.5,color='#555')
    for ext in ['png','pdf']:fig.savefig(ROOT/'figures'/f'transfer_pilot.{ext}')
    plt.close(fig)
    print(json.dumps({'primary':report['primary'],'shadows':report['shadows'],'staged_trajectories':report['staged_trajectories']},indent=2))

if __name__=='__main__':main()
