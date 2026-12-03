"""Bounded fresh same-kernel delta replay after retained full-scope timeout."""
import datetime,hashlib,json,os,re,signal,subprocess,time
from pathlib import Path
B=Path(__file__).resolve().parents[2];R=B.parent;O=Path(__file__).resolve().parent/'unified/replay_delta';O.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
def write(p,d):p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
def control():
    assert read(R/'research/continuous_20261012/CONTROL.json')['mode']=='active'
    assert not any((R/'research/continuous_20261012'/n).exists() for n in ['STOP','STOP.json'])
control();assert not (O/'kernel_replay_receipt.json').exists()
baseline=B/'round4/checkpoints/integrated_229_1025_R04_F06_20261013'
assert sha(baseline/'MANIFEST.json')=='18d4c235a16ea53b5ac12451ef1edb62fdfbae08f217812b6c5410f5764273bc'
prior=read(baseline/'technical/kernel_replay.json');assert prior['exit_code']==0 and prior['source_unchanged']
baseline_sources={p:h for p,h in prior['project_source_sha256'].items() if p!='lean/VerifyAll.lean'}
assert len(baseline_sources)==61 and all(sha(B/p)==h for p,h in baseline_sources.items())
target=B/'lean/VerifyBirthWitness.lean'
target.write_text('import Project.BirthWitnessGeometry\nimport Project.BirthWitnessSpectral\nimport Project.BirthWitnessModel\nimport Project.BirthWitnessBounds\n')
checked={}
def collect(p):
    name=str(p.relative_to(B))
    if name in checked:return
    checked[name]=sha(p)
    for module in re.findall(r'^import (Project\.\w+)',p.read_text(),re.M):collect(B/'lean'/Path(*module.split('.')).with_suffix('.lean'))
collect(target)
all_sources={m['source']:m['source_sha256'] for m in read(B/'round4/resume_F07/unified/MODULE_MANIFEST.json')['modules']}
assert set(all_sources)==set(baseline_sources)|{f'lean/Project/BirthWitness{n}.lean' for n in ['Geometry','Spectral','Model','Bounds']}
assert set(all_sources)<=set(checked)|set(baseline_sources)
all_sources['lean/VerifyAll.lean']=sha(B/'lean/VerifyAll.lean')
env=dict(os.environ,PATH=str(B/'toolchain/lean-4.34.1-darwin_aarch64/bin')+':'+os.environ['PATH'],LEAN_NUM_THREADS='2')
commands=[]
def run(cmd,log,timeout):
    control();started=datetime.datetime.now(datetime.timezone.utc).isoformat();t=time.monotonic()
    with (O/log).open('w') as f:
        proc=subprocess.Popen(cmd,cwd=B/'lean',env=env,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
        try:code=proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid,signal.SIGKILL);proc.wait();code=124
    result={'command':cmd,'cwd':str(B/'lean'),'started_utc':started,'finished_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_seconds':time.monotonic()-t,'exit_code':code,'log':str((O/log).relative_to(B))}
    commands.append(result);write(O/'commands.json',commands);print(json.dumps(result),flush=True)
    return result
compiled=run(['lake','env','lean','-j1','-DwarningAsError=true','-o',str(B/'lean/.lake/build/lib/lean/VerifyBirthWitness.olean'),'VerifyBirthWitness.lean'],'import_compile.log',40)
if compiled['exit_code']!=0:raise SystemExit(compiled['exit_code'])
replay=run(['lake','env','leanchecker','--fresh','VerifyBirthWitness'],'kernel_replay.log',430)
record={**replay,'assurance':'Fresh replay by the same Lean kernel for all four new modules and their full imported dependency closure. Unchanged prior61modules retain successful F06 fresh replay;65module current strict build/type/axiom/dependency audit passed. Not a fresh replay of unrelated unchanged modules and not an independent checker.','mode':'fresh_same_kernel_delta_with_unchanged_baseline','project_source_sha256':all_sources,'source_unchanged':all(sha(B/p)==h for p,h in all_sources.items()) and all(sha(B/p)==h for p,h in checked.items()),'fresh_replayed_project_source_sha256':checked,'fresh_replayed_project_source_count':len(checked),'unchanged_baseline_project_source_sha256':baseline_sources,'baseline_manifest':str((baseline/'MANIFEST.json').relative_to(B)),'baseline_manifest_sha256':sha(baseline/'MANIFEST.json'),'baseline_successful_replay_sha256':sha(baseline/'technical/kernel_replay.json'),'retained_failed_full_scope_attempt':'round4/resume_F07/unified/replay/kernel_replay_receipt.json','delta_import_compile_receipt':str((O/'commands.json').relative_to(B))}
write(O/'kernel_replay_receipt.json',record);write(B/'technical/kernel_replay.json',record)
print(json.dumps({k:v for k,v in record.items() if not k.endswith('sha256')}),flush=True)
raise SystemExit(record['exit_code'] if record['source_unchanged'] else 1)
