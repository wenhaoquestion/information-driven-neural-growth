"""Held-forward global search from released controlled issue histories only."""
import argparse
from collections import Counter, deque
import csv
import gzip
import io
from functools import lru_cache
from hashlib import file_digest
from itertools import combinations, product
import json
import math
import mmap
import os
import re
from pathlib import Path
import statistics
from time import perf_counter

for variable in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
    os.environ[variable]='1'
import numpy as np

HERE=Path(__file__).resolve().parent
RELEASE=HERE.parent/'prototype'/'results'
PROTOCOL='75d30a1ffbd3f4698bc1b767a549c8347d2bd1ae224d7225c313988d905a31ac'
SEEDS=list(range(91400,91424))
PAIRS=tuple(combinations(range(12),2))
ENTRIES=(None,)+tuple((a,b,d) for a,b in PAIRS for d in (-1.,-.5,.5,1.))
STATES=((),)+tuple((i,) for i in range(1,len(ENTRIES)))+tuple((i,j) for i,j in combinations(range(1,len(ENTRIES)),2) if (i-1)//4!=(j-1)//4)
STATE_ID={s:k for k,s in enumerate(STATES)}


def sha(path):
    with path.open('rb') as f:
        return file_digest(f,'sha256').hexdigest()


def edit_distance(x,y):
    return max(len(set(x)-set(y)),len(set(y)-set(x)))


@lru_cache(maxsize=None)
def neighbors(current):
    if len(current)==0:
        indices=tuple(range(len(ENTRIES)))
    elif len(current)==1:
        k=current[0]
        indices=list(range(len(ENTRIES)))+[STATE_ID[tuple(sorted((k,i)))] for i in range(1,len(ENTRIES)) if (i-1)//4!=(k-1)//4]
    else:
        indices={STATE_ID[(k,)] for k in current}
        for k in current:
            indices.update(STATE_ID[tuple(sorted((k,i)))] for i in range(1,len(ENTRIES)) if (i-1)//4!=(k-1)//4)
    return np.array(sorted(indices),dtype=int)


def prediction(state,q,mask):
    eta=np.log(q)-np.log1p(-q)
    for k in state:
        a,b,d=ENTRIES[k]
        parity=1-2*(((mask>>a)^(mask>>b))&1).astype('int8')
        eta=eta+d*parity
    return 1/(1+np.exp(-eta))


def logloss(p,y,valid):
    return np.where(valid,np.where(y,-np.log(p),-np.log1p(-p)),0.).sum()


def coverage():
    assert sha(HERE/'global_controlled_protocol.md')==PROTOCOL
    assert len(STATES)==34585 and len(ENTRIES)==265
    for current,n in [((),265),((1,),525),((1,5),521)]:
        ids=neighbors(current)
        assert len(ids)==n and {STATES[k] for k in ids}=={s for s in STATES if edit_distance(s,current)<=1}
    common={d:[tuple(range(t-d-3,t-d+1)) for t in range(24,216)] for d in (2,1)}
    assert common[2][0]==(19,20,21,22) and common[1][-1]==(211,212,213,214)
    distinct=set(common[1]+common[2]); assert len(distinct)==193
    print('Per clock: 4,608 decisions, 294,912 held-forward cases, 159,367,680 full-state ranks. Shared across clocks: 4,632 unique histories.')


LAW='add_retire_old'
PERIODS=('full','stable','middle','final')
DELAYS=(2,1)
LOCAL=3       # See prototype/study.py POLICIES.
MUTABLE=7
GATE=2        # SEARCH puts mutable_two third. neighbor_counts uses the policy axis.


def state(ids):
    return tuple(sorted(int(e) for e in ids if e>0))


def phase(t):
    return 'stable' if t<56 else 'middle' if t<120 else 'final'


def paired(values):
    mu=statistics.mean(values)
    span=1.96*statistics.stdev(values)/math.sqrt(len(values))
    return dict(seeds=len(values),mean=mu,lower=mu-span,upper=mu+span,
                wins=sum(v< -1e-8 for v in values),ties=sum(abs(v)<=1e-8 for v in values),losses=sum(v>1e-8 for v in values))


def issue_record(seed,t,delay,origin,window,global_best,q,mask,y,valid,theta,local,gate,nom,sizes,issued,pending):
    k=DELAYS.index(delay)
    incumbent=state(gate[k,t]); served=state(local[k,t])
    released=slice(origin-3,origin+1)
    def past(s):
        return float(logloss(prediction(s,q[released],mask[released]),y[released],valid[released]))
    expected=lambda p: float(np.sum(np.where(valid[t],-theta[t]*np.log(p)-(1-theta[t])*np.log1p(-p),0.)))
    glob=global_best.state; pg=prediction(glob,q[t],mask[t]); lp=issued[k,t]
    local_error=float(np.max(abs(prediction(served,q[t],mask[t])-lp)))
    assert local_error<2e-14
    ll=lambda p:float(logloss(p,y[t],valid[t]))
    lg,llocal=ll(pg),ll(lp)
    assert len(neighbors(incumbent)) in (265,521,525)
    nsize=int(sizes[k,MUTABLE,t])
    assert sizes[k,LOCAL,t] in (265,521,525) and nsize in (0,len(neighbors(incumbent)))
    # A trial already pending survives only until its originating issue's first release.
    old_open=any(np.any(nom[k,u]>=0) for u in range(max(24,t-delay+1),t))
    assert bool(nsize)==(not old_open)
    challenger=state(nom[k,t]) if np.any(nom[k,t]>=0) else None
    gate_pending=int(pending[k,t])
    if nsize:
        assert gate_pending==(t if challenger is not None else -1)
    else:
        assert challenger is None and t-delay<gate_pending<t
    dl=lg-llocal
    changed=np.abs(pg-lp)>1e-12
    row=dict(seed=seed,delay=delay,issue=t,phase=phase(t),last_release=origin,
             valid=int(valid[t].sum()),global_state=glob,immediate_state=served,
             global_past=global_best.loss,global_past_rounded=global_best.rounded_loss,global_rounded_ties=global_best.ties,
             global_decimals=global_best.decimal_rechecks,global_refinement_changed=int(global_best.refinement_changed),
             global_loss=lg,immediate_loss=llocal,forward_delta=dl,
             global_expected=expected(pg),immediate_expected=expected(lp),
             changed_valid=int((valid[t]&changed).sum()),immediate_probability_error=local_error,
             gated_incumbent=incumbent,nomination=challenger,eligible=int(bool(nsize)),evaluated_neighbors=nsize,
             immediate_candidates=int(sizes[k,LOCAL,t]),global_issued_term_products=len(q[t])*len(glob),
             immediate_issued_term_products=len(q[t])*len(served))
    if not nsize:
        return row
    neighbor=window.best(incumbent=incumbent); raw=neighbor.loss-global_best.loss
    rounded=round(neighbor.rounded_loss-global_best.rounded_loss,10)
    assert rounded>=0 and (not rounded or edit_distance(incumbent,glob)==2)
    strict=neighbor.rounded_loss<window.rounded_loss(incumbent)
    expected_nom=neighbor.state if strict else None
    assert challenger==expected_nom,(seed,delay,t,challenger,expected_nom)
    if glob!=neighbor.state and rounded==0:
        assert global_best.ties>1
    local_past=past(neighbor.state)
    assert abs(local_past-neighbor.loss)<2e-10
    pn=prediction(neighbor.state,q[t],mask[t])
    row.update(neighbor=neighbor.state,neighbor_past=neighbor.loss,neighbor_past_rounded=neighbor.rounded_loss,
               past_gap=raw,rounded_gap=rounded,distance_to_global=edit_distance(glob,incumbent),
               global_differs_neighbor=int(glob!=neighbor.state),neighbor_rounded_ties=neighbor.ties,
               neighbor_decimals=neighbor.decimal_rechecks,neighbor_refinement_changed=int(neighbor.refinement_changed),
               forward_global_minus_neighbor=lg-ll(pn),neighbor_loss=ll(pn),
               neighbor_probability_changes=int((valid[t]&(np.abs(pn-pg)>1e-12)).sum()))
    return row


def apply_seed(archive,seed,dictionary,account):
    prefix=f'seed_{seed}_'
    get=lambda key: archive[prefix+key]
    q,mask,y,valid=get('bases'),get('feature_masks'),get('labels'),get('valid').astype(bool)
    assert q.shape==mask.shape==y.shape==valid.shape==(216,64) and valid.all()
    theta=get('true_probabilities')
    ids=get('active_ids'); probs=get('probabilities')[:,LOCAL]
    nominee=get('nominee_ids')[:,GATE]; pending=get('pending_review_blocks')[:,GATE]; sizes=get('neighbor_counts')
    assert sizes.shape==(2,8,216) and pending.shape==(2,216) and nominee.shape==(2,216,2)
    z=(2*((mask[:,:,None]>>np.arange(12))&1)-1).astype(np.int8)
    records=[]
    blocks=deque(maxlen=4)
    for origin in range(19,215):
        started=perf_counter()
        block=dictionary.rows(q[origin],z[origin],y[origin],valid[origin])
        duration=perf_counter()-started
        for name in ['shared']+[str(d) for d in DELAYS if 24-d-3<=origin<=215-d]:
            for field in ('input_rows','counted_groups','valid_rows','physical_pair_products','shifted_logloss_values','projection_dot_terms','gram_dot_terms'):
                account[name]['block_'+field]+=block.cost[field]
            account[name]['blocks_built']+=1
            account[name]['block_build_wall_seconds']+=duration
        blocks.append(block)
        if len(blocks)<4:continue
        started=perf_counter()
        window=dictionary.window(blocks); g=window.best()
        duration=perf_counter()-started
        names=['shared']+[str(d) for d in DELAYS if 24<=origin+d<216]
        for name in names:
            costs=account[name]
            costs['window_build_and_global_rank_wall_seconds']+=duration
            for field in ('ranking_candidates_seen','direct_state_group_lookups','unique_decimal_cells'):
                costs['global_only_'+field]+=window.cost[field]
            costs['windows_ranked']+=1; costs['global_direct_contenders']+=g.contenders
            costs['global_decimal_rechecks']+=g.decimal_rechecks;costs['global_refinements_changing_canonical_winner']+=int(g.refinement_changed)
            costs['peak_window_score_array_bytes']=max(costs['peak_window_score_array_bytes'],window.cost['resident_score_array_bytes'])
            costs['peak_four_block_numeric_bytes']=max(costs['peak_four_block_numeric_bytes'],window.cost['retained_block_numeric_array_bytes'])
        started=perf_counter()
        past_slice=slice(origin-3,origin+1)
        raw=logloss(prediction(g.state,q[past_slice],mask[past_slice]),y[past_slice],valid[past_slice])
        assert abs(raw-g.loss)<2e-10
        for d in DELAYS:
            t=origin+d
            if not 24<=t<216:continue
            before=dict(window.cost)
            row=issue_record(seed,t,d,origin,window,g,q,mask,y,valid,theta,ids[:,LOCAL],ids[:,MUTABLE],
                             nominee,sizes,probs,pending)
            for name in ('shared',str(d)):
                for f in ('ranking_candidates_seen','direct_state_group_lookups','unique_decimal_cells'):
                    account[name]['diagnostic_extra_'+f]+=window.cost[f]-before[f]
            records.append(row)
        account['shared']['verification_and_forward_scoring_wall_seconds']+=perf_counter()-started
    assert len(records)==384
    return records


def describe(rows):
    seeds=sorted({r['seed'] for r in rows}); assert seeds==SEEDS
    eligible=[r for r in rows if r['eligible']]
    positive=[r for r in eligible if r['rounded_gap']>0]
    def pooled(items,key):return math.fsum(r[key] for r in items)
    def byseed(items,key):return {s:pooled([r for r in items if r['seed']==s],key) for s in seeds}
    deltas=byseed(rows,'forward_delta')
    gaps=[r['past_gap'] for r in eligible]
    return dict(issues=len(rows),cases=sum(r['valid'] for r in rows),eligibles=len(eligible),blocked=len(rows)-len(eligible),
        nominated=sum(r['nomination'] is not None for r in eligible),eligible_no_nomination=sum(r['nomination'] is None for r in eligible),
        registered_immediate_candidate_ranks=sum(r['immediate_candidates'] for r in rows),
        global_issued_term_products=sum(r['global_issued_term_products'] for r in rows),
        immediate_issued_term_products=sum(r['immediate_issued_term_products'] for r in rows),
        global_loss=pooled(rows,'global_loss'),registered_immediate_loss=pooled(rows,'immediate_loss'),
        forward_delta=pooled(rows,'forward_delta'),forward_by_seed=deltas,paired=paired(list(deltas.values())),
        global_expected=pooled(rows,'global_expected'),immediate_expected=pooled(rows,'immediate_expected'),
        differing_issues=sum(r['global_state']!=r['immediate_state'] for r in rows),differing_cases=pooled(rows,'changed_valid'),
        max_probability_reconstruction_error=max(r['immediate_probability_error'] for r in rows),
        global_history_tied=sum(r['global_rounded_ties']>1 for r in rows),
        forward_counts=dict(better=sum(r['forward_delta']< -1e-10 for r in rows),equal=sum(abs(r['forward_delta'])<=1e-10 for r in rows),worse=sum(r['forward_delta']>1e-10 for r in rows)),
        positive_gap=len(positive),positive_by_seed={s:sum(r['seed']==s for r in positive) for s in seeds},
        equal_rounded=len(eligible)-len(positive),different_canonical=sum(r['global_differs_neighbor'] for r in eligible),
        same_objective_different_function=sum(r['global_differs_neighbor'] and not r['rounded_gap'] for r in eligible),
        two_edits_to_global=sum(r['distance_to_global']==2 for r in eligible),
        historical_gap_total=math.fsum(gaps),historical_mean=statistics.mean(gaps),historical_max=max(gaps),
        historical_rounded_gap_total=pooled(eligible,'rounded_gap'),
        positive_forward_global_minus_neighbor=pooled(positive,'forward_global_minus_neighbor'),
        positive_forward_counts=dict(better=sum(r['forward_global_minus_neighbor']< -1e-10 for r in positive),
            equal=sum(abs(r['forward_global_minus_neighbor'])<=1e-10 for r in positive),
            worse=sum(r['forward_global_minus_neighbor']>1e-10 for r in positive)),
        eligible_forward_global_minus_neighbor=pooled(eligible,'forward_global_minus_neighbor'),
        eligible_forward_changed_cases=pooled(eligible,'neighbor_probability_changes'))


def audit_fixture():
    # An unrelated synthetic panel checks the 216-block tensor interface and the pending boundary.
    from global_scores import Dictionary
    rng=np.random.default_rng(117)
    mask=rng.integers(0,4096,(216,64),dtype=np.uint16)
    q=np.full((216,64),.5); valid=np.ones_like(q,dtype=bool)
    truth=(4,88)
    theta=prediction(truth,q,mask); y=rng.random(q.shape)<theta
    signs=(2*((mask[:,:,None]>>np.arange(12))&1)-1).astype(np.int8)
    local=np.zeros((2,216,2),dtype=np.int16); gate=local.copy()
    nominee=np.full_like(local,-1); pending=np.full((2,216),-1)
    counts=np.zeros((2,8,216),dtype=int);p=np.full((2,216,64),.5)
    dictionary=Dictionary(PAIRS)
    blocks=[dictionary.rows(q[t],signs[t],y[t]) for t in range(19,24)]
    w=dictionary.window(blocks[:4]); g=w.best(); n=w.best(incumbent=())
    assert g.state==truth and n.state in ((4,),(88,))
    local[0,24,0]=n.state[0];p[0,24]=prediction(n.state,q[24],mask[24])
    nominee[0,24]=[n.state[0],0];pending[0,24:26]=24
    counts[0,MUTABLE,24]=265;counts[0,LOCAL,24:26]=265
    row=issue_record(0,24,2,22,w,g,q,mask,y,valid,theta,local,gate,nominee,counts,p,pending)
    assert row['rounded_gap']>0 and row['distance_to_global']==2 and row['eligible']
    w=dictionary.window(blocks[1:])
    row=issue_record(0,25,2,23,w,w.best(),q,mask,y,valid,theta,local,gate,nominee,counts,p,pending)
    assert not row['eligible'] and 'rounded_gap' not in row
    print('Designed panel: two-edit historical winner, native nomination, and the pending block checked.')


def release_digests(path):
    # The writer seals a single-level archive-name-to-digest object in a much larger JSON file.
    with path.open('rb') as f, mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as contents:
        match=re.search(rb'"ledgers"\s*:\s*(\{[^{}]*\})',contents)
        if not match:raise ValueError('missing release archive digest object')
        return json.loads(match.group(1))


def apply_release():
    from global_scores import Dictionary
    started=perf_counter()
    source=RELEASE/(LAW+'.npz');manifest=RELEASE/'controlled.json'
    receipt=release_digests(manifest)
    expected=sha(source)
    assert receipt[source.name]==expected,'archive checksum differs from release manifest'
    dictionary=Dictionary(PAIRS)
    assert dictionary.size==len(STATES)
    for current in ((),(2,),(4,8)):
        assert set(map(dictionary.decode,dictionary.neighborhood(current)))=={STATES[k] for k in neighbors(current)}
    rows=[];account={k:Counter() for k in ('shared','2','1')}
    with np.load(source,allow_pickle=False) as ar:
        for seed in SEEDS:
            rows.extend(apply_seed(ar,seed,dictionary,account))
    rows.sort(key=lambda r:(r['delay'],r['seed'],r['issue']))
    fields=list(dict.fromkeys(k for r in rows for k in r))
    target=HERE/'global_controlled_issues.csv.gz'
    with target.open('wb') as out, gzip.GzipFile(filename='',mode='wb',fileobj=out,mtime=0) as buf, io.TextIOWrapper(buf,newline='',encoding='utf8') as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows)
    summaries={}
    for d in DELAYS:
        per_delay=[r for r in rows if r['delay']==d]
        assert len(per_delay)==4608
        summaries[d]={ph:describe([r for r in per_delay if ph=='full' or r['phase']==ph]) for ph in PERIODS}
        assert account[str(d)]['global_only_ranking_candidates_seen']==159367680
    assert account['shared']['windows_ranked']==4632
    result=dict(law=LAW,delays=DELAYS,seeds=SEEDS,inputs={p.name:sha(p) for p in (source,manifest,HERE/'global_scores.py',HERE/'global_controlled.py',HERE/'global_controlled_protocol.md')},
        issue_output=dict(file=target.name,bytes=target.stat().st_size,sha256=sha(target)),
        dictionary=dictionary.cost,expense=account,elapsed_seconds=perf_counter()-started,summaries=summaries)
    (HERE/'global_controlled.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    write_report(result,rows)
    for d in DELAYS:
        x=summaries[d]['full']
        print(d,{k:x[k] for k in ('paired','eligibles','positive_gap','historical_gap_total','positive_forward_global_minus_neighbor','positive_forward_counts','two_edits_to_global','different_canonical','differing_issues','differing_cases')})


def write_report(result,rows):
    summary=result['summaries']
    lines=['# Global four-block search on the controlled primary stream','',
        'All 24 add-then-retire-original streams contributed 192 scored blocks of 64 cases to each release clock. Each global state minimized the rounded log loss on the latest four released blocks. The registered immediate model could move by one edit each issue. The table gives held-forward cumulative loss per seed in nats. Intervals use ±1.96 paired seed standard errors. Wins mean lower loss for global search.','',
        '| Release delay | Phase | Global | Local immediate | Global minus local [95% interval] | Seed wins / ties / losses |',
        '|---:|---|---:|---:|---:|---:|']
    for d,v in summary.items():
        for phase,r in v.items():
            p=r['paired']
            lines.append(f"| {d} | {phase} | {r['global_loss']/24:.2f} | {r['registered_immediate_loss']/24:.2f} | {p['mean']:+.2f} [{p['lower']:+.2f}, {p['upper']:+.2f}] | {p['wins']} / {p['ties']} / {p['losses']} |")
    lines+=['','## What the single-edit restriction excluded','',
        'At each eligible mutable-two issue, the two searches use the same four released blocks and the same archived incumbent. Positive gaps count strict improvement in the rounded history score. The forward comparison applies both chosen states to that issue’s 64 newly issued cases. Historical sums repeatedly count overlapping releases.','',
        '| Delay | Eligible / all issues | Positive gaps / contributing seeds | Equal gaps | Two edits to global | Historical gain, total / maximum nats | Forward global minus neighbor on positive gaps, total nats | Better / tied / worse forward issues on positive gaps |',
        '|---:|---:|---:|---:|---:|---:|---:|---:|']
    for d,v in summary.items():
        r=v['full'];c=r['positive_forward_counts']
        lines.append(f"| {d} | {r['eligibles']:,} / {r['issues']:,} | {r['positive_gap']} / {sum(bool(v) for v in r['positive_by_seed'].values())} | {r['equal_rounded']:,} | {r['two_edits_to_global']} | {r['historical_gap_total']:.2f} / {r['historical_max']:.2f} | {r['positive_forward_global_minus_neighbor']:+.2f} | {c['better']} / {c['equal']} / {c['worse']} |")
    lines+=['','Across eligible issues, distinct full-ID tuples describe distinct functions on the full signed cube. Different functions can share the same rounded historical objective.']
    for d,v in summary.items():
        r=v['full']
        lines+=['',f"At delay {d}, {r['same_objective_different_function']} eligible issues had different canonical winners at equal rounded loss. There were {r['nominated']:,} nominations and {r['eligible_no_nomination']:,} eligible issues without a strictly improving neighbor. Global and registered immediate service differed on {r['differing_issues']:,} issues and {int(r['differing_cases']):,} of {r['cases']:,} settled probabilities (absolute tolerance 1e−12)."]
    examples=[r for r in rows if r.get('rounded_gap',0)>0 and r['forward_global_minus_neighbor']>1e-10]
    if examples:
        e=max(examples,key=lambda r:r['forward_global_minus_neighbor'])
        lines+=['',f"The largest adverse next-block difference after a strict historical gain occurred at delay {e['delay']}, seed {e['seed']}, issue {e['issue']}. The global state {e['global_state']} saved {e['past_gap']:.3f} nats on the released window against neighbor {e['neighbor']}, then cost {e['forward_global_minus_neighbor']:.3f} extra nats on the next 64 labels."]
    costs=result['expense'];cc=costs['shared']
    lines+=['','## Search expense and verification','',
        f"Each standalone clock ranked {costs['2']['global_only_ranking_candidates_seen']:,} candidate states over 4,608 windows. The registered immediate model ranked {summary[2]['full']['registered_immediate_candidate_ranks']:,} local candidates at delay two and {summary[1]['full']['registered_immediate_candidate_ranks']:,} at delay one. The shared audit ranked {cc['global_only_ranking_candidates_seen']:,} candidates across {cc['windows_ranked']:,} distinct histories, building {cc['blocks_built']:,} released blocks. Reusing a window preserves the history while the two clocks issue separate forecasts on different target blocks.",'',
        f"The peak score vector used {cc['peak_window_score_array_bytes']:,} bytes. Four retained block payloads used up to {cc['peak_four_block_numeric_bytes']:,} bytes and the persistent index arrays used {result['dictionary']['static_index_array_bytes']:,} bytes. These numeric sizes exclude work arrays, Python objects, audit records and process overhead. Building all shared blocks took {cc['block_build_wall_seconds']:.2f} s and building windows plus ranking all global candidates took {cc['window_build_and_global_rank_wall_seconds']:.2f} s in this audit. Extra local rankings and forward verification are charged separately in the receipt.",'',
        f"All eligible registered nominations and pending blocks matched. The maximum absolute difference between reconstructed and archived immediate probabilities was {max(v['full']['max_probability_reconstruction_error'] for v in summary.values()):.3g}. Direct row sums agreed with selected global and neighbor historical losses to 2e−10 nats. The scorer refined {cc['global_decimal_rechecks']:,} global contender rankings at decimal boundaries and changed {cc['global_refinements_changing_canonical_winner']} provisional global winners.",'',
        'Full results cover one controlled law. The intervals describe seed variation on this law. [Registered scope](global_controlled_protocol.md) · [Summary, input digests and costs](global_controlled.json) · [Every issue](global_controlled_issues.csv.gz) · [Runnable check](global_controlled.py)']
    (HERE/'global_controlled.md').write_text('\n'.join(lines)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fixture',action='store_true',help='verify family size, neighborhoods and release clocks without opening results')
    args=parser.parse_args()
    coverage()
    if args.fixture:audit_fixture()
    else:apply_release()
