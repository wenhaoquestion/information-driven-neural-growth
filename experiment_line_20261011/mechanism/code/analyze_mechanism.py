"""Analyze the complete frozen exploratory pilot; never train/select an arm."""
import csv
import json
from pathlib import Path
import sys
import numpy as np
from scipy.stats import t
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import run_mechanism as mech


def interval(values):
    z=np.asarray(values,dtype=float); n=len(z); mean=float(z.mean())
    sd=float(z.std(ddof=1)); radius=float(t.ppf(.975,n-1)*sd/np.sqrt(n))
    return dict(n=n,mean=mean,sd=sd,ci95_t=[mean-radius,mean+radius],median=float(np.median(z)),
                minimum=float(z.min()),maximum=float(z.max()))


def csvwrite(path,rows):
    with path.open('w',newline='') as handle:
        writer=csv.DictWriter(handle,fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)


def main():
    source=mech.ROOT/'pilot'; dest=mech.ROOT/'analysis'
    cfg=json.loads((source/'freeze.json').read_text())['config']
    index=json.loads((source/'run_index.json').read_text())
    assert index['completed']==len(cfg['seeds']) and index['failed']==0
    budgets=cfg['budgets']; seeds=cfg['seeds']; arms=mech.ARMS
    risk={a:np.zeros((len(seeds),len(budgets))) for a in arms}
    wall={a:[] for a in arms}; work={a:[] for a in arms}; steps={a:[] for a in arms}
    trajectory_rows=[]; event_rows=[]; cost_rows=[]; byseed={}
    for i,seed in enumerate(seeds):
        data=json.loads((source/'results'/f'{seed}.json').read_text())
        assert data['complete'] and data['seed']==seed
        mech.assert_pairing(data['trajectories'])
        byseed[seed]={}
        for tr in data['trajectories']:
            a=tr['arm']; b=tr['budget']; j=budgets.index(b)
            byseed[seed][(a,b)]=tr
            risk[a][i,j]=tr['final_excess_risk']
            wall[a].append(tr['learner_seconds']); work[a].append(tr['total_proxy'])
            nsteps=sum(e['fit']['steps'] for e in tr['events']); steps[a].append(nsteps)
            p=mech.ref.unpack(tr['final_parameters'])
            row=dict(seed=seed,arm=a,budget_per_arrival=b,allocated_total_proxy=7*b,
                     actual_total_proxy=tr['total_proxy'],final_excess_risk=tr['final_excess_risk'],
                     final_total_risk=tr['final_risk'],final_width=len(p['a']),
                     dense_parameters=sum(x.size for x in p.values()),nonzero_parameters=sum(int(np.count_nonzero(x)) for x in p.values()),
                     fit_steps=nsteps,fit_visits=sum(e['fit']['total_fit_visits'] for e in tr['events']),
                     clipped_steps=sum(e['fit']['clipped_steps'] for e in tr['events']),
                     intentionally_withheld_proxy=sum(e['intentionally_withheld_proxy'] for e in tr['events']),
                     learner_seconds=tr['learner_seconds'])
            trajectory_rows.append(row)
            cost_rows.append(dict(seed=seed,arm=a,budget_per_arrival=b,**tr['cumulative_costs']))
            cumulative_work=0
            for e in tr['events']:
                cumulative_work+=e['total_event_proxy']
                event_rows.append(dict(seed=seed,arm=a,budget_per_arrival=b,event=e['t'],width=e['width'],
                   dense_parameters=e['parameters'],excess_risk=e['excess_risk_after'],fit_steps=e['fit']['steps'],
                   fit_visits=e['fit']['total_fit_visits'],clipped_steps=e['fit']['clipped_steps'],
                   actual_batch_contents_sha256=e['fit']['actual_batch_contents_sha256'],
                   moment_label_accesses=e['moment_label_accesses'],event_proxy=e['total_event_proxy'],
                   cumulative_proxy=cumulative_work,cumulative_learner_seconds=e['cumulative_learner_seconds']))
    x=np.log(7*np.asarray(budgets))
    auc={a:np.trapezoid(risk[a],x,axis=1)/(x[-1]-x[0]) for a in arms}
    auc_rows=[dict(seed=s,**{f'auc_{a}':float(auc[a][i]) for a in arms},
                 H_minus_D=float(auc['H'][i]-auc['D'][i]),L_minus_R=float(auc['L'][i]-auc['R'][i]),
                 H_minus_R=float(auc['H'][i]-auc['R'][i])) for i,s in enumerate(seeds)]
    contrasts={}
    for left,right,label in [('H','D','direction_H_minus_D'),('L','R','opportunity_L_minus_R'),('H','R','algorithm_H_minus_R')]:
        delta=auc[left]-auc[right]
        contrasts[label]=dict(**interval(delta),left_wins=int(np.count_nonzero(delta<0)),ties=int(np.count_nonzero(delta==0)),
             provisional_margin=cfg['provisional_mean_auc_effect_margin'],
             by_budget=[dict(budget=b,**interval(risk[left][:,j]-risk[right][:,j]),left_wins=int(np.count_nonzero(risk[left][:,j]<risk[right][:,j]))) for j,b in enumerate(budgets)])
    summary=dict(classification='exploratory pilot, unadjusted descriptive intervals; not confirmation',
          independent_seeds=len(seeds),trajectories=len(trajectory_rows),failed_seeds=index['failed'],
          primary_descriptive_contrast='direction_H_minus_D',auc={a:interval(auc[a]) for a in arms},contrasts=contrasts,
          by_budget={a:[dict(budget=b,**interval(risk[a][:,j])) for j,b in enumerate(budgets)] for a in arms},
          runtime={a:dict(total_seconds=float(sum(wall[a])),mean_seconds=float(np.mean(wall[a])),median_seconds=float(np.median(wall[a]))) for a in arms},
          mean_total_proxy={a:float(np.mean(work[a])) for a in arms},mean_steps={a:float(np.mean(steps[a])) for a in arms},
          D_L_exact_identity=True,all_widths_scheduled=[1,2,3,4,5,6,7],final_dense_parameters=92,
          whole_invocation_seconds=index['whole_seconds'],process_high_water_rss_bytes=index['process_high_water_rss'],
          audit='All raw trajectories reread; paired sequence, age, state identity and cost checks rerun.',
          cost_unit='Phase6 declared algorithmic scalar-work proxy, not hardware FLOPs')
    for name,rows in [('trajectory_metrics.csv',trajectory_rows),('event_metrics.csv',event_rows),('cost_ledger.csv',cost_rows),('seed_auc.csv',auc_rows)]:
        csvwrite(dest/name,rows)
    (dest/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    colors={'H':'#16697a','D':'#e07a5f','L':'#9e5c96','R':'#3c7040'}
    names={'H':'H: historical','D':'D/L: direction discarded','R':'R: efficient random'}
    fig,axes=plt.subplots(1,3,figsize=(14,4.3),constrained_layout=True)
    for a in ('H','D','R'):
        means=risk[a].mean(axis=0); sem=risk[a].std(axis=0,ddof=1)/np.sqrt(len(seeds))
        axes[0].plot(7*np.array(budgets)/1e6,means,'o-',color=colors[a],label=names[a])
        axes[0].fill_between(7*np.array(budgets)/1e6,means-2.04*sem,means+2.04*sem,color=colors[a],alpha=.12)
    axes[0].set(xlabel='Total allocated proxy (millions)',ylabel='Final excess population risk',title='Same allocated cap')
    axes[0].legend(fontsize=8)
    for left,right,label,color in [('H','D','H - D (direction)','#16697a'),('L','R','L - R (opportunity)','#a35793')]:
        delta=risk[left]-risk[right]; means=delta.mean(axis=0); error=2.04*delta.std(axis=0,ddof=1)/np.sqrt(len(seeds))
        axes[1].errorbar(np.array(budgets)/1e6,means,yerr=error,fmt='o-',label=label,color=color,capsize=3)
    axes[1].axhline(0,color='black',lw=.8); axes[1].set(xlabel='Per-arrival cap (million proxy)',ylabel='Paired mean risk difference',title='Directions and opportunities separated')
    axes[1].legend(fontsize=8)
    axes[2].scatter(auc['D'],auc['H'],s=25,color=colors['H'],alpha=.8)
    low=min(auc['D'].min(),auc['H'].min()); high=max(auc['D'].max(),auc['H'].max())
    axes[2].plot([low,high],[low,high],'k--',lw=1)
    axes[2].set(xlabel='D: random, matched opportunities AUC',ylabel='H: historical direction AUC',title='32 independent problem seeds')
    for ax in axes: ax.grid(alpha=.18)
    for ext in ('png','pdf'): fig.savefig(mech.ROOT/'figures'/f'mechanism_contrasts.{ext}',dpi=170)
    plt.close(fig)
    fig,axes=plt.subplots(1,3,figsize=(14,4),constrained_layout=True)
    middle=6400000
    for a in ('H','D','R'):
        evs=[[byseed[s][(a,middle)]['events'][j] for s in seeds] for j in range(7)]
        cost=np.cumsum([np.mean([e['total_event_proxy'] for e in group]) for group in evs])/1e6
        means=[np.mean([e['excess_risk_after'] for e in group]) for group in evs]
        axes[0].plot(cost,means,'o-',label=names[a],color=colors[a])
        axes[1].plot(np.arange(1,8),[np.mean([e['fit']['steps'] for e in group]) for group in evs],'o-',label=names[a],color=colors[a])
    axes[0].set(xlabel='Cumulative executed proxy (millions)',ylabel='Excess population risk',yscale='log',title='6.4M cap: training trajectory')
    axes[0].legend(fontsize=8)
    axes[1].set(xlabel='Arrival',ylabel='Adam steps per arrival',title='D and L share H fitting opportunities')
    axes[2].step(np.arange(1,8),np.arange(1,8),where='post',color='#555555')
    axes[2].scatter(np.arange(1,8),np.arange(1,8),color='#555555')
    axes[2].set(xlabel='Arrival',ylabel='Allocated units (all arms)',title='Scheduled size; no autonomous claim',ylim=(.5,7.5))
    for ax in axes: ax.grid(alpha=.18)
    for ext in ('png','pdf'): fig.savefig(mech.ROOT/'figures'/f'training_cost_and_size.{ext}',dpi=170)
    plt.close(fig)
    print(json.dumps({k:summary[k] for k in ['independent_seeds','trajectories','contrasts','runtime','mean_steps','whole_invocation_seconds']},indent=2))


if __name__=='__main__': main()
