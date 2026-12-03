from pathlib import Path
import hashlib,json,os,sys,time
BASE=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(BASE))
import runtime_contract as rt
from startup_env import verify_environment,base_environment,assert_metadata_only
out=BASE/'preparation/STAGE2/ADMISSION_CHECK.json'
start=time.monotonic()
report={'schema':'E16-stage2-nonlearning-admission-check-v1','target_launched':False,'slot_consumed':False,'numeric_probe':False}
try:
    grant=BASE/'admissions/RUNTIME_ADMISSION.json'
    expected=hashlib.sha256(grant.read_bytes()).hexdigest()
    environment=verify_environment(base_environment(),'stage2_nonlearning_admission')
    a=rt.load_admission(grant,expected,verify=True)
    assert_metadata_only()
    size=sum(Path(p).stat().st_size for p in a['effective_sources'])
    free=os.statvfs(BASE).f_bavail*os.statvfs(BASE).f_frsize
    assert free>=a['resources']['min_free_bytes']
    assert not any(Path(a['paths'][k]).exists() for k in ['output_root','outer_root','overhead_root'])
    report.update(passed=True,grant_sha256=expected,effective_source_count=len(a['effective_sources']),effective_source_bytes=size,environment=environment,free_bytes=free,source_bytes_cap=16777216,guards=rt.guard_snapshot())
except BaseException as exc:
    report.update(passed=False,error_type=type(exc).__name__,error=str(exc)[:4096])
    raise
finally:
    report['elapsed_seconds']=time.monotonic()-start
    raw=(json.dumps(report,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode()
    with out.open('xb') as f:f.write(raw)
    print(json.dumps({k:v for k,v in report.items() if k not in ['environment','guards']},ensure_ascii=False,sort_keys=True))
