"""Bounded metadata/compiler command; fresh requires driver admission."""
import sys,time,json
from pathlib import Path
sys.dont_write_bytecode=True
from supervisor import execute
F=Path(__file__).resolve().parents[1];B=F.parents[1];R=B.parent
read=lambda p:json.loads(p.read_text())
def control():
 c=R/'research/continuous_20261012';x=read(c/'CONTROL.json')
 assert x['mode']=='active' and not any((c/n).exists() for n in ('STOP','STOP.json'))
 assert any(w['role']=='formal' and w['task_id']=='R04-F17-CU1-AND-REGISTRY01' for w in x['workers'])
tag=sys.argv[1];cap=float(sys.argv[2]);cmd=sys.argv[3:]
assert 7<=cap<=180 and not any('leanchecker' in x for x in cmd)
p=read(F/'ENVIRONMENT_POLICY.json');cmd=[p['pinned_binaries']['lean'] if x=='LEAN' else x for x in cmd]
used=sum(read(q)['elapsed_seconds_including_cleanup'] for q in (F/'runs').glob('root-*/RECEIPT.json'))
assert used+cap+15<=200,(used,cap)
x=execute(F/'runs'/('root-'+tag),cmd,p['runtime_cwd'],p['effective_environment'],control,cap,cap-6)
print(json.dumps({k:v for k,v in x.items() if k not in ('environment','process_observations')}))
print((F/'runs'/('root-'+tag)/'stdout.log').read_text()[-2500:]);print((F/'runs'/('root-'+tag)/'stderr.log').read_text()[-1500:])
raise SystemExit(0 if x['success'] else 1)
