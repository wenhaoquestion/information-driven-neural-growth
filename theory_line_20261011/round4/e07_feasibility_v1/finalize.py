"""One-use source-review packaging; no target code or evidence payload access."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import time

folder=Path(__file__).resolve().parent
root=folder.parents[2]
coord=root/'research/continuous_20261012'
manifest_path=folder/'MANIFEST_v1.json'
if manifest_path.exists():
    raise SystemExit('Already frozen; do not silently replace')
control=json.loads((coord/'CONTROL.json').read_text())
if control['mode']!='active' or (coord/'STOP.json').exists():
    raise SystemExit('STOP/inactive before publication')
now=time.time(); utc=datetime.now(timezone.utc).isoformat()
intake=json.loads((folder/'INTAKE.json').read_text())
root_elapsed=now-intake['first_read_epoch']
child_intervals=[211,17,24]
overhead_reserve=5.0
charge=root_elapsed+sum(child_intervals)+30+overhead_reserve+120
if charge>1800:
    raise SystemExit('Resource envelope exhausted before closure')
def raw_sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def write(path, value): path.write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n')

ledger=dict(task_id='R04-T-E07-FEASIBILITY01',at_utc=utc,
 limits=dict(cumulative_analysis_helper_seconds=1800,compute_threads=1,new_artifact_bytes=20*1024**2,closure_reserve_seconds=120),
 root_start_epoch=intake['first_read_epoch'],root_elapsed_through_freeze_seconds=root_elapsed,
 reviewer_observed_active_intervals_seconds=child_intervals,
 reviewer_active_total_seconds=sum(child_intervals),pre_read_reserve_seconds=30,
 additional_helper_and_subsecond_review_margin_seconds=overhead_reserve,
 closure_reserve_charged_seconds=120,aggregate_conservative_charge_seconds=charge,
 remaining_to_cap_after_reserved_closure=1800-charge,
 accounting='Full root elapsed includes analysis, tool waits, source/metadata/hash helpers, writing and orchestration; reviewer intervals charged again even while overlapping. Additional5s covers reported helper subtotals and subsecond review timing.120s publication tail charged in advance. Not a hardware CPU/FLOP measurement.',
 source_pin_helper_seconds=json.loads((folder/'SOURCE_PINS.json').read_text())['helper_elapsed_seconds'],
 root_arithmetic_seconds=[json.loads((folder/f'COUNT_RESULTS_attempt0{i}.json').read_text())['helper_elapsed_seconds'] for i in (1,2)],
 reviewer_reported_tool_helper_seconds=0.029450624+0.000017125+0.000007875,
 reviewer_internal_arithmetic_seconds=0.000066333,
 prior_budget_reset=False,prior_status_snapshot='STATUS_AT_START.json',
 paid_resources=0,target_imports=0,numpy_imports=0,training_calls=0,optimizer_steps=0,
 model_data_test_payload_reads=0,target_test_runs=0,formal_builds=0,execution_leases=0,
 helpers='Two root arithmetic invocations, one child stdlib recomputation, source/hash/JSON inspection and packaging; no target execution.',
 actual_artifact_census='Final external freeze receipt includes package, full updated status, handoff and this-task messages. Full status bytes charged conservatively, not just its delta.',
 child_closure='Only orientation_opt_review used; all three passes finished. No active owned computation/process.',
 scope='Completed bounded source-only review; no scientific/formal acceptance or authority granted.')
write(folder/'RESOURCE_LEDGER.json',ledger)
write(folder/'DISPOSITION.json',dict(task_id=ledger['task_id'],at_utc=utc,
 decision='complete_source_review_resource_feasibility_unproven',
 source_pins='SOURCE_PINS.json',counts='COUNT_RESULTS.json',report='REVIEW.md',patch_plan='PATCH_PLAN.md',
 recommendation='B first: R04-EPOCH-I64-v1 whole-epoch transport, strict guards retained; A deferred',
 necessary_followup='Coordinator intake and prospective experiment-owner patch after E08 reconciliation; separately admitted storage-lineage census and full resource decision before numerical cohort.',
 successful_cohort_call_upper=6313,training_epoch_call_upper=2304,minibatch_upper=57600,
 strict_guard_upper=6435,stream_objects_upper_before=12200,stream_objects_upper_after=488,
 stream_object_bounds_are_not_realized_counts=True,
 execution_authorized=False,scientific_acceptance=False,new_formal_credit=0,
 gates=dict(research='not_met',full_formal_coverage='not_met'),
 unresolved=['Unique state/auxiliary objects and full metadata/reference footprint','Actual allocated/copy/RSS and complete cumulative I/O','Wall time through independent readback and cleanup','Corrected driver, runtime/source fidelity, prior-attempt inventory and execution admission']))
files={}
for p in sorted(folder.rglob('*')):
    if p.is_file(): files[str(p.relative_to(folder))]=dict(bytes=p.stat().st_size,sha256=raw_sha(p))
bound_bytes=sum(v['bytes'] for v in files.values())
if bound_bytes>20*1024**2-1024*1024:
    raise SystemExit('Artifact limit reserve unavailable')
write(manifest_path,dict(schema='E07-feasibility-review-manifest-v1',task_id=ledger['task_id'],at_utc=utc,
 root=str(folder),files=files,file_count=len(files),bound_bytes=bound_bytes,
 target_execution=False,scientific_acceptance=False,new_formal_credit=0,
 resource_ledger='RESOURCE_LEDGER.json',scope='Source review and deterministic arithmetic only'))
manifest_hash=raw_sha(manifest_path)
handoff_path=coord/'messages/theory/R04-T-E07-FEASIBILITY01.shared-handoff.json'
handoff=dict(message_id='R04-T-E07-FEASIBILITY01-M002',task_id=ledger['task_id'],at_utc=utc,
 from_role='theory',to_role='coordinator',kind='stable_substantive_result',
 manifest=str(manifest_path.relative_to(root)),manifest_sha256=manifest_hash,
 findings=['Complete successful cohort: N<=6313 includingcohortreceipt; trainingepochs<=2304, minibatches<=57600; all300checkpoints/all8utilities retained.',
 '1456streamoccurrences/488semanticseed-epochkeys yield36400chunkrefs and12200uniquechunkupper; this doesnot prove8192objectcap failure.',
 'Strictguardcount=N+122<=6435; callsalone N(N+1) freshsnapshotbundlechecks.600GiB is illustrative packcomponent, not measured/minimum/total.',
 'Resourcefeasibility remainsunproven. CurrentE07 synthetic gate/absentStage2driver and separateadmission blockrealcohort.',
 'RecommendBfirst: prospective R04-EPOCH-I64-v1 codec; streamobjectupper488, refsreduce34944, explicitconcatcopy36132096bytes; strictguardsunchanged.',
 'Wholeepochcodec mayincreaseactualpackbytes ifchunksdedupacrossepochs. Live-indexactualuse fidelity notestablishedbysealedhashes; use readonlyflags and consumer/sourceaudit.',
 'A sessionprefixcache deferred because advisorylocks donot establishunchangedprefix; requires explicittrust policy or enforcedimmutability.'],
 requested_action='Review the stable package; incorporate B as a prospective source-only follow-up after current E08 reconciliation, then decide a separately admitted bounded storage-lineage census. Do not infer execution authority or alter frozen scientific criteria.',
 reply_expectation='No acknowledgement needed; any next work requires a concrete new bounded assignment.',
 scientific_acceptance=False,new_formal_credit=0,execution_authority=False,
 aggregate_conservative_charge_seconds=charge,
 resource_ledger=str((folder/'RESOURCE_LEDGER.json').relative_to(root)),
 task_state='completed_bounded_pass_ready_for_review',global_gates=control['acceptance'])
write(handoff_path,handoff)
status_path=coord/'status/theory.json'; status=json.loads(status_path.read_text())
status.update(task_id=ledger['task_id'],state='ready_for_review',updated_at_utc=utc,
 current_question='Completed source-bound E07 cohort count, feasibility distinction and smallest faithful versioned transport plan.',
 review_phase='completed_source_review_no_execution',
 next_action=handoff['requested_action'],
 remaining=['Coordinator intake of this stable source review.','Prospective storage-lineage and complete resource certification; numerical driver and separate admission.','Research and full formal coverage gates remain unmet.'],
 current_review_manifest=dict(path=str(manifest_path.relative_to(root)),sha256=manifest_hash),
 current_communication=dict(state='stable_shared_file_handoff_prepared',path=str(handoff_path.relative_to(root)),sha256=raw_sha(handoff_path),peer_send_attempts=0),
 e07_feasibility_completion=dict(state='completed_bounded_pass_ready_for_review',manifest_sha256=manifest_hash,
   handoff_sha256=raw_sha(handoff_path),independent_review='three passes; arithmetic and mutation-claim corrections incorporated',global_gates=control['acceptance']))
status['cumulative_compute'][ledger['task_id']]=dict(resource_ledger=str((folder/'RESOURCE_LEDGER.json').relative_to(root)),
 aggregate_analysis_upper_bound_seconds=charge,target_model_data_test_build_calls=0,prior_budgets_preserved=True)
for p in (manifest_path,folder/'REVIEW.md',folder/'PATCH_PLAN.md',folder/'COUNT_RESULTS.json'):
 status['artifacts'].append(dict(path=str(p.relative_to(root)),sha256=raw_sha(p)))
status['message_ids'].append(handoff['message_id'])
status['completed_claims_or_experiments'].append('R04-T-E07-FEASIBILITY01 source-only count/scalability review complete; no experiment, proof credit or execution grant.')
write(status_path,status)
for rel,record in files.items():
    p=folder/rel
    if p.stat().st_size!=record['bytes'] or raw_sha(p)!=record['sha256']:
        raise SystemExit('Manifest verification failed')
receipt=dict(task_id=ledger['task_id'],at_utc=datetime.now(timezone.utc).isoformat(),manifest_sha256=manifest_hash,
 bound_file_count=len(files),bound_bytes=bound_bytes,
 whole_package_bytes=sum(p.stat().st_size for p in folder.rglob('*') if p.is_file()),
 status_bytes=status_path.stat().st_size,handoff_bytes=handoff_path.stat().st_size,
 handoff_sha256=raw_sha(handoff_path),verification='All bound files independently reread and matched after freeze',
 control_mode=control['mode'],stop_present=False)
receipt['package_plus_status_and_handoff_bytes']=receipt['whole_package_bytes']+receipt['status_bytes']+receipt['handoff_bytes']
write(coord/'messages/theory/R04-T-E07-FEASIBILITY01.freeze-receipt.json',receipt)
print(json.dumps(dict(manifest_sha256=manifest_hash,charge_seconds=charge,receipt=receipt),ensure_ascii=False))
