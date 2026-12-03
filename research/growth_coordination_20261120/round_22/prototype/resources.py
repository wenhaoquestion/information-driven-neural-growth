"""Charge each arm for the work and storage visible in its original issue ledger."""
from collections import Counter,defaultdict
import gzip
import hashlib
import json
from statistics import mean
from zipfile import ZipFile

from analysis_common import *
from gate_head import EXTRA


def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def archive_storage(manifest):
    """Account for retained research files separately from live model buffers."""
    records=[]
    for stem,meta in manifest['conditions'].items():
        archive=OUT/meta['archive']
        with ZipFile(archive) as pack:
            entries=pack.infolist()
        # Members use seed_<decimal>_<field>.npy. File_size also includes the NPY header.
        fields=defaultdict(Counter)
        for entry in entries:
            field=entry.filename.split('_',2)[2].removesuffix('.npy')
            row=fields[field];row.update(members=1,compressed_bytes=entry.compress_size,npy_bytes=entry.file_size)
        assert set(fields)==set(meta['fields']) and all(v['members']==len(SEEDS) for v in fields.values())
        event=OUT/meta['events']
        records.append(dict(stem=stem,case_archive_bytes=archive.stat().st_size,
                            event_archive_bytes=event.stat().st_size,
                            zip_container_bytes=archive.stat().st_size-sum(x.compress_size for x in entries),
                            field_members=fields))
    receipt=dict(status='PASS',controlled_sha256=sha(OUT/'controlled.json'),conditions=records,
                 case_archive_bytes=sum(x['case_archive_bytes'] for x in records),
                 event_archive_bytes=sum(x['event_archive_bytes'] for x in records),
                 scope='Stored binary case arrays and gzipped event histories. Native memory is measured separately. Each per-field compressed size excludes ZIP container overhead.')
    (OUT/'archive_storage.json').write_text(json.dumps(receipt,indent=2)+'\n')
    return receipt


def main():
    manifest=json.loads((OUT/'controlled.json').read_text())
    storage=archive_storage(manifest)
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
                                  confirmed_splits=sum(r['installed_role']=='T' and r['edit']=='split' for r in rec['reviews']),
                                  service=len(rec['split_service']),warm_reread_bytes=cut['cut_reread_bytes'],history_reread_bytes=live['history_reread_bytes'],
                                  fit_rows=combined['fit_a_rows'],score_offset_rows=combined['score_offset_rows'],candidate_rows=combined['candidate_score_rows'],
                                  bank_expert_rows_scored=combined['bank_expert_rows_scored'],bank_expert_rows_issued=combined['bank_expert_rows_issued'],
                                  original_a_scores=combined['original_a_score_rows'],lift_rows=combined['joint_lift_rows'],**row['timing'][str(d)][m])
                        for field in EXTRA:item[field]=combined[field]
                        assert item['confirmed_splits']==live['split_installs']
                        assert live['parent_installs']==sum(r['installed_role']=='P' for r in rec['reviews'])
                        arms.append(item)
                        if (law,sc,d)==('common_subgroup','permanent',2):primary[m].append(item)
    write(OUT/'seed_resources.csv',arms);write(OUT/'phase_resources.csv',phases)
    lines=['# Costs of deciding between the incumbent, refitted parent and nominated split','',
           'Means per seed on the delayed common-shift-then-subgroup law with a permanent B outage. Every native method receives the same supplied joint base and A marginal. Total modeling time includes emitting both the A vector and its lifted joint. Data generation, evaluation-only labels, action selection and file writing are outside the standalone timings.','',
           '| Policy | Warm candidates | Live candidates | Extra parent forecast rows, operating / diagnostic | Discarded / issued shadows | Peak retained bytes | Later issue, µs | Ordinary release, µs | Terminal release, µs |',
           '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    for m in MODES[:-1]:
        get=lambda k:mean(r[k] for r in primary[m])
        us=timing['arms'][f'{m}_2']['median_us_per_call']
        lines.append(f"| {POLICY_NAMES[MODES.index(m)]} | {get('warm_candidates'):,.0f} | {get('online_candidates'):,.0f} | {get('operating_parent_new_forecast_rows'):.1f} / {get('audit_parent_new_forecast_rows'):.1f} | {get('discarded'):.1f} / {get('shadows'):.1f} | {get('peak_array_bytes'):,.0f} | {us['later_scored_issue']:.1f} | {us['scored_release']:.1f} | {us['terminal_release']:.1f} |")
    lines+=['','## Confirmation and counterfactual comparisons','',
            '| Policy | Distinct parent A rows priced for its gate | Distinct parent A rows priced for diagnostics | Operating dispositions | Extra matched choices recorded | Extra forecast rows on next-issue comparisons |',
            '| --- | ---: | ---: | ---: | ---: | ---: |']
    for m in ('unguarded','guarded','unguarded_no_fallback','guarded_no_fallback','original'):
        rows=primary[m];ks=('operating_parent_new_loss_rows','audit_parent_new_loss_rows','operating_dispositions','assessor_dispositions','matched_service_extra_forecast_rows')
        lines.append('| '+' | '.join([POLICY_NAMES[MODES.index(m)],*(f'{mean(x[k] for x in rows):,.1f}' for k in ks)])+' |')
    lines+=['','Every factorial policy uses the same historically ranked nominee and best fitted parent given the same history. With live histories allowed to diverge, the number of searches and nominations can differ. An aliased parent forecast or loss is charged once. Unguarded without fallback and the original gate need only I and T for their own decisions. Their measured parent forecasts are separately charged to diagnostics. The other three matched policies use P operationally. Costs for repricing all four recommendations and extra I/P/T forecasts on the next actual issue are retained separately.','',
            'The A bank has 1,331 distinct functions, with 16,355,328 scored expert-hour prediction equivalents per seed and clock. Four update vectors require 42,592 bytes. Grouped numerical contractions and total conceptual work appear in the per-phase records. All warm fixed and fixed-topology policies pay for their actual training. Timings come from three rotated standalone runs and a distinct allocation replay. Peak retained bytes count numerical buffers. Tracemalloc measures tracked transient allocations.','',
            '[Every arm and seed](results/seed_resources.csv) · [Phase counts](results/phase_resources.csv) · [Standalone timings](timing.json) · [Decision arithmetic and parent prices](results/gate_costs.json) · [Schedule timing](results/decision_costs.json) · [Original runtime](results/runtime.json)']
    lines+=['',f"The five original case archives occupy {storage['case_archive_bytes']:,} bytes and their five original event ledgers occupy {storage['event_archive_bytes']:,} bytes. These archives include assessor-only data and all policies. Native issue and release timings include the diagnostics computed inside the shared head. [Storage by original field](results/archive_storage.json)"]
    (HERE/'costs.md').write_text('\n'.join(lines)+'\n')
    receipt=dict(status='PASS',native_paths=len(arms),phase_rows=len(phases),controlled_sha256=sha(OUT/'controlled.json'),
                 files={name:sha(OUT/name) for name in ('seed_resources.csv','phase_resources.csv')})
    (OUT/'resource_verification.json').write_text(json.dumps(receipt,indent=2)+'\n')


if __name__=='__main__':main()
