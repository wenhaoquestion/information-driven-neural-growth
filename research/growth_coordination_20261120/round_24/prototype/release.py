"""Freeze, portably exercise and verify the controlled residual model releases."""
from datetime import datetime, timezone
import argparse
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
COORD=HERE.parents[1]
MODEL=('API.md','residual_head.py','test_residual_native.py','native_verification.json','residual_fixture.py','residual_fixture.json',
       'test_residual.py','FIXTURE.md','verification.json')
PREVIOUS=('round_19/prototype/tree_head.py','round_21/prototype/a_head.py','round_22/prototype/gate_head.py','round_23/prototype/delivery.json')


def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def doc(path):
    return json.loads(path.read_text())


def pins(paths):
    return {p.relative_to(ROOT).as_posix():sha(p) for p in sorted(set(paths))}


def publish(name,scope,paths):
    target=HERE/name
    with target.open('x') as f:
        json.dump(dict(locked_utc=datetime.now(timezone.utc).isoformat(),scope=scope,python=platform.python_version(),
                       numpy=np.__version__,sha256=pins(paths)),f,indent=2)
        f.write('\n')
    print(name,sha(target),len(set(paths)),'files',flush=True)


def check(path):
    for name,h in doc(path)['sha256'].items():assert sha(ROOT/name)==h,name


def model():
    paths=[*(HERE/n for n in MODEL),HERE.parent/'BRIEF.md']
    publish('model_lock.json','Frozen common residual head including outcome-blind interface and independent deterministic boundary fixtures.',paths)
    paths.append(HERE/'model_lock.json');dest=HERE/'shared_model.zip'
    with ZipFile(dest,'x',compression=ZIP_DEFLATED) as z:
        for p in sorted(paths):
            info=ZipInfo(p.relative_to(ROOT).as_posix(),(2026,12,3,0,0,0));info.compress_type=ZIP_DEFLATED
            z.writestr(info,p.read_bytes())
    print(dest.name,sha(dest),flush=True)


def package():
    lock=HERE/'model_lock.json';archive=HERE/'shared_model.zip'
    records=doc(lock)['sha256']
    with tempfile.TemporaryDirectory() as temp:
        base=Path(temp);rel=HERE.relative_to(ROOT)
        with ZipFile(archive) as z:
            assert set(z.namelist())==set(records)|{(rel/'model_lock.json').as_posix()}
            z.extractall(base)
        for n,h in records.items():assert sha(base/n)==h
        stage=base/rel;assert sha(stage/'model_lock.json')==sha(lock)
        for test,receipt in [('test_residual_native.py','native_verification.json'),('test_residual.py','verification.json')]:
            subprocess.run([sys.executable,'-B',str(stage/test)],check=True,cwd=stage)
            assert sha(stage/receipt)==sha(HERE/receipt),receipt
    out=dict(status='PASS',model_lock_sha256=sha(lock),shared_model_sha256=sha(archive),independently_staged_files=len(records),
             regenerated_native_and_literal_receipts_both_byte_identical=True)
    (HERE/'package_verification.json').write_text(json.dumps(out,indent=2)+'\n')


def freeze():
    lock=HERE/'model_lock.json';check(lock)
    names=('shared_model.zip','package_verification.json','model_lock.json','study.py','STUDY_API.md','PROTOCOL.md','scores.py','timing.py')
    paths=[ROOT/n for n in doc(lock)['sha256']]+[HERE/n for n in names]+[COORD/n for n in PREVIOUS]
    publish('freeze.json','Pre-outcome bank and residual policies, five residual heads and causal controls, four synthetic strata, fresh seeds 92400–92423, masked release clock, assessment and cost protocol.',paths)


def files():
    return [p for p in HERE.rglob('*') if p.is_file() and '__pycache__' not in p.parts
            and not any(q.startswith('.') for q in p.relative_to(HERE).parts) and p!=HERE/'delivery.json']


def delivery():
    check(HERE/'freeze.json')
    publish('delivery.json','Original controlled forecasts, causal tapes, bank and exhaustive residual search, all comparison and verification receipts.',files())


def verify():
    assert set(doc(HERE/'delivery.json')['sha256'])=={p.relative_to(ROOT).as_posix() for p in files()}
    for name in ('model_lock.json','freeze.json','delivery.json'):check(HERE/name)
    check(COORD/'round_23/prototype/delivery.json')
    controlled=HERE/'results/controlled.json';manifest=doc(controlled)
    for kind in ('ledgers','event_ledgers'):
        for name,h in manifest[kind].items():assert sha(controlled.parent/name)==h,name
    assert manifest['freeze_sha256']==sha(HERE/'freeze.json')
    for name in ('ledger_verification.json','summary_verification.json','resource_export_verification.json','reproduction.json','evaluator_handoff.json','timing.json','package_verification.json',
                 'results/structure_verification.json','results/resource_verification.json'):
        assert doc(HERE/name)['status']=='PASS',name
    results=controlled.parent
    def verify_group(directory,fields):
        for name,value in fields.items():assert sha(directory/name)==value,name
    summary=doc(HERE/'summary_verification.json')
    verify_group(results,summary['source_sha256'])
    assert summary['checker_sha256']==sha(HERE/'check_summary.py')
    cost=doc(HERE/'resource_export_verification.json')
    verify_group(results,cost['sha256'])
    assert cost['verifier_sha256']==sha(HERE/'check_resource_exports.py')
    structure=doc(results/'structure_verification.json')
    verify_group(results,structure['exports'])
    for name,value in structure['sources'].items():assert sha((results if name=='controlled.json' else HERE)/name)==value
    audit=doc(HERE/'ledger_verification.json');rerun=doc(HERE/'reproduction.json')
    assert audit['verifier_sha256']==sha(HERE/'check_ledgers.py') and rerun['driver_sha256']==sha(HERE/'replay.py')
    assert audit['manifest_sha256']==rerun['controlled_sha256']==sha(controlled)
    assert audit['tables']['seed_file_sha256']==sha(results/'seed_scores.csv') and audit['tables']['paired_file_sha256']==sha(results/'paired_intervals.csv')
    assert audit['freeze_sha256']==rerun['freeze_sha256']==manifest['freeze_sha256']
    assert set(rerun['conditions'])==set(manifest['conditions'])
    for condition in rerun['conditions'].values():verify_group(results,condition['files'])
    handoff=doc(HERE/'evaluator_handoff.json');field=HERE.parent/'evaluation'
    verify_group(ROOT,handoff['shared_source_sha256'])
    assert handoff['public_implementation_lock_sha256']==sha(field/'implementation_lock.json')
    assert handoff['public_package_sha256']==sha(field/'execution_files.zip')
    assert handoff['prototype_model_lock_sha256']==sha(HERE/'model_lock.json')
    assert handoff['prototype_package_sha256']==sha(HERE/'shared_model.zip')
    assert doc(HERE/'timing.json')['sha256']==sha(HERE/'timing.py')
    print('Delivery verified',sha(HERE/'delivery.json'),flush=True)


if __name__=='__main__':
    modes=dict(model=model,package=package,freeze=freeze,delivery=delivery,verify=verify)
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=list(modes))
    modes[parser.parse_args().mode]()
