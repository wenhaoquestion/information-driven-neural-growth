"""Provenance and training-only format audit for preselected Landsat Satellite.

The test payload is hashed as uninterpreted bytes. It is never decoded or loaded.
Outputs are immutable by default; pass --output-dir for an independent rerun.
No model import, prediction, training, new dependency, or network call occurs.
"""
from pathlib import Path
from zipfile import ZipFile
from datetime import datetime, timezone
import argparse
import hashlib
import json
import re
import subprocess
import time
import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
CONTROL=ROOT/'research/continuous_20261012'


def sha(path):
    h=hashlib.sha256()
    with path.open('rb')as f:
        for block in iter(lambda:f.read(1024*1024),b''):
            h.update(block)
    return h.hexdigest()


def check_active():
    control=json.loads((CONTROL/'CONTROL.json').read_text())
    if control['mode']!='active' or (CONTROL/'STOP.json').exists():
        raise RuntimeError('Research is stopped or inactive; refusing new audit work.')
    return {'mode':control['mode'],'stop_exists':False,
            'control_sha256':sha(CONTROL/'CONTROL.json'),
            'checked_at_utc':datetime.now(timezone.utc).isoformat()}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output-dir',type=Path,default=HERE)
    args=parser.parse_args();out=args.output_dir
    start=time.perf_counter();control=check_active()
    out.mkdir(parents=True,exist_ok=True)
    for name in ['PRIOR_USE_SEARCH.json','TRAINING_FORMAT_AUDIT.json','INVENTORY.json']:
        if(out/name).exists():raise FileExistsError(out/name)
    excludes=['-g','!.venv/**','-g','!**/.git/**',
              '-g','!experiment_line_20261011/round4/**',
              '-g','!theory_line_20261011/round4/**']
    specific=r'statlog.*(landsat|satellite)|landsat.*satellite|satimage|satellite[.](trn|tst)|sat[.](trn|tst)|statlog\+landsat'
    broad=r'satellite|landsat|satimage|statlog'
    searches=[]
    for pattern in [specific,broad]:
        cmd=['rg','-n','-i','--hidden',*excludes,pattern,'.']
        result=subprocess.run(cmd,cwd=ROOT,text=True,capture_output=True)
        searches.append(dict(command_argv=cmd,exit_code=result.returncode,
                             stdout=result.stdout,stderr=result.stderr))
        assert result.returncode in [0,1]
    cmd=['rg','--files','--hidden',*excludes]
    files=subprocess.run(cmd,cwd=ROOT,text=True,capture_output=True)
    assert files.returncode==0
    paths=files.stdout.splitlines()
    pattern=re.compile(r'satimage|landsat|satellite|(^|/)sat[.](trn|tst|doc)$',re.I)
    archive_rows=[]
    for rel in paths:
        path=ROOT/rel
        if path.suffix.lower()=='.zip':
            try:
                with ZipFile(path)as z:
                    members=z.namelist()
                    archive_rows.append(dict(path=rel,members=len(members),
                        matching_names=[x for x in members if pattern.search(x)]))
            except Exception as exc:
                archive_rows.append(dict(path=rel,error=repr(exc)))
    search_record=dict(created_at_utc=datetime.now(timezone.utc).isoformat(),
        searches=searches,path_inventory_command=cmd,files_scanned=len(paths),
        matching_paths=[x for x in paths if pattern.search(x)],archives=archive_rows,
        interpretation='Dataset-specific search is assessed separately from generic satellite terms in Lean/mathlib. Excluded current round4 mentions are not prior use.',
        limitations='Ordinary text and archive member names, not anonymous arrays or recursively decoded embedded archives; absence of recorded prior use cannot establish absence of external unrecorded use.')
    (out/'PRIOR_USE_SEARCH.json').write_text(json.dumps(search_record,indent=2)+'\n')
    check_active()
    train=np.loadtxt(HERE/'sat.trn',dtype=np.float64)
    assert train.shape==(4435,37)
    x=train[:,:36];labels=train[:,36]
    assert np.isfinite(train).all() and np.array_equal(train,np.floor(train))
    assert x.min()>=0 and x.max()<=255
    values,counts=np.unique(labels.astype(np.int64),return_counts=True)
    assert np.array_equal(values,np.array([1,2,3,4,5,7]))
    unique_features=len(set(map(tuple,x)))
    unique_full=len(set(map(tuple,train)))
    report=dict(local_date='2026-10-12',created_at_utc=datetime.now(timezone.utc).isoformat(),
        shape=list(train.shape),features=36,classes=6,class_labels=values.tolist(),
        class_counts=counts.tolist(),known_label_to_index={str(v):i for i,v in enumerate(values.tolist())},
        all_finite=True,all_integer=True,feature_min=float(x.min()),feature_max=float(x.max()),
        per_feature_min=x.min(0).tolist(),per_feature_max=x.max(0).tolist(),
        unique_feature_rows=unique_features,duplicate_feature_row_excess=len(train)-unique_features,
        unique_feature_plus_label_rows=unique_full,duplicate_full_row_excess=len(train)-unique_full,
        raw_training_float64_bytes=train.nbytes,
        test_payload_policy='No decoding, row counting, label parsing, sample display, duplicate comparison, prediction, or metric computation; only exact bytes extracted and SHA256 hashed.',
        test_rows='2000 according to official sat.doc metadata; payload count not checked here.',
        scientific_limit='Spatially neighboring rows from one scene may be correlated; no geography or independent-region split is established.',
        predictive_evaluation='None',control_check=control)
    (out/'TRAINING_FORMAT_AUDIT.json').write_text(json.dumps(report,indent=2)+'\n')
    with ZipFile(HERE/'landsat_satellite.zip')as z:
        members=[dict(name=i.filename,raw_bytes=i.file_size,compressed_bytes=i.compress_size)
                 for i in z.infolist()]
        for name in ['Index','sat.doc','sat.trn','sat.tst']:
            assert hashlib.sha256(z.read(name)).hexdigest()==sha(HERE/name)
    inventory=dict(task_id='R04-E01',archive_url='https://archive.ics.uci.edu/static/public/146/statlog%2Blandsat%2Bsatellite.zip',
        archive_members=members,files={name:dict(bytes=(HERE/name).stat().st_size,sha256=sha(HERE/name))
            for name in ['landsat_satellite.zip','Index','sat.doc','sat.trn','sat.tst','SELECTION.json','audit_training_data.py']},
        training_parse_permitted=True,test_parsed=False,models_evaluated=0,
        package_installations=0,archive_raw_bytes=sum(i['raw_bytes']for i in members),
        audit_wall_seconds=time.perf_counter()-start,
        resource_expectation='One existing NumPy CPU process; <20MB task arrays, under1MiB downloaded/extracted payloads; no model computation.',
        audit_output_hashes={name:sha(out/name)for name in ['PRIOR_USE_SEARCH.json','TRAINING_FORMAT_AUDIT.json']})
    (out/'INVENTORY.json').write_text(json.dumps(inventory,indent=2)+'\n')
    print(json.dumps({'train':report,'archive_files':inventory['files'],
        'files_scanned':len(paths),'archives_checked':len(archive_rows),
        'specific_search_matches':searches[0]['stdout'],
        'prior_matching_archive_names':[x for x in archive_rows if x.get('matching_names')or 'error'in x],
        'audit_wall_seconds':inventory['audit_wall_seconds']},indent=2))


if __name__=='__main__':
    main()
