"""Bind the field issue implementation to the authentic shared allocator and historical forecasts."""
from datetime import datetime,timezone
from pathlib import Path
import subprocess
import sys
from cohorts import HERE,ROUND25,ROUND26,SITES,paths
from field_io import read,sha,write

ROOT=HERE.parents[3]
SHARED=HERE.parent/'prototype'
R26MODEL=ROUND26.parent/'prototype/transform.py'

def main():
    model=SHARED/'model_lock.json';package=SHARED/'shared_model.zip';confirmation=SHARED/'package_verification.json'
    record=read(confirmation);assert record['status']=='PASS' and sha(package)==record['package_sha256']
    assert sha(model)==record['model_lock_sha256']
    for k,h in read(model)['sha256'].items():assert sha(ROOT/k)==h,k
    subprocess.run([sys.executable,'-B',str(HERE/'test_field.py')],check=True)
    runtime=[ROUND25/'isolate.py',HERE/'field_worker.py',HERE/'field_io.py',HERE/'cohorts.py',R26MODEL,SHARED/'allocator.py']
    pins=[*runtime,HERE/'issue.py',HERE/'test_field.py',HERE/'protocol_lock.json',HERE/'source/implementation_lock.json',
          HERE/'source/source_lock.json',HERE/'independent_fixture_lock.json',package,model,confirmation]
    for site in SITES:
        d=paths(site);pins.extend([d['native']/'execution_receipt.json',d['prior']/'transform_receipt.json'])
    write(HERE/'implementation_lock.json',dict(locked_utc=datetime.now(timezone.utc).isoformat(),
          scope='Before issuing any R27 field cohort. Outcome-blind public worker, frozen R26 and R27 shared sources, historical forecasts, three-cohort registration, fixture checks and source custody.',
          runtime_modules=[str(f.relative_to(ROOT)) for f in runtime],sha256={str(f.relative_to(ROOT)):sha(f) for f in pins}))
    print(sha(HERE/'implementation_lock.json'),flush=True)

if __name__=='__main__':main()
