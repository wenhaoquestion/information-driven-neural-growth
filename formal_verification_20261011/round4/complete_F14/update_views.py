"""Refresh live proof views after DG3 integration; preserve previous bytes."""
import gzip,hashlib,json,subprocess,sys
from pathlib import Path
W=Path(__file__).resolve().parent;B=W.parents[1];R=B.parent
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
c=R/'research/continuous_20261012'
assert read(c/'CONTROL.json')['mode']=='active'
assert not any((c/n).exists() for n in ('STOP','STOP.json'))
fresh=read(W/'runs/fresh01/RECEIPT.json')
assert fresh['success'] and read(W/'FRESH_RESULT.json')['passed']
fidelity=read(W/'review/FINAL_FIDELITY.json');assert fidelity['full_original_pass']
group=fidelity['claims']['F09-round4-DG3']['complete_declaration_group']
new_theorems={x['declaration'] for x in read(W/'VERIFIED_THEOREMS.json')}
assert len(new_theorems)==68 and new_theorems<=set(group)
assert not {x['declaration'] for x in read(W/'AUDITED_DEFINITIONS.json')}.intersection(group)
accepted_group=len(group)-68
staged=read(W/'corpus/STAGED_MANUAL_SOURCES.json')
assert staged['proposed_added_full_reads']=={'groups':3,'paths':3,'lines':59}
assert staged['proposed_totals_after_intake']=={'full_read_groups':104,'full_read_paths':150,'full_read_lines':24355}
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
runtime=read(W/'RUNTIME_BINDINGS.json')
shared=f"""The live registry contains **233 source records: 37 complete originals, 1 checked refutation, 195 unfinished**. DG1–DG3 are complete; DG4 remains pending. Both global gates remain unmet. The semantic denominator is incomplete and no prospective scientific advantage has been established.

The owner-complete composition, pending coordinator intake, contains **79 mathematical modules and 1373 authored theorem declarations**. F14 adds 68 theorem declarations and audits 23 definitions, with no theorem credit for definitions and no original-completion credit for helpers. The full DG3 declaration group adds {accepted_group} genuinely used accepted theorem references. Strict incremental compilation, actual exported types and definition bodies, axiom/dependency audits, independent full-source fidelity and one successful scoped fresh `VerifySelectorGauge` support this completion. Its serialized closure has {runtime['serialized_project_modules']} project/wrapper modules among {runtime['serialized_imported_modules']} total imported modules; pre/post guards bind {len(runtime['identities'])} files and {len(runtime['absent_paths'])} absence states. It uses the same pinned Lean kernel. No full 79-module fresh `VerifyAll` or independent kernel implementation is claimed.

DG3 constructs the specified 5-input, 8-unit, 6-class supplied state, proves source-valid metadata and exact initial format representability, and relates end epoch 40 to deletion slot 1/event 8. Given opportunity admission, the actual lexicographic raw-norm selector changes from stable ID0 to ID1 under shift(2,0,...,0). Every unit retains a nonzero centered contribution. Actual six-class cross-entropy and strictly decreasing f yield stable-ID I1>I0>0 on the two-row evaluation (and every nonempty repetition). Accepted DG2 supplies invariant fixed-ID immediate/recovered vectors for every common prescribed stream, with source int64 prefix bounds. There is no recovered sign/order/magnitude/threshold,gate acceptance,cost advantage,trained-state reachability,float64 execution or whole-controller claim.

The semantic tranche adds 3 groups / 3 paths / 59 manuscript lines, 248 provenance-code lines and 309 orientation-core context lines. With 211 root source-context lines, total intake is 827/1000. All 101 prior source objects remain unchanged; current corpus totals are 104 groups / 150 paths / 24355 lines. Semantic reading gives zero registration or proof credit. The next frozen boundary is `phase4/publication/finite/manuscript/numerical_table.tex:1–16`. OP1–OP4 still require full dependency review and global deduplication; CAND-F10-uniform-objective-transfer remains pending global deduplication.

All 75 prior mathematical source files and prior evidence packages remain unchanged. Every failed development attempt is retained. F13 fresh was interrupted by STOP05: its original exit/reap remains unknown and its charge stays 1769.512128876002 seconds. F14 is a distinct authorized recovery; its own process cleanup is independently observed. The 167-page manuscript and PDF are byte-unchanged. No training,data execution,dependency installation,paper compilation or full-union replay occurred.
"""
(B/'README_ZH.md').write_text("# Research paper and partial formal proof archive\n\n"+shared+"\n- [Research paper](output/unified_research_paper.pdf) and [LaTeX](manuscript/unified_research_paper.tex).\n- [Coverage dashboard](audit/DASHBOARD.md), [registry](audit/CLAIM_REGISTRY.md), [unfinished IDs](audit/UNFINISHED_IDS.txt).\n- [F14 delta](round4/complete_F14/DELTA/MANIFEST.json), [full DG3 fidelity](round4/complete_F14/review/FINAL_FIDELITY.json), [reproduction notes](REPRODUCE.md).\n")
(B/'REPRODUCE.md').write_text("# Inspect and reproduce the accepted composition\n\n"+shared+"\nInspect `technical/kernel_replay.json` and `round4/complete_F14/DELTA/MANIFEST.json`. The manifest binds compressed canonical snapshots, new sources/objects and all task evidence. Prior immutable packages are hash references rather than copied caches. Exactly DG3 changes original status; the other 232 source records and old 1305 theorem exports remain unchanged.\n\nThe 91 new public exports comprise 68 theorems and 23 definitions. `STRICT_AUDIT.json` binds actual strict compilation/export receipts. Runtime bindings observe serialized module resolution under the accepted ENV03 environment. The documented Python CF encoding exception is never forwarded to the checker; static native linkage is not an exhaustive loaded-image certificate.\n\nHistorical scripts are evidence, not instructions to rerun. Future compute needs a separately bounded assignment. Failed development attempts are preserved. The original F13 exit/reap is unknown; F14 process cleanup is independently observed. No retry of the single fresh attempt is permitted.\n")
p=B/'technical/ASSURANCE.md';s=p.read_text();start=s.index('## Current accepted composition');end=s.index('## Evidence and reproducibility')
s=s[:start]+"## Current accepted composition (22 October 2026)\n\n"+shared+"\n"+s[end:]
s=s.replace('DG1 and DG2 are complete; DG3-DG4 remain unfinished.','DG1–DG3 are complete; DG4 remains unfinished.')
p.write_text(s)
for x in files.values():
 p=R/x['path'];x.update(after_sha256=sha(p),after_bytes=p.stat().st_size)
d['files']=list(files.values());(W/'CANONICAL_DELTA.json').write_text(json.dumps(d,indent=2)+'\n')
print('Live proof views refreshed; previous bytes preserved.')
