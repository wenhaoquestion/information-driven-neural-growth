"""Freeze and verify the certified-domain head, portable fixture, original issues and reproductions."""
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
MODEL=('HANDOFF.md','API.md','domain_head.py','test_domain_native.py','native_verification.json','domain_fixture.py','domain_fixture.json','test_domain.py','FIXTURE.md','verification.json')
PREREQ=('round_24/prototype/API.md','round_24/prototype/residual_head.py','round_24/prototype/residual_fixture.py')
PREVIOUS=('round_19/prototype/tree_head.py','round_21/prototype/a_head.py','round_22/prototype/gate_head.py','round_24/prototype/delivery.json')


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
    paths=[*(HERE/n for n in MODEL),*(COORD/n for n in PREREQ),HERE.parent/'BRIEF.md']
    publish('model_lock.json','Frozen certified-domain model and shared numerical interface, literal fixture, full-domain equivalence with Round 24, and original numerical prerequisites.',paths)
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
        base=Path(temp).resolve();rel=HERE.relative_to(ROOT)
        with ZipFile(archive) as z:
            assert set(z.namelist())==set(records)|{(rel/'model_lock.json').as_posix()}
            z.extractall(base)
        for n,h in records.items():assert sha(base/n)==h
        stage=base/rel;assert sha(stage/'model_lock.json')==sha(lock)
        for test,receipt in [('test_domain_native.py','native_verification.json'),('test_domain.py','verification.json')]:
            subprocess.run([sys.executable,'-B',str(stage/test)],check=True,cwd=stage)
            assert sha(stage/receipt)==sha(HERE/receipt),receipt
    out=dict(status='PASS',model_lock_sha256=sha(lock),shared_model_sha256=sha(archive),independently_staged_files=len(records),
             regenerated_native_and_literal_receipts_both_byte_identical=True)
    (HERE/'package_verification.json').write_text(json.dumps(out,indent=2)+'\n')


def freeze():
    lock=HERE/'model_lock.json';check(lock)
    names=('shared_model.zip','package_verification.json','model_lock.json','study.py','STUDY_API.md','PROTOCOL.md','scores.py')
    paths=[ROOT/n for n in doc(lock)['sha256']]+[HERE/n for n in names]+[COORD/n for n in PREVIOUS]
    publish('freeze.json','Pre-outcome domain declaration and original comparison models, masked generator and fresh seeds 92500–92523, four registered strata and complete paired score protocol.',paths)


def files():
    return [p for p in HERE.rglob('*') if p.is_file() and '__pycache__' not in p.parts
            and not any(q.startswith('.') for q in p.relative_to(HERE).parts) and p!=HERE/'delivery.json']


def delivery():
    check(HERE/'freeze.json')
    publish('delivery.json','Original controlled bank and arm marginals, domain and shape receipts, nested reviews and first service, baselines, independent verification and clean replay.',files())


def verify():
    assert set(doc(HERE/'delivery.json')['sha256'])=={p.relative_to(ROOT).as_posix() for p in files()}
    for name in ('model_lock.json','freeze.json','delivery.json'):check(HERE/name)
    check(COORD/'round_24/prototype/delivery.json')
    results=HERE/'results'
    controlled=results/'controlled.json'
    manifest=doc(controlled)
    for kind in ('ledgers','event_ledgers'):
        for name,h in manifest[kind].items():assert sha(results/name)==h,name
    rerun=doc(HERE/'reproduction.json');frozen=sha(HERE/'freeze.json')
    assert manifest['freeze_sha256']==rerun['freeze_sha256']==frozen
    assert rerun['driver_sha256']==sha(HERE/'replay.py') and rerun['controlled_sha256']==sha(controlled)
    assert set(rerun['conditions'])==set(manifest['conditions'])
    for condition in rerun['conditions'].values():
        for name,h in condition['files'].items():assert sha(results/name)==h
    for name in ('ledger_verification.json','reproduction.json','timing.json','evaluator_handoff.json','package_verification.json','resource_export_verification.json','display_verification.json',
                 'results/structure_verification.json','results/resource_verification.json','summary_verification.json'):
        assert doc(HERE/name)['status']=='PASS',name
    handoff=doc(HERE/'evaluator_handoff.json');field=HERE.parent/'evaluation'
    for name,h in handoff['shared_source_sha256'].items():assert sha(ROOT/name)==h,name
    assert sha(field/'implementation_lock.json')==handoff['public_implementation_lock_sha256']
    assert sha(field/'execution_files.zip')==handoff['public_package_sha256']
    assert sha(HERE/'model_lock.json')==handoff['prototype_model_lock_sha256']
    assert sha(HERE/'shared_model.zip')==handoff['prototype_package_sha256']
    summary=doc(HERE/'summary_verification.json');audit=doc(HERE/'ledger_verification.json')
    assert audit['manifest_sha256']==sha(controlled) and audit['freeze_sha256']==frozen
    assert audit['verifier_sha256']==sha(HERE/'check_ledgers.py')
    assert summary['checker_sha256']==sha(HERE/'check_summary.py')
    def linked(directory,items):
        for name,h in items.items():assert sha(directory/name)==h,name
    linked(results,summary['source_sha256'])
    display=doc(HERE/'display_verification.json')
    linked(HERE,display['sha256'])
    cost=doc(HERE/'resource_export_verification.json')
    linked(results,cost['sha256'])
    assert cost['verifier_sha256']==sha(HERE/'check_resource_exports.py')
    for name,h in doc(results/'resource_verification.json')['checked_sha256'].items():
        assert sha((HERE if name=='costs.md' else results)/name)==h,name
    structure=doc(results/'structure_verification.json')
    assert structure['controlled_sha256']==sha(controlled)
    linked(HERE,structure['source_sha256'])
    linked(results,structure['exports_sha256'])
    correction=doc(results/'structure_rebuild_verification.json')
    assert correction['status']=='PASS' and correction['structure_sha256']==sha(HERE/'structure.py')
    assert doc(HERE/'timing.json')['hashes']['timing.py']==sha(HERE/'timing.py')
    print('Delivery verified',sha(HERE/'delivery.json'),flush=True)


if __name__=='__main__':
    modes=dict(model=model,package=package,freeze=freeze,delivery=delivery,verify=verify)
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=list(modes))
    modes[parser.parse_args().mode]()
