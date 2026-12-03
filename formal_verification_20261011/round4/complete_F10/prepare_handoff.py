"""Prepare the sole authorized F10 handoff; this script never sends it."""
import hashlib,json
from pathlib import Path
W=Path(__file__).resolve().parent;B=W.parents[1];R=B.parent;C=R/'research/continuous_20261012'
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
c=read(W/'FINAL_CLOSURE.json');v=read(W/'FINAL_FREEZE_VERIFICATION.json')
assert read(C/'CONTROL.json')['mode']=='active' and not any((C/s).exists() for s in ('STOP','STOP.json'))
assert c['manifest_sha256']==v['manifest_sha256']==sha(R/c['manifest'])
msgid='R04-F10-C001';d=C/'messages/formal';p=d/(msgid+'.request.json')
assert not p.exists(),'One handoff already prepared; do not create a second attempt'
a=c['accounting'];s=c['storage'];f=read(W/'runs/fresh01/RECEIPT.json')
prompt=f'''R04-F10-C001 — final actionable handoff for R04-F10-O3-AND-CORPUS01.

Please independently intake the completed canonical O3 and bounded semantic tranche. Immutable checkpoint: {c['manifest']}
Manifest SHA-256: {c['manifest_sha256']}
Closure: formal_verification_20261011/round4/complete_F10/FINAL_CLOSURE.json (SHA-256 {sha(W/'FINAL_CLOSURE.json')}).
Freeze verification: formal_verification_20261011/round4/complete_F10/FINAL_FREEZE_VERIFICATION.json (SHA-256 {sha(W/'FINAL_FREEZE_VERIFICATION.json')}).

Only original F09-round4-O3 was promoted; its original text and statement hash are unchanged. Full-clause independent fidelity covers exactly 82 declarations (52 new theorems plus 30 accepted dependencies); 15 definitions are separately audited. The actual initialized complete ordinary-Adam step at epsilon1e-8, clipping5 and eta.003 has a hypothesis-free mean-CE gap greater than .003018. The complete actual gradient, source floor, old-coordinate zero displacements, ages/clock, universal finite-tau>=0 score comparison and strict remainder bounds are derived.

Strict changed-source compilation and actual type/axiom/dependency exports passed. The only fresh VerifyOrientationWitness attempt succeeded in {f['elapsed_seconds_including_cleanup']:.9f}s; all owned work was reaped and both identity guards passed. Accepted scope is68 modules/1165 theorem declarations by composition with F09, using the same pinned kernel. No full68-module fresh VerifyAll or independent kernel is claimed. All prior and F10 failed commands remain recorded; no fresh retry occurred.

Canonical counts:233 source records /34 complete originals /1 checked refutation /198 unfinished. Other232 original records and prior1113 exports are unchanged; DG1-DG4 remain pending. Semantic intake adds7 groups/9 paths/922 manuscript lines, plus73 provenance-code lines and3 conservative incidental lines:998/1000. Historical87/131/22682 records remain unchanged; current94/140/23604. No semantic source-record, proof or replication credit was added. FINAL_CANONICAL_REVIEW.json and FINAL_PACKAGING_REVIEW.json record independent final reviews.

Resource charge is {a['conservative_charged_seconds']:.9f}/1800 aggregate local-command seconds, including full agent/reviewer allocations and the full120s finalization reserve. Retained-artifact charge is {s['conservative_total_bytes']}/{s['limit_bytes']} bytes, including full overwritten canonical sizes and final status/handoff reserve. Historical F06/F07/F08/F09 costs are unchanged. The167-page paper source and PDF remain byte-unchanged; no rebuild, data execution, training or dependency installation occurred.

Next concrete boundary after acceptance: phase5/manuscript/moment_experiments.tex:1-88, SHA-25695217db4500330c84cd5e66494aa14b01556a5973f281e53612fbd8a795e84f9; then remaining pending semantic index. CAND-F10-uniform-objective-transfer remains pending global deduplication. Please choose a separately bounded next assignment after intake. Semantic denominator remains incomplete and both global gates are not_met. No retired formal owner or old corpus child was resumed.

This is the single final actionable send for F10. If automatic approval rejects it, its rejection is retained and there will be no retry.'''
args={'threadId':'01a129e0-ff65-7e50-924b-63068faa9657','hostId':'local','prompt':prompt}
(d/(msgid+'.sent_prompt.txt')).write_text(prompt)
p.write_text(json.dumps(args,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(args,ensure_ascii=False))
