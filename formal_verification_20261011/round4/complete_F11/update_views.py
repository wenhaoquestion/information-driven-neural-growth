"""Refresh live proof views after DG1 integration; preserve previous bytes."""
import gzip,hashlib,json,subprocess,sys
from pathlib import Path
W=Path(__file__).resolve().parent;B=W.parents[1];R=B.parent
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
d=read(W/'CANONICAL_DELTA.json');files={x['path']:x for x in d['files']}
def before(p):
 key=str(p.relative_to(R))
 if key in files:return
 raw=p.read_bytes();q=W/'before'/((str(p.relative_to(B)).replace('/','__'))+'.gz')
 if not q.exists():q.write_bytes(gzip.compress(raw,mtime=0))
 files[key]={'path':key,'before_sha256':sha(p),'before_bytes':len(raw),'before_snapshot':str(q.relative_to(W))}
for name in ['audit/DASHBOARD.md','audit/CLAIM_REGISTRY.md','audit/dependency_graph.json','audit/dependency_graph.dot','audit/UNFINISHED_IDS.txt','README_ZH.md','REPRODUCE.md','technical/ASSURANCE.md']:before(B/name)
subprocess.run([sys.executable,str(B/'scripts/registry_render.py')],cwd=R,check=True)
(B/'README_ZH.md').write_text('''# Research paper and partial formal proof archive

The project remains partially verified: **233 registered source records,35 complete originals,1 checked refutation,197 unfinished**. DG2-DG4 remain pending. The project-wide semantic denominator is incomplete and both global acceptance gates remain unmet.

- [Unified research paper](output/unified_research_paper.pdf) and [editable LaTeX](manuscript/unified_research_paper.tex).
- [Coverage dashboard](audit/DASHBOARD.md), [registry](audit/CLAIM_REGISTRY.md), and [unfinished IDs](audit/UNFINISHED_IDS.txt).
- [Assurance](technical/ASSURANCE.md), [composed replay evidence](technical/kernel_replay.json), and [actual theorem exports](technical/verified_declarations.json).
- [F11 compact checkpoint](round4/complete_F11/DELTA/MANIFEST.json), [DG1 fidelity review](round4/complete_F11/review/FINAL_FIDELITY.json), and [reproduction notes](REPRODUCE.md).

F11 completes exactly original DG1. Outgoing class-common translation preserves every gradient coordinate, full norm and source floor clipping; ordinary coordinate-age Adam commutes with that translation. Independently iterated trajectories agree under the translation for every prescribed finite nonempty minibatch sequence, including optimizer memory, metadata and valid counter domains. No zero-sum Adam-update premise is assumed.

The accepted union is72 mathematical modules and1235 authored theorem declarations. F11 adds70 theorem declarations;25 definitions/abbreviations and8 generated structure support exports receive no theorem credit. Auxiliary counts do not measure completed originals. Evidence composes accepted F10 with strict incremental DG1 checks and one successful scoped fresh `VerifyGaugeTranslation`, using the same pinned Lean kernel. No full72-module fresh `VerifyAll` or independently implemented kernel is claimed. Historical failures and budgets remain preserved.

Semantic intake adds4 groups/4 paths/304 manuscript lines and257 supporting-code lines. With172 root source-context lines conservatively charged, total new intake is733/1000. Prior94/140/23604 records remain unchanged; current totals are98/144/23908. Inventory confers no proof or replication credit. The next boundary is `phase2/manuscript/experiments.tex:1-355`; the uniform-objective-transfer candidate remains pending genuine global deduplication.

The167-page paper source and PDF remain byte-unchanged from F10. No paper compilation,training,data execution or dependency installation occurred.
''')
(B/'REPRODUCE.md').write_text('''# Reproduce and inspect the current delivery

Inspect `technical/kernel_replay.json` for the exact composition of accepted F10 evidence and F11 strict source checks,actual declaration types/definition bodies,axioms/dependencies,independent complete-original fidelity,runtime bindings,and the single fresh `VerifyGaugeTranslation` receipt. The accepted union is72 modules/1235 authored theorem declarations. Replay uses the same Lean kernel implementation; no full-union fresh `VerifyAll` is asserted.

`round4/complete_F11/DELTA/MANIFEST.json` binds compressed canonical snapshots,new proof sources and objects,and retained task evidence. Prior immutable packages are hash references instead of copies. Verify hashes and decompress canonical snapshots to inspect the exact delta. Only DG1 changes original status; other232 records and prior1165 theorem exports remain unchanged. Definitions,generated structure support and semantic inventory are excluded from proof counts.

Lean4.34.1 ARM64 and existing dependencies were reused. New sources were compiled with warnings treated as errors. `STRICT_AUDIT.json` binds the actual compilation/export receipts. Runtime inspection observes serialized module resolution. ENV03's exact checker environment is preserved; only the documented Python-role CF encoding extra is allowed and is not forwarded. Static native linkage does not certify every runtime-loaded image.

Every failed development compile remains recorded, including bounded timeouts; all owned processes were reaped. The fresh receipt requires both identity guards and one-attempt admission. Historical scripts are evidence, not instructions to rerun; future computation requires a separately bounded assignment.

DG1 concerns finite exact-real independent arrays,positive-epsilon ordinary Adam,matched optimizer fields and common prescribed batches,without structural edits or other training terms. Natural counters cover every finite horizon; the literal source integer contract bounds initial clock plus horizon by2^63-1. This is not a float64 refinement,runtime alias/guard proof,reachability result,or DG2/DG3 completion.

The167-page manuscript and PDF are unchanged. Semantic provenance in `round4/complete_F11/corpus/` covers4 exact-byte groups and all42 spans/36 numerical cells without rerunning experiments or reading outcome archives. Global source deduplication and the corpus denominator remain incomplete.
''')
p=B/'technical/ASSURANCE.md';s=p.read_text();start=s.index('## Current accepted composition');end=s.index('## Evidence and reproducibility')
runtime=read(W/'RUNTIME_BINDINGS.json')
s=s[:start]+f'''## Current accepted composition (17 October 2026)

The live registry contains **233 source records:35 complete originals,1 checked refutation,197 unfinished**. DG1 is complete; DG2-DG4 remain pending. The original229-record subset remains34 complete,1 refuted and194 unfinished. The accepted scoped union is **72 modules/1235 authored theorem declarations**. F11 adds70 theorems and audits25 definitions/abbreviations plus8 generated structure support rows without theorem credit. The semantic denominator remains incomplete and both global gates are unmet.

`kernel_replay.json` composes accepted F10 with F11 strict incremental compilation and the single successful fresh `VerifyGaugeTranslation`. Its closure contains{runtime['serialized_project_modules']} project/wrapper modules within{runtime['serialized_imported_modules']} serialized imported modules. All{len(runtime['identities'])} bound files and{len(runtime['absent_paths'])} absence states passed pre/post guards. Only `propext`,`Classical.choice`,`Quot.sound` occur. No independently implemented kernel or full72-module fresh `VerifyAll` is claimed.

DG1's original text and hash are unchanged. Its complete group contains70 new and9 accepted theorem declarations. The proof derives explicit tanh/softmax mean-CE gradients in all W,b,V,c blocks,full norm and floor clipping,ordinary local-age Adam commutation,independent finite trajectories,valid moments/positive bias corrections/epsilon,and unchanged metadata. Natural-counter and int64-prefix theorems are separate. The least-index argmax tie rule is explicit. There is no zero-sum Adam-update assumption,float64 refinement,source runtime guard claim,training reachability guarantee,or deletion/selector completion.

Existing wrappers and all68 accepted mathematical sources remain unchanged. F11 adds four mathematical modules and one scoped wrapper. Failed development attempts,including timeouts,remain retained with terminal cleanup receipts. No dependency rebuild or new experiment occurred.

Four semantic passes add304 manuscript and257 supporting-code lines;172 root context lines are conservatively charged,733/1000 total. Prior94/140/23604 records remain intact; totals are98/144/23908. Empirical inventory gives no proof or replication credit. Uniform-objective-transfer remains pending global deduplication. The167-page paper remains byte-unchanged from F10.

'''+s[end:]
s=s.replace('the separately registered DG source claims remain unfinished.','DG1 is completed by F11,while DG2-DG4 remain unfinished.')
p.write_text(s)
for x in files.values():
 p=R/x['path'];x.update(after_sha256=sha(p),after_bytes=p.stat().st_size)
d['files']=list(files.values());(W/'CANONICAL_DELTA.json').write_text(json.dumps(d,indent=2)+'\n')
print('Live proof views refreshed; previous bytes preserved.')
