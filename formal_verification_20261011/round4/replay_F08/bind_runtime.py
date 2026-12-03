"""Freeze actual serialized import closure identities and exact project restart bytes."""
import datetime,hashlib,json,os,shutil,subprocess,time
from pathlib import Path
W=Path(__file__).resolve().parent;B=W.parents[1];R=B.parent
read=lambda p:json.loads(p.read_text())
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(4*1024**2),b''):h.update(b)
    return h.hexdigest()
raw=W/'helpers/003_runtime_inspector_repaired/stdout.log';d=read(raw)
assert read(raw.parent/'RECEIPT.json')['normal_exit_zero']
assert Path(d['cwd']).resolve()==(B/'lean').resolve()
toolchain=B/'toolchain/lean-4.34.1-darwin_aarch64'
assert Path(d['sysroot']).resolve()==toolchain.resolve()
assert d['environment']['LEAN_NUM_THREADS']=='2'
resolved_binaries={n:str(Path(shutil.which(n,path=d['environment']['PATH'])).resolve()) for n in ['lean','leanchecker','lake']}
for n,p in resolved_binaries.items():assert Path(p)==(toolchain/'bin'/n).resolve()
expected=['Project.BirthWitness'+s for s in ['Geometry','Spectral','Model','Bounds']]+['VerifyBirthWitness']
assert [x['target'] for x in d['targets']]==expected
for x in d['targets']:
    assert x['matched_names']==[x['target']]
    assert Path(x['resolved']).resolve()==(B/'lean/.lake/build/lib/lean'/Path(*x['target'].split('.')).with_suffix('.olean')).resolve()
prior=read(B/'round4/resume_F07/replay_policy_review/DURING_REPLAY_ARTIFACT_OBSERVATION.json')
project_names={p.removeprefix('lean/').removesuffix('.lean').replace('/','.') for p in prior['project_sources']}
mods={m['module']:m for m in d['imported_modules']};assert len(mods)==len(d['imported_modules'])
assert {n for n in mods if n.startswith('Project.') or n=='VerifyBirthWitness'}==project_names
assert all(n in mods for m in d['imported_modules'] for n in m['imports'])
identities={};absence=[]
def bind(p,kind):
    p=p.resolve();key=str(p)
    if key not in identities:
        s=p.stat();identities[key]={'path':key,'relative_to_formal':str(p.relative_to(B)) if p.is_relative_to(B) else None,'sha256':sha(p),'bytes':s.st_size,'mtime_ns':s.st_mtime_ns,'allocated_bytes':s.st_blocks*512,'kinds':[kind]}
    elif kind not in identities[key]['kinds']:identities[key]['kinds'].append(kind)
for m in d['imported_modules']:
    p=Path(m['resolved']);assert p.is_file();bind(p,'resolved_module_main')
    for ext,flag in [('.server','server_exists'),('.private','private_exists')]:
        q=Path(str(p)+ext);assert q.is_file()==m[flag]
        if m[flag]:bind(q,'present_module_data_part')
        else:absence.append(str(q.resolve()))
        if m['isModule']:assert m[flag],(m['module'],ext)
    for ext,flag in [('ir.sig','ir_sig_exists'),('ir','ir_exists')]:
        q=p.with_suffix('.'+ext);assert q.is_file()==m[flag]
        if m[flag]:bind(q,'present_import_IR')
        else:absence.append(str(q.resolve()))
    if m['ir_sig_exists']:assert m['ir_exists'],m['module']
for x in d['targets']:
    for p in x['default_target_read_parts']:bind(Path(p),'default_target_selected_part')
    assert all(n in mods for imports in x['part_imports'] for n in imports)
for p in resolved_binaries.values():bind(Path(p),'resolved_executable')
for p in (toolchain/'lib/lean').glob('*.dylib'):bind(p,'pinned_native_runtime_library')
for n in ['lean-toolchain','lakefile.toml','lake-manifest.json']:bind(B/'lean'/n,'pinned_project_config')
for p,h in prior['project_sources'].items():assert sha(B/p)==h;bind(B/p,'project_source')
for p,h in read(B/'round4/resume_F07/unified/baseline_evidence/technical/kernel_replay.json')['project_source_sha256'].items():
    if p!='lean/VerifyAll.lean':assert sha(B/p)==h;bind(B/p,'unchanged_baseline_source')
for f in ['technical/verified_declarations.json','technical/lean_direct_dependencies.json','technical/build_scope.json','lean/VerifyAll.lean','lean/AxiomAudit.lean','lean/DependencyAudit.lean']:
    bind(B/'round4/resume_F07/unified/partial_attempt'/f,'staged_strict_evidence')
for f in ['technical/verified_declarations.json','technical/build_scope.json','technical/kernel_replay.json','audit/claim_registry.json']:
    bind(B/f,'unchanged_canonical_acceptance')
for row in read(W/'STATIC_PREFLIGHT.json')['runtime']:
    assert sha(B/row['path'])==row['sha256'];bind(B/row['path'],'prior_pinned_runtime')
dependencies=[]
for package in read(B/'lean/lake-manifest.json')['packages']:
    repo=B/'lean/.lake/packages'/package['name'];t=time.monotonic()
    commands=[['git','-C',str(repo),'rev-parse','HEAD'],['git','-C',str(repo),'status','--porcelain','--untracked-files=no']]
    outs=[subprocess.run(cmd,capture_output=True,text=True,timeout=8,check=True).stdout for cmd in commands]
    assert outs[0].strip()==package['rev'] and not outs[1].strip(),package['name']
    dependencies.append({'name':package['name'],'pinned_revision':package['rev'],'commands':commands,'outputs':outs,'elapsed_seconds':time.monotonic()-t})
# Preserve the small exact project objects and sources, not entire dependency caches/checkpoints.
copies=read(W/'STATIC_PREFLIGHT.json')['planned_copies'];assert sum(x['bytes'] for x in copies)<32*1024**2
copied=[]
for row in copies:
    src=B/row['source'];dst=W/row['destination'];dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
    h=sha(src);assert sha(dst)==h
    copied.append({'original_path':row['source'],'packaged_path':str(dst.relative_to(W)),'sha256':h,'bytes':src.stat().st_size})
record={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'runtime_inspector_source_sha256':sha(W/'RuntimeInspect.lean'),'runtime_inspector_output':str(raw.relative_to(B)),'runtime_inspector_output_sha256':sha(raw),'runtime_cwd':d['cwd'],'runtime_environment':d['environment'],'sysroot':d['sysroot'],'resolved_binaries':resolved_binaries,'search_path':d['search_path'],'targets':d['targets'],'serialized_imported_modules':len(mods),'serialized_project_modules_including_wrapper':len(project_names),'binding_method':'Actual Lean runtime searchPathRef/findOLean and imported serialized ModuleData; bind present data and IR parts and absence states conservatively. No static-source import guess.','identities':list(identities.values()),'absent_paths':sorted(set(absence)),'pinned_dependency_repositories':dependencies,'copied_project_bundle':copied,'checker_diagnostics_or_replay_run':False,'canonical_count_unchanged':32,'math_sources_changed':False}
(W/'RUNTIME_BINDINGS.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({'modules':len(mods),'project_modules_including_wrapper':len(project_names),'bound_files':len(identities),'bound_external_bytes':sum(x['bytes'] for x in identities.values()),'absent_part_paths':len(set(absence)),'copied_files':len(copied),'copied_bytes':sum(x['bytes'] for x in copied),'targets':{x['target']:x['matched_names'] for x in d['targets']}}))
