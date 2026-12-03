"""F18 author strict compilation, exact F15 supervisor, task-local outputs only."""
from pathlib import Path
import sys,json,hashlib
from supervisor import execute
F=Path(__file__).resolve().parents[1];B=F.parents[1];R=B.parent
read=lambda p:json.loads(p.read_text())
def control():
 c=R/'research/continuous_20261012';d=read(c/'CONTROL.json')
 assert d['mode']=='active' and not any((c/n).exists() for n in ('STOP','STOP.json'))
 assert any(x['role']=='formal' and x['task_id']=='R04-F18-CU4-ENVELOPE01' for x in d['workers'])
control();tag=sys.argv[1];assert tag.isalnum();name=sys.argv[2] if len(sys.argv)>2 else 'CenteredUtilityEnvelope';assert name.startswith('CenteredUtilityEnvelope') and name.isalnum()
prior=sum(read(p)['elapsed_seconds_including_cleanup'] for p in (F/'source/author_runs').glob('*/RECEIPT.json'))
cap=min(90,390-prior);assert cap>=10
src=B/('lean/Project/'+name+'.lean');snap=F/('source/attempt_'+tag+'.lean');assert not snap.exists();snap.write_bytes(src.read_bytes())
policy=B/'round4/replay_F08/env_recovery03/ENVIRONMENT_POLICY.json';env=read(policy)['effective_environment'].copy();env['LEAN_NUM_THREADS']='2'
d=F/'source/author_runs'/tag;cmd=[str(B/'toolchain/lean-4.34.1-darwin_aarch64/bin/lean'),'-DwarningAsError=true','-DautoImplicit=false','-o',str(d/(name+'.olean')),'Project/'+name+'.lean']
r=execute(str(d),cmd,str(B/'lean'),env,control,cap=cap,execution_timeout=cap-6)
(d/'SOURCE_BINDING.json').write_text(json.dumps({'source':str(src),'sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'snapshot':str(snap),'fresh':False,'dependency_build':False,'prior_compile_seconds':prior,'author_limit_seconds':440},indent=2)+'\n')
print(json.dumps({k:r[k] for k in ['success','returncode','cleanup_known','elapsed_seconds_including_cleanup','termination','error']}))
for n in ['stdout.log','stderr.log']:
 if (d/n).exists():print((d/n).read_text()[-18000:])
raise SystemExit(0 if r['success'] else 1)
