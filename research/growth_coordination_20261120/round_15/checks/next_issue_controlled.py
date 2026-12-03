"""Score four choices at the first possible service issue of each standard replacement review."""
import argparse
from collections import Counter
import csv
import gzip
from hashlib import file_digest
import io
from itertools import combinations
import json
import math
import mmap
from pathlib import Path
import re
import statistics
from time import perf_counter

import numpy as np

HERE=Path(__file__).resolve().parent
ROUND14=HERE.parents[1]/'round_14'
ROUND15=HERE.parent
LAW='add_retire_old'
PAIRS=tuple(combinations(range(12),2))
AMPS=(-1.,-.5,.5,1.)
ARMS=('standard','stricter','without_fallback','with_fallback')
L10,L20=math.log(10),math.log(20)
TOL=1e-8


def sha(p):
    with p.open('rb') as f:return file_digest(f,'sha256').hexdigest()


def state(ids):
    return tuple(sorted(int(c) for c in ids if c>0))


def unpack(s):
    return tuple(int(e) for e in s.split(',') if e)


def pack(s):
    return ','.join(str(e) for e in s)


def forecast(s,q,masks):
    logits=np.log(q)-np.log1p(-q)
    for e in s:
        edge,offset=divmod(e-1,4)
        i,j=PAIRS[edge]
        sign=1-2*(((masks>>i)^(masks>>j))&1).astype('int8')
        logits=logits+AMPS[offset]*sign
    return 1/(1+np.exp(-logits))


def scores(p,y,theta,valid):
    n=-np.log1p(-p[valid]);pos=-np.log(p[valid]); yy=y[valid]; qq=theta[valid]
    return math.fsum(np.where(yy,pos,n)),math.fsum((1-qq)*n+qq*pos)


def decisions(sk,kt,st,n):
    qualifies=bool(n) and st>=L10
    raised=bool(n) and st>=L20
    complete=raised and kt>=L10
    deletion=bool(n) and sk>=L20
    return dict(standard='T' if qualifies else 'S',stricter='T' if raised else 'S',
                without_fallback='T' if complete else 'S',
                with_fallback='T' if complete else 'K' if deletion else 'S')


def summary(rows,seeds):
    def band(z):
        mean=statistics.mean(z);half=1.96*statistics.stdev(z)/math.sqrt(len(z))
        return dict(mean_nats_per_seed=mean,lower=mean-half,upper=mean+half,pooled_nats=math.fsum(z),
                    seed_wins=sum(v<-TOL for v in z),seed_ties=sum(abs(v)<=TOL for v in z),seed_losses=sum(v>TOL for v in z))
    def metrics(rs,a,base='standard'):
        residual={s:[[],[]] for s in seeds}
        for r in rs:
            assert r['seed'] in residual
            if r['terminal']:continue
            old,new=r['choice_'+base],r['choice_'+a]
            for j,kind in enumerate(('observed','expected')):
                residual[r['seed']][j].append(r[kind+'_'+new]-r[kind+'_'+old])
        return dict(reviews=len(rs),terminal=sum(r['terminal'] for r in rs),service=sum(not r['terminal'] for r in rs),
                    cases=sum(r['next_valid'] for r in rs),different_choices=sum(r['choice_'+a]!=r['choice_'+base] and not r['terminal'] for r in rs),
                    observed=band([math.fsum(z[0]) for z in residual.values()]),expected=band([math.fsum(z[1]) for z in residual.values()]))
    out={}
    for a in ARMS:
        groups={'all':rows}
        for x,b in [('identical_at_review',lambda r:r['choice_'+a]==r['choice_standard']),
                    ('fallback_from_standard_S',lambda r:r['choice_'+a]=='K' and r['choice_standard']=='S'),
                    ('fallback_from_standard_T',lambda r:r['choice_'+a]=='K' and r['choice_standard']=='T'),
                    ('retain_S_stricter_joint_failed',lambda r:r['choice_'+a]=='S' and r['choice_standard']=='T' and r['choice_stricter']=='S'),
                    ('retain_S_increment_failed_after_strict_pass',lambda r:r['choice_'+a]=='S' and r['choice_stricter']=='T'),
                    ('new_signed_true_at_review',lambda r:r['new_true_review']),
                    ('new_signed_false_at_review',lambda r:not r['new_true_review']),
                    ('new_signed_true_at_service',lambda r:not r['terminal'] and r['new_true_next']),
                    ('new_signed_false_at_service',lambda r:not r['terminal'] and not r['new_true_next']),
                    ('changed_truth_before_service',lambda r:not r['terminal'] and r['next_truth']!=r['review_truth'])]:
            groups[x]=[r for r in rows if b(r)]
        out[a]={k:metrics(v,a) for k,v in groups.items()}
        parts=('identical_at_review','fallback_from_standard_S','fallback_from_standard_T','retain_S_stricter_joint_failed','retain_S_increment_failed_after_strict_pass')
        assert sum(out[a][k]['reviews'] for k in parts)==len(rows)
        for kind in ('observed','expected'):
            assert abs(math.fsum(out[a][k][kind]['pooled_nats'] for k in parts)-out[a]['all'][kind]['pooled_nats'])<1e-8
    out['incremental_contrasts']={f'{a}_minus_{b}':metrics(rows,a,b) for a,b in zip(ARMS[1:],ARMS[:-1])}
    out['per_seed']={str(s):{a:dict(
        observed=math.fsum(r['observed_'+r['choice_'+a]]-r['observed_'+r['choice_standard']] for r in rows if r['seed']==s and not r['terminal']),
        expected=math.fsum(r['expected_'+r['choice_'+a]]-r['expected_'+r['choice_standard']] for r in rows if r['seed']==s and not r['terminal']))
        for a in ARMS} for s in seeds}
    return out


def verify_close(errors,k,actual,recorded,tol):
    discrepancy=float(np.max(np.abs(np.asarray(actual)-np.asarray(recorded)),initial=0.))
    errors[k]=max(errors.get(k,0.),discrepancy)
    if discrepancy>tol:raise ValueError((k,discrepancy))


def inspect_review(seed,delay,k,t,panel,paths,gains,errors,cost):
    q,mask,y,valid,theta,truth=panel
    active,issued,nominee,shadow,cut_ids,cut_p=paths
    end=len(q);due=t+delay
    s,new=state(active[k,t]),state(nominee[k,t]); common=tuple(sorted(set(s)&set(new)))
    removed,added=set(s)-set(common),set(new)-set(common)
    assert len(removed)==len(added)==1
    added=added.pop(); removed=removed.pop()
    states={'S':s,'K':common,'T':new}
    p={a:forecast(st,q[t],mask[t]) for a,st in states.items()}
    verify_close(errors,'original_probability_S',p['S'],issued[k,t],2e-14)
    verify_close(errors,'original_probability_T',p['T'],shadow[k,t],2e-14)
    if cut_p is not None:
        assert state(cut_ids[k,t])==common
        verify_close(errors,'original_probability_K',p['K'],cut_p[k,t],2e-14)
    label=valid[t]
    observed={a:scores(pp,y[t],theta[t],label)[0] for a,pp in p.items()}
    sk=observed['S']-observed['K'];kt=observed['K']-observed['T'];st=observed['S']-observed['T']
    verify_close(errors,'gain_identity',sk+kt,st,1e-10)
    pub=gains[(seed,delay,t)]
    assert (s,common,new)==(pub['S'],pub['K'],pub['T']) and due==pub['due'] and int(label.sum())==pub['valid']
    for name,val in [('ST',st),('SK',sk),('KT',kt)]:
        if name in pub:verify_close(errors,'published_gain_'+name,val,pub[name],1e-10)
    # Selection finishes here, using only confirmation responses that have reached the policy.
    choice=decisions(sk,kt,st,int(label.sum()))
    assert choice['standard']==pub['choice'] and pub['terminal']==(due>=end)
    assert pub['installed']==(choice['standard']=='T' and due<end)
    if 'fallback' in pub:assert choice['with_fallback']==pub['fallback']
    now_truth=state(truth[t])
    row=dict(seed=seed,delay=delay,issue=t,due=due,terminal=due>=end,S=pack(s),K=pack(common),T=pack(new),removed=removed,added=added,
             review_truth=pack(now_truth),new_true_review=added in now_truth,review_valid=int(label.sum()),
             gain_SK=sk,gain_KT=kt,gain_ST=st,**{'choice_'+a:b for a,b in choice.items()},
             next_valid=0,next_truth=None,new_true_next=None)
    cost['reviews']+=1;cost['reconstructed_confirmation_probabilities']+=3*len(label)
    cost['confirmation_term_row_products']+=sum(len(st) for st in states.values())*len(label)
    cost['additional_K_forecasts_vs_standard']+=len(label);cost['additional_K_terms_vs_standard']+=len(common)*len(label)
    cost['additional_K_valid_log_losses_vs_standard']+=int(label.sum())
    if due>=end:return row
    future_truth=state(truth[due])
    assert state(active[k,due])==states[choice['standard']],(seed,delay,t,s,choice['standard'],active[k,due])
    if due>t+1: assert all(state(x)==s for x in active[k,t+1:due])
    row.update(next_valid=int(valid[due].sum()),next_truth=pack(future_truth),new_true_next=added in future_truth)
    for arm,u in states.items():
        pred=forecast(u,q[due],mask[due]); yy,xx=scores(pred,y[due],theta[due],valid[due])
        row['observed_'+arm]=yy;row['expected_'+arm]=xx
        if arm==choice['standard']:
            verify_close(errors,'first_service_probability',pred,issued[k,due],2e-14)
    cost['scored_first_service_issues']+=1;cost['held_forward_forecasts']=cost.get('held_forward_forecasts',0)+3*len(q[due])
    cost['held_forward_term_row_products']+=sum(len(st) for st in states.values())*len(q[due])
    cost['held_forward_observed_loss_rows']+=3*int(valid[due].sum())
    return row


def load_r14():
    p=ROUND14/'checks/replacement_parts.csv.gz'; receipt=ROUND14/'checks/replacement_parts.json'
    archive=ROUND14/'prototype/results'/f'{LAW}.npz'
    src=json.loads(receipt.read_text())['source_sha256']; assert sha(archive)==src[archive.name]
    gains={}
    with gzip.open(p,'rt',newline='') as f:
        for r in csv.DictReader(f):
            key=tuple(int(r[k]) for k in ('seed','delay','issue'))
            assert key not in gains
            gains[key]=dict(S=unpack(r['S']),K=unpack(r['K']),T=unpack(r['T']),due=int(r['due']),valid=int(r['valid']),
                SK=float(r['gain_SK']),KT=float(r['gain_KT']),ST=float(r['gain_ST']),terminal=r['terminal']=='True',
                choice='T' if r['old_net10']=='True' else 'S',installed=r['installed']=='True',fallback=r['frozen_choice'])
    return archive,gains,range(91400,91424),7,2,[archive,p,receipt]


def load_r15():
    root=ROUND15/'prototype/results'; manifest=root/'controlled.json'; p=root/'reviews.csv';archive=root/(LAW+'.npz')
    # The single-level manifest entry gives digests without parsing hundreds of MB of other laws.
    with manifest.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as mm:
        digest_block=re.search(rb'"ledgers"\s*:\s*(\{[^{}]*\})',mm)
        if not digest_block:raise ValueError('missing archive digest registry')
        assert json.loads(digest_block.group(1))[archive.name]==sha(archive)
    gains={}
    with p.open(newline='') as f:
        for r in csv.DictReader(f):
            if (r['law'],r['arm'],r['proposed_action'])!=(LAW,'joint','replace'):continue
            key=tuple(int(r[k]) for k in ('seed','delay','issue'))
            assert key not in gains
            gains[key]=dict(S=unpack(r['incumbent']),K=unpack(r['cut']),T=unpack(r['challenger']),
                due=int(r['due']),valid=int(r['valid_cases']),SK=float(r['gain_SK']),KT=float(r['gain_KT']),ST=float(r['gain_ST']),
                terminal=r['terminal']=='True',choice=r['decision'],installed=r['installed']=='True')
    return archive,gains,range(91500,91524),7,2,[archive,p,manifest]


def write_report(report):
    rid=report['round']
    labels={'stricter':'Stricter joint','without_fallback':'Separate, no fallback','with_fallback':'Separate, with fallback'}
    lines=[f'# First effective forecasts on Round {rid} standard replacement reviews','',
        'Every standard joint-gate replacement review on the add-then-retire-original law contributes once. At release, each alternative chooses the incumbent S, proposed replacement T, or the common subset K. Only then is its choice evaluated on the one subsequent issue at which it could first serve. Terminal reviews have zero exposure. All cumulative differences below are nats per seed, including decisions where the forecasts agreed. Intervals are paired means ±1.96 standard errors over the 24 original seeds.','',
        '| Delay | Alternative minus standard | Nonterminal / total reviews | Valid next cases | Changed decisions | Observed difference [95% interval] | Conditional expected difference | Seed wins / ties / losses |',
        '|---:|---|---:|---:|---:|---:|---:|---:|']
    for d,v in report['clocks'].items():
        for a,name in labels.items():
            z=v[a]['all'];y=z['observed'];e=z['expected']
            lines.append(f"| {d} | {name} | {z['service']:,} / {z['reviews']:,} | {z['cases']:,} | {z['different_choices']} | {y['mean_nats_per_seed']:+.2f} [{y['lower']:+.2f}, {y['upper']:+.2f}] | {e['mean_nats_per_seed']:+.2f} | {y['seed_wins']} / {y['seed_ties']} / {y['seed_losses']} |")
    lines+=['','## Which choices account for the difference?','',
        'The first five rows within each clock partition the full fallback-versus-standard contrast. The last two rows regroup the same opportunities by whether the added signed coefficient is part of the true law on the next issue. Each subgroup contributes its loss sum divided by all 24 seeds.','',
        '| Delay | Decision or truth class | Service issues | Differing decisions | Observed contribution | Conditional expected contribution |','|---:|---|---:|---:|---:|---:|']
    for d,v in report['clocks'].items():
        for k,name in [('identical_at_review','Choices agree'),('fallback_from_standard_S','Delete when standard retained S'),('fallback_from_standard_T','Delete when standard selected T'),('retain_S_stricter_joint_failed','Retain S after failure on the raised joint threshold'),('retain_S_increment_failed_after_strict_pass','Retain S after passing the raised threshold and failing the increment'),('new_signed_true_at_service','New signed coefficient true on next issue'),('new_signed_false_at_service','New signed coefficient false on next issue')]:
            z=v['with_fallback'][k]
            lines.append(f"| {d} | {name} | {z['service']:,} | {z['different_choices']} | {z['observed']['mean_nats_per_seed']:+.2f} | {z['expected']['mean_nats_per_seed']:+.2f} |")
    for d,v in report['clocks'].items():
        z=v['incremental_contrasts']
        diffs=[m['observed']['mean_nats_per_seed'] for m in z.values()]
        lines+=['',f'At delay {d}, raising the joint threshold alone contributed {diffs[0]:+.2f} nats per seed. Adding the incremental test while retaining S on rejection contributed {diffs[1]:+.2f} more. Allowing deletion when the replacement failed contributed {diffs[2]:+.2f} relative to that no-fallback choice.']
    w=report['work'];e=report['checks']
    lines+=['','## Chronology, expense and scope','',
        f"The standard choice equalled its recorded decision on all {w['reviews']:,} reviews. On each of {w['scored_first_service_issues']:,} distinct first-service panels its selected full-ID state equalled the archived state, and the probabilities matched to {e['first_service_probability']:.2g}. The prospective decisions used only the review’s settled labels. The conditional expected score uses the original generator probabilities at the next issue’s realized inputs.",'',
        f"Compared with issuing only the standard incumbent and proposed replacement, reconstructing the common subset on all reviews adds {w['additional_K_forecasts_vs_standard']:,} case forecasts, {w['additional_K_terms_vs_standard']:,} signed term–row products and {w['additional_K_valid_log_losses_vs_standard']:,} settled row losses. The offline audit computed {w['held_forward_forecasts']:,} case forecasts for the three possible next states. Those forward evaluations use archived inputs and contribute no search or historical reranking cost. Allocation and timing for actual continuously running policies are separate from these logical counts.",'',
        'Choosing an alternative here changes this single issue only. A full policy taking that edit could have different later incumbents, nominations and review opportunities. This audit estimates neither the cumulative effect of that alternative path nor its deployment cost. '+f'[Registered estimand](next_issue.md) · [Summary, seed intervals and digests](next_issue_controlled_r{rid}.json) · [Every review](next_issue_controlled_r{rid}_reviews.csv.gz) · [Reproduction](next_issue_controlled.py)']
    if rid==15:
        full=report['published_full_path_means']
        lines+=['',f"The independently evolving fallback and standard policies accumulated {full['2']:+.2f} nats per seed at delay two and {full['1']:+.2f} at delay one for fallback minus standard over all 12,288 issued cases per seed. Those full-path totals include subsequent decisions on different histories. The difference between a full-path total and this fixed-opportunity total has no unique attribution to later service. [Registered full-policy results](../prototype/results/summary.json)"]
    (HERE/f'next_issue_controlled_r{rid}.md').write_text('\n'.join(lines)+'\n')


def run(round_id,inputs):
    started=perf_counter();archive,gains,seeds,arm,search,sources=inputs
    rows=[];errors={};ledger_cost=Counter()
    with np.load(archive,allow_pickle=False) as ar:
        for seed in seeds:
            get=lambda name:ar[f'seed_{seed}_{name}']
            q,mask,y,valid,theta,truth=(get(k) for k in ('bases','feature_masks','labels','valid','true_probabilities','true_entry_ids'))
            assert q.shape==mask.shape==y.shape==valid.shape==theta.shape==(216,64)
            panel=q,mask,y,valid.astype(bool),theta,truth
            active,issued,nom,shadow=(get(k)[:,i] for k,i in [('active_ids',arm),('probabilities',arm),('nominee_ids',search),('shadow_probabilities',search)])
            cut_ids=get('cut_ids')[:,search] if round_id==15 else None
            cut_p=get('cut_probabilities')[:,search] if round_id==15 else None
            for k,d in enumerate((2,1)):
                for t in range(24,len(q)):
                    if np.all(nom[k,t]<0):continue
                    s,n=state(active[k,t]),state(nom[k,t])
                    if not (set(s)-set(n) and set(n)-set(s)):continue
                    rows.append(inspect_review(seed,d,k,t,panel,(active,issued,nom,shadow,cut_ids,cut_p),gains,errors,ledger_cost))
    assert {(r['seed'],r['delay'],r['issue']) for r in rows}==set(gains)
    assert len({(r['seed'],r['delay'],r['due']) for r in rows})==len(rows)
    outpath=HERE/f'next_issue_controlled_r{round_id}_reviews.csv.gz'
    fields=list(dict.fromkeys(k for r in rows for k in r))
    with outpath.open('wb') as raw,gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0) as compressed,io.TextIOWrapper(compressed,encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fields);writer.writeheader();writer.writerows(rows)
    report=dict(scope='First effective issue of each frozen standard replacement opportunity; no later adaptive trajectory rescored.',
        round=round_id,law=LAW,adapter_sha256=sha(Path(__file__)),sources={str(p.relative_to(ROUND15.parents[0])):sha(p) for p in [*sources,HERE/'next_issue.md']},
        rows=dict(file=outpath.name,sha256=sha(outpath),bytes=outpath.stat().st_size),checks=errors,work=ledger_cost,
        clocks={d:summary([r for r in rows if r['delay']==d],seeds) for d in (2,1)},elapsed_seconds=perf_counter()-started)
    if round_id==15:
        path=ROUND15/'prototype/results/summary.json'
        ref=json.loads(path.read_text())[LAW]
        report['published_full_path_means']={d:v['full']['observed']['contrasts']['joint']['mean'] for d,v in ref.items()}
        report['sources'][str(path.relative_to(ROUND15.parents[0]))]=sha(path)
    (HERE/f'next_issue_controlled_r{round_id}.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    write_report(report)
    for d,c in report['clocks'].items():
        a=c['with_fallback']['all']
        print(d,a)
        print('steps',[(p,round(m['observed']['mean_nats_per_seed'],3),round(m['expected']['mean_nats_per_seed'],3)) for p,m in c['incremental_contrasts'].items()])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--round',type=int,choices=(14,15),required=True)
    args=parser.parse_args()
    run(args.round,load_r14() if args.round==14 else load_r15())
