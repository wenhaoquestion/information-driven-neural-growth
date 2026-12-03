from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,gzip
B=Path.cwd()/'formal_verification_20261011';W=B/'round4/integrate_F09';R=B.parent
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
paths={x['path'] for x in read(W/'BEFORE.json')}
paths.update(['audit/lean_proof_dependency_graph.json','audit/DASHBOARD.md','audit/CLAIM_REGISTRY.md','audit/dependency_graph.json','audit/dependency_graph.dot','audit/UNFINISHED_IDS.txt','audit/paper_fidelity.md','technical/declarations.json','technical/accepted_scope_evidence.json','round4/NEXT_CLOSURES.md','paper_support/additional_locations.json','paper_support/LEGACY_EXPORTS.md','output/unified_research_paper.txt','output/unified_research_paper.log','output/unified_research_paper.aux','output/unified_research_paper.toc','output/unified_research_paper.out','output/DELIVERY_MANIFEST.json'])
now=datetime.now(timezone.utc).isoformat();fc=read(B/'paper_support/final_checks.json');counts=read(W/'FINAL_VALIDATION.json')['counts']
p=B/'output/DELIVERY_MANIFEST.json';backup=W/'before/output__DELIVERY_MANIFEST.json.gz'
if not backup.exists():backup.write_bytes(gzip.compress(p.read_bytes(),mtime=0))
delivery={'generated_utc':now,'task':'R04-F09-INTEGRATE-B3-DG01','status':'canonical_integration_complete_pending_coordinator_intake','counts':counts,'paper':{'source':'manuscript/unified_research_paper.tex','source_sha256':fc['source_sha256'],'pdf':'output/unified_research_paper.pdf','pdf_sha256':fc['pdf_sha256'],'pages':167,'visual_review':'output/visual_review.json'},'composed_evidence':'technical/kernel_replay.json','checkpoint':'round4/integrate_F09/DELTA/MANIFEST.json','prior_delivery_retained':'round4/integrate_F09/before/output__DELIVERY_MANIFEST.json.gz','semantic_denominator_complete':False,'global_research_gate':'not_met','global_full_formal_gate':'not_met','new_proof_builds_or_replays':0,'old_experiment_text_unchanged':True};dump(p,delivery)
# Stable current source mapping with a historical observation is explicitly dated.
review=read(W/'review/final_metadata_review.json');print('independentreviewkeys',list(review))
text='''# F09 canonical integration closure

B3 is now accepted as one complete original statement through the exact prior97-declaration group:88 new theorems and9 inherited bridges. Its original statement/source/proof hashes are unchanged. Accepted assurance composes F06's61/1025 scope, F07's strict65/1113 union and F08 ENV03's successful fresh VerifyBirthWitness replay. No new theorem build, dependency rebuild, fresh retry or full VerifyAll was run. No mathematical Lean source or import wrapper changed. The earlier timeouts, environment failures and cost receipts remain referenced and unchanged.

The canonical registry contains233 source records:33 complete originals,1 checked refutation and199 unfinished. Among the original229 records, only B3's completion status changed and195 remain unfinished. DG1-DG4 add four pending source records, with exact spans/hashes/hypotheses/dependencies. DG4 is an elementary explanatory component and has no independent-original completion credit. The accepted scoped union contains1113 theorem declarations across65 modules;29 audited B3 definitions receive no theorem credit.

The conventional paper now has167 pages. It adds a concise representation-dependence limitation and the full exact-real gradient, clipped-Adam, fixed-ID deletion, common-continuation and strict-selector argument. Primary sources acknowledge softmax symmetry and existing magnitude/reparameterization concerns. The original manuscript is byte-for-byte recoverable by removing three inserted blocks; existing experiments, inconclusive/failed branches and all prior text are unchanged. The final source compiled in the built-in editor and two installedpdflatex passes; final logs contain no warnings. Nine affected pages were rendered and inspected. Compilation is not proof.

The new argument retains arbitrary matched moments/ages, independent state coordinates, prescribed common finite batches, valid integer metadata and horizon, physical deletion with inherited optimizer state, and one common continued full reference. No reachable epoch40 state, float64 equivalence, recovered sign/order/size, .002 threshold, whole-controller invariance, centered-norm recommendation, novelty or superiority is claimed. No formal/checker/task/environment-recovery exposition was added to the paper.

Both global gates remain not_met and the semantic denominator is incomplete. The historical whole-file coverage remains87 byte groups/131 paths/22682 lines. The exact next semantic segment is neural_table.tex:1-35, SHA29894272c3cf227469acefe6967411c19b48b8a7805b29a4af4e7bf874f1266f; O3 is the separate next full-source proof proposal. Neither was completed in this task.

`DELTA/MANIFEST.json` binds compressed canonical snapshots and compact task evidence, with exact external references instead of recursive copies of frozen packages. `FINAL_VALIDATION.json` records parent consistency checks; `review/final_metadata_review.json` records42 independent metadata checks. Final resource and file-hash verification are recorded outside the manifest to avoid a self-hash cycle. F08 remains865.3671103311353/1800seconds; the new F09 allowance is separate.
'''
# Normalize readability around frequent numeric runs in new external prose.
for a,z in [('prior97','prior 97'),('new65','new 65'),('contains233','contains 233'),('33 complete originals,1','33 complete originals, 1'),('refutation and199','refutation and 199'),('original229','original 229'),('and195','and 195'),('contains1113','contains 1113'),('across65','across 65'),(';29','; 29'),('has167','has 167'),('installedpdflatex','installed pdflatex'),('remains87','remains 87'),('records42','records 42'),('remains865','remains 865')]:text=text.replace(a,z)
(W/'CLOSURE_REPORT.md').write_text(text)
dump(W/'CANONICAL_PATHS.json',sorted(paths))
canonical=sum((B/p).stat().st_size for p in paths);task=sum(p.stat().st_size for p in W.rglob('*') if p.is_file());compressed=sum(len(gzip.compress((B/p).read_bytes(),mtime=0)) for p in paths)
forecast={'canonical_full_current_bytes_conservatively_charged':canonical,'task_current_bytes':task,'forecast_snapshot_compressed_bytes':compressed,'evidence_copy_and_final_record_reserve_bytes':1048576,'forecast_total_bytes':canonical+task+compressed+1048576,'limit_bytes':67108864};assert forecast['forecast_total_bytes']<67108864,forecast;dump(W/'FREEZE_STORAGE_ADMISSION.json',forecast);print(forecast)
