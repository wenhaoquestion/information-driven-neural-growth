"""Reconcile candidate work, shadow use, bank dimensions and per-phase costs from original events."""
from collections import Counter,defaultdict
import csv
import gzip
import hashlib
import json
from pathlib import Path
from statistics import mean,median
from time import perf_counter_ns

import numpy as np

from analysis_common import CLOCKS,HERE,LABELS,LAWS,MODES,OUT,SEEDS,write

NATIVE=MODES[:11]


def leaves(t):
    return 1 if t[0]==0 else leaves(t[2])+leaves(t[3])


def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def bench_product():
    from timing import fixture
    panels=[p for p,_,_ in fixture()];samples=[];fingerprints=[]
    for _ in range(3):
        h=hashlib.sha256();spent=0
        for q in panels:
            t=perf_counter_ns();n=q[:,1]+q[:,3];s=q[:,2]+q[:,3]
            out=np.stack(((1-n)*(1-s),n*(1-s),(1-n)*s,n*s),axis=1)
            spent+=perf_counter_ns()-t;h.update(out.astype('>f8').tobytes())
        samples.append(spent);fingerprints.append(h.hexdigest())
    assert len(set(fingerprints))==1
    return dict(panels=len(panels),hours=sum(map(len,panels)),samples_ns=samples,sha256=fingerprints[0],median_us=median(samples)/len(panels)/1000)


def main():
    meta=json.loads((OUT/'controlled.json').read_text());timing=json.loads((HERE/'timing.json').read_text())
    assert timing['model_lock_sha256']==sha(HERE/'model_lock.json')
    per=[];work=[];models=defaultdict(list)
    for law in LAWS:
        assert sha(OUT/f'{law}.jsonl.gz')==meta['event_ledgers'][f'{law}.jsonl.gz']
        with gzip.open(OUT/f'{law}.jsonl.gz','rt') as log,np.load(OUT/f'{law}.npz') as f:
            for seed,line in zip(SEEDS,log,strict=True):
                evt=json.loads(line);assert evt['seed']==seed
                cnt=f[f'seed_{seed}_neighbor_counts'];act=f[f'seed_{seed}_tree_ids'];catalog=evt['tree_catalog']
                for ci,d in enumerate(CLOCKS):
                    for mi,m in enumerate(NATIVE):
                        path=evt['clocks'][str(d)]['policies'][m];z=path['work'];cut=z['cut_work'];sc=z['scored'];wa=z['warm']
                        bt=path['before_terminal_work']['scored'];terminal={k:sc[k]-bt[k] for k in sc}
                        assert sc['issued_rows']==192*64 and wa['issued_rows']==24*64
                        assert z['pending_rows']==0 and z['pending_payload_bytes']==0 and terminal['release_blocks']==d
                        ranks=path['rankings'];hist=sum(int(r['candidate_count']) for r in ranks)
                        assert len(ranks)==sc['rankings'] and hist==int(cnt[ci,mi].sum())==sc['ranked_candidates']
                        for k in ('eligible_splits','ineligible_splits','distinct_partitions','distinct_score_partitions'):
                            if k in sc:assert sum(int(r[k]) for r in ranks)==sc[k]
                        assert sc['used_shadow_panels']+sc['discarded_shadow_panels']==sc['shadow_panels']
                        if m=='bank':
                            assert sc['bank_expert_rows_issued']==192*64*1331 and z['bank_entries']==1331
                            assert z['bank_raw_stump_options']==12*121 and z['peak_bank_score_vector_bytes']==4*1331*8
                        warm_rank=([path['commission']['root_ranking']] if path['commission']['root_ranking'] is not None else [])+path['commission']['warm_rankings']
                        assert cut['ranked_candidates']==sum(k['candidate_count'] for k in warm_rank)
                        name=dict(law=law,seed=seed,delay=d,policy=m)
                        for stage,ops in (('warm_origin',wa),('commission',cut),('scored_ordinary',bt),('terminal',terminal)):
                            work.append(dict(**name,phase=stage,**ops))
                        total=Counter();total.update(wa);total.update(sc);total.update(cut)
                        tm=evt['timing'][str(d)][m]
                        demand=dict(**name,rankings=len(ranks),online_candidates=hist,warm_candidates=cut['ranked_candidates'],
                            scored_splits_eligible=sc['eligible_splits'],scored_splits_unsupported=sc['ineligible_splits'],
                            unique_support_partitions=sc['distinct_partitions'],unique_scoring_partitions=sc.get('distinct_score_partitions',sc['distinct_partitions']),
                            scoring_candidate_rows=total['candidate_score_rows'],actual_row_offset_scores=total['score_offset_rows'],
                            bank_offset_score_cells=total['bank_score_offset_rows'],partition_projection_cells=total['split_score_projection_cells'],
                            past_read_bytes=sc['history_reread_bytes'],warm_read_bytes=cut['cut_reread_bytes'],shadows=sc['shadow_panels'],
                            used=sc['used_shadow_panels'],discarded=sc['discarded_shadow_panels'],bank_emitted_expert_rows=sc['bank_expert_rows_issued'],
                            bank_scored_discordant_expert_rows=total['bank_expert_rows_scored'],
                            scored_issued_joint_scalar_values=sc['issued_rows']*4,scored_shadow_joint_scalar_values=sc['shadow_rows']*4,
                            first_service_comparisons=total['service_comparisons'],peak_array_bytes=z['peak_state_array_bytes'],
                            peak_history_bytes=z['peak_history_bytes'],peak_pending_bytes=z['peak_pending_payload_bytes'],peak_cut_bytes=z['peak_cut_numeric_bytes'],
                            peak_archive_bytes=z['peak_archive_bytes'],peak_grouped_workspace_bytes=z['peak_group_workspace_bytes'],bank_metadata_bytes=z['bank_metadata_bytes'],
                            max_served_leaves=max((leaves(catalog[i]) for i in set(act[ci,mi,24:]) if i>=0),default=0),
                            **tm)
                        per.append(demand);models[law,d,m].append(demand)
    write(OUT/'seed_resources.csv',per);write(OUT/'phase_resources.csv',work)
    product=bench_product()
    rows=['# Work and memory for the direction-selection study','',
        'Each native model receives the same externally supplied joint base and known binary predicates. Original event timings include its release, history, four-way forecasts and any search or shadow work. Peak state counts retained NumPy arrays. The grouped kernel workspace counter measures named numerical buffers; the separate tracemalloc high-water readings include temporary allocations tracked by Python. Neither measure is process RSS.','',
        '## Heterogeneous law under two-block feedback','',
        '| Policy | Warm candidates | Searches | Online candidates | Eligible / unsupported splits | Distinct scoring partitions | Shadow panels issued / discarded | Peak retained bytes |',
        '| --- | ---:| ---:| ---:| --- | ---:| --- | ---:|']
    for m in NATIVE:
        data=models['hetero',2,m]
        av=lambda k:mean(v[k] for v in data)
        rows.append(f"| {LABELS[MODES.index(m)]} | {av('warm_candidates'):,.1f} | {av('rankings'):.1f} | {av('online_candidates'):,.1f} | {av('scored_splits_eligible'):.1f} / {av('scored_splits_unsupported'):.1f} | {av('unique_scoring_partitions'):.1f} | {av('shadows'):.1f} / {av('discarded'):.1f} | {av('peak_array_bytes'):,.0f} |")
    rows+=['','Candidate counts include all 121 ordered grid-offset combinations per admissible split, all sibling merges and one-leaf refits. The engine computes row-by-offset loss once for a history and projects it onto predicates. Eligible partitions are counted within each leaf. Arrays and the original issue-time q are available for every full candidate reconstruction. Warm tree and fixed-topology arms pay for the realized warm greedy search. Raw stump enumeration has 1,452 options, with 1,331 distinct functions including the base and ten nonzero constants. The bank issues 16,355,328 conceptual expert-hour predictions per scored seed and clock. The four original loss vectors occupy 42,592 bytes in addition to the prior and serving state.','',
        '## Standalone timing fixture','',
        'Each entry is microseconds per call from three order-rotated serial runs on 12 warm and 36 scored panels. A separate allocation replay reproduced the forecasts and work. The first scored issue includes commissioning and its own search. Timings vary with machine load.','',
        '| Policy | Delay | First scored issue | Later issue | Ordinary scored release | Terminal release |','| --- | ---:| ---:| ---:| ---:| ---:|']
    for d in CLOCKS:
        for m in NATIVE:
            v=timing['arms'][f'{m}_{d}']['median_us_per_call']
            rows.append('| '+' | '.join([LABELS[MODES.index(m)],str(d),*(f'{v[k]:,.1f}' for k in ('cut_issue','later_scored_issue','scored_release','terminal_release'))])+' |')
    rows+=['',f"The independence-product comparator applies the two marginalizations and four products once per hour. Its same-fixture median was {product['median_us']:.1f} µs per issued panel. It retains zero learned parameters and zero pending outcomes. The oracle uses generator information provided only for diagnostic scoring. The cost of generating common q and truth, scoring comparisons, allocating the synthetic shifts, and serializing ledgers is included in the end-to-end run or its downstream analysis, separately from the learner timings.",'',
        '[Seed costs for both clocks and all laws](results/seed_resources.csv) · [Warm, cut, ordinary and terminal operation counts](results/phase_resources.csv) · [Timing and temporary allocations](timing.json) · [Original runtime](results/runtime.json)']
    (HERE/'costs.md').write_text('\n'.join(rows)+'\n')
    result=dict(status='PASS',models=len(per),phases=len(work),source_sha256=sha(Path(__file__)),controlled_sha256=sha(OUT/'controlled.json'),
                resources={f:sha(OUT/f) for f in ('seed_resources.csv','phase_resources.csv')},product=product)
    (OUT/'resource_verification.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':main()
