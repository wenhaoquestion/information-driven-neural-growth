"""Regenerate descriptive tables/figures from immutable saved benchmark outputs."""
import os
os.environ['MPLCONFIGDIR']=str(__import__('pathlib').Path(__file__).resolve().parents[1]/'mplcache')
import csv,json,pathlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import t
ROOT=pathlib.Path(__file__).resolve().parents[1]
LABELS={'fixed8':'Fixed 8','fixed32':'Fixed 32','scheduled_random':'Scheduled random','scheduled_gradmax':'Scheduled GradMax',
        'adaptive_grow':'Adaptive growth','adaptive_full':'Adaptive growth + deletion','adaptive_random':'Adaptive random + deletion',
        'fixed_final':'Fixed discovered width','fixed_final_cost':'Fixed discovered width, full budget'}
ORDER=list(LABELS);COLORS=dict(zip(ORDER,['#777777','#111111','#c4a045','#6c91bf','#7762ad','#b22222','#e78556','#33896e','#056c51']))
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'savefig.bbox':'tight'})

def stat(xs):
    x=np.array(xs);mean=float(x.mean());half=float(t.ppf(.975,len(x)-1)*x.std(ddof=1)/np.sqrt(len(x))) if len(x)>1 else 0
    return {'n':len(x),'mean':mean,'sd':float(x.std(ddof=1)),'ci95_seed_t':[mean-half,mean+half]}
def save(fig,name):
    for ext in ['png','pdf']:fig.savefig(ROOT/'figures'/f'{name}.{ext}')
    plt.close(fig)
def main():
    folder=ROOT/'results/pilot';raw=json.loads((folder/'test_metrics.json').read_text());out={};records=[]
    for stem,row in raw.items():
        r=json.loads((folder/(stem+'.json')).read_text());records.append({'stem':stem,'seed':row['seed'],'method':row['method'],
                'accuracy':row['test']['accuracy'],'ce':row['test']['ce'],'width':row['width'],'params':row['params'],'nonzero':row['nonzero_params'],
                'work':row['cost']['total_work'],'seconds':row['learner_seconds'],'inference_seconds':row['inference_seconds_1797'],
                'forward_proxy':row['dense_forward_work_per_example'],'growth_events':sum(e['action']=='grow' for e in r['events']),
                'delete_events':sum(e['action']=='delete' for e in r['events']),'history':r['history']})
    for method in ORDER:
        rows=[r for r in records if r['method']==method];out[method]={key:stat([r[key] for r in rows]) for key in ['accuracy','ce','width','params','nonzero','work','seconds','inference_seconds','forward_proxy','growth_events','delete_events']}
    pairs={}
    for method in ['adaptive_grow','adaptive_random','fixed8','fixed32','fixed_final','fixed_final_cost','scheduled_gradmax','scheduled_random']:
        paired=[]
        for seed in range(10112000,10112006):
            lhs=next(r for r in records if r['method']=='adaptive_full' and r['seed']==seed);rhs=next(r for r in records if r['method']==method and r['seed']==seed)
            paired.append({'seed':seed,'ce_diff':lhs['ce']-rhs['ce'],'accuracy_diff':lhs['accuracy']-rhs['accuracy'],'params_diff':lhs['params']-rhs['params'],'work_ratio':lhs['work']/rhs['work']})
        pairs[method]={key:stat([p[key] for p in paired]) for key in ['ce_diff','accuracy_diff','params_diff','work_ratio']};pairs[method]['raw']=paired
    (folder/'analysis_summary.json').write_text(json.dumps({'classification':'exploratory; intervals conditional on one dataset/split; no equivalence or confirmatory claim','methods':out,'full_minus_baseline':pairs},indent=2))
    fields=[k for k in records[0] if k!='history']
    with (folder/'metrics.csv').open('w') as f:
        w=csv.DictWriter(f,fields);w.writeheader();w.writerows([{k:r[k] for k in fields} for r in records])
    fig,axes=plt.subplots(1,2,figsize=(12,4.3),layout='constrained')
    for method in ORDER:
        rows=[r for r in records if r['method']==method];x=np.array([r['params'] for r in rows]);y=np.array([r['accuracy']*100 for r in rows]);cost=np.array([r['work']/1e9 for r in rows])
        marker='s' if method=='fixed_final_cost' else 'o'
        axes[0].scatter(x,y,c=COLORS[method],alpha=.28,s=22);axes[0].scatter(x.mean(),y.mean(),c=COLORS[method],s=70,marker=marker,label=LABELS[method])
        axes[1].scatter(cost,y,c=COLORS[method],alpha=.28,s=22);axes[1].scatter(cost.mean(),y.mean(),c=COLORS[method],s=70,marker=marker)
    axes[0].set(xlabel='Final dense allocated parameters',ylabel='Official test accuracy (%)',title='Final size / predictive quality')
    axes[1].set(xlabel='All-branch training work proxy (billions)',ylabel='Official test accuracy (%)',title='Training cost / predictive quality')
    axes[0].legend(fontsize=7,loc='lower right');fig.suptitle('Optical Digits pilot: 6 training seeds, one fixed split',fontsize=12)
    save(fig,'benchmark_tradeoffs')
    fig,axes=plt.subplots(1,2,figsize=(12,4.3),layout='constrained')
    for method in ORDER:
        rows=[r for r in records if r['method']==method];x=np.array([r['params'] for r in rows]);y=np.array([r['ce'] for r in rows]);cost=np.array([r['work']/1e9 for r in rows])
        marker='s' if method=='fixed_final_cost' else 'o'
        for ax,xx in zip(axes,[x,cost]):
            ax.scatter(xx,y,c=COLORS[method],alpha=.28,s=22);ax.scatter(xx.mean(),y.mean(),c=COLORS[method],s=70,marker=marker,label=LABELS[method])
    axes[0].set(xlabel='Final dense allocated parameters',ylabel='Official test cross-entropy (lower is better)',title='Final size / predictive loss')
    axes[1].set(xlabel='All-branch training work proxy (billions)',ylabel='Official test cross-entropy (lower is better)',title='Training cost / predictive loss')
    axes[0].legend(fontsize=7,loc='upper right');fig.suptitle('Optical Digits pilot: test loss and accuracy need separate assessment',fontsize=12)
    save(fig,'benchmark_ce_tradeoffs')
    fig,axes=plt.subplots(1,2,figsize=(11,4),layout='constrained')
    for method in ['adaptive_full','adaptive_grow','adaptive_random','scheduled_gradmax','fixed32']:
        rows=[r for r in records if r['method']==method]
        for r in rows:axes[0].plot([h['epoch'] for h in r['history']],[h['width'] for h in r['history']],c=COLORS[method],alpha=.15)
        hs=rows[0]['history'];widths=np.array([[h['width'] for h in r['history']] for r in rows]);ces=np.array([[h['ce'] for h in r['history']] for r in rows]);costs=np.array([[h['total_work']/1e9 for h in r['history']] for r in rows])
        axes[0].plot([h['epoch'] for h in hs],widths.mean(0),c=COLORS[method],label=LABELS[method],lw=2)
        axes[1].plot(costs.mean(0),ces.mean(0),c=COLORS[method],lw=2)
    axes[0].set(xlabel='Selected-path training epoch',ylabel='Actual hidden tensor width',title='Emergent width (thin lines: all seeds)');axes[0].legend(fontsize=8)
    axes[1].set(xlabel='Cumulative all-branch work proxy (billions)',ylabel='Reused structure-holdout CE',yscale='log',title='Learning trajectory (selection data)');save(fig,'benchmark_trajectories')
    if (folder/'contributions.json').exists():
        ab=json.loads((folder/'contributions.json').read_text())['runs'];fig,axes=plt.subplots(1,2,figsize=(10,4),layout='constrained')
        for method in ['adaptive_full','adaptive_grow','fixed_final']:
            rows=[v for k,v in ab.items() if k.startswith(method+'_')];xx=[];yy=[]
            for r in rows:
                xx.extend(u['immediate_test_ce_increase'] for u in r['units']);yy.extend(u['refit_test_ce_increase_vs_refit_continuation'] for u in r['units'])
            axes[0].scatter(xx,yy,s=12,alpha=.5,c=COLORS[method],label=LABELS[method])
            axes[1].scatter([r['width'] for r in rows],[r['refit_low_cost_count']/r['width'] for r in rows],c=COLORS[method],s=35,label=LABELS[method])
        axes[0].axhline(.002,c='#888',ls='--',lw=1);axes[0].set(xlabel='Immediate single-unit ablation CE increase',ylabel='CE increase after 2-epoch recovery',title='Individual contributions (test evaluator)');axes[0].legend(fontsize=8)
        axes[1].set(xlabel='Final width',ylabel='Fraction with refit CE increase ≤ .002',title='Conditional single-unit recoverability',ylim=(-.05,1.05));save(fig,'unit_contributions')
    lines=['| Method | Test accuracy | Test CE | Width | Dense params | Work (G proxy) | Learner s |','|---|---:|---:|---:|---:|---:|---:|']
    for m in ORDER:
        d=out[m];lines.append(f"| {LABELS[m]} | {100*d['accuracy']['mean']:.2f}% | {d['ce']['mean']:.4f} | {d['width']['mean']:.2f} | {d['params']['mean']:.0f} | {d['work']['mean']/1e9:.3f} | {d['seconds']['mean']:.3f} |")
    (folder/'table.md').write_text('\n'.join(lines)+'\n');print('\n'.join(lines))
if __name__=='__main__':main()
