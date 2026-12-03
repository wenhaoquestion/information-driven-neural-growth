"""Finite per-process operational counters and checked bounded reads.

This is cooperative accounting, not hostile-process isolation. No filesystem
write, project import, NumPy import, or clock-based event estimate occurs here.
Rejected work is not performed; overflow latches failure without saturation.
"""
import json
import math
import os
from pathlib import Path
import stat
import sys

SCALAR_TOKEN_CHARS = 129
MAX_COUNTER = 2**256 - 1  # 78 decimal digits; strictly within the 129-character codec cap.
MAX_EVENT_FAMILIES = 128
MAX_EVENT_NAME = 128
MAX_MODULE_NAME = 256
MAX_PATH_CHARS = 4096
MAX_PROJECT_SOURCES = 128
MAX_RUNTIME_MEMBERS = 2048
# Project loaders allow eight events per maximum128 source rows. NumPy allows
#2048 import events for428 frozen NumPy files, with4096 final aliases across
#at most two scans. These operational ceilings do not promise every import fits.
PROJECT_IMPORT_LIMIT = 8 * MAX_PROJECT_SOURCES
NUMPY_IMPORT_LIMIT = MAX_RUNTIME_MEMBERS
MODULE_TABLE_LIMIT = 8 * MAX_RUNTIME_MEMBERS
FINDER_EVENT_LIMIT = MODULE_TABLE_LIMIT
CONTROL_BYTES = 2 * 1024**2
SOURCE_BYTES = 2 * 1024**2

class BoundExceeded(RuntimeError):
    pass

def checked_scalar(value):
    if type(value) is int:
        if not 0 <= value <= MAX_COUNTER:
            raise BoundExceeded('counter integer token envelope')
    elif type(value) is float:
        if not math.isfinite(value) or value < 0 or len(json.dumps(value, allow_nan=False)) > SCALAR_TOKEN_CHARS:
            raise BoundExceeded('counter finite float token envelope')
    else:
        raise BoundExceeded('counter must be a plain nonnegative scalar')
    return value

class CheckedCounters(dict):
    """Existing scalar keys only; rejects before changing any stored value."""
    def __init__(self, values):
        if type(values) is not dict or len(values) > MAX_EVENT_FAMILIES:
            raise BoundExceeded('counter mapping envelope')
        self.failed = False
        self.failure = None
        for k,v in values.items():
            if type(k) is not str or not 0 < len(k) <= MAX_EVENT_NAME:
                raise BoundExceeded('counter key envelope')
            checked_scalar(v)
        dict.__init__(self, values)
    def __setitem__(self, key, value):
        try:
            if self.failed or key not in self:
                raise BoundExceeded('counter failed or unknown key')
            checked_scalar(value)
        except BaseException:
            self.failed = True
            if self.failure is None:
                self.failure = {'reason': 'scalar mutation rejected',
                                'key': key[:MAX_EVENT_NAME] if type(key) is str else '<invalid>',
                                'attempted_value': value if type(value) is int and 0 <= value <= MAX_COUNTER else None,
                                'unknown_rejected_residual': True}
            raise
        dict.__setitem__(self, key, value)
    def update(self, *args, **kwargs):
        raise BoundExceeded('counter bulk mutation forbidden')
    def setdefault(self, *args, **kwargs):
        raise BoundExceeded('counter implicit key forbidden')
    def __ior__(self, other):
        raise BoundExceeded('counter bulk mutation forbidden')
    def __delitem__(self, key):
        raise BoundExceeded('counter deletion forbidden')
    def clear(self):
        raise BoundExceeded('counter deletion forbidden')
    def pop(self, *args):
        raise BoundExceeded('counter deletion forbidden')
    def popitem(self):
        raise BoundExceeded('counter deletion forbidden')
    def failure_snapshot(self):
        return {'completed': dict(self), 'failure': dict(self.failure) if self.failure is not None else None}
    def checked_snapshot(self):
        result = dict(self)
        for value in result.values():checked_scalar(value)
        if self.failed:
            raise BoundExceeded('counter previously rejected a mutation')
        return result

class EventBudget:
    """Single process named counters; no shared lock or concurrency domain."""
    def __init__(self, limits):
        if type(limits) is not dict or not 0 < len(limits) <= MAX_EVENT_FAMILIES:
            raise BoundExceeded('event family envelope')
        for name,limit in limits.items():
            if type(name) is not str or not 0 < len(name) <= MAX_EVENT_NAME or type(limit) is not int or not 0 <= limit <= MAX_COUNTER:
                raise BoundExceeded('event limit envelope')
        self.limits = dict(limits)
        self.used = dict.fromkeys(limits, 0)
        self.failure = None
    def take(self, name, amount=1):
        if self.failure is not None:
            raise BoundExceeded('event budget already failed')
        if type(name) is not str or name not in self.limits or type(amount) is not int or not 0 <= amount <= MAX_COUNTER:
            self.failure = {'family': name[:MAX_EVENT_NAME] if type(name) is str else '<invalid>', 'reason': 'invalid event'}
            raise BoundExceeded('event schema')
        if amount > self.limits[name] - self.used[name]:
            self.failure = {'family': name, 'reason': 'limit exceeded', 'attempted_amount': amount}
            raise BoundExceeded('event ceiling: ' + name)
        self.used[name] += amount
        return self.used[name]
    def snapshot(self):
        return {'limits': dict(self.limits), 'used': dict(self.used),
                'failure': dict(self.failure) if self.failure is not None else None}

EVENTS = EventBudget({
    'project_install': 8, 'project_find': FINDER_EVENT_LIMIT,
    'project_create': PROJECT_IMPORT_LIMIT, 'project_exec': PROJECT_IMPORT_LIMIT,
    'numpy_install': 2, 'numpy_find': NUMPY_IMPORT_LIMIT,
    'numpy_create': NUMPY_IMPORT_LIMIT, 'numpy_exec': NUMPY_IMPORT_LIMIT,
    'numpy_final_scan': 2, 'numpy_final_alias': 2 * NUMPY_IMPORT_LIMIT,
    'numpy_final_row': 2 * NUMPY_IMPORT_LIMIT,
    'module_table_name': 4 * MODULE_TABLE_LIMIT,
    'journal_operation': 4096, 'journal_access': 32768,
    'journal_environment': 1048576, 'capability_reads': 524288,
    'control_read': 1048576,
    'runtime_manifest_parse': 32, 'runtime_manifest_verify': 16,
    # Explicit operational limits; readiness is not inferred from clock time.
    'poll_work': 262144, 'poll_startup': 8192,
    'poll_cleanup': 8192, 'poll_summary': 8192,
})

def checked_name(name):
    if type(name) is not str or not 0 < len(name) <= MAX_MODULE_NAME or not name.isascii():
        raise BoundExceeded('module name envelope')
    return name

def bounded_read(path, cap, *, expected_size=None, on_read=None, on_open=None, on_stat=None):
    """One read of at most fixed/cap+1 bytes, retaining actual read accounting.

Callbacks run after the corresponding successful operation, including bytes
read before later growth rejection. No read is made for a pre-stat violation.
A caller supplies failure/unknown-residual handling for unsuccessful OS calls.
"""
    if type(cap) is not int or not 0 <= cap <= 134217728:
        raise BoundExceeded('read cap envelope')
    if expected_size is not None and (type(expected_size) is not int or not 0 <= expected_size <= cap):
        raise BoundExceeded('fixed source length envelope')
    p = Path(path)
    if len(str(p)) > MAX_PATH_CHARS or p.is_symlink():
        raise BoundExceeded('read path envelope')
    fd = os.open(p, os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0))
    try:
        if on_open is not None:on_open()
        before = os.fstat(fd)
        if on_stat is not None:on_stat()
        limit = expected_size if expected_size is not None else cap
        if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1 or not 0 <= before.st_size <= limit or (expected_size is not None and before.st_size != expected_size):
            raise BoundExceeded('pre-read regular/fixed/cap envelope')
        handle = os.fdopen(fd, 'rb', closefd=False)
        try:
            raw = handle.read(limit + 1)
        finally:
            primary = sys.exc_info()[1]
            try:handle.close()
            except BaseException:
                if primary is None:raise
                primary.add_note('secondary bounded reader handle close failure')
        if on_read is not None:on_read(len(raw))
        after = os.fstat(fd)
        if on_stat is not None:on_stat()
        fields = lambda s: (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
        if len(raw) > limit or len(raw) != before.st_size or fields(before) != fields(after):
            raise BoundExceeded('read growth/change detected')
        return raw
    finally:
        primary = sys.exc_info()[1]
        try:os.close(fd)
        except BaseException:
            if primary is None:raise
            primary.add_note('secondary bounded reader descriptor close failure')
