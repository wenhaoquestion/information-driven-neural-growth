"""Charge each arm for the work and storage visible in its original issue ledger."""
from collections import Counter,defaultdict
import gzip
import hashlib
import json
from statistics import mean

from analysis_common import *


def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def main():
    manifest=json.loads((OUT/'controlled.json').read_text())
    timing=json.loads((HERE/'timing.json').read_text());assert timing['model_lock_sha256']==sha(HERE/'model_lock.json')
    arms=[];phases=[];primary=defaultdict(list)
    for stem,meta in manifest['conditions'].items():
        law,sc=meta['law'],meta['scenario'];ev=OUT/meta['events']
        assert sha(ev)==manifest['event_ledgers'][ev.name]
        with gzip.open(ev,'rt') as f,np.load(OUT/meta['archive']) as orig:
            for s,line in zip(SEEDS,f,strict=True):
                row=json.loads(line);assert row['seed']==s
                known=orig[f'seed_{s}_released_labels'][...,0]>=0
                for d in CLOCKS:
                    for m in MODES[:-1]:
                        rec=row['clocks'][str(d)]['policies'][m];w=rec['work'];before=rec['before_terminal_work']['scored']
                        warm,cut,live=(w[k] for k in ('warm','cut_work','scored'))
                        tail={k:v-before[k] for k,v in live.items()}
                        assert tail['release_blocks']==d and live['issued_rows']==192*64 and warm['issued_rows']==24*64
                        assert w['pending_rows']==0 and w['pending_payload_bytes']==0
                        ranks=rec['rankings'];commission=rec['commission'];root=commission['root_ranking']
                        assert live['ranked_candidates']==sum(r['candidate_count'] for r in ranks)
                        assert cut['ranked_candidates']==sum(r['candidate_count'] for r in ([root] if root else [])+commission['warm_rankings'])
                        for k in ('eligible_splits','ineligible_splits','eligible_a_splits','eligible_legacy_splits','blocked_by_legacy_locations'):
                            assert live[k]==sum(r[k] for r in ranks)
                        assert live['used_shadow_panels']+live['discarded_shadow_panels']==live['shadow_panels']
                        assert live['known_a_rows']==int(known[24:].sum())
                        if m=='bank':
                            assert live['bank_expert_rows_issued']==192*64*1331 and live['bank_expert_rows_scored']==1331*int(known[24:].sum())
                            assert w['peak_bank_score_vector_bytes']==4*1331*8
                        key=dict(law=law,scenario=sc,seed=s,delay=d,policy=m)
                        for phase,x in [('warm_origin',warm),('commission',cut),('scored_ordinary',before),('terminal',tail)]:
                            phases.append(dict(**key,phase=phase,**x))
                        combined=Counter(warm);combined.update(cut);combined.update(live)
                        item=dict(**key,rankings=len(ranks),online_candidates=live['ranked_candidates'],warm_candidates=cut['ranked_candidates'],
                                  peak_array_bytes=w['peak_state_array_bytes'],peak_history_bytes=w['peak_history_bytes'],
                                  peak_pending_bytes=w['peak_pending_payload_bytes'],peak_workspace_bytes=w['peak_group_workspace_bytes'],
                                  eligible_a=live['eligible_a_splits'],eligible_legacy=live['eligible_legacy_splits'],
                                  rejected=live['ineligible_splits'],shadows=live['shadow_panels'],discarded=live['discarded_shadow_panels'],
                                  confirmed_splits=sum(r['installed'] and r['edit']=='split' for r in rec['reviews']),
                                  service=len(rec['split_service']),warm_reread_bytes=cut['cut_reread_bytes'],history_reread_bytes=live['history_reread_bytes'],
                                  fit_rows=combined['fit_a_rows'],score_offset_rows=combined['score_offset_rows'],candidate_rows=combined['candidate_score_rows'],
                                  bank_expert_rows_scored=combined['bank_expert_rows_scored'],bank_expert_rows_issued=combined['bank_expert_rows_issued'],
                                  original_a_scores=combined['original_a_score_rows'],lift_rows=combined['joint_lift_rows'],**row['timing'][str(d)][m])
                        arms.append(item)
                        if (law,sc,d)==('subgroup','permanent',2):primary[m].append(item)
    write(OUT/'seed_resources.csv',arms);write(OUT/'phase_resources.csv',phases)
    lines=['# Standalone and conditional costs of A-support growth','',
           'Means per seed on the delayed subgroup law with a permanent B outage. Every native method receives the same supplied joint base and A marginal. Total modeling time includes emitting both the A vector and its lifted joint. Data generation, evaluation-only labels, action selection and file writing are outside the standalone timings.','',
           '| Policy | Warm candidates | Live candidates | Matched A / legacy eligible locations | Discarded / issued shadows | Peak retained bytes | Later issue, µs | Ordinary release, µs | Terminal release, µs |',
           '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    for m in MODES[:-1]:
        get=lambda k:mean(r[k] for r in primary[m])
        us=timing['arms'][f'{m}_2']['median_us_per_call']
        lines.append(f"| {POLICY_NAMES[MODES.index(m)]} | {get('warm_candidates'):,.0f} | {get('online_candidates'):,.0f} | {get('eligible_a'):.1f} / {get('eligible_legacy'):.1f} | {get('discarded'):.1f} / {get('shadows'):.1f} | {get('peak_array_bytes'):,.0f} | {us['later_scored_issue']:.1f} | {us['scored_release']:.1f} | {us['terminal_release']:.1f} |")
    lines+=['','Eligible locations compare both support rules at the actual incumbent. The actual rule determines which location receives 121 child-coefficient combinations. Different incumbents can offer different locations. Historical candidate-row equivalents count exhaustive scoring. The native kernel computes the offset loss grid and shares projections. The fixed bank has 1,331 functions and produces 16,355,328 expert-hour equivalents per scored path. Its four retained update vectors occupy 42,592 bytes. The original per-seed ledgers price the fixed topology and fixed warm tree at their actual warm search costs.','',
            'Each timing uses three rotated serial passes and a separate allocation replay. Scored release time in the original run is assigned by call time, while deterministic model work is credited to the originating panel. The four phase tables reconcile warm-origin work, commissioning, ordinary scored work and terminal work. Peak retained state counts element buffers, and a separate tracemalloc replay measures tracked transient allocations.','',
            '[All native per-seed costs](results/seed_resources.csv) · [Per-phase operation counts](results/phase_resources.csv) · [Standalone and lift kernel measurements](timing.json) · [Schedule selection cost](results/decision_costs.json) · [Elapsed time of the original study](results/runtime.json)']
    (HERE/'costs.md').write_text('\n'.join(lines)+'\n')
    receipt=dict(status='PASS',native_paths=len(arms),phase_rows=len(phases),controlled_sha256=sha(OUT/'controlled.json'),
                 files={name:sha(OUT/name) for name in ('seed_resources.csv','phase_resources.csv')})
    (OUT/'resource_verification.json').write_text(json.dumps(receipt,indent=2)+'\n')


if __name__=='__main__':main()
