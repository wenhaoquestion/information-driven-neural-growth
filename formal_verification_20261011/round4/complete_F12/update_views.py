"""Refresh live proof views after DG2 integration; preserve previous bytes."""
import gzip,hashlib,json,subprocess,sys
from pathlib import Path
W=Path(__file__).resolve().parent;B=W.parents[1];R=B.parent
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
c=R/'research/continuous_20261012'
assert read(c/'CONTROL.json')['mode']=='active'
assert not any((c/n).exists() for n in ('STOP','STOP.json'))
fresh=read(W/'runs/fresh01/RECEIPT.json')
assert fresh['success'] and fresh['identity_after_passed']
fidelity=read(W/'review/FINAL_FIDELITY.json');assert fidelity['full_original_pass']
group=fidelity['claims']['F09-round4-DG2']['complete_declaration_group']
new_theorems={x['declaration'] for x in read(W/'VERIFIED_THEOREMS.json')}
assert len(new_theorems)==70 and new_theorems<=set(group)
assert not {x['declaration'] for x in read(W/'AUDITED_DEFINITIONS.json')}.intersection(group)
accepted_group=len(group)-70
staged=read(W/'corpus/STAGED_MANUAL_SOURCES.json')
assert staged['proposed_added_full_reads']=={'groups':3,'paths':3,'lines':388}
assert staged['proposed_totals_after_intake']=={'groups':101,'paths':147,'lines':24296}
d=read(W/'CANONICAL_DELTA.json');files={x['path']:x for x in d['files']}
def before(p):
 key=str(p.relative_to(R))
 if key in files:return
 raw=p.read_bytes();q=W/'before'/((str(p.relative_to(B)).replace('/','__'))+'.gz')
 q.parent.mkdir(parents=True,exist_ok=True)
 if not q.exists():q.write_bytes(gzip.compress(raw,mtime=0))
 files[key]={'path':key,'before_sha256':sha(p),'before_bytes':len(raw),'before_snapshot':str(q.relative_to(W))}
for name in ['audit/DASHBOARD.md','audit/CLAIM_REGISTRY.md','audit/dependency_graph.json','audit/dependency_graph.dot','audit/UNFINISHED_IDS.txt','README_ZH.md','REPRODUCE.md','technical/ASSURANCE.md']:before(B/name)
subprocess.run([sys.executable,str(B/'scripts/registry_render.py')],cwd=R,check=True)
(B/'README_ZH.md').write_text('''# Research paper and partial formal proof archive

The project remains partially verified: **233 registered source records, 36 complete originals, 1 checked refutation, 196 unfinished**. DG1 and DG2 are complete; DG3-DG4 remain pending. The project-wide semantic denominator is incomplete and both global acceptance gates remain unmet.

- [Unified research paper](output/unified_research_paper.pdf) and [editable LaTeX](manuscript/unified_research_paper.tex).
- [Coverage dashboard](audit/DASHBOARD.md), [registry](audit/CLAIM_REGISTRY.md), and [unfinished IDs](audit/UNFINISHED_IDS.txt).
- [Assurance](technical/ASSURANCE.md), [composed replay evidence](technical/kernel_replay.json), and [actual theorem exports](technical/verified_declarations.json).
- [F12 compact checkpoint](round4/complete_F12/DELTA/MANIFEST.json), [DG2 fidelity review](round4/complete_F12/review/FINAL_FIDELITY.json), and [reproduction notes](REPRODUCE.md).

F12 completes exactly original DG2. Physical deletion slices all unit-associated parameters,moments,ages and metadata through the increasing survivor map,retaining output bias,clock and next ID. A fixed original stable ID has the same unique position in translated states. Deletion commutes with outgoing class-common translation. The selected,deleted,continued full-reference and recovered-deletion per-row CE endpoints agree between paired states. Immediate and recovered difference vectors and their means are invariant simultaneously for all original IDs,with every deletion starting afresh from the same selected state. Different IDs and immediate versus recovered effects are not identified.

The accepted union is 75 mathematical modules and 1305 authored theorem declarations. F12 adds 70 theorem declarations and 23 definitions/abbreviations; definitions receive no theorem credit. Auxiliary counts do not measure completed originals. Evidence composes accepted F11 with strict incremental DG2 checks and one successful scoped fresh `VerifyDeletionGauge`,using the same pinned Lean kernel. No full 75-module fresh `VerifyAll` or independently implemented kernel is claimed. Historical failures and budgets remain preserved.

Semantic intake adds 3 groups / 3 paths / 388 manuscript lines and 257 supporting-code lines. With 199 root source-context lines conservatively charged,total new intake is 844/1000. Prior 98/144/23908 records remain unchanged; current totals are 101/147/24296. Inventory confers no proof or replication credit. The next boundary is `phase3/manuscript/betting_followup_table.tex:1-14`; the uniform-objective-transfer candidate remains pending genuine global deduplication. Orientation OP1-OP4 remains an explicit intake queue with zero new registration or proof credit.

The 167-page paper source and PDF remain byte-unchanged. No paper compilation,training,data execution or dependency installation occurred.
''')
(B/'REPRODUCE.md').write_text('''# Reproduce and inspect the current delivery

Inspect `technical/kernel_replay.json` for the exact composition of accepted F11 evidence and F12 strict source checks,actual declaration types/definition bodies,axioms/dependencies,independent complete-original fidelity,runtime bindings,and the single fresh `VerifyDeletionGauge` receipt. The accepted union is 75 modules/1305 authored theorem declarations. Replay uses the same Lean kernel implementation; no full-union fresh `VerifyAll` is asserted.

`round4/complete_F12/DELTA/MANIFEST.json` binds compressed canonical snapshots,new proof sources and objects,and retained task evidence. Prior immutable packages are hash references instead of copies. Verify hashes and decompress canonical snapshots to inspect the exact delta. Only DG2 changes original status; other 232 records and prior 1235 theorem exports remain unchanged. The 93 new public exports comprise 70 theorems and 23 definitions/abbreviations. Definitions and semantic inventory are excluded from proof counts.

Lean4.34.1 ARM64 and existing dependencies were reused. New sources were compiled with warnings treated as errors. `STRICT_AUDIT.json` binds the actual compilation/export receipts. Runtime inspection observes serialized module resolution. ENV03's exact checker environment is preserved; only the documented Python-role CF encoding extra is allowed and is not forwarded. Static native linkage does not certify every runtime-loaded image.

Every failed development compile remains recorded; all owned processes were reaped. The fresh receipt requires both identity guards and one-attempt admission. Historical scripts are evidence,not instructions to rerun; future computation requires a separately bounded assignment.

DG2 concerns fixed original stable-ID physical deletion from finite exact-real independent arrays and the accepted DG1 ordinary-Adam trajectories. Every narrower branch inherits sliced optimizer memory and starts from the same original selected state. It uses the same prescribed batch stream and fixed nonempty evaluation set as the full branch. Recovered differences subtract one common full continuation; immediate differences subtract the selected state. Positive surviving width and int64 horizon restrictions remain explicit. The prescribed 3102-row,batch128,two-epoch protocol has K=50; this does not equate full/narrower FLOP costs. No float64 refinement,controller/selector equivariance,reachability or utility-performance result is claimed. DG3-DG4 remain pending.

The 167-page manuscript and PDF are unchanged. Semantic provenance in `round4/complete_F12/corpus/` covers3 new exact-byte source groups and their supporting code,without rerunning experiments or reading outcome archives. All98 prior semantic records remain intact. Global source deduplication and the corpus denominator remain incomplete. The orientation intake queue grants no new claim registration or proof credit.
''')
p=B/'technical/ASSURANCE.md';s=p.read_text();start=s.index('## Current accepted composition');end=s.index('## Evidence and reproducibility')
runtime=read(W/'RUNTIME_BINDINGS.json')
s=s[:start]+f'''## Current accepted composition (17 October 2026)

The live registry contains **233 source records: 36 complete originals, 1 checked refutation, 196 unfinished**. DG1 and DG2 are complete; DG3-DG4 remain pending. The accepted scoped union is **75 modules/1305 authored theorem declarations**. F12 adds 70 theorems and audits 23 definitions/abbreviations without theorem credit. The semantic denominator remains incomplete and both global gates are unmet.

`kernel_replay.json` composes accepted F11 with F12 strict incremental compilation and the single successful fresh `VerifyDeletionGauge`. Its closure contains{runtime['serialized_project_modules']} project/wrapper modules within{runtime['serialized_imported_modules']} serialized imported modules. All{len(runtime['identities'])} bound files and{len(runtime['absent_paths'])} absence states passed pre/post guards. Only `propext`,`Classical.choice`,`Quot.sound` occur. No independently implemented kernel or full 75-module fresh `VerifyAll` is claimed.

DG2's original text and hash are unchanged. Its complete group contains 70 new and{accepted_group} accepted theorem declarations. The proof defines physical deletion of complete coordinate states and aligned metadata,proves exact ordered survivors and unique stable-ID location,and derives deletion/translation commutation. Independent full and narrower trajectories use the same prescribed stream and every narrower branch starts from the original selected state. All four per-row CE endpoints,immediate differences and paired recovered differences are invariant for every original ID simultaneously. Recovery compares to a common full continuation. Natural-counter and source int64-prefix domains remain separate. The K=50 protocol bridge grants no equal-FLOP claim. There is no float64 refinement,runtime alias/guard proof,reachability,controller/selector or utility-advantage claim.

Existing wrappers and all 72 accepted mathematical sources remain unchanged. F12 adds three mathematical modules and one scoped wrapper. Failed development attempts remain retained with terminal cleanup receipts. No dependency rebuild or new experiment occurred.

Three semantic passes add 388 manuscript and 257 supporting-code lines;199 root context lines are conservatively charged, 844/1000 total. Prior 98/144/23908 records remain intact; totals are 101/147/24296. Empirical inventory gives no proof or replication credit. Uniform-objective-transfer remains pending global deduplication. Orientation OP1-OP4 remains a pending intake queue with zero added claims or proofs. The 167-page paper remains byte-unchanged.

'''+s[end:]
s=s.replace('DG1 is completed by F11,while DG2-DG4 remain unfinished.','DG1 and DG2 are complete; DG3-DG4 remain unfinished.')
p.write_text(s)
for x in files.values():
 p=R/x['path'];x.update(after_sha256=sha(p),after_bytes=p.stat().st_size)
d['files']=list(files.values());(W/'CANONICAL_DELTA.json').write_text(json.dumps(d,indent=2)+'\n')
print('Live proof views refreshed; previous bytes preserved.')
