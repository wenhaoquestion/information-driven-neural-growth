"""Load each exact fixture under the original import name in an isolated interpreter and compare every service result."""
from collections import Counter
from datetime import datetime,timezone
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
PROTOTYPE=HERE.parent/'prototype'
sha=lambda x:hashlib.sha256(x).hexdigest()
pathhash=lambda p:sha(p.read_bytes())
encoded=lambda data:json.dumps(data,sort_keys=True,separators=(",",":"),allow_nan=False).encode()


def trial(fixture):
    sys.path[:0]=[str(HERE),str(PROTOTYPE)]
    spec=importlib.util.spec_from_file_location("residual_fixture",fixture)
    f=importlib.util.module_from_spec(spec);sys.modules[spec.name]=f;spec.loader.exec_module(f)
    import test_mechanism as suite
    assert Path(suite.f.__file__).resolve()==fixture.resolve()
    original=suite.fixture;cases={};sizes=Counter()
    def tracked(profile,arm,clock,count=19):
        k=f"{profile}/{arm}/{clock}/{count}"
        tables,summary=original(profile,arm,clock,count)
        assert k not in cases
        cases[k]=sha(encoded((tables,summary)))
        for key,arr in zip(("openings","stages","decisions","service_intervals"),tables,strict=True):sizes[key]+=len(arr)
        return tables,summary
    suite.fixture=tracked
    s=unittest.defaultTestLoader.loadTestsFromTestCase(suite.MechanismTests)
    out=io.StringIO()
    res=unittest.TextTestRunner(stream=out,verbosity=2).run(s)
    assert res.wasSuccessful(),out.getvalue()
    assert res.testsRun==3 and len(cases)==22
    return dict(fixture_path=str(fixture.relative_to(ROOT)),fixture_sha256=pathhash(fixture),tests_run=res.testsRun,
                tests_passed=res.testsRun-len(res.errors)-len(res.failures),trajectory_count=len(cases),full_service_table_rows=sizes,
                trajectory_sha256=cases,all_trajectory_digest=sha(encoded(cases)))


def main():
    master=HERE/'service_analysis_lock.json'
    lock=json.loads(master.read_text());versions={'service_registration':HERE/'registration/service_residual_fixture.py','prototype_release':PROTOTYPE/'residual_fixture.py'}
    historic=lock['sha256'][str(versions['prototype_release'].relative_to(ROOT))]
    assert pathhash(versions['service_registration'])==historic
    assert pathhash(versions['prototype_release'])=='e66c4c35c7265c30056c386e4518f493534b0bb9b49158e6bc77db4126798352'
    for f,h in lock['sha256'].items():
        if str(versions['prototype_release'].relative_to(ROOT))!=f:assert pathhash(ROOT/f)==h,f
    runs={k:json.loads(subprocess.check_output([sys.executable,'-I','-B',str(Path(__file__).resolve()),'--fixture',str(v)])) for k,v in versions.items()}
    one,two=runs.values()
    for k in ('tests_run','tests_passed','trajectory_sha256','all_trajectory_digest','full_service_table_rows'):assert one[k]==two[k],k
    result=dict(verified=True,inputs={'original_service_lock_sha256':pathhash(master),'service_reader_sha256':pathhash(HERE/'mechanism.py'),
               'service_test_sha256':pathhash(HERE/'test_mechanism.py'),'residual_head_sha256':pathhash(PROTOTYPE/'residual_head.py'),
               'verification_script_sha256':pathhash(Path(__file__))},runs=runs,all_existing_production_sha256={})
    for s in ('fremont','thomas'):
        d=HERE/s;ref=json.loads((d/'mechanism.json').read_bytes())
        for f,h in ref['output_sha256'].items():assert pathhash(d/f)==h
        result['all_existing_production_sha256'][s]=dict(mechanism_sha256=pathhash(d/'mechanism.json'),service_tables=ref['output_sha256'],
                                                          numerical_execution_sha256=pathhash(d/'execution_receipt.json'))
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='--fixture':print(json.dumps(trial(Path(sys.argv[2]))))
    else:main()
