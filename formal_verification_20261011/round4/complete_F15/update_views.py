"""Generate coherent component-aware views; retain all previous bytes in exact delta."""
import gzip,hashlib,json,subprocess,sys
from pathlib import Path
F=Path(__file__).resolve().parent;B=F.parents[1];R=B.parent
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
c=R/'research/continuous_20261012';assert read(c/'CONTROL.json')['mode']=='active' and not any((c/n).exists() for n in ('STOP','STOP.json'))
assert read(F/'FRESH_RESULT.json')['passed'] and read(F/'review/PREAPPLICATION_CANONICAL_REVIEW.json')['passed']
d=read(F/'CANONICAL_DELTA.json');application=read(F/'APPLICATION_RECEIPT.json');review=read(F/'review/PREAPPLICATION_CANONICAL_REVIEW.json')
assert application['passed'] and application['canonical_delta_sha256']==sha(F/'CANONICAL_DELTA.json')==review['canonical_delta_sha256']
for x in d['files']:assert sha(R/x['path'])==x['after_sha256'],x['path']
files={x['path']:x for x in d['files']}
def before(p):
 key=str(p.relative_to(R))
 if key in files:return
 b=p.read_bytes();q=F/'before'/(str(p.relative_to(B)).replace('/','__')+'.gz')
 if not q.exists():q.write_bytes(gzip.compress(b,mtime=0))
 assert gzip.decompress(q.read_bytes())==b
 files[key]={'path':key,'before_sha256':sha(p),'before_bytes':len(b),'before_snapshot':str(q.relative_to(F))}
for n in ['scripts/registry_render.py','audit/DASHBOARD.md','audit/CLAIM_REGISTRY.md','audit/dependency_graph.json','audit/dependency_graph.dot','audit/UNFINISHED_IDS.txt','README_ZH.md','REPRODUCE.md','technical/ASSURANCE.md']:before(B/n)
p=B/'scripts/registry_render.py';s=p.read_text();old="pending=[c for c in claims if c['status'] not in ['kernel_checked_faithful',"
assert old in s;s=s.replace(old,"components=[c for c in claims if c['status']=='kernel_checked_faithful_component']\npending=[c for c in claims if c['status'] not in ['kernel_checked_faithful_component','kernel_checked_faithful',")
needle="lines += [f'| {k} | {v} |' for k,v in sorted(counts.items())]";assert needle in s
s=s.replace(needle,needle+'''\nlines += ['', f"Closed non-independent components: **{len(components)}**, excluded from independent-original completions. The historical-style accounting remainder is {len(claims)-len(strict)-sum(c['status']=='refuted_original_with_checked_counterexample' for c in claims)} records outside independent-original proof/refutation; it includes these closed components. The unfinished list below excludes closed components."]''');p.write_text(s)
subprocess.run([sys.executable,str(p)],cwd=R,check=True)
runtime=read(F/'RUNTIME_BINDINGS.json')
shared=f'''The live registry retains **233 source records, 37 complete independent originals and 1 checked refutation**. DG4 is now a **closed non-independent algebraic component**, with zero original-completion credit. The accounting remainder195 comprises this component and194 other unresolved records; `audit/UNFINISHED_IDS.txt` lists those194. The source statement, mean=sum/6, six-class domain, source hashes and original component relationship are preserved. DG1–DG3 remain complete.

F15 adds5 theorem declarations and0 definitions, reusing accepted `Project.EndpointSelection.centered_norm_sq`. Its literal source bridge proves the Euclidean square decomposition with factor6, zero centered sum and invariance of the centered vector and norm under every real common translation. The composition now contains80 mathematical modules and1378 authored theorem declarations. Strict compilation, actual type/axiom/dependency exports, independent full-source fidelity and one successful scoped fresh `VerifyCenteredRowGauge` support only this component. It adds no estimator-quality, training-reachability, controller-adoption or experiment-arm claim.

The scoped replay uses the same pinned Lean kernel. Its serialized closure contains {runtime['serialized_project_modules']} project/wrapper modules among{runtime['serialized_imported_modules']} imports, with pre/post guards for{len(runtime['identities'])} files and{len(runtime['absent_paths'])} absence states. There was no dependency rebuild, full80-module VerifyAll replay, independent kernel implementation, training run or paper compilation. Both global gates remain not_met; owner completion is pending coordinator intake.

Semantic intake adds1 complete frozen table/1 path/16 lines/9 segments. Totals are105 groups/151 paths/24371 lines; all104 prior source objects are retained exactly. The conservative combined read tranche is669/1000 lines:456 unique table/provenance lines plus213 reserved DG source-context lines. The30 displayed cells match saved CSV and selected high-precision records; this verifies provenance and rendering, not the scientific numerical calculation or optimality. The stochastic columns remain a numerically evaluated lower bound and explicit-encoder upper bound.

The next frozen include boundary is `phase9/research_20261007/manuscript/computational_checks.tex:1–40`, not yet read in this tranche. Full raw partition/chain arrays and reproduction/precision certificates remain unread. OP1–OP4 full dependency review and global dedup, and CAND-F10-uniform-objective-transfer global dedup, remain pending. The semantic denominator is incomplete.

All79 prior mathematical sources, the167-page manuscript/PDF and prior immutable packages are unchanged. Both F15 unsuccessful development receipts are preserved. Strict01 exit1/reap was observed, its group observation was denied by sandbox; a separate current-absence check preserves that historical unknown. The first metadata-only inspector timed out with known cleanup; its partial JSON receives no evidence credit. F13's original fresh exit/reap remains permanently unknown and its1769.512128876002-second charge is unchanged; F14 remains separately accepted. F15 conservatively charges the entire1800-second allocation, including its900-second single fresh reservation, with no retry or refund.
'''
(B/'README_ZH.md').write_text('# Research paper and partial formal proof archive\n\n'+shared+'\n[Research paper](output/unified_research_paper.pdf) · [Coverage dashboard](audit/DASHBOARD.md) · [F15 manifest](round4/complete_F15/DELTA/MANIFEST.json) · [Reproduction notes](REPRODUCE.md)\n')
(B/'REPRODUCE.md').write_text('# Inspect the accepted composition\n\n'+shared+'\nInspect `technical/kernel_replay.json`, the F15 manifest, actual exports and full-component fidelity review. Historical scripts and consumed admissions are evidence, not authorization to rerun. Compressed snapshots verify against manifest hashes. External prior packages retain their original path/hash resolution; no copied F13 evidence is remapped into F15. Static native load-command strings do not certify all runtime-loaded images.\n')
p=B/'technical/ASSURANCE.md';s=p.read_text().replace('DG1–DG3 are complete; DG4 remains unfinished.','DG1–DG3 are complete; DG4 is a closed non-independent algebraic component with zero additional original-completion credit.');start=s.index('## Current accepted composition');end=s.index('## Evidence and reproducibility');p.write_text(s[:start]+'## Current composition: F15 owner complete, coordinator intake pending\n\n'+shared+'\n'+s[end:])
for x in files.values():p=R/x['path'];x.update(after_sha256=sha(p),after_bytes=p.stat().st_size)
d['files']=list(files.values());(F/'CANONICAL_DELTA.json').write_text(json.dumps(d,indent=2)+'\n')
print('Views refreshed; independent-original count37, component1, unfinished list194.')
