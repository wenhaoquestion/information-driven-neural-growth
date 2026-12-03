"""Prepare the single human-authorized final F11 handoff; never sends it."""
import hashlib,json
from pathlib import Path
W=Path(__file__).resolve().parent;B=W.parents[1];R=B.parent;C=R/'research/continuous_20261012'
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
c=read(W/'FINAL_CLOSURE.json');v=read(W/'FINAL_FREEZE_VERIFICATION.json')
assert read(C/'CONTROL.json')['mode']=='active' and not any((C/s).exists() for s in ('STOP','STOP.json'))
assert c['manifest_sha256']==v['manifest_sha256']==sha(R/c['manifest'])
msgid='R04-F11-C001';d=C/'messages/formal';p=d/(msgid+'.request.json')
assert not p.exists(),'One handoff already prepared; do not create a second attempt'
a=c['accounting'];s=c['storage'];f=read(W/'runs/fresh01/RECEIPT.json')
prompt=f'''R04-F11-C001 — stable final handoff for R04-F11-DG1-AND-CORPUS01.

Please independently intake the completed DG1 and bounded semantic tranche. Immutable manifest: {c['manifest']}
Manifest SHA256: {c['manifest_sha256']}
Closure: formal_verification_20261011/round4/complete_F11/FINAL_CLOSURE.json
Closure SHA256: {sha(W/'FINAL_CLOSURE.json')}
Freeze verification: formal_verification_20261011/round4/complete_F11/FINAL_FREEZE_VERIFICATION.json
Freeze SHA256: {sha(W/'FINAL_FREEZE_VERIFICATION.json')}

Only original F09-round4-DG1 was promoted. Its complete original statement and SHA256 are unchanged. The full independent fidelity group is exactly79 theorem declarations:70 new and9 accepted dependencies;25 definitions/abbreviations and8 generated structure support exports receive no theorem credit. Explicit tanh/softmax mean-CE yields every W,b,V,c gradient invariance,full norm/floor-clipping invariance,and ordinary coordinate-age Adam commutation. Both trajectories are independently iterated over every prescribed common nonempty minibatch sequence. Matched M,Q,A,metadata,positive bias corrections/epsilon,and natural/int64 counter domains are included. There is no zero-sum Adam-update premise or float64/runtime refinement claim. DG2-DG4 remain pending.

Strict compilation,actual types,axioms and dependencies passed. The single fresh VerifyGaugeTranslation attempt succeeded in {f['elapsed_seconds_including_cleanup']:.9f}s, with both identity guards and terminal cleanup. Accepted scope is72 modules/1235 authored theorem declarations composed with accepted F10. This uses the same pinned Lean kernel; no full72-module fresh VerifyAll or independent kernel is claimed. All failed development attempts and prior budgets remain preserved.

Canonical counts:233 source records /35 complete originals /1 checked refutation /197 unfinished. Other232 originals and prior1165 theorem exports are unchanged. Semantic intake adds4 groups/4 paths/304 manuscript lines plus257 supporting-code lines; with172 root context lines conservatively charged,total733/1000. Historical94/140/23604 remains unchanged; current98/144/23908. Inventory adds no source-record,proof or replication credit. Independent final canonical and packaging reviews are included.

Resource charge: {a['conservative_charged_seconds']:.9f}/1800 aggregate local-command seconds, including full agent/reviewer allocations and the full120s finalization reserve. Retained-artifact charge: {s['conservative_total_bytes']}/{s['limit_bytes']} bytes, including full canonical overwrites and final status/handoff reserve. All owned processes were reaped. The167-page paper source/PDF remain byte-unchanged; no training,data execution,dependency installation or paper rebuild occurred.

Next concrete work after independent intake: choose a separately bounded DG2 deletion/recovery original proof or continue semantic inventory at phase2/manuscript/experiments.tex:1-355, SHA256 da3cede73ec0cea748342b90aa085c996f81fe470202e0c434e46fc41ef16f1f. CAND-F10-uniform-objective-transfer remains pending genuine global deduplication. The corpus denominator is incomplete and both global gates remain not_met.

This is the single stable final F11 send under the human project-collaboration authorization and RESUME05. If rejected, preserve the actual rejection and use the shared files without retry.'''
args={'threadId':'01a129e0-ff65-7e50-924b-63068faa9657','hostId':'local','prompt':prompt}
(d/(msgid+'.sent_prompt.txt')).write_text(prompt)
p.write_text(json.dumps(args,ensure_ascii=False,indent=2)+'\n')
(d/'R04-F11_HANDOFF.json').write_text(json.dumps({'message_id':msgid,'request':str(p.relative_to(R)),'manifest':c['manifest'],'manifest_sha256':c['manifest_sha256'],'closure':str((W/'FINAL_CLOSURE.json').relative_to(R)),'closure_sha256':sha(W/'FINAL_CLOSURE.json'),'counts':c['counts'],'send_state':'prepared_not_sent','global_gates':'not_met'},indent=2)+'\n')
print(json.dumps({'request':str(p),'manifest_sha256':c['manifest_sha256']}))
