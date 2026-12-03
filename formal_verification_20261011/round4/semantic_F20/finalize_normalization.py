"""Freeze F20 after independent metadata review and exact application."""
from pathlib import Path
from datetime import datetime, timezone
import gzip, hashlib, json, time

started=time.monotonic()
F=Path(__file__).resolve().parent;B=F.parents[1];R=B.parent;C=R/'research/continuous_20261012'
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def ref(p):return {'path':str(Path(p).relative_to(R)),'sha256':sha(p),'bytes':Path(p).stat().st_size}
def put(p,x):Path(p).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
assert not (F/'MANIFEST.json').exists()
applied=read(F/'APPLICATION_RECEIPT.json');assert applied['passed']
review=read(F/'review/REVIEW.json');assert review['passed'] and review['independent_of_normalization_author']
assert applied['independent_review']['sha256']==sha(F/'review/REVIEW.json')
candidate=read(F/'CANDIDATE_MANIFEST_v2.json')
assert review['candidate_manifest_sha256']==sha(F/'CANDIDATE_MANIFEST_v2.json')
assert applied['candidate_manifest']['sha256']==sha(F/'CANDIDATE_MANIFEST_v2.json')
for ch in candidate['changes']:assert sha(R/ch['path'])==ch['after_sha256']
baseline=read(F/'BEFORE_BINDINGS.json');changed={c['path']:c for c in candidate['changes']}
unchanged=[]
for b in baseline['bindings']:
 expected=changed[b['path']]['after_sha256'] if b['path'] in changed else b['sha256']
 assert sha(R/b['path'])==expected
 if b['path'] not in changed:unchanged.append(b)
status_path=C/'status/formal.json';status=read(status_path)
assert status['task_id']=='R04-F20-SEMANTIC-NORMALIZE01'
prior=json.loads(gzip.decompress((F/'PRIOR_FORMAL_STATUS.json.gz').read_bytes()))
assert all(status['cumulative_compute'].get(k)==v for k,v in prior['cumulative_compute'].items())
mode=read(C/'CONTROL.json')['mode'];stop=any((C/n).exists() for n in ['STOP','STOP.json'])
now=datetime.now(timezone.utc).isoformat()
resources={'task_id':status['task_id'],'aggregate_command_seconds_cap':600,
 'conservative_charged_seconds':600,'allocations_charged_in_full_seconds':{'root_normalization':330,'independent_metadata_review':150,'closure':120},
 'accounting_basis':'Entire separate600second allowance charged conservatively, including root reads/preparation failure/v1-v2 repair, one capacity failure, successful independent metadata review, gzip/hash/application/closure. Not600 measured wallseconds.',
 'compute_threads':1,'new_artifact_bytes_cap':16777216,'closure_seconds_reserved_and_charged':120,
 'artifact_accounting':'All F20 files including compressed before/after v1/v2 drafts and failure records, positive canonical file-size growth, new handoff, and conservatively full own status bytes. Existing canonical inventory is edited in place; no uncompressed duplicate inventory is written.',
 'one_MiB_closure_and_external_status_reserve':1048576,
 'independent_metadata_review_completed':True,'independent_reviewer':'/root/semantic_intake',
 'failed_reviewer_dispatches':1,'failed_reviewer':'/root/supervisor_review','failure':'model_capacity_before_tool_output',
 'shared_review_allocation_seconds':150,'root_failed_preparation_attempts':1,
 'reviewer_command_ledger':ref(F/'review/COMMAND_LEDGER.json'),'reviewer_local_diagnostic_errors':2,
 'preparation_failure':'Historical source-segment schema may omit id; failure occurred before canonical mutation, retained attempt01 and corrected ID-set extraction only.',
 'candidate_versions_reviewed':2,'first_candidate_applied':False,'approved_candidate_version':'v2',
 'new_mathematical_source_research_read_lines':0,'registered_previously_reviewed_source_lines':214,
 'retired_live_partial_lines':40,'additional_frozen_paths_created':0,
 'new_Lean_fresh_fullunion_model_RNG_test_or_validator_runs':0,'paper_compiles_or_rewrites':0,
 'new_scientific_execution_slots':0,'new_independent_original_or_component_credit':0,
 'previous_cumulative_compute_fields_exactly_preserved':True,'old_allowances_reused':False,
 'F13_exit_reap_uncertainty_preserved':True,'F13_charge_seconds_preserved':1769.512128876002,
 'F14_F15_F16_F17_F18_charges_each_preserved':1800,'F19_charge_preserved':900,
 'F19_rejected_message_preserved_no_retry':True,
 'owned_background_processes_started':0,'owned_live_process_groups':0,
 'STOP_checkpoint_at_closure':{'control_mode':mode,'live_stop':stop},
}
put(F/'RESOURCE_LEDGER.json',resources)
report='''# F20 已审阅来源的正式语义登记

本轮只完成 F19 已经阅读并获协调者独立验收的 214 行来源的正式登记。去重后的全文覆盖为 **108 个字节组、154 条路径、24695 行**；活动部分阅读记录为 **0 行**，待逐项阅读的冻结组由 33 降至 32。原 40 行记录完整归档，算式是 **24481+214=24695**，不额外再加 40。

目标为 `phase9/research_20261007/research/adversarial/coordinate_obstructions.tex`，SHA-256 `2b7556bea8f30f567c14450f4600664c47421b052a43ca3abaf8eeaeeb6f016e`。它与父文并非整文件字节副本，所以单独增加一个内容组和一条路径；相似数学内容通过父文/直接上下文依赖连接，不增加原始论断或证明信用。

规范化记录含 11 个首尾相接、无缺口和重叠的片段，覆盖 1–214 行。保留原五个 F18 片段 ID，完整归档旧片段、40 行边界、计数、摘录来源和六条依赖边；这六条活动边改为全文上下文关系，另加 21 条后续片段依赖边。原来 107 个全文来源对象及原有完整义务前缀保持对象一致。历史 sources 片段 2151 与 staged obligations 2038 的人口差异原样保留，本次只在对应数组追加这 11 条记录；最终 staged obligations 为 2049。

十个元数据/审计说明文件按批准候选的确切字节更新，包括语义清单、源依赖图、覆盖与进度、审计页面及其渲染脚本。独立复核员 `/root/semantic_intake` 核对了压缩前后快照、分组/路径/行数、片段连续性和零证明信用。复核发现的两处问题已在 v2 修复：旧片段阅读限制明确标为历史状态；仪表板渲染从当前进度读取计数。v1、失败准备尝试和复核记录全部保留，v1 从未应用。

正式证明分区仍为 **242=38+1+4+199**；83 模块、1466 声明不变。167 页论文及 PDF、原证明登记表、冻结 F18 部分阅读证据、F19 包和公平对照协议保持原哈希。源码阅读完成不等于忠实形式证明、递归依赖闭包或全项目语义分母完成；两个全局门槛仍未满足。未读取新数学材料或实验原始数据，未执行模型、NumPy、RNG、Lean/fresh/full-union、测试或科学 validator，未编译论文。

新额度 600 aggregate commandseconds 全额保守记账（主处理 330、独立复核 150、收尾 120），一个计算线程，旧额度未复用。所有 F13–F19 历史费用、失败及 F19 被拒绝的消息保留。本次另有一次复核代理容量失败和一次元数据准备失败，均含在本轮额度内；独立复核最终完成。包内使用 gzip 前后快照，避免复制未压缩的大型清单。

详见 `CANDIDATE_MANIFEST_v2.json`、`COUNT_RECONCILIATION_v2.json`、`review/REVIEW.json`、`APPLICATION_RECEIPT.json` 和 `FINAL_CLOSURE.json`。独立精确元数据审查通过并已应用；本轮稳定交付仍待协调者验收。
'''
(F/'REPORT.md').write_text(report)
put(F/'CURRENT_CANONICAL_VERIFICATION.json',{'passed':True,'verified_at_utc':now,
 'applied_candidate':ref(F/'CANDIDATE_MANIFEST_v2.json'),'independent_review':ref(F/'review/REVIEW.json'),
 'application_receipt':ref(F/'APPLICATION_RECEIPT.json'),'after_bindings':[ref(R/c['path']) for c in candidate['changes']],
 'unchanged_baseline_bindings':unchanged,'full_semantics':[108,154,24695],'partial_lines':0,
 'partition':[242,38,1,4,199],'old_full_source_objects_unchanged':107,
 'proof_component_credit':0,'semantic_denominator_complete':False,'both_global_gates':'not_met',
 'prior_status_compute_fields_preserved':True,'frozen_F19_preservation_checked_in_application_receipt':True})
excluded={'MANIFEST.json','FINAL_CLOSURE.json','FINAL_VERIFICATION.json'}
files=[ref(p) for p in sorted(F.rglob('*')) if p.is_file() and p.relative_to(F).as_posix() not in excluded]
payload_bytes=sum(b['bytes'] for b in files)
positive_delta=candidate['positive_canonical_size_delta_bytes']
assert payload_bytes+positive_delta+1048576<16777216
manifest={'schema':'F20-canonical-semantic-normalization-v1','task_id':status['task_id'],'frozen_at_utc':now,
 'files':files,'path_base':'workspace_root','bound_file_count':len(files),'bound_bytes':payload_bytes,
 'excluded_final_receipts':sorted(excluded),'canonical_candidate':ref(F/'CANDIDATE_MANIFEST_v2.json'),
 'independent_exact_metadata_review':ref(F/'review/REVIEW.json'),'application':ref(F/'APPLICATION_RECEIPT.json'),
 'current_canonical':ref(F/'CURRENT_CANONICAL_VERIFICATION.json'),'canonical_full_semantics':[108,154,24695],
 'canonical_partial_lines':0,'proof_partition':[242,38,1,4,199],'proof_credit':0,'component_credit':0,
 'conservative_command_seconds':600,'new_scientific_execution_slots':0}
put(F/'MANIFEST.json',manifest)
for b in files:assert sha(R/b['path'])==b['sha256']
closure={'task_id':status['task_id'],'state':'completed_ready_for_coordinator_review','closed_at_utc':now,
 'manifest':ref(F/'MANIFEST.json'),'report':ref(F/'REPORT.md'),
 'independent_exact_metadata_review':ref(F/'review/REVIEW.json'),'application_receipt':ref(F/'APPLICATION_RECEIPT.json'),
 'canonical_verification':ref(F/'CURRENT_CANONICAL_VERIFICATION.json'),'resources':ref(F/'RESOURCE_LEDGER.json'),
 'full_semantics_before':[107,153,24481],'full_semantics_after':[108,154,24695],
 'active_partial_lines_before':40,'active_partial_lines_after':0,'pending_frozen_groups_after':32,
 'previous_partial_evidence':ref(F/'RETIRED_PARTIAL_HISTORY_v2.json'),'target_registered_once':True,
 'contiguous_target_lines':[1,214],'new_scientific_read_lines':0,'new_original_proof_credit':0,'new_component_credit':0,
 'partition':[242,38,1,4,199],'modules':83,'declarations':1466,'paper_pages':167,
 'paper_registry_frozen_F18_F19_design_preserved':True,'global_research_gate':'not_met','global_full_formal_gate':'not_met',
 'semantic_denominator_complete':False,'charged_seconds':600,'prior_costs_and_failures_preserved':True,
 'bound_payload_bytes':payload_bytes,'positive_canonical_growth_bytes':positive_delta,
 'one_MiB_closure_external_reserve_included_under_16MiB':True,'owned_running_processes':0,'owned_live_process_groups':0,
 'stop_observed_during_finalization':stop or mode!='active',
 'handoff':'research/continuous_20261012/messages/formal/R04-F20_HANDOFF.json',
 'final_verification':str((F/'FINAL_VERIFICATION.json').relative_to(R))}
put(F/'FINAL_CLOSURE.json',closure)
status.update(state='stopped_saved' if stop or mode!='active' else 'ready_for_review',
 status='stopped_saved' if stop or mode!='active' else 'ready_for_review',updated_at_utc=now,
 current_milestone='F20_independent_metadata_review_passed_canonical_normalization_applied',
 closure_manifest=str((F/'MANIFEST.json').relative_to(R)),closure_manifest_sha256=sha(F/'MANIFEST.json'),
 current_batch_command_wall_seconds=600,
 next_action='Coordinator stable-package intake. F20 allowance is fully charged; no further source research or execution is allocated. E14 ownership remains unchanged.',
 current_batch_evidence={'normalization':ref(F/'NORMALIZED_RECORD_v2.json'),'independent_review':ref(F/'review/REVIEW.json'),
 'application':ref(F/'APPLICATION_RECEIPT.json'),'closure':ref(F/'FINAL_CLOSURE.json'),
 'full_semantic_counts':[108,154,24695],'active_partial_lines':0,'new_original_credit':0,'new_component_credit':0,
 'model_RNG_Lean_fresh_runs':0},
 remaining=['Broader semantic denominator, raw-array/numerical reproduction/precision, OP1-OP4 and global dedup obligations remain unresolved; no additional source is selected in F20.',
 'All five IC records remain pending; no proof or component credit added.',
 'Both global acceptance gates remain not_met; no empirical advantage established by metadata normalization.'],
 child_states={'/root/supervisor_review':'F20_capacity_failure_before_output','/root/semantic_intake':'F20_independent_exact_v2_metadata_review_passed','/root/dg3_fidelity':'not_used_in_F20'},
 current_canonical_semantic_counts=[108,154,24695],owned_running_processes=0,owned_live_process_groups=0,
 last_delivery={'message_id':'R04-F20-C001','state':'shared_file_ready_pending_coordinator_intake','stable_handoff':closure['handoff'],'retry_count':0},
 semantic_denominator_complete=False,global_research_gate='not_met',global_full_formal_gate='not_met')
status['cumulative_compute']['current_F20']=resources
status['completed_claims_or_experiments'].update(manual_distinct_full_sources=108,manual_path_copies=154,manual_lines=24695,
 partial_source_records=0,partial_semantic_lines=0,new_original_completions=0)
for p in [F/'MANIFEST.json',F/'FINAL_CLOSURE.json',F/'CURRENT_CANONICAL_VERIFICATION.json']:
 status['artifacts'].append(ref(p))
status['message_ids'].append('R04-F20-C001')
assert all(status['cumulative_compute'].get(k)==v for k,v in prior['cumulative_compute'].items())
put(status_path,status)
handoff=R/closure['handoff']
put(handoff,{'message_id':'R04-F20-C001','task_id':status['task_id'],'created_at_utc':now,
 'state':'shared_file_ready_pending_coordinator_intake','manifest':ref(F/'MANIFEST.json'),'closure':ref(F/'FINAL_CLOSURE.json'),
 'independent_review':ref(F/'review/REVIEW.json'),'canonical_verification':ref(F/'CURRENT_CANONICAL_VERIFICATION.json'),
 'report':ref(F/'REPORT.md'),'final_verification_path':closure['final_verification'],
 'full_semantics':[108,154,24695],'active_partial_lines':0,'pending_frozen_groups':32,
 'partition':[242,38,1,4,199],'independent_original_or_component_credit':0,
 'old_partial40_history_preserved_and_not_double_counted':True,'frozen_F19_protocol_and_paper_unchanged':True,
 'new_charge_seconds':600,'previous_charges_failures_and_F19_message_rejection_preserved':True,
 'numerical_execution_admission':False,'outgoing_message_or_ack_required':False})
actual_bytes=sum(p.stat().st_size for p in F.rglob('*') if p.is_file())+positive_delta+status_path.stat().st_size+handoff.stat().st_size
assert actual_bytes+65536<16777216
for b in files:assert sha(R/b['path'])==b['sha256']
assert {str(p.relative_to(R)) for p in F.rglob('*') if p.is_file() and p.relative_to(F).as_posix() not in excluded}=={b['path'] for b in files}
for c in candidate['changes']:assert sha(R/c['path'])==c['after_sha256']
put(F/'FINAL_VERIFICATION.json',{'passed':True,'verified_at_utc':datetime.now(timezone.utc).isoformat(),
 'manifest':ref(F/'MANIFEST.json'),'closure':ref(F/'FINAL_CLOSURE.json'),'own_status':ref(status_path),'handoff':ref(handoff),
 'payload_file_set_exact':True,'payload_files_verified':len(files),'payload_bytes':payload_bytes,
 'canonical_after_files_verified':10,'unchanged_baseline_files_verified':len(unchanged),
 'full_semantics':[108,154,24695],'active_partial_lines':0,'partition':[242,38,1,4,199],
 'prior_cumulative_compute_fields_exactly_preserved':True,'conservative_charged_seconds':600,
 'new_artifacts_plus_positive_canonical_growth_and_full_status_handoff_bytes_before_this_receipt':actual_bytes,
 'final_receipt_byte_reserve':65536,'cap_bytes':16777216,'under_cap_with_reserve':True,
 'owned_processes':0,'closure_script_elapsed_seconds':time.monotonic()-started})
print(json.dumps({'passed':True,'manifest_sha256':sha(F/'MANIFEST.json'),'closure_sha256':sha(F/'FINAL_CLOSURE.json'),
 'final_verification_sha256':sha(F/'FINAL_VERIFICATION.json'),'files':len(files),'payload_bytes':payload_bytes,
 'accounted_bytes':actual_bytes+(F/'FINAL_VERIFICATION.json').stat().st_size,'semantics':[108,154,24695],'partition':[242,38,1,4,199]}))
