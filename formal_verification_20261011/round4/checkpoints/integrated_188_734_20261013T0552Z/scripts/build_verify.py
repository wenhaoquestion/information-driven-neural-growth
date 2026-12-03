"""Rebuild only project artifacts, retain pinned library caches, audit axioms and types."""
from pathlib import Path
import subprocess,re,json,hashlib,os,datetime,shutil,sys,argparse,time
root=Path(__file__).resolve().parents[1]; lean=root/'lean'; logs=root/'logs'
parser=argparse.ArgumentParser();parser.add_argument('--clean',action='store_true');parser.add_argument('--exclude',action='append',default=[]);parser.add_argument('--log-dir');args=parser.parse_args()
if args.log_dir:logs=root/args.log_dir
logs.mkdir(parents=True,exist_ok=True)
def control():
 assert not (root.parent/'research/continuous_20261012/STOP.json').exists(), 'Shared STOP is present'
 assert json.loads((root.parent/'research/continuous_20261012/CONTROL.json').read_text())['mode']=='active'
control()
env=os.environ.copy();env.update(PATH=str(root/'toolchain/lean-4.34.1-darwin_aarch64/bin')+os.pathsep+env['PATH'],MATHLIB_CACHE_DIR=str(root/'toolchain/mathlib-cache'),LEAN_NUM_THREADS='2',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
modules={ 'Project.'+p.stem:p for p in (lean/'Project').glob('*.lean') if 'Project.'+p.stem not in args.exclude }
order=[];seen=set()
def visit(m):
 if m in seen:return
 seen.add(m)
 for dep in re.findall(r'^import (Project\.\w+)',modules[m].read_text(),re.M):visit(dep)
 order.append(m)
for m in sorted(modules):visit(m)
(lean/'VerifyAll.lean').write_text(''.join('import '+m+'\n' for m in order))
decls=[]
for m in order:
 p=modules[m];s=p.read_text();ns=re.search(r'^namespace (\S+)',s,re.M).group(1)
 for mat in re.finditer(r'^(?:theorem|lemma) (\w+)\b',s,re.M):
  name=ns+'.'+mat.group(1)
  decls.append({'declaration':name,'module':m,'source':str(p.relative_to(root)), 'line':s[:mat.start()].count('\n')+1,'statement':None,'statement_origin':'compiler_exported_type_after_audit','source_sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(lean/'AxiomAudit.lean').write_text('import VerifyAll\nset_option format.width 140\n'+''.join(f'#check @{d["declaration"]}\n#print axioms {d["declaration"]}\n' for d in decls))
(root/'technical/declarations.json').write_text(json.dumps(decls,indent=2,ensure_ascii=False)+'\n')
commands=[]
def run(cmd,log):
 control()
 start=datetime.datetime.now(datetime.timezone.utc).isoformat()
 clock_start=time.monotonic()
 with (logs/log).open('w') as f:r=subprocess.run(cmd,cwd=lean,env=env,stdout=f,stderr=subprocess.STDOUT)
 commands.append({'command':cmd,'cwd':str(lean),'mode':'clean_project_cached_dependencies' if args.clean else 'incremental','started_utc':start,'elapsed_seconds':time.monotonic()-clock_start,'exit_code':r.returncode,'log':str((logs/log).relative_to(root))})
 (logs/'build_commands.json').write_text(json.dumps(commands,indent=2))
 if r.returncode:
  print('FAILED',log,flush=True);print((logs/log).read_text()[-6000:]);sys.exit(r.returncode)
 print('PASS',log,flush=True)
if args.clean:
 shutil.rmtree(lean/'.lake/build',ignore_errors=True)
 for p in (lean/'Project').iterdir():
  if p.suffix in {'.olean','.ilean','.trace','.c'}:p.unlink()
run(['lean','--version'],'lean_version.log')
run(['lake','--version'],'lake_version.log')
for m in order:run(['lake','--wfail','build',m],'build_'+m.replace('.','_')+'.log')
run(['lake','--wfail','build','VerifyAll'],'verify_all_build.log')
run(['lake','env','lean','AxiomAudit.lean'],'axiom_audit.log')
audit=(logs/'axiom_audit.log').read_text();allowed={'propext','Classical.choice','Quot.sound'}
results=[]
previous_end=0
for d in decls:
 name=d['declaration'];m=re.search("'"+re.escape(name)+r"' (?:depends on axioms: \[([^]]*)\]|does not depend on any axioms)",audit,re.S)
 if not m:raise RuntimeError('Missing axiom output '+name)
 axs=[x.strip() for x in (m.group(1) or '').split(',') if x.strip()]
 if set(axs)-allowed:raise RuntimeError('Disallowed axioms '+name+': '+str(axs))
 assert hashlib.sha256((root/d['source']).read_bytes()).hexdigest()==d['source_sha256'], 'Source changed during audit'
 actual_type=audit[previous_end:m.start()].strip()
 results.append(dict(d,statement=actual_type,axioms=axs,axiom_audit='passed',compilation_status='passed',elaborated_type_output=actual_type,type_log=str((logs/'axiom_audit.log').relative_to(root))))
 previous_end=m.end()
(root/'technical/verified_declarations.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n')
print('AUDITED',len(results),'declarations',flush=True)

(lean/'DependencyAudit.lean').write_text("import VerifyAll\nopen Lean Elab Command\nrun_cmd do\n  let env ← getEnv\n  let mut out : Array Json := #[]\n  for name in #[" + ', '.join('`'+d['declaration'] for d in decls) + "] do\n    let some info := env.find? name | throwError \"missing declaration {name}\"\n    let deps := info.getUsedConstantsAsSet.toList.map (fun n => Json.str n.toString)\n    out := out.push (Json.mkObj [(\"declaration\", Json.str name.toString), (\"dependencies\", Json.arr deps.toArray)])\n  liftIO <| IO.FS.writeFile \"../technical/lean_direct_dependencies.json\" (Json.arr out).pretty\n")
run(['lake','env','lean','DependencyAudit.lean'],'dependency_audit.log')
(root/'technical/build_scope.json').write_text(json.dumps({'included_modules':order,'explicitly_excluded_in_progress':args.exclude,'global_scope_complete':False,'mode':'clean_project_cached_dependencies' if args.clean else 'incremental','commands':str((logs/'build_commands.json').relative_to(root))},indent=2)+'\n')
