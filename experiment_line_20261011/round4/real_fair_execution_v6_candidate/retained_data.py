"""Retain actual allowed input arrays; audit reloads bytes, never raw dataset/RNG."""
from pathlib import Path
import hashlib
import json
import os

NAMES = ('fit_x','fit_y','gate_x','gate_y','dev_x','dev_y','fit_indices','gate_indices','dev_indices')

def save(data, root, budget):
    from resource_limits import RETAINED_INPUT_BYTES
    from io_bounds import durable_makedirs
    root = Path(root)
    if root.exists():
        raise RuntimeError('retained input root already exists')
    durable_makedirs(root)
    values = (*data.arrays(), *data.indices)
    records = []
    total = 0
    for name, array in zip(NAMES, values):
        raw = array.tobytes(order='C')
        total += len(raw)
        if total > RETAINED_INPUT_BYTES:
            raise RuntimeError('retained input byte quota')
        path = root / (name + '.bin')
        budget.write_bytes(path, raw)
        records.append(dict(name=name, file=path.name, dtype=array.dtype.str, shape=list(array.shape),
                            bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()))
    manifest = dict(schema='E15-retained-real-input-v1', specification=data.specification(), arrays=records,
                    actual_raw_entry_once=True, generated=False, source_admission_sha256=data.admission_sha256)
    budget.write_json(root / 'MANIFEST.json', manifest)
    return root / 'MANIFEST.json'

def load(manifest_path, expected_sha256, *, approved_entry_sha256):
    # Caller is the separately admitted audit process after numeric child exit.
    # The manifest and every array have exact external seal pins; literal known
    # historical hashes are independently rechecked by RealDevelopmentData.
    from bounded_io import read_file, census
    from real_data import RealDevelopmentData, _TOKEN, digest
    from resource_limits import RETAINED_INPUT_BYTES
    import numpy as np
    manifest_path = Path(manifest_path)
    raw = read_file(manifest_path, 65536)
    if hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise RuntimeError('retained input manifest binding')
    m = json.loads(raw)
    if (set(m) != {'schema','specification','arrays','actual_raw_entry_once','generated','source_admission_sha256'}
            or m['schema'] != 'E15-retained-real-input-v1' or m['actual_raw_entry_once'] is not True
            or m['generated'] is not False or m['source_admission_sha256'] != approved_entry_sha256
            or len(m['arrays']) != 9 or [r['name'] for r in m['arrays']] != list(NAMES)):
        raise RuntimeError('retained input manifest identity')
    inventory = census(manifest_path.parent, max_files=10, max_dirs=0)
    if {r['path'] for r in inventory['files']} != {'MANIFEST.json', *(n + '.bin' for n in NAMES)}:
        raise RuntimeError('retained input exact census')
    arrays = []
    total = 0
    shapes = ((3102,36),(3102,),(662,36),(662,),(671,36),(671,),(3102,),(662,),(671,))
    for position, (expected_name, r) in enumerate(zip(NAMES, m['arrays'])):
        if set(r) != {'name','file','dtype','shape','bytes','sha256'} or r['file'] != expected_name + '.bin':
            raise RuntimeError('retained input member identity')
        if tuple(r['shape']) != shapes[position] or r['dtype'] != ('<f8' if position in (0,2,4) else '<i8'):
            raise RuntimeError('retained real geometry/dtype differs')
        payload = read_file(manifest_path.parent / r['file'], 1048576)
        total += len(payload)
        if total > RETAINED_INPUT_BYTES or len(payload) != r['bytes'] or hashlib.sha256(payload).hexdigest() != r['sha256']:
            raise RuntimeError('retained input byte/hash quota')
        a = np.frombuffer(payload, dtype=np.dtype(r['dtype'])).reshape(r['shape'])
        a.flags.writeable = False
        arrays.append(a)
    data = RealDevelopmentData(*arrays[:6], tuple(arrays[6:]), digest(arrays[:6]), approved_entry_sha256, _TOKEN).validate()
    if data.specification() != m['specification']:
        raise RuntimeError('retained input specification differs')
    return data
