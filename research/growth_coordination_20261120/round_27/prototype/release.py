"""Freeze the shared numerical head and its fixtures and verify every published R27 artifact."""
import argparse
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo
import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
COORD=HERE.parents[1]
R25=COORD/'round_25/prototype'
R26=COORD/'round_26/prototype'
R25_DELIVERY='abac0303f3075d9d54547e81d3695a9c8f6c55ded40249c817ef4114c70437ed'
R26_DELIVERY='1db209a0d91fb829ee3202e3ebec4ab9b40fc410c4f0228c74a52502065755cd'
STEMS=('band_d2','band_d1','threshold_d2','stationary_d2')
CORE=('allocator.py','API.md','HANDOFF.md','allocator_fixture.json','FIXTURE.md','test_allocator_native.py','native_verification.json',
      'allocator_oracle.py','test_allocator.py','verification.json','TEST_SCOPE.md','price_stress.py')


def sha(path):
    with path.open('rb') as source:
        return hashlib.file_digest(source,'sha256').hexdigest()


def doc(path):
    return json.loads(path.read_text())


def dump(path,data):
    path.write_text(json.dumps(data,indent=2)+'\n')


def pin(paths):
    return {p.relative_to(ROOT).as_posix():sha(p) for p in sorted(set(paths))}


def seal(path,scope,paths):
    payload=dict(locked_utc=datetime.now(timezone.utc).isoformat(),scope=scope,python=platform.python_version(),
                 numpy=np.__version__,sha256=pin(paths))
    with path.open('x') as f:f.write(json.dumps(payload,indent=2)+'\n')
    print(path.name,sha(path),len(payload['sha256']),flush=True)


def check(lock):
    for name,want in doc(lock)['sha256'].items():
        assert sha(ROOT/name)==want,name


def historical():
    a=['results/controlled.json','results/seed_resources.csv','results/seed_scores.csv']
    b=['study.py','transform.py','freeze.json','model_lock.json','results/issuance.json','results/controlled.json',
       'results/issue_runtime.json','results/seed_scores.csv.gz','results/resource_costs.csv.gz']
    for stem in STEMS:
        a.append('results/'+stem+'.npz')
        b.append('results/'+stem+'_issues.npz')
    paths=[]
    for base,digest,names in ((R25,R25_DELIVERY,a),(R26,R26_DELIVERY,b)):
        prev=base/'delivery.json'
        assert sha(prev)==digest
        stamps=doc(prev)['sha256']
        for n in names:
            f=base/n;assert sha(f)==stamps[f.relative_to(ROOT).as_posix()],n
            paths.append(f)
        paths.append(prev)
    return paths


def model():
    inputs=[HERE/n for n in CORE]+[HERE.parent/'BRIEF.md',R26/'transform.py']
    lock=HERE/'model_lock.json'
    seal(lock,'R27 stateless allocator and menu, separate oracle entry, exact-budget and value certificates, stress inputs and independent numerical fixtures.',inputs)
    with ZipFile(HERE/'shared_model.zip','x') as z:
        for p in sorted(inputs+[lock]):
            info=ZipInfo(p.relative_to(ROOT).as_posix(),(2026,12,3,0,0,0));info.compress_type=ZIP_DEFLATED
            z.writestr(info,p.read_bytes())
    print('shared_model.zip',sha(HERE/'shared_model.zip'),flush=True)


def package():
    lock=HERE/'model_lock.json'
    refs=doc(lock)['sha256']
    with tempfile.TemporaryDirectory() as tmp:
        dest=Path(tmp).resolve();stage=dest/HERE.relative_to(ROOT)
        with ZipFile(HERE/'shared_model.zip') as z:
            assert set(z.namelist())==set(refs)|{lock.relative_to(ROOT).as_posix()}
            z.extractall(dest)
        assert sha(stage/'model_lock.json')==sha(lock)
        for name,h in refs.items():assert sha(dest/name)==h,name
        for test,receipt in [('test_allocator_native.py','native_verification.json'),('test_allocator.py','verification.json')]:
            subprocess.run([sys.executable,'-B',test],cwd=stage,check=True)
            assert sha(stage/receipt)==sha(HERE/receipt),receipt
    dump(HERE/'package_verification.json',dict(status='PASS',model_lock_sha256=sha(lock),package_sha256=sha(HERE/'shared_model.zip'),
                    extracted_files=len(refs)+1,regenerated_fixture_receipts_identical=True))


def freeze():
    lock=HERE/'model_lock.json';check(lock)
    names=('model_lock.json','shared_model.zip','package_verification.json','study.py','assess.py','STUDY_API.md','PROTOCOL.md','solver_cost.py','stress.json','stress.md')
    paths=[ROOT/n for n in doc(lock)['sha256']]+[HERE/n for n in names]+historical()
    seal(HERE/'freeze.json','Before issue of controlled cohorts. Fixed menu, self-valued allocator, assessor oracle, independent fixtures, four pinned input streams, evaluation and resource rules.',paths)


def deliverables():
    return sorted(p for p in HERE.rglob('*') if p.is_file() and p!=HERE/'delivery.json'
                  and '__pycache__' not in p.parts and not any(k.startswith('.') for k in p.relative_to(HERE).parts))


def validate():
    for n in ('model_lock.json','freeze.json'):check(HERE/n)
    for n in ('package_verification.json','native_verification.json','verification.json','ledger_verification.json','reproduction.json',
              'results/resource_verification.json','results/summary_verification.json','evaluator_handoff.json',
              'reports_verification.json','resource_export_verification.json','results/mechanism_verification.json',
              'results/paired_solver_cost.json','results/valuation.json','timing.json'):
        assert doc(HERE/n)['status']=='PASS',n
    r=doc(HERE/'reproduction.json')
    assert r['freeze_sha256']==sha(HERE/'freeze.json') and r['driver_sha256']==sha(HERE/'replay.py')
    for n,h in r['reproduced_files'].items():assert sha(HERE/'results'/n)==h,n
    out=HERE/'results';issue=doc(out/'issuance.json');assess=doc(out/'assessment.json');ctrl=doc(out/'controlled.json')
    assert issue['freeze_sha256']==sha(HERE/'freeze.json')
    assert assess['issuance_sha256']==sha(out/'issuance.json') and ctrl['assessment_sha256']==sha(out/'assessment.json')
    assert sha(out/'controlled.json')==r['controlled_sha256']
    for scope in (issue['stems'],assess['oracle']):
        assert set(scope)==set(STEMS)
        for v in scope.values():assert sha(out/v['file'])==v['sha256']
    summary=doc(out/'summary_verification.json')
    assert summary['code_sha256']==sha(HERE/'summary.py') and summary['source_sha256']==sha(out/'seed_scores.csv.gz')
    for n,h in summary['published'].items():assert sha(out/n)==h,n
    comparisons=doc(HERE/'reports_verification.json')
    assert comparisons['checker']==sha(HERE/'check_summary.py')
    for n,h in comparisons['inputs'].items():assert sha(out/n)==h,n
    costs=doc(out/'resource_verification.json')
    for n,h in costs['checked_files'].items():assert sha(HERE/n)==h,n
    forced=doc(out/'paired_solver_cost.json')
    assert forced['driver_sha256']==sha(HERE/'solver_cost.py')
    assert forced['csv_sha256']==sha(out/'paired_solver_cost.csv.gz') and forced['issue_seal']==sha(out/'issuance.json')
    valued=doc(out/'valuation.json')
    assert valued['sha256']==sha(out/'controlled.json') and valued['code']==sha(HERE/'objectives.py')
    public=doc(HERE/'evaluator_handoff.json')
    for n,h in public['shared'].items():assert sha(ROOT/n)==h,n
    assert public['field_lock']==sha(HERE.parent/'evaluation/implementation_lock.json')
    assert public['field_worker']==sha(HERE.parent/'evaluation/field_worker.py')
    assert public['model_lock']==sha(HERE/'model_lock.json')
    assert public['package']==sha(HERE/'shared_model.zip')



def delivery():
    validate()
    seal(HERE/'delivery.json','Round 27 controlled issue-only allocation, independent certificates and fixtures, scores, schedules, costs and clean replay.',deliverables())


def verify():
    validate();lock=HERE/'delivery.json'
    assert set(doc(lock)['sha256'])=={p.relative_to(ROOT).as_posix() for p in deliverables()}
    check(lock)
    print('Verified controlled release',sha(lock),flush=True)


if __name__=='__main__':
    funcs=dict(model=model,package=package,freeze=freeze,delivery=delivery,verify=verify)
    parser=argparse.ArgumentParser();parser.add_argument('operation',choices=funcs)
    funcs[parser.parse_args().operation]()
