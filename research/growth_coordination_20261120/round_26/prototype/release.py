"""Portable numerical handoff, immutable registration and verification of the R26 controlled release."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OLD = HERE.parents[1] / 'round_25/prototype'
MODEL = ('HANDOFF.md', 'API.md', 'transform.py', 'test_transform_native.py', 'native_verification.json',
         'transform_fixture.py', 'transform_fixture.json', 'test_transform.py', 'FIXTURE.md', 'verification.json')
STEMS = ('band_d2', 'band_d1', 'threshold_d2', 'stationary_d2')
OLD_DELIVERY = 'abac0303f3075d9d54547e81d3695a9c8f6c55ded40249c817ef4114c70437ed'
OLD_ISSUES = 'cce95995e84f09c1199dee1750e501b293ccd2f897e38659948ba2ae9b625f75'


def sha(path):
    with path.open('rb') as source:
        return hashlib.file_digest(source,'sha256').hexdigest()


def doc(path):
    return json.loads(path.read_text())


def dump(path, data):
    path.write_text(json.dumps(data, indent=2)+'\n')


def pins(paths):
    return {p.relative_to(ROOT).as_posix(): sha(p) for p in sorted(set(paths))}


def seal(path, scope, paths):
    data = dict(locked_utc=datetime.now(timezone.utc).isoformat(), scope=scope,
                python=platform.python_version(), numpy=np.__version__, sha256=pins(paths))
    with path.open('x') as target:
        target.write(json.dumps(data, indent=2)+'\n')
    print(path.name,sha(path),len(data['sha256']),flush=True)


def check(path):
    for name, expected in doc(path)['sha256'].items():
        assert sha(ROOT/name)==expected, name


def model():
    paths=[HERE/n for n in MODEL]+[HERE.parent/'BRIEF.md']
    lock=HERE/'model_lock.json'
    seal(lock,'Portable outcome-blind numerical head, deterministic fixtures and numerical contract.',paths)
    with ZipFile(HERE/'shared_model.zip','x') as z:
        for p in sorted(paths+[lock]):
            info=ZipInfo(p.relative_to(ROOT).as_posix(), (2026,12,3,0,0,0))
            info.compress_type=ZIP_DEFLATED
            z.writestr(info,p.read_bytes())
    print('shared_model.zip',sha(HERE/'shared_model.zip'),flush=True)


def package():
    lock=HERE/'model_lock.json'
    records=doc(lock)['sha256']
    with tempfile.TemporaryDirectory() as tmp:
        base=Path(tmp).resolve()
        with ZipFile(HERE/'shared_model.zip') as z:
            assert set(z.namelist())==set(records)|{lock.relative_to(ROOT).as_posix()}
            z.extractall(base)
        for name,h in records.items():
            assert sha(base/name)==h,name
        stage=base/HERE.relative_to(ROOT)
        for test, receipt in [('test_transform_native.py','native_verification.json'),('test_transform.py','verification.json')]:
            subprocess.run([sys.executable,'-B',test],cwd=stage,check=True)
            assert sha(stage/receipt)==sha(HERE/receipt),receipt
    dump(HERE/'package_verification.json',dict(status='PASS', model_lock_sha256=sha(lock), package_sha256=sha(HERE/'shared_model.zip'),
                                              extracted_and_checked_files=len(records)+1,byte_identical_fixture_receipts=True))


def old_pins():
    assert sha(OLD/'delivery.json')==OLD_DELIVERY and sha(OLD/'results/controlled.json')==OLD_ISSUES
    release=doc(OLD/'delivery.json')['sha256']
    original=doc(OLD/'results/controlled.json')
    files=['results/controlled.json','results/seed_scores.csv','results/seed_resources.csv','results/phase_costs.csv.gz','results/runtime.json','results/storage.json','costs.md']
    for stem in STEMS:
        for suffix,key in [('.npz','ledgers'),('.jsonl.gz','event_ledgers')]:
            name=stem+suffix
            assert release[(OLD/'results'/name).relative_to(ROOT).as_posix()]==original[key][name]
            files.append('results/'+name)
    out=[OLD/n for n in files]
    for p in out:
        assert sha(p)==release[p.relative_to(ROOT).as_posix()],p
    return [OLD/'delivery.json',*out]


def freeze():
    lock=HERE/'model_lock.json'
    check(lock)
    inputs=[HERE/n for n in ('model_lock.json','shared_model.zip','package_verification.json','study.py','assess.py','STUDY_API.md','PROTOCOL.md')]
    seal(HERE/'freeze.json','Before first pricing of controlled cohorts. Outcome-blind issue engine, four fixed policies, four reused law/clock panels and prospective score registration.',
         [ROOT/n for n in doc(lock)['sha256']]+inputs+old_pins())


def files():
    return sorted(p for p in HERE.rglob('*') if p.is_file() and p.name!='delivery.json'
                  and '__pycache__' not in p.parts and not any(n.startswith('.') for n in p.relative_to(HERE).parts))


def verify_inputs():
    for n in ['model_lock.json','freeze.json']:
        check(HERE/n)
    old_pins()
    required=['native_verification.json','verification.json','package_verification.json','ledger_verification.json',
              'reproduction.json','results/summary_verification.json','results/resource_verification.json','timing.json','evaluator_handoff.json','results/risk_summary.json',
              'emitted_limits_verification.json','resource_export_verification.json','reports_verification.json',
              'results/gain_dispersion.json','results/exposure_verification.json']
    for n in required:
        assert doc(HERE/n)['status']=='PASS',n
    reproduction=doc(HERE/'reproduction.json')
    assert reproduction['freeze_sha256']==sha(HERE/'freeze.json')
    for n,h in reproduction['reproduced_files'].items():
        assert sha(HERE/'results'/n)==h,n
    assert reproduction['driver_sha256']==sha(HERE/'replay.py')
    summary=doc(HERE/'results/summary_verification.json')
    assert summary['controlled_sha256']==sha(HERE/'results/controlled.json')
    for n,h in summary['files'].items():
        assert sha(HERE/'results'/n)==h,n
    assert sha(HERE/'summary.py')==summary['code_sha256']
    costs=doc(HERE/'results/resource_verification.json')
    for n,h in costs['checked_files'].items():
        assert sha(HERE/n)==h,n
    handoff=doc(HERE/'evaluator_handoff.json')
    field=HERE.parent/'evaluation'
    assert sha(field/'transform_lock.json')==handoff['field_lock_sha256']
    assert sha(field/'field_transform.py')==handoff['field_adapter_sha256']
    assert sha(HERE/'transform.py')==handoff['shared_source_sha256']
    out=HERE/'results'
    issue_hash=sha(out/'issuance.json')
    assert issue_hash==doc(out/'controlled.json')['issuance_sha256']
    audit=doc(HERE/'ledger_verification.json')
    assert audit['issuance_sha256']==issue_hash and audit['assessment_sha256']==sha(out/'assessment.json')
    assert audit['freeze_sha256']==sha(HERE/'freeze.json') and audit['source_sha256']==sha(HERE/'check_ledgers.py')
    assert audit['oracle_sha256']==sha(HERE/'transform_fixture.py')
    limits=doc(HERE/'emitted_limits_verification.json')
    assert limits['issuance_sha256']==issue_hash and limits['verifier_sha256']==sha(HERE/'check_actual_limits.py')
    assert limits['exact_emitted_limit_violations']==0
    for name,code,field_name in [('gain_dispersion.json','dispersion.py','code_sha256'),('risk_summary.json','risk_report.py','source_sha256')]:
        r=doc(out/name)
        assert r['issuance_sha256']==issue_hash and r[field_name]==sha(HERE/code)
    exposure=doc(out/'exposure_verification.json')
    assert exposure['source']==sha(HERE/'exposure.py')
    for n,h in exposure['results'].items():
        assert sha((out if n.endswith('.json') else HERE)/n)==h
    check_cost=doc(HERE/'resource_export_verification.json')
    assert check_cost['auditor']==sha(HERE/'check_resource_exports.py')
    for n,h in check_cost['sha256'].items():
        assert sha((OLD/'results' if n=='seed_resources.csv' else out)/n)==h,n
    displayed=doc(HERE/'reports_verification.json')
    assert displayed['audit_code_sha256']==sha(HERE/'check_reports.py')
    assert displayed['controlled_sha256']==sha(out/'controlled.json')
    for n,h in displayed['inputs'].items():
        assert sha(HERE.parents[1]/n)==h,n


def delivery():
    verify_inputs()
    seal(HERE/'delivery.json','Controlled-only R26 portfolio of issue transforms, scores, resource accounts, verification and original archive references.',files())


def verify():
    verify_inputs()
    path=HERE/'delivery.json'
    assert set(doc(path)['sha256'])=={p.relative_to(ROOT).as_posix() for p in files()}
    check(path)
    print('Verified full controlled delivery',sha(path),flush=True)


if __name__=='__main__':
    entries={'model':model,'package':package,'freeze':freeze,'delivery':delivery,'verify':verify}
    parser=argparse.ArgumentParser()
    parser.add_argument('operation',choices=entries)
    entries[parser.parse_args().operation]()
