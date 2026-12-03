"""Seal or verify the portable model, source-based study and compact deliverables."""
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

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
COORD=HERE.parents[1]
ORIG=COORD/'round_22/prototype'
MODEL_FILES=('API.md','FIXTURE.md','switch_head.py','test_switch_native.py','native_verification.json',
             'test_switch.py','literal_replay.py','switch_fixture.json','verification.json')
DEPS=('round_19/prototype/tree_head.py','round_19/prototype/tree_fixture.py',
      'round_21/prototype/a_head.py','round_21/prototype/a_fixture.py',
      'round_22/prototype/gate_head.py','round_22/prototype/gate_fixture.py')
LAWS=('common_subgroup','stationary','persistent')


def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def load(path):
    return json.loads(path.read_text())


def inventory(files):
    return {x.relative_to(ROOT).as_posix():sha(x) for x in sorted(set(files))}


def seal(path,scope,pins):
    with path.open('x') as f:
        json.dump(dict(locked_utc=datetime.now(timezone.utc).isoformat(),python=platform.python_version(),
                       numpy=np.__version__,scope=scope,sha256=pins),f,indent=2)
        f.write('\n')
    print(path.name,sha(path),len(pins),'files',flush=True)


def check(path):
    for name,want in load(path)['sha256'].items():
        assert sha(ROOT/name)==want,name


def model():
    files=[HERE/n for n in MODEL_FILES]+[COORD/n for n in DEPS]+[HERE.parent/'BRIEF.md']
    lock=HERE/'model_lock.json';seal(lock,'Shared switch intervention, compact replay, native and literal fixtures.',inventory(files))
    package=HERE/'shared_model.zip'
    with ZipFile(package,'x',compression=ZIP_DEFLATED) as out:
        for src in sorted(files+[lock]):
            item=ZipInfo(src.relative_to(ROOT).as_posix(),(2026,12,2,0,0,0))
            item.compress_type=ZIP_DEFLATED
            out.writestr(item,src.read_bytes())
    print(package.name,sha(package),flush=True)


def package_check():
    package=HERE/'shared_model.zip';lock=HERE/'model_lock.json'
    pins=load(lock)['sha256']
    with tempfile.TemporaryDirectory() as tmp:
        base=Path(tmp)
        with ZipFile(package) as z:
            assert set(z.namelist())==set(pins)|{lock.relative_to(ROOT).as_posix()}
            z.extractall(base)
        for name,want in pins.items():assert sha(base/name)==sha(ROOT/name)==want,name
        staged=base/HERE.relative_to(ROOT)
        assert sha(staged/'model_lock.json')==sha(lock)
        for f,r in [('test_switch_native.py','native_verification.json'),('test_switch.py','verification.json')]:
            subprocess.run([sys.executable,'-B',str(staged/f)],cwd=staged,check=True)
            assert sha(staged/r)==sha(HERE/r),r
    record=dict(status='PASS',package_sha256=sha(package),lock_sha256=sha(lock),pinned_files=len(pins),
                both_fixture_receipts_reproduced_byte_identically=True)
    (HERE/'package_verification.json').write_text(json.dumps(record,indent=2)+'\n')


def freeze():
    lock=HERE/'model_lock.json';check(lock)
    originals=load(ORIG/'results/controlled.json');files=[ROOT/p for p in load(lock)['sha256']]
    files.extend([HERE/n for n in ('model_lock.json','shared_model.zip','package_verification.json','study.py',
                                  'STUDY_API.md','PROTOCOL.md','analysis_common.py','summarize.py')])
    files.extend([ORIG/'results/controlled.json',ORIG/'delivery.json',ORIG/'model_lock.json',ORIG/'freeze.json'])
    for law in LAWS:
        stem=originals['conditions'][law+'_permanent']
        for kind,field in [('ledgers','archive'),('event_ledgers','events')]:
            name=stem[field];src=ORIG/'results'/name
            assert sha(src)==originals[kind][name]
            files.append(src)
    seal(HERE/'freeze.json','Existing controlled streams only. All 96 fixed law/clock/seed cases, both prefix orders, forward time interventions and first-three versus later paired estimands.',inventory(files))


def delivered():
    return [x for x in HERE.rglob('*') if x.is_file() and '__pycache__' not in x.parts
            and not any(p.startswith('.') for p in x.relative_to(HERE).parts) and x!=HERE/'delivery.json']


def delivery():
    check(HERE/'freeze.json')
    seal(HERE/'delivery.json','Complete Round 23 controlled attribution deliverables and verification receipts.',
         inventory(delivered()))


def verify():
    assert set(load(HERE/'delivery.json')['sha256'])=={p.relative_to(ROOT).as_posix() for p in delivered()}
    for f in ('delivery.json','freeze.json','model_lock.json'):check(HERE/f)
    check(ORIG/'delivery.json')
    for f in ('results/endpoint_verification.json','ledger_verification.json','native_verification.json',
              'verification.json','package_verification.json','reproduction.json','literal_representative.json',
              'summary_verification.json','results/resource_verification.json','evaluator_handoff.json'):
        assert load(HERE/f)['status']=='PASS',f
    controlled=HERE/'results/controlled.json'
    manifest=load(controlled)
    for name,want in manifest['source_sha256'].items():
        assert sha(ROOT/manifest['source_folder']/name)==want,name
    for name,info in manifest['files'].items():
        assert sha(HERE/'results'/name)==info['sha256'],name
    for name in ('ledger_verification.json','reproduction.json','results/runtime.json'):
        r=load(HERE/name)
        assert r['controlled_sha256']==sha(controlled) and r['freeze_sha256']==sha(HERE/'freeze.json'),name
    ledger=load(HERE/'ledger_verification.json')
    assert ledger['literal_receipt_sha256']==sha(HERE/'literal_representative.json')
    for name,want in ledger['source_sha256'].items():assert sha(ROOT/name)==want,name
    summary=load(HERE/'summary_verification.json')
    assert summary['checker_sha256']==sha(HERE/'check_summary.py')
    for name,want in summary['file_sha256'].items():assert sha(HERE/'results'/name)==want,name
    for name,want in summary['source_R22'].items():assert sha(ORIG/'results'/name)==want,name
    handoff=load(HERE/'evaluator_handoff.json')
    public=HERE.parent/'evaluation/switch_lock.json'
    assert sha(public)==handoff['public_switch_lock_sha256']
    for name,want in handoff['source_sha256'].items():assert load(public)['sha256'][name]==sha(ROOT/name)==want,name
    print('Delivery verified',sha(HERE/'delivery.json'),flush=True)


if __name__=='__main__':
    modes={'model':model,'package':package_check,'freeze':freeze,'delivery':delivery,'verify':verify}
    parser=argparse.ArgumentParser();parser.add_argument('mode', choices=list(modes))
    modes[parser.parse_args().mode]()
