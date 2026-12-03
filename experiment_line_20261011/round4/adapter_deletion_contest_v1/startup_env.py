"""Exact E10 startup contract; bounded diagnostics never dump inherited values."""
import json
import os
from pathlib import Path
import stat
import sys

_BASE = dict(OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1', OMP_NUM_THREADS='1',
             VECLIB_MAXIMUM_THREADS='1', NUMEXPR_NUM_THREADS='1',
             PYTHONDONTWRITEBYTECODE='1', LC_ALL='C',
             __CF_USER_TEXT_ENCODING='0x1F5:0x0:0x0')
_VALUES = frozenset(_BASE) | {'LC_CTYPE', 'E08_OWNED_PGID', 'ADAPTER_ATTEMPT_FD'}

def base_environment():
    return dict(_BASE)

def _keys(keys):
    return [str(k)[:96] for k in sorted(keys)[:32]]

def verify_environment(expected, label):
    actual = dict(os.environ)
    if actual != expected:
        changed = {k for k in actual.keys() & expected.keys() if actual[k] != expected[k]}
        detail = dict(boundary=label, missing=_keys(expected.keys()-actual.keys()),
                      unexpected=_keys(actual.keys()-expected.keys()), changed=_keys(changed),
                      actual_key_count=len(actual), expected_key_count=len(expected),
                      allowlisted_values={k: {'expected': expected.get(k, '')[:32],
                                               'actual': actual.get(k, '')[:32]}
                                          for k in sorted(_VALUES) if actual.get(k) != expected.get(k)})
        # Whole error remains bounded even with adversarial key names/values.
        raise RuntimeError('startup environment differs: ' + json.dumps(detail, sort_keys=True)[:6144])
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        raise RuntimeError('startup requires -I -S -B')
    return dict(boundary=label, environment_exact=True, keys=sorted(expected),
                fixed_values={k: actual[k] for k in sorted(_VALUES & actual.keys())},
                pid=os.getpid(), ppid=os.getppid(), pgid=os.getpgrp(), sid=os.getsid(0),
                runtime=sys.executable, version=list(sys.version_info[:3]),
                isolated=True, no_site=True, no_bytecode=True)

def child_environment(aggregate):
    value = os.environ.get('ADAPTER_ATTEMPT_FD', '')
    if not value.isdecimal() or len(value)>10 or not stat.S_ISFIFO(os.fstat(int(value)).st_mode):
        raise RuntimeError('numeric child inherited FIFO descriptor invalid')
    return dict(_BASE, E08_OWNED_PGID=str(os.getpgrp()),
                ADAPTER_AGGREGATE_ROOT=str(Path(aggregate).absolute()), ADAPTER_ATTEMPT_FD=value)

def assert_metadata_only():
    forbidden = {'fixture_batch', 'stage2_driver', 'stage2_worker', 'fake_durable',
                 'durability', 'engine', 'numerics', 'tiny_synthetic', 'numerical_audit', 'journal_bridge'}
    bad = []
    for name, module in tuple(sys.modules.items()):
        file = getattr(module, '__file__', None)
        if name.split('.')[0] == 'numpy' or name in forbidden or (isinstance(file,str) and Path(file).stem in forbidden):
            bad.append(name)
    if bad:
        raise RuntimeError('metadata probe imported forbidden modules: '+','.join(sorted(bad)[:16]))
    return True
