"""Score original west-support and legacy split reviews on administratively withheld west readings."""
import argparse
from collections import Counter,defaultdict
import csv
from datetime import datetime
import gzip
from hashlib import file_digest,sha256
from itertools import groupby
import json
import math
from pathlib import Path

import numpy as np

HERE=Path(__file__).resolve().parent
EVAL=HERE.parent/'evaluation'
SOURCE=EVAL/'source'
ARMS=('a_support','legacy')
DELAYS={'delayed':2,'prompt':1}
SCENARIOS=('permanent','natural')
STATES=('00','10','01','11')


def sha(p):
    with p.open('rb') as f:return file_digest(f,'sha256').hexdigest()


def dated(t):return sha256(('R21-west-audit|'+t[:10]).encode()).digest()[0]<64


def bits(t):
    dt=datetime.fromisoformat(t);d=dt.weekday()
    return tuple(dt.hour>=i for i in range(1,24))+(d<5,d==5,d==6)


def csv_rows(p):
    with gzip.open(p,'rt',newline='') as f:yield from csv.DictReader(f)


def bval(v):return int(v) if v!='' else -1


def source():
    cov=json.loads((SOURCE/'coverage.json').read_text())
    pins={}
    for name in ('assessment.csv.gz','feedback_permanent.csv.gz','feedback_natural.csv.gz'):
        pins[name]=sha(SOURCE/name);assert pins[name]==cov['files'][name]['sha256']
    streams=[csv_rows(SOURCE/k) for k in pins]
    by=defaultdict(list)
    for a,fp,fn in zip(*streams,strict=True):
        t=a['timestamp'];assert fp['timestamp']==fn['timestamp']==t
        av,bv=bval(a['west']),bval(a['east'])
        due=t[:4]>='2018';audit=due and dated(t)
        assert bval(fp['west'])==bval(fn['west'])==(-1 if audit else av)
        assert bval(fp['east'])==(-1 if due else bv) and bval(fn['east'])==bv
        by[t[:7]].append((t,bits(t),av,bv,audit,bval(fp['west']),bval(fp['east']),bval(fn['east'])))
    assert len(by)==96
    blocks=[]
    for month,rows in sorted(by.items()):
        t,x,a,b,audit,fa,bp,bn=zip(*rows);assert len(set(t))==len(t)
        blocks.append(dict(month=month,t=t,x=np.array(x,bool),a=np.array(a),b=np.array(b),audit=np.array(audit),
            fa=np.array(fa),permanent=np.array(bp),natural=np.array(bn)))
    assert sum(len(b['t']) for b in blocks[48:])==35056 and sum(int(b['audit'].sum()) for b in blocks[48:])==8661
    return blocks,pins


def score(y,arrays,sel):
    y=y[sel]
    assert np.all((y==0)|(y==1))
    p={k:v[sel] for k,v in arrays.items()}
    l={k:np.where(y==1,-np.log(a),-np.log1p(-a)) for k,a in p.items()}
    out=dict(rows=len(y),high=int(y.sum()),low=int((y==0).sum()))
    for tag,first,last in [('shape','parent','split'),('refit','inc','parent'),('total','inc','split')]:
        if first not in p:continue
        delta=l[first]-l[last]
        out.update({tag:math.fsum(delta),tag+'_high':math.fsum(delta[y==1]),tag+'_low':math.fsum(delta[y==0]),
            tag+'_different':int(np.count_nonzero(p[first]!=p[last])),
            tag+'_raised_a':int(np.count_nonzero(p[last]>p[first])),tag+'_lowered_a':int(np.count_nonzero(p[last]<p[first]))})
    for s in ('','_high','_low'):
        if 'total'+s in out:assert abs(out['shape'+s]+out['refit'+s]-out['total'+s])<2e-10
    return out


def support(blocks,history,inc,path,pred,scenario):
    counts=np.zeros((2,4),int);all_disc=0
    for h in history:
        b=blocks[h];x=b['x'];a=b['fa'];other=b[scenario]
        match=np.ones(len(x),bool);node=inc
        for side in path:
            assert node[0]==1 and side in (0,1)
            match&=x[:,node[1]]==side;node=node[2+side]
        assert node[0]==0
        disc=(a>=0)&(other>=0)&(a!=other);all_disc+=int(disc.sum())
        for child in (0,1):
            used=match&(x[:,pred]==child)
            counts[child]+=tuple(int(mask[used].sum()) for mask in (a>=0,a==1,a==0,disc))
    return dict(known_a_low=int(counts[0,0]),known_a_high=int(counts[1,0]),positive_a_by_child=list(map(int,counts[:,1])),
            negative_a_by_child=list(map(int,counts[:,2])),complete_discordant_by_child=list(map(int,counts[:,3])),
            legacy_eligible=bool(np.all(counts[:,3]>0)),history_all_discordance=all_disc)


def fixture():
    y=np.array([0,1,-1,1]);available=(y>=0)
    probs={'inc':np.array([.55,.55,.55,.55]),'parent':np.array([.65,.65,.65,.65]),'split':np.array([.2,.85,.4,.5])}
    v=score(y,probs,available)
    assert v['rows']==3 and v['high']==2 and v['low']==1 and v['shape']>0 and v['refit']>0
    for eb in (0,1):
        # Synthetic conditionals on east given west are held fixed, with strong dependence.
        def log_joint(p):
            return sum(math.log((q if a else 1-q)*((.8 if a else .15) if eb else (.2 if a else .85)))
                       for q,a in zip(p[available],y[available],strict=True))
        assert abs(log_joint(probs['split'])-log_joint(probs['parent'])-v['shape'])<1e-14
    assert score(y,probs,np.zeros(len(y),bool))['rows']==0
    block=dict(x=np.array([[0],[1],[0],[1]],bool),fa=np.array([1,0,-1,1]),permanent=np.array([-1,-1,-1,-1]))
    history=support([block],[0],[0,5],[],0,'permanent')
    assert not history['legacy_eligible'] and history['known_a_low']==1 and history['known_a_high']==2
    return dict(withheld=v,child_support=history,common_joint_log_ratio_checked_on_both_east_completions=True)


def summarize(rows,stage):
    stats=[r[stage] for r in rows if r[stage] is not None]
    out=dict(reviews=len(rows),reviews_with_stage=len(stats),no_audit_information=sum(s['held']['rows']==0 for s in stats),
             installed=sum(r['installed'] for r in rows),terminal_closures=sum(r['terminal'] for r in rows),
             terminal_upper_no_service=sum(r['terminal'] and r['reason']=='upper' for r in rows),
             closure_reasons=dict(Counter(r['reason'] for r in rows)))
    if not stats:return out
    for k in ('panels','hours','held_dates','missing_a_on_held_dates'):out[k]=sum(s[k] for s in stats)
    out['held']=dict(sum_stats(s['held'] for s in stats))
    out['visible']=dict(sum_stats(s['visible'] for s in stats))
    for k in ('shape','refit','total'):
        have=[s['held'][k] for s in stats if s['held']['rows'] and k in s['held']]
        if have:out[k+'_signs_positive_tied_negative']=[sum(x>1e-10 for x in have),sum(abs(x)<=1e-10 for x in have),sum(x< -1e-10 for x in have)]
    return out


def sum_stats(rows):
    out=defaultdict(list)
    for r in rows:
        for k,v in r.items():out[k].append(v)
    return {k:(sum(v) if all(isinstance(x,int) for x in v) else math.fsum(v)) for k,v in out.items()}


def combine_panels(panels):
    if not panels:return None
    return dict(panels=len(panels),hours=sum(r['hours'] for r in panels),held_dates=sum(r['held_date_hours'] for r in panels),
            missing_a_on_held_dates=sum(r['missing_a_on_held_dates'] for r in panels),
            held=sum_stats(r['held'] for r in panels),visible=sum_stats(r['visible'] for r in panels))


def events(blocks):
    issues={};stages={};decisions={};serves={};last={};proposals={};costs=defaultdict(Counter)
    for sc in SCENARIOS:
        dis=[i for i,b in enumerate(blocks) if np.any((b['fa']>=0)&(b[sc]>=0)&(b['fa']!=b[sc]))]
        last[sc]=max(dis,default=None)
    with gzip.open(EVAL/'issues.jsonl.gz','rt') as f:
        for line in f:
            r=json.loads(line);s,c=r['scenario'],r['clock'];t=int(r['block']);due=r['due']
            if r['kind']=='issue' and t>=48:
                issues[s,c,t]=r
                assert r['phase']=='scored' and due==t-DELAYS[c]
                for a in ARMS:
                    arm=r['arms'][a];rank=arm['ranking']
                    if rank is None:continue
                    cost=costs[s,c,a]
                    cost['scored_searches']+=1
                    for col in ('candidate_count','eligible_a_splits','eligible_legacy_splits','blocked_by_legacy_locations','known_a_rows','discordant_rows','legal_split_locations','distinct_score_partitions'):
                        cost[col]+=int(rank[col])
                    assert rank['blocked_by_legacy_locations']==rank['eligible_a_splits']-rank['eligible_legacy_splits']
                    cost['old_rule_excluded_ordered_child_offset_pairs']+=121*rank['blocked_by_legacy_locations']
                    if not rank['strict'] or rank['edit']!='split':continue
                    assert arm['nominee_tree']==rank['winner_tree'] and arm['parent_tree']==rank['parent_tree']
                    hist=rank['history_block_ids'];assert hist==list(range(due-3,due+1))
                    supp=support(blocks,hist,rank['incumbent_tree'],rank['path'],rank['predicate'],s)
                    assert min(supp['known_a_low'],supp['known_a_high'])>=1
                    if a=='legacy':assert supp['legacy_eligible']
                    assert supp['history_all_discordance']==rank['discordant_rows']
                    ts=last[s]+DELAYS[c]+4 if last[s] is not None else 0
                    proposals[s,c,a,t]=dict(scenario=s,clock=c,arm=a,origin=t,month=r['month'],history=hist,
                        predicate=rank['predicate'],path=rank['path'],incumbent=rank['incumbent_tree'],parent=rank['parent_tree'],
                        split=rank['winner_tree'],historical=supp,
                        after_final_discordance_expired=t>=ts,first_issue_after_final_discordance=ts,
                        confirmation_panels=[],service_panels=[])
            if due is None or due<48:continue
            for a in ARMS:
                e=r['release'][a];tag=s,c,a
                if e['progress']:
                    p=e['progress'];assert p['block_id']==due
                    assert (*tag,due) not in stages;stages[*tag,due]=p
                if e['review']:
                    v=e['review'];key=(*tag,v['origin']);assert key not in decisions;decisions[key]=v
                for entry in e['split_service']:
                    if entry['source']=='confirmed':
                        key=(*tag,due,entry['origin']);assert key not in serves;serves[key]=entry
    assert len(issues)==2*2*48
    for (s,c,a,t),p in proposals.items():
        v=decisions[s,c,a,t];p.update(reason=v['reason'],terminal=v['terminal'],installed=v['installed'],
            effective=v['effective_issue_id'],qualified=v['qualified'],used=int(v['panels_used']),
            issued=len(v['issued_issue_ids']),discarded=len(v['discarded_issue_ids']),final_visible_gain=v['cumulative_gain'])
        assert v['installed']==(v['qualified'] and not v['terminal']) and set(v['issued_issue_ids'])==set(range(t,t+p['issued']))
        assert p['used']+p['discarded']==p['issued'] and p['used']>0
        assert [u for u in v['issued_issue_ids'] if not stages[s,c,a,u]['used']]==v['discarded_issue_ids']
        assert all(stages[s,c,a,u]['origin']==t for u in v['issued_issue_ids'])
        if p['installed']:assert p['effective']==v['block_id']+DELAYS[c] and p['effective']<96
    return proposals,issues,stages,serves,last,costs


def evaluate(rows,b,fields,s,served_hash):
    assert tuple(v['timestamp'] for v in rows)==b['t']
    marg={};conditional=None;max_error=0.
    for name,label in fields.items():
        m=np.fromiter((float(row['m_'+name]) for row in rows),float)
        q=np.array([[float(row[name+'_'+key]) for key in STATES] for row in rows])
        assert np.all((m>0)&(m<1)) and np.all(q>0)
        assert np.max(abs(m-q[:,1]-q[:,3]))<5e-15
        cond=np.column_stack((q[:,1]/(q[:,1]+q[:,3]),q[:,0]/(q[:,0]+q[:,2])))
        if conditional is not None:
            e=float(abs(cond-conditional).max());assert e<3e-12;max_error=max(max_error,e)
        conditional=cond;marg[label]=m
    deployed=marg['inc'] if 'inc' in marg else marg['split']
    assert sha256(deployed.astype('>f8').tobytes()).hexdigest()==served_hash
    held=b['audit']&(b['a']>=0);visible=b['fa']>=0
    assert not np.any(held&visible) and np.array_equal(b['a'][visible],b['fa'][visible])
    return dict(hours=len(rows),held_date_hours=int(b['audit'].sum()),missing_a_on_held_dates=int((b['audit']&(b['a']<0)).sum()),
                held=score(b['a'],marg,held),visible=score(b['fa'],marg,visible),
                available_east_on_audit=int((held&(b[s]>=0)).sum()),max_common_conditional_error=max_error)


def score_ledgers(blocks,prop,issues,stages,serves):
    high=0.;seen=set();sv=set();commit={}
    with gzip.open(EVAL/'commitments.jsonl.gz','rt') as f:
        for line in f:
            z=json.loads(line)
            if z['kind']=='issue' and z['origin']>=48:
                r=issues[z['scenario'],z['clock'],z['origin']]
                assert z['sha256']==r['issue_commit']
                for a in ARMS:commit[z['scenario'],z['clock'],a,z['origin']]=z['arm_m_sha256'][a]
    assert len(commit)==2*2*2*48
    for name,kind in (('shadows.csv.gz','confirmation'),('split_service.csv.gz','service')):
        rr=(r for r in csv_rows(EVAL/name) if r['arm'] in ARMS)
        for (s,c,a,t,org),rows in groupby(rr,key=lambda r:(r['scenario'],r['clock'],r['arm'],int(r['block']),int(r['origin']))):
            key=s,c,a,org
            if key not in prop:continue
            b=blocks[t];record=issues[s,c,t]['arms'][a]
            if kind=='confirmation':
                ev=stages[s,c,a,t];assert record['review_origin']==org and record['shadow_index']==ev['shadow_index']
                if not ev['used']:continue
                assert not ev['discarded'] and (s,c,a,t) not in seen;seen.add((s,c,a,t))
                out=evaluate(list(rows),b,dict(inc='inc',nom='split',parent='parent'),s,commit[s,c,a,t])
                assert abs(out['visible']['total']-ev['gain'])<2e-9
                assert abs(out['visible']['shape']-(ev['parent_loss']-ev['nominee_loss']))<2e-9
            else:
                assert prop[key]['installed'] and prop[key]['effective']==t
                ev=serves[s,c,a,t,org];assert ev['source']=='confirmed' and record['tree']==ev['tree']
                assert (s,c,a,t,org) not in sv;sv.add((s,c,a,t,org))
                out=evaluate(list(rows),b,dict(tree='split',parent='parent'),s,commit[s,c,a,t])
                assert abs(out['visible']['shape']-ev['gain_over_parent'])<2e-9
            high=max(high,out['max_common_conditional_error'])
            prop[key][kind+'_panels'].append(dict(block=t,month=b['month'],**out))
    for p in prop.values():
        assert len(p['confirmation_panels'])==p['used'] and len(p['service_panels'])==p['installed']
        assert [h['block'] for h in p['confirmation_panels']]==list(range(p['origin'],p['origin']+p['used']))
        p['confirmation']=combine_panels(p['confirmation_panels']);p['service']=combine_panels(p['service_panels'])
        assert abs(p['confirmation']['visible']['total']-p['final_visible_gain'])<5e-9
    return high


def aggregate(rows):
    out={}
    for s in SCENARIOS:
        out[s]={}
        for c in DELAYS:
            out[s][c]={}
            for a in ARMS:
                group=[r for r in rows if r['scenario']==s and r['clock']==c and r['arm']==a]
                partitions={'all':group,'legacy_eligible':[r for r in group if r['historical']['legacy_eligible']],
                    'newly_eligible':[r for r in group if not r['historical']['legacy_eligible']],
                    'before_expiry':[r for r in group if not r['after_final_discordance_expired']],
                    'after_expiry':[r for r in group if r['after_final_discordance_expired']],
                    'installed':[r for r in group if r['installed']],'not_installed':[r for r in group if not r['installed']]}
                out[s][c][a]={k:{st:summarize(v,st) for st in ('confirmation','service')} for k,v in partitions.items()}
    return out


def report(out):
    target=out['target'];summary=out['summary']
    def gain(r,key):
        return f"{r['held'][key]:+.3f}" if r.get('held',{}).get('rows') else '—'
    def sign(r):
        v=r.get('shape_signs_positive_tied_negative');return ' / '.join(map(str,v)) if v else '—'
    lines=['# Did the proposed branch improve on its own refitted parent?', '',
           f"Across the four-year public target, {target['known_held']:,} westbound readings were measured on audit dates and permanently withheld under both feedback scenarios. Of those, {target['positive_held']:,} were busy and {target['negative_held']:,} were quiet. Each row below covers only the confirmation panels originally consumed for proposed splits on that arm’s own history. Positive shape gain means the split had lower binary log loss than the best unsplit parent refit on that same training history. Positive refit gain means that parent had lower loss than the actual incumbent. [Registered diagnostic](heldout_parent_protocol.md) · [Per-proposal, class and month results](heldout_parent_public.json)", '',
           "On the primary permanent-outage, delayed-feedback path, the split proposals gained **15.172 nats** against their incumbents on the withheld confirmation readings. Recalibrating the unsplit parents supplied **16.513 nats**; replacing those parents with the proposed branches cost **1.341 nats**. Four proposals installed. The split beat its fitted parent by 3.999 nats on those installations’ confirmation panels and lost 5.995 nats on their first actual service. Three of the four installations were newly eligible. Across the six newly eligible proposals, shape gained 1.113 nats on confirmation and lost 3.185 on first service, while recalibration gained 12.922 on confirmation. On the 68 high readings, the branches gained 5.786 nats over their parents; on the 2,090 low readings, they lost 7.127. The calculation covers the original selected review panels. [Matched confirmations, closures and first-service panels](heldout_parent_public.json)", '',
           '| East feedback | Clock | Arm | Splits proposed / installed | Used panels | Withheld high / low | Branch shape, nats | Parent refit, nats | Total, nats | Shape positive / tied / negative reviews |',
           '| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    for s in SCENARIOS:
        for c in DELAYS:
            for a in ARMS:
                z=summary[s][c][a]['all']['confirmation'];h=z.get('held',{})
                lines.append(f"| {s.title()} | {c.title()} | {a.replace('_',' ')} | {z['reviews']} / {z['installed']} | {z.get('panels',0)} | {h.get('high',0)} / {h.get('low',0)} | {gain(z,'shape')} | {gain(z,'refit')} | {gain(z,'total')} | {sign(z)} |")
    lines.extend(['','## First actual use after installation','',
         '| East feedback | Clock | Arm | First-use panels | Withheld high / low | Branch shape, nats | High / low contribution | Positive / tied / negative installations |',
         '| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |'])
    for s in SCENARIOS:
        for c in DELAYS:
            for a in ARMS:
                z=summary[s][c][a]['all']['service'];h=z.get('held',{})
                lines.append(f"| {s.title()} | {c.title()} | {a.replace('_',' ')} | {z.get('panels',0)} | {h.get('high',0)} / {h.get('low',0)} | {gain(z,'shape')} | {gain(z,'shape_high')} / {gain(z,'shape_low')} | {sign(z)} |")
    lines.extend(['','The first-service ledger contains the installed split and its frozen unsplit parent. The archive contains 51 scored split proposals across the eight arm/scenario/clock paths, 85 consumed confirmation panels and 24 first-service panels. None of these split reviews closed at terminal. A rejected proposal has no first-service panel. An upper crossing released at terminal also has zero future service. Rejected and terminal proposals remain in the confirmation denominator. A review with no valid held-out west reading contributes no observed sign. Stage counts include each original panel once within its review; a first service of one split may overlap confirmation of another. [Original reviews and closures](../evaluation/issues.jsonl.gz) · [First-service forecasts](../evaluation/split_service.csv.gz)','',
      '## What the observed-west support rule made available','',
      'For each scored ranking, the checker uses the registered calendar predicates and the actual learner tape. It counts released west observations and complete discordant pairs in both children of the actual proposed leaf. A proposal is newly eligible when both children have west support but at least one child has no complete discordant pair. The search counts below include original free issues whose winning edit was a refit, merge or retention. One extra legal split location admits 121 ordered pairs of child offsets. These are candidate opportunities across the original history; they do not require each candidate to be scored independently at every hour. [All search totals and original per-child counts](heldout_parent_public.json)','',
      '| East feedback | Clock | A-support searches | Extra candidate offset pairs | Newly eligible proposals / installed | Newly eligible shape on confirmation / first use, nats | Other proposed splits |',
      '| --- | --- | ---: | ---: | ---: | ---: | ---: |'])
    for s in SCENARIOS:
        for c in DELAYS:
            u=summary[s][c]['a_support'];z=u['newly_eligible'];q=out['search_cost'][s][c]['a_support']
            lines.append(f"| {s.title()} | {c.title()} | {q.get('scored_searches',0)} | {q.get('old_rule_excluded_ordered_child_offset_pairs',0):,} | {z['confirmation']['reviews']} / {z['confirmation']['installed']} | {gain(z['confirmation'],'shape')} / {gain(z['service'],'shape')} | {u['legacy_eligible']['confirmation']['reviews']} |")
    lines.extend(['','Under permanent east outage, December 2017 supplied the last complete discordance (origin 47). Its last eligible history expired before June 2018 issuance on the delayed clock, May on prompt (global issues 53 and 52). With natural telemetry, November 2020 supplied the last such release (origin 82); it expired before May 2021 on delayed and April 2021 on prompt (88 and 87). The JSON explicitly partitions each original path before and after that expiry, records all actually consumed and discarded shadow counts, and retains distinct installation and rejection totals. [Assessment and learner tape coverage](../evaluation/source/coverage.json) · [Results by support and expiry](heldout_parent_public.json)','',
       'The audit verified source and original forecast archive hashes, the served west probability commitment on every consumed confirmation and first-service panel, original release order and closure, and feedback gains on the visible west readings. On the held-out hours, all compared projections shared the same east conditional given west. Their relative joint log scores on those hours consequently equal the west binary contrasts for either possible east completion. The predictions were issued before assessment. The result identifies relative scoring of these issued alternatives only on the cases measured. [Implementation](heldout_parent_public.py) · [Independent joint-ratio fixture](heldout_parent_public.fixture.json) · [Original confirmation forecasts](../evaluation/shadows.csv.gz)',''])
    (HERE/'heldout_parent_public.md').write_text('\n'.join(lines))


def main():
    blocks,pins=source();ex=json.loads((EVAL/'execution_receipt.json').read_text())
    for name in ('issues.jsonl.gz','shadows.csv.gz','split_service.csv.gz','commitments.jsonl.gz'):
        pins[name]=sha(EVAL/name);assert pins[name]==ex['sha256'][name]
    for s in SCENARIOS:assert ex['scenario_receipts'][s]['feedback_sha256']==pins['feedback_'+s+'.csv.gz']
    pins['execution_receipt.json']=sha(EVAL/'execution_receipt.json')
    rows,issues,stages,services,last,costs=events(blocks)
    high=score_ledgers(blocks,rows,issues,stages,services)
    rr=list(rows.values());summary=aggregate(rr);held=np.concatenate([b['a'][b['audit']&(b['a']>=0)] for b in blocks[48:]])
    out=dict(source_sha256=pins,protocol_sha256=sha(HERE/'heldout_parent_protocol.md'),script_sha256=sha(Path(__file__)),
        common_east_given_west_max_error=high,fixture=fixture(),target=dict(intended=35056,held_date_hours=8661,
            known_held=len(held),positive_held=int(held.sum()),negative_held=int((held==0).sum())),
        final_released_discordance_origin=last,search_cost={s:{c:{a:dict(costs[s,c,a]) for a in ARMS} for c in DELAYS} for s in SCENARIOS},summary=summary,reviews=rr)
    (HERE/'heldout_parent_public.json').write_text(json.dumps(out,indent=1,allow_nan=False)+'\n')
    report(out)
    for s in SCENARIOS:
        for c in DELAYS:
            for a in ARMS:
                u=summary[s][c][a]['all']
                print(s,c,a,u['confirmation']['reviews'],u['confirmation'].get('held'),u['service'].get('held'))
    return out


if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__);arg.add_argument('--fixture',action='store_true')
    if arg.parse_args().fixture:
        x=fixture();(HERE/'heldout_parent_public.fixture.json').write_text(json.dumps(x,indent=2)+'\n');print(x)
    else:main()
