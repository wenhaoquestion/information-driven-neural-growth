#!/usr/bin/env python3
"""Read-only assurance composition audit; writes only this review directory."""
from pathlib import Path
import datetime, hashlib, json, re

O=Path(__file__).resolve().parent
B=O.parents[2]
R=B.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
def info(p):return {'path':str(p.relative_to(B)),'sha256':sha(p),'bytes':p.stat().st_size}
def write(n,v):(O/n).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
assert read(R/'research/continuous_20261012/CONTROL.json')['mode']=='active'
assert not any((R/'research/continuous_20261012'/n).exists() for n in ['STOP','STOP.json'])
base=B/'round4/checkpoints/integrated_229_1025_R04_F06_20261013'
assert sha(base/'MANIFEST.json')=='18d4c235a16ea53b5ac12451ef1edb62fdfbae08f217812b6c5410f5764273bc'
basefiles={x['path']:x for x in read(base/'MANIFEST.json')['files']}
base_paths=['technical/kernel_replay.json','technical/build_scope.json','technical/verified_declarations.json','technical/R04_F05_toolchain_recheck.json','technical/toolchain_provenance.json','lean/lean-toolchain','lean/lakefile.toml','lean/lake-manifest.json']
for s in base_paths:assert sha(base/s)==basefiles[s]['sha256']
prior=read(base/'technical/kernel_replay.json')
assert prior['exit_code']==0 and prior['source_unchanged'] and prior['command']==['lake','env','leanchecker','--fresh','VerifyAll']
old_sources={k:v for k,v in prior['project_source_sha256'].items() if k!='lean/VerifyAll.lean'}
assert len(old_sources)==61 and all(sha(B/p)==h for p,h in old_sources.items())
frozen=read(B/'round4/resume_F07/unified/MODULE_MANIFEST.json')
assert sha(B/'round4/resume_F07/unified/MODULE_MANIFEST.json')=='8811f18264a93cf2a449969b89a934d5ecdfc8824542fb1edb664555f17d2926'
current={x['source']:x['source_sha256'] for x in frozen['modules']}
new=set(current)-set(old_sources)
assert new=={f'lean/Project/BirthWitness{x}.lean' for x in ['Geometry','Spectral','Model','Bounds']}
assert len(current)==65 and all(sha(B/p)==h for p,h in current.items())
old_types=read(base/'technical/verified_declarations.json')
new_types=read(B/'technical/verified_declarations.json');v={x['declaration']:x for x in new_types}
normalize=lambda s:' '.join(s.split())
assert len(old_types)==1025 and len(new_types)==1113
for x in old_types:
 y=v[x['declaration']]
 assert x['source_sha256']==y['source_sha256'] and x['axioms']==y['axioms'] and normalize(x['statement'])==normalize(y['statement'])
configs=['lean/lean-toolchain','lean/lakefile.toml','lean/lake-manifest.json']
assert all(sha(B/x)==sha(base/x) for x in configs)
binary_refs=read(base/'technical/R04_F05_toolchain_recheck.json')['executable_sha256']
binary_bindings=[]
for n,h in binary_refs.items():
 p=B/'toolchain/lean-4.34.1-darwin_aarch64/bin'/n;assert sha(p)==h;binary_bindings.append(info(p))
deps=read(O/'DEPENDENCY_PIN_RECHECK.json')
assert len(deps)==9 and all(x['expected_revision']==x['actual_revision'] and x['tracked_source_clean'] for x in deps)
original=B/'round4/resume_F07/corpus/proof_fidelity/FULL_PARENT_COMPLETION_RECOMMENDATIONS.json'
assert sha(original)=='8ea6c4ee805862bd4d5e3204b0fe1b03e6c312151b501e7bbd2a924475477f1b'
assert sha(original.parent/'MANIFEST.json')=='3920e5ddf00de442455a0f4d48cb77745f7d3431926312c87af03a4eaaafe3ac'
obs=read(O/'DURING_REPLAY_ARTIFACT_OBSERVATION.json')
assert obs['immutable_original_recommendation_sha256']==sha(original)
target=B/'lean/VerifyBirthWitness.lean'
exact=''.join('import Project.BirthWitness'+n+'\n' for n in ['Geometry','Spectral','Model','Bounds'])
assert target.read_text()==obs['target_text']==exact
closure={};edges={}
def collect(p):
 s=str(p.relative_to(B))
 if s in closure:return
 closure[s]=sha(p);edges[s]=re.findall(r'^(?:(?:public|private)\s+)?import\s+([^\n]+)',p.read_text(),re.M)
 for row in edges[s]:
  for mod in row.split():
   if mod.startswith('Project.'):collect(B/'lean'/Path(*mod.split('.')).with_suffix('.lean'))
collect(target)
assert closure==obs['project_sources'] and len(closure)==23
project_closure=set(closure)-{'lean/VerifyBirthWitness.lean'}
assert new<=project_closure and set(current)==project_closure|set(old_sources)
assert len(project_closure&set(old_sources))==18
recommend=read(original)['claims']['F09-round4-B3']
assert all(v[n]['source'] in project_closure for n in recommend['complete_declaration_group'])
artifact_matches=[]
for a in obs['project_artifacts']:
 p=B/a['path'];assert sha(p)==a['sha256'] and p.stat().st_size==a['bytes'] and p.stat().st_mtime_ns==a['mtime_ns']
 artifact_matches.append(info(p))
assert len(artifact_matches)==45
strict=B/'round4/resume_F07/unified/build/build_commands.json'
assert len(read(strict))==5 and all(x['exit_code']==0 for x in read(strict))
failed=B/'round4/resume_F07/unified/replay/kernel_replay_receipt.json'
fail=read(failed);assert fail['exit_code']==124 and fail['source_unchanged']
assert fail['command']==['lake','env','leanchecker','--fresh','VerifyAll']
delta=B/'round4/resume_F07/unified/replay_delta'
cmds=read(delta/'commands.json');assert cmds[0]['exit_code']==0
assert cmds[0]['command']==['lake','env','lean','-j1','-DwarningAsError=true','-o',str((B/'lean/.lake/build/lib/lean/VerifyBirthWitness.olean').resolve()),'VerifyBirthWitness.lean']
delta_receipt=delta/'kernel_replay_receipt.json'
delta_pass=False;delta_binding=None
if delta_receipt.exists():
 d=read(delta_receipt);delta_binding=info(delta_receipt)
 assert d['command']==['lake','env','leanchecker','--fresh','VerifyBirthWitness']
 assert d['source_unchanged'] and d['fresh_replayed_project_source_sha256']==closure
 assert d['unchanged_baseline_project_source_sha256']==old_sources
 assert d['baseline_manifest_sha256']==sha(base/'MANIFEST.json') and d['baseline_successful_replay_sha256']==sha(base/'technical/kernel_replay.json')
 assert {k:h for k,h in d['project_source_sha256'].items() if k!='lean/VerifyAll.lean'}==current
 assert len(cmds)==2 and cmds[1]['exit_code']==d['exit_code']
 delta_pass=d['exit_code']==0
status=('COMPOSITE_REPLAY_GATE_PASSED' if delta_pass else
        'NOT_SATISFIED_PARTIAL_DELTA_TIMEOUT' if delta_receipt.exists() else
        'COMPOSITE_POLICY_VALID_DELTA_SUCCESS_REQUIRED')
requirements=[
 {'id':'unchanged_f06','status':'passed','requirement':'Accepted F06 immutable manifest and successful fresh same-kernel receipt; all61 project sources and1025 public theorem types/axioms unchanged.'},
 {'id':'pinned_environment','status':'passed','requirement':'Same pinned Lean/lake/checker binaries and project configs; all9 dependency repositories retain pinned revisions and clean tracked source.'},
 {'id':'current_strict','status':'passed','requirement':'Current frozen65-module source manifest, all1113 actual types/axioms and direct dependencies with all5 strict-build commands successful.'},
 {'id':'exact_target','status':'passed','requirement':'New target contains exactly the4 literal imports and no declarations; strict target .olean compilation succeeds in the recorded build directory.'},
 {'id':'closure_coverage','status':'passed','requirement':'22 project modules plus target; all4 new modules and all97 B3 group declarations lie in this fresh replay closure; remaining43 modules retain historical F06 replay.'},
 {'id':'fresh_delta','status':'passed' if delta_pass else 'failed' if delta_receipt.exists() else 'pending','requirement':'Recorded lake env leanchecker --fresh VerifyBirthWitness exits0; source_unchanged is true and every source/manifest map equals this reviewed binding.'},
 {'id':'artifact_stability','status':'passed_after_delta_completion' if delta_receipt.exists() else 'observed_stable_so_far_final_check_required','requirement':'Target and22 project .olean files and22 build traces retain recorded bytes/hash/mtime from the during-replay snapshot through final completion; parent freezes them or their manifest. Snapshot is not misrepresented as a pre-start capture.'},
 {'id':'honest_scope','status':'required_in_final_checkpoint','requirement':'Retain the full65 fresh timeout exit124; report historical unchanged baseline plus fresh delta closure, never a full65 fresh pass or independent checker.'},
 {'id':'immutable_prior_review','status':'passed','requirement':'Original B3 review8ea6... and its3920... manifest remain unchanged; this separate supplement changes only the replay assurance gate.'}
]
bindings={
 'accepted_manifest':info(base/'MANIFEST.json'),'accepted_successful_replay':info(base/'technical/kernel_replay.json'),
 'accepted_raw_replay_log':info(base/prior['log']),'accepted_build_scope':info(base/'technical/build_scope.json'),
 'current_manifest':info(B/'round4/resume_F07/unified/MODULE_MANIFEST.json'),'current_strict_commands':info(strict),
 'current_actual_types':info(B/'technical/verified_declarations.json'),'current_direct_dependencies':info(B/'technical/lean_direct_dependencies.json'),
 'retained_full65_timeout':info(failed),'delta_commands':info(delta/'commands.json'),'delta_receipt':delta_binding,
 'exact_target':info(target),'target_olean':info(B/'lean/.lake/build/lib/lean/VerifyBirthWitness.olean'),
 'same_kernel_implementation':[info(B/('toolchain/lean-4.34.1-darwin_aarch64/src/lean/'+f)) for f in ['LeanChecker.lean','Lean/Replay.lean']],
 'binaries':binary_bindings,'pinned_configs':[info(B/x) for x in configs],
 'dependency_recheck':info(O/'DEPENDENCY_PIN_RECHECK.json'),'during_replay_observation':info(O/'DURING_REPLAY_ARTIFACT_OBSERVATION.json'),
 'unchanged_original_recommendation':info(original),'unchanged_original_manifest':info(original.parent/'MANIFEST.json')
}
report={
 'schema_version':1,'review_id':'R04-F07-B3-COMPOSITE-REPLAY-POLICY-v1','reviewer':'/root/source_delta_review','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'status':status,'policy_valid':True,'acceptance':delta_pass,'accepted_after_delta_exit_zero_and_all_identity_checks':delta_pass,'delta_fresh_success_observed':delta_pass,'full65_fresh_success':False,
 'final_delta_result':{'exit_code':d['exit_code'],'elapsed_seconds':d['elapsed_seconds'],'finished_utc':d['finished_utc'],'source_unchanged':d['source_unchanged']} if delta_receipt.exists() else None,
 'final_disposition':'Do not promote B3. Preserve the full-original source-fidelity PASS as conditional and checkpoint the65-module1113-theorem strict staged evidence; accepted baseline remains61modules/1025theorems. No further compiler budget is requested.' if delta_receipt.exists() and not delta_pass else 'Conditional on all final gates.',
 'post_replay_restore_boundary':'Coordinator restoration of active technical artifacts and import roots after the completed delta is a separate state transition; it is not a mutation during replay. Preserve staged evidence with its hashes before restoration.',
 'original_recommendation_unchanged':True,'changes_assurance_gate_only':True,
 'original_single_target_requirement_satisfied':False,
 'replacement_gate':'For exactly the frozen65-module source set: current strict build/type/axiom/dependency audit plus accepted fresh F06 replay on61 unchanged modules and successful fresh VerifyBirthWitness replay of all4 new modules with their full imported dependency closure. This is an explicit narrower composite policy, not a claim that the failed full65 invocation succeeded.',
 'conclusion':'This composition is sufficient to retain the prior accepted baseline and discharge the added B3 fresh same-kernel replay gate if and only if every listed final requirement passes. The B3 complete97-declaration group is entirely inside the fresh target closure. No source-fidelity or theorem-content requirement is weakened.',
 'requirements':requirements,'bindings':bindings,'project_source_sha256':current,'fresh_project_closure_source_sha256':closure,
 'fresh_project_import_edges':edges,'stable_project_artifacts':artifact_matches,
 'counts':{'current_modules':65,'unchanged_old_modules':61,'fresh_project_modules':22,'fresh_old_dependency_modules':18,'new_modules':4,'historical_only_modules':43,'fresh_target_files':1,'unchanged_old_theorems':1025,'new_theorems':88,'current_theorems':1113,'B3_group_inside_fresh_closure':97},
 'implementation_review':[
  'Pinned LeanChecker.replayFromFresh uses withImportModules on the exact target, then replays env.constants.map1 into mkEmptyEnvironment. It does not merely trust project dependency declarations already loaded from their oleans.',
  'Kernel.Environment.replay sends safe theorem/definition declarations to addDeclCore and checks constructors/recursors against generated declarations; unsafe/partial constants are skipped. The four new files contain no unsafe or partial declarations; the public theorem axiom audit remains separately required.',
  'The same Lean kernel and official binary supply chain remain trusted. This is not independently implemented proof checking, binary reproducible-build assurance, or real-program correctness.',
  'The new target has no own theorem content. Its compilation and exact four imports select the fresh closure; no omission of a new module or of a B3 completion-group declaration is permitted.',
  'A full-scope timeout is a resource outcome, not success and not a finding of a rejected proof. It remains a separate retained receipt and charged attempt.'
 ],
 'assurance_limits':['No full65-module fresh-pass claim.','The43 unrelated unchanged project modules keep the accepted historical F06 replay; their current artifacts are not asserted freshly replayed here.','The artifact snapshot was captured during the active replay, not before launch. It binds observed artifact identity and post-completion stability under the frozen build workflow.','This review performs no compiler/checker/training commands, canonical edits, status promotion or proof credit.','Parent must freeze final delta receipt/log/artifact bindings and preserve the original source-fidelity review unchanged.'],
 'staged_evidence_snapshot':info(O/'FINAL_STAGE_OBSERVATION.json') if (O/'FINAL_STAGE_OBSERVATION.json').exists() else None,
 'final_post_exit_observation':read(O/'FINAL_POST_EXIT_OBSERVATION.json') if (O/'FINAL_POST_EXIT_OBSERVATION.json').exists() else None,
 'reviewer_compiler_commands':0,'canonical_writes':0,'proof_credit_applied':0
}
write('REPLAY_POLICY_SUPPLEMENT.json',report)
(O/'REPLAY_POLICY_SUPPLEMENT.md').write_text(f'''# B3 replay-policy supplement

**Disposition: {status}.** The composition is valid under the exact gates in `REPLAY_POLICY_SUPPLEMENT.json`. A final delta exit0 and stable source/artifact bindings are mandatory. The original B3 fidelity report8ea6... and manifest3920... are unchanged.

The complete65-module fresh replay timed out after600.0394355seconds with exit124. That attempt remains retained and is not described as successful. This supplement explicitly substitutes a narrower composite replay policy for the original single-target full65 gate; it does not retroactively satisfy or rewrite that earlier gate.

The bounded delta replay also exited124 after430.0294879580033seconds. **Acceptance is false; the replacement replay gate is not satisfied. Do not promote B3.** Preserve the strict65-module/1113-theorem evidence as staged partial work and keep the accepted61-module/1025-theorem baseline active. No further compiler work is requested.

The accepted F06 replay exited0. All61 prior source files, all1025 theorem types/axioms, the pinned compiler/checker binaries, project configs and9 dependency revisions are unchanged. The current65-module strict build and1113-type/axiom/dependency audit passed. VerifyBirthWitness imports exactly the4 new modules; its strict import compilation passed.

The new target imports22 project modules: all4 new modules and18 old dependencies. All97 declarations in the complete B3 group occur in that closure. The other43 modules retain their successful historical F06 replay. This is sufficient for the B3 delta when the fresh target replay exits0, because the pinned checker imports the target and replays its imported safe constants into an empty kernel environment. It is the same Lean kernel, not an independent checker.

The separate artifact observation records23 .olean files (target plus22 modules) and22 build traces during the active replay. Final acceptance requires those hashes/bytes/mtimes and all frozen source hashes to remain unchanged at completion. It is not described as a pre-start artifact snapshot. The parent must retain final command/receipt/log evidence and freeze these bindings.

No new compiler command, experiment, canonical edit or proof credit was performed by this review. All source, scope and finite-positive-epsilon requirements from the original B3 report remain intact.

All frozen source identities and45 observed project artifact identities remained unchanged through the completed delta attempt. The source-fidelity PASS remains conditional. Staged current types, dependencies, scope, targets and timeout receipts are copied under observed_stage before the parent restores active technical metadata. A later restoration is not classified as mutation during replay.
''')
files=[{'path':str(p.relative_to(O)),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(O.rglob('*')) if p.is_file() and p!=O/'MANIFEST.json']
write('MANIFEST.json',{'review_id':report['review_id'],'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':status,'files':files,'file_count':len(files),'total_bytes':sum(x['bytes'] for x in files),'original_recommendation_unchanged':True,'compiler_commands':0})
print(json.dumps({'status':status,'supplement':info(O/'REPLAY_POLICY_SUPPLEMENT.json'),'manifest':info(O/'MANIFEST.json')},indent=2))
