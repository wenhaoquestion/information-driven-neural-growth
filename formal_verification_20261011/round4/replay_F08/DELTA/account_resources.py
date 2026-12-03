"""Charge nested commands once; account new F08 files and changed cache artifacts."""
import datetime,hashlib,importlib.util,json
from pathlib import Path
W=Path(__file__).resolve().parent;B=W.parents[1]
spec=importlib.util.spec_from_file_location('f08_runner',W/'checker_runner.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
read=lambda p:json.loads(p.read_text())
baseline={x['path']:x for x in read(W/'CACHE_BASELINE.json')};changed=[]
for root in [B/'lean/.lake/build',B/'lean/.lake/packages']:
    for p in root.rglob('*'):
        if not p.is_file():continue
        s=p.stat();key=str(p.relative_to(B));old=baseline.get(key)
        if old is None or old['size']!=s.st_size or old['mtime_ns']!=s.st_mtime_ns:changed.append(p)
files=set(p for p in W.rglob('*') if p.is_file())|set(changed)
logical=sum(p.stat().st_size for p in files);allocated=sum(p.stat().st_blocks*512 for p in files)
attempts=[read(p) for p in sorted((W/'attempts').glob('*/RECEIPT.json'))]
helpers=[read(p) for p in sorted((W/'helpers').glob('*/RECEIPT.json'))]
guards=[read(p) for p in sorted((W/'guards').glob('*.json'))]
res={'measured_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'task_id':'R04-F08-B3-REPLAY-RECOVERY-01','command_seconds_charged_completed':m.charges(),'limit_seconds':1800,'prior_F06_seconds':1543.0796947509807,'prior_F07_seconds':1739.5631546280347,'helper_receipts':len(helpers),'helper_elapsed_seconds':sum(x['elapsed_seconds_including_reap'] for x in helpers),'helper_failures_retained':sum(not x['normal_exit_zero'] for x in helpers),'guard_receipts':len(guards),'guard_elapsed_seconds':sum(x['elapsed_seconds'] for x in guards),'checker_attempts':len(attempts),'checker_elapsed_seconds':sum(x['elapsed_seconds_including_reap'] for x in attempts),'checker_failures_retained':sum(not x['normal_exit_zero'] for x in attempts),'diagnostic_elapsed_seconds':sum(x['elapsed_seconds_including_reap'] for x in attempts if x['kind']=='diagnostic'),'fresh_elapsed_seconds':sum(x['elapsed_seconds_including_reap'] for x in attempts if x['kind']=='fresh'),'storage':{'files':len(files),'logical_bytes':logical,'allocated_file_bytes':allocated,'new_cache_or_package_file_count':len(changed),'changed_cache_paths':[str(p.relative_to(B)) for p in changed],'overhead_and_final_record_reserve_bytes':16*1024**2,'limit_bytes':256*1024**2,'physical_volume_delta_certified':False,'unknown_APFS_sharing_and_metadata':True,'changed_file_accounting':'Whole sizes charged; no negative netting. All F08 directories, failed/temp/log outputs and compact package counted.'},'reasoning_and_orchestration_elapsed':'Unmeasured and not asserted zero; command wall and a conservative30second miscellaneous-command allowance are charged.','snapshot_self_serialization_growth':'Covered by16MiB overhead/final receipt reserve.'}
(W/'RESOURCE_SNAPSHOT.json').write_text(json.dumps(res,indent=2)+'\n')
assert res['command_seconds_charged_completed']<=1800
assert res['diagnostic_elapsed_seconds']<=180 and res['fresh_elapsed_seconds']<=1200
assert max(logical,allocated)+16*1024**2<256*1024**2
print(json.dumps(res))
