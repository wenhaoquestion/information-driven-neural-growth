"""Refresh live views after integration, preserving pre-F10 bytes and historical checkpoints."""
import gzip,hashlib,json,subprocess,sys
from pathlib import Path
W=Path(__file__).resolve().parent;B=W.parents[1];R=B.parent
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
d=read(W/'CANONICAL_DELTA.json');files={x['path']:x for x in d['files']}
def before(p):
 key=str(p.relative_to(R))
 if key in files:return
 raw=p.read_bytes();q=W/'before'/((str(p.relative_to(B)).replace('/','__'))+'.gz')
 if not q.exists():
  with gzip.open(q,'wb') as f:f.write(raw)
 files[key]={'path':key,'before_sha256':sha(p),'before_bytes':len(raw),'before_snapshot':str(q.relative_to(W))}
for name in ['audit/DASHBOARD.md','audit/CLAIM_REGISTRY.md','audit/dependency_graph.json','audit/dependency_graph.dot','audit/UNFINISHED_IDS.txt','README_ZH.md','REPRODUCE.md','technical/ASSURANCE.md']:before(B/name)
subprocess.run([sys.executable,str(B/'scripts/registry_render.py')],cwd=R,check=True)
(B/'README_ZH.md').write_text('''# Research paper and partial formal proof archive

The project is not fully formally verified. Current accounting is **233 registered source records:34 complete originals,1 checked refutation and198 unfinished**. DG1–DG4 remain pending. The project-wide semantic denominator is incomplete; both global acceptance gates remain unmet.

- [Unified research paper](output/unified_research_paper.pdf) and [editable standalone LaTeX](manuscript/unified_research_paper.tex).
- [Coverage dashboard](audit/DASHBOARD.md), [full registry](audit/CLAIM_REGISTRY.md), and [unfinished IDs](audit/UNFINISHED_IDS.txt).
- [Assurance and limits](technical/ASSURANCE.md), [composed replay evidence](technical/kernel_replay.json), and [actual theorem exports](technical/verified_declarations.json).
- [F10 compact checkpoint](round4/complete_F10/DELTA/MANIFEST.json), [full O3 fidelity review](round4/complete_F10/review/FINAL_FIDELITY.json), and [reproduction notes](REPRODUCE.md).

F10 completes exactly one original,O3: the actual initialized two-newborn-unit same-subspace ordinary-Adam witness has a strict mean-CE advantage greater than .003018 at the source epsilon and rate. It adds52 theorem declarations and15 separately audited definitions. The accepted union is68 mathematical modules and1165 theorem declarations. Auxiliary declaration counts do not measure completed originals.

Evidence composes the previously accepted F09 scope (F06 replay,F07 strict union,F08 scoped fresh B3 replay) with F10 strict incremental O3 evidence and successful fresh `VerifyOrientationWitness`. It uses the same pinned Lean kernel. There is no new full68-module fresh `VerifyAll` result. The old F06 active wrappers remain unchanged; F10 adds a separate scoped wrapper. All historical failures and budgets remain preserved; F10 also retains its compiler and metadata-helper failures.

The semantic inventory adds7 exact-byte full-read groups covering9 paths and922 manuscript lines, plus73 provenance-code lines (conservative total998/1000). The historical87/131/22682 baseline is preserved; current totals are94/140/23604. Empirical tables add no proof or replication credit. The next unread boundary is `phase5/manuscript/moment_experiments.tex:1–88`; the uniform-objective-transfer source candidate still needs global deduplication.

The167-page research manuscript and PDF are byte-unchanged from accepted F09. No paper compilation,training,data execution or numerical experiment was performed in F10.
''')
(B/'REPRODUCE.md').write_text('''# Reproduce and inspect the current delivery

The current proof evidence is the explicit composition in `technical/kernel_replay.json`. It references the immutable accepted F09 composition and F10's strict changed-scope compilation,actual types and definition bodies,axiom/dependency exports,independent full-original fidelity review,runtime binding,and one successful scoped fresh `VerifyOrientationWitness` receipt. The accepted union is68 modules/1165 theorem declarations; no full68-module fresh `VerifyAll` is claimed. Replay uses the same Lean kernel implementation.

`round4/complete_F10/DELTA/MANIFEST.json` binds the compact immutable delta,compressed canonical snapshots,new mathematical sources and objects,and retained task/prior evidence. Verify hashes and decompress snapshots to compare exact canonical bytes. Historical packages remain references rather than recursive copies. The233-record registry now contains34 full originals,1 checked refutation and198 unfinished records. Only original O3 changed status. Definitions are not theorem credit,and the semantic denominator remains incomplete.

The pinned Lean4.34.1 ARM64 toolchain and dependency caches were reused. New modules were compiled incrementally with warnings treated as errors. `round4/complete_F10/STRICT_AUDIT.json` binds the exact commands and exports. The scoped wrapper imports only the new witness dependency closure. Runtime inspection observes actual serialized module resolution,not a guessed source import list. ENV03's exact child environment is retained; Python's sole allowed role extra is explicitly recorded and never forwarded to the checker. Static native linkage hashes do not certify every runtime-loaded image.

Retain all F10 failures: three geometry and three bounds development attempts,a clean inspector timeout,a rejected system-Python metadata environment,and a post-success stale metadata call rejected before spawning. Successful corrected metadata receipts and explicit reconciliations do not erase those costs. There was exactly one fresh checker attempt; its receipt and both identity guards are required. Rerunning historical scripts is not part of inspecting this delivery; a future run needs a separately frozen scope and resource allowance.

The167-page `manuscript/unified_research_paper.tex` and `output/unified_research_paper.pdf` remain unchanged from F09. No PDF rebuild or experiment rerun is necessary to inspect this proof delta. Semantic reading covers seven new exact-byte groups with raw spans,duplicate mappings,empirical row provenance and a precise next unread boundary in `round4/complete_F10/corpus/`. File reading and table registration confer no kernel or replication credit.
''')
p=B/'technical/ASSURANCE.md';s=p.read_text();start=s.index('## Current accepted composition');end=s.index('## Evidence and reproducibility')
s=s[:start]+'''## Current accepted composition (15 October 2026)

The live registry has **233 source records:34 complete originals,1 checked refutation,198 unfinished**. The original229-record set has34 complete,1 refuted and194 unfinished; DG1–DG4 remain pending. The accepted scoped union is **68 modules/1165 theorem declarations**. F10 adds52 theorem declarations and15 separately audited definitions to accepted F09. The semantic denominator is incomplete and both global gates remain unmet.

`kernel_replay.json` composes the immutable accepted F09 evidence (F06's61/1025 fresh baseline,F07's65/1113 strict union,and F08 ENV03's fresh B3 closure) with F10 incremental strict compilation and one successful fresh `VerifyOrientationWitness` replay. This F10 target has28 project/wrapper modules inside5069 imported modules. All25277 bound files and112 absence states were checked before and after replay. Only foundational `propext`,`Classical.choice`,`Quot.sound` occur. No independently implemented kernel or full68-module fresh `VerifyAll` run is claimed.

O3's unchanged original statement is completed by52 new and30 inherited declarations. Actual network gradients,source floor clipping,vanishing old parameter displacements,age increments and the complete Adam-to-CE bridge are derived. The exact universal finite-tau score comparison includes the continuous zero score convention; the optimizer endpoint uses positive epsilon1e-8 and eta.003. Its CE gap is strictly greater than1509/500000. This is an initialized exact-real two-unit witness,not saved-run reachability,float64 correspondence,menu-width performance or a later-refit guarantee.

Old F06 active wrappers remain unchanged; F10 adds a scoped wrapper and three mathematical witness modules. All earlier failures,costs and immutable packages remain referenced unchanged. F10 retains development compile failures and metadata recovery records: a bounded inspector timeout,the strict rejection of system-Python extra environment variables,and a stale duplicate metadata call rejected before spawning. The successful metadata recovery preserves ENV03's allowlist and exact child map. No loader-neutrality claim is made for rejected environments. There was only one fresh checker attempt.

The seven new full-file semantic passes add922 manuscript lines across9 paths,plus73 unique provenance-code lines (conservative total998/1000). Historical87/131/22682 counts remain a frozen baseline; current totals are94/140/23604. Empirical tables give no proof or replication credit,and one uniform-objective-transfer candidate still needs global deduplication. The167-page paper and PDF remain byte-unchanged from F09.

'''+s[end:]
s=s.replace("O3's complete initialized finite-step witness remains unfinished, as do the separately registered DG source claims.","O3's complete initialized finite-step witness is now covered by F10's exact reviewed composition; the separately registered DG source claims remain unfinished.")
p.write_text(s)
for x in files.values():
 p=R/x['path'];x.update(after_sha256=sha(p),after_bytes=p.stat().st_size)
d['files']=list(files.values());(W/'CANONICAL_DELTA.json').write_text(json.dumps(d,indent=2)+'\n')
print('Live documentation/rendered registry refreshed; prior bytes retained.')
