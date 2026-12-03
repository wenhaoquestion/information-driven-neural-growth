"""E15 live-prefix-v1 durable single-fit journal; no learner or dataset imports.

The caller owns scientific completeness and numerical finite checks. This module
owns pre-call reservations, full snapshots, crash evidence, and cohort integrity.
No call is automatically retried, including a call with a verified old receipt.
"""
import codec_bounds
from diagnostics import exception_summary
from bounded_events import (BoundExceeded, CheckedCounters, bounded_read,
                            checked_scalar, CONTROL_BYTES, SOURCE_BYTES, EVENTS)
from contextlib import contextmanager
from functools import wraps
from pathlib import Path
import copy
import fcntl
import hashlib
import json
import math
import os
import tempfile
import time
import stat

from object_pool import ObjectPool, PoolError, collect_references
from io_bounds import AggregateBudget, AggregateQuotaExceeded, durable_makedirs
from attempts import TrialCapability, AuditGrant, CertifiedGrant

import numpy as np


class JournalError(RuntimeError):
    """Base journal error."""


class Blocked(JournalError):
    """Further work needs external review; no automatic repair or retry."""


class Stop(Blocked):
    pass


class Deadline(Stop):
    pass


class BudgetExceeded(Blocked):
    pass


class StorageExceeded(Blocked):
    pass


class SerializationError(Blocked):
    pass


class CallFailed(Blocked):
    pass


DEFAULT_CONTROL = Path(__file__).resolve().parents[3] / 'research/continuous_20261012'
SCHEMA = 2


def _integer(value, name):
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, (int, np.integer)) or value < 0:
        raise Blocked(f'{name} must be a nonnegative integer')
    return int(value)


def _json(value):
    codec_bounds.take('codec')
    try:
        return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('utf-8')
    except (ValueError, TypeError, OverflowError) as exc:
        raise SerializationError('metadata must be finite JSON') from exc


def _plain(value):
    """Detach JSON metadata so later caller mutations cannot change identities."""
    return json.loads(_json(value))


def _digest(payload):
    return hashlib.sha256(payload).hexdigest()


def _reject_constant(value):
    raise ValueError('non-JSON numeric constant: ' + value)


def _pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError('duplicate JSON key')
        result[key] = value
    return result


def _failure_state(exc, state_provider):
    """Retain reachable local allocation state even if the main provider fails."""
    result = {}
    try:
        result['state'] = state_provider()
    except BaseException as secondary:
        result['state_provider_error_class'] = type(secondary).__name__
    try:
        result['numerical_partial_states'] = getattr(exc, 'numerical_partial_states', [])
    except BaseException as secondary:
        result['numerical_partial_states_error_class'] = type(secondary).__name__
    return result


def _operation(*, mutating=False, audit=False):
    """The exception boundary includes argument checks and context-manager exit."""
    def decorate(method):
        @wraps(method)
        def owned(self, *args, **kwargs):
            try:
                EVENTS.take('journal_operation')
                self._access(mutating=mutating, audit=audit)
                result = method(self, *args, **kwargs)
                if self._access_mode == 'live' and method.__name__ != 'fail_stage':
                    self._access(mutating=False)
                return result
            except BaseException as exc:
                self._poison(exc)
                raise
        return owned
    return decorate


def _close_preserving(close, primary):
    try:
        close()
    except BaseException as secondary:
        if primary is None:
            raise
        try:
            primary.add_note('secondary descriptor close failure: ' + type(secondary).__name__)
        except BaseException:
            pass


class _CheckedObjectPool(ObjectPool):
    """Keep even pool reset assignments inside the plain-scalar guard."""
    @property
    def io(self):
        return self._checked_io
    @io.setter
    def io(self, values):
        if hasattr(self, '_checked_io') and self._checked_io.failed:
            raise BoundExceeded('failed pool counters cannot be reset')
        self._checked_io = CheckedCounters(values)


class Journal:
    """One root is one cohort, including fits, stages, and subsequent utilities.

    ``sources`` maps existing source file paths to expected SHA256 hex digests.
    ``progress(n)`` records cumulative completed work within one call. ``fn``
    returns (value, actual_charge); ``call`` returns value after durable closure.
    Deadline is persisted cohort lifetime and cooperative, not signal preemption.
    """

    def __init__(self, root, sources, config, *, execution=None, authority=None, **kwargs):
        self._poisoned = False
        self._committed_records = None
        self._sources_checked = False
        self._poison_reason = None
        self._live_stage = None
        self._execution = execution
        self._authority = authority
        self._access_mode = ('live' if type(execution) is TrialCapability and authority is None else
                             'audit' if execution is None and type(authority) is AuditGrant else
                             'results' if execution is None and type(authority) is CertifiedGrant else None)
        try:
            if self._access_mode is None:
                raise Blocked('a new single-use owner or explicit external audit/result authority is required')
            self._initialize(root, sources, config, **kwargs)
        except BaseException as exc:
            self._poison(exc)
            raise

    def _poison(self, exc):
        if type(self._execution) is not TrialCapability:
            return
        self._poisoned = True
        self._live_stage = None
        if self._poison_reason is None:
            self._poison_reason = type(exc).__name__
        # This is deliberately memory-only; no successful failure write is
        # assumed. The outside single-use attempt permanently denies restart.
        try:
            self._execution.poison(exc)
        except BaseException as secondary:
            try:
                exc.add_note('secondary capability poison failure: ' + type(secondary).__name__)
            except BaseException:
                pass

    def _access(self, *, mutating=False, audit=False):
        EVENTS.take('journal_access')
        if self._poisoned:
            raise Blocked('this live Journal is poisoned; audit only through outside authority')
        if self._access_mode == 'live':
            if audit:
                raise Blocked('live execution is not the external evidence-audit path')
            self._execution.check_access(self, mutating=mutating)
        elif self._access_mode == 'audit':
            if mutating or not audit:
                raise Blocked('audit authority never authorizes execution or normal scientific loads')
            self._authority.check_access(self, mutating=False)
        elif self._access_mode == 'results':
            if mutating or audit:
                raise Blocked('certified results are detached and read-only')
            self._authority.check_access(self, mutating=False)
        else:
            raise Blocked('missing outcome authority')

    @classmethod
    def open_audit(cls, root, sources, config, *, authority, **kwargs):
        if type(authority) is not AuditGrant:
            raise Blocked('explicit external audit grant required')
        return cls(root, sources, config, authority=authority, **kwargs)

    @classmethod
    def open_results(cls, root, sources, config, *, authority, **kwargs):
        if type(authority) is not CertifiedGrant:
            raise Blocked('freshly acknowledged external certification required')
        return cls(root, sources, config, authority=authority, **kwargs)

    def _initialize(self, root, sources, config, *, control_dir=DEFAULT_CONTROL,
                 cap, storage_limit=256 * 1024**2, deadline_seconds=300, fault_hook=None, snapshot_limits=None,
                 metadata_limit=512 * 1024, max_calls=6400, max_stages=32):
        self.root = Path(root).absolute()
        if self.root.is_symlink():
            raise Blocked('symlink cohort root')
        self.root = self.root.resolve()
        self.control_dir = Path(control_dir).resolve()
        self.cap = _integer(cap, 'cap')
        self.storage_limit = _integer(storage_limit, 'storage_limit')
        if not isinstance(deadline_seconds, (int, float)) or isinstance(deadline_seconds, bool) or not math.isfinite(deadline_seconds) or deadline_seconds <= 0:
            raise Blocked('deadline_seconds must be finite and positive')
        self.deadline_seconds = float(deadline_seconds)
        self.config = _plain(config)
        self.metadata_limit = _integer(metadata_limit, 'metadata_limit')
        self.max_calls = _integer(max_calls, 'max_calls')
        self.max_stages = _integer(max_stages, 'max_stages')
        if not 4096 <= self.metadata_limit <= 512 * 1024 or not 1 <= self.max_calls <= 6400 or not 1 <= self.max_stages <= 32:
            raise Blocked('metadata/member quota exceeds versioned maximum')
        self.index_limit = 2 * 1024**2
        if len(_json(self.config)) > self.metadata_limit // 4:
            raise Blocked('configuration metadata quota')
        if not isinstance(sources, dict) or not isinstance(self.config, dict):
            raise Blocked('sources and config must be dictionaries')
        if len(sources) > 128:
            raise Blocked('source member quota')
        self.sources = {}
        self._source_sizes = {}
        self._io_failure = None
        for key, value in sources.items():
            if not isinstance(key, (str, os.PathLike)) or not isinstance(value, str) or len(value) != 64 or any(x not in '0123456789abcdef' for x in value):
                raise Blocked('sources must map file paths to lowercase SHA256')
            path = str(Path(key).resolve())
            if len(path.encode('utf-8')) > 4096:
                raise Blocked('source path quota')
            if path in self.sources:
                raise Blocked('duplicate canonical source path')
            self.sources[path] = value
        self.fault_hook = fault_hook
        self._active = False
        self._live_stage = None
        self._stage_mode = False
        self._validated_stages = {}
        self._pool_view = None
        self._pool_emergency = False
        self._validated_refs = []
        self._pending_refs = 0
        self.aggregate = AggregateBudget.from_environment() if self._access_mode == 'live' else None
        if self._access_mode == 'live' and self.config.get('integrity_contract') != 'E15-live-prefix-v1':
            raise Blocked('explicit E15 integrity contract missing')
        snapshot_limits = dict(snapshot_limits or {})
        snapshot_limits['max_metadata_bytes'] = min(snapshot_limits.get('max_metadata_bytes', self.metadata_limit), self.metadata_limit)
        self.pool = _CheckedObjectPool(self.root / 'objects', check=self._pool_check,
                               before_write=self._pool_before_write,
                               after_write=self._pool_after_write,
                               limits=snapshot_limits, fault_hook=self._pool_fault if fault_hook is not None else None)
        self._known_file_bytes = None
        self._known_size_bytes = None
        self._deadline_at = float('inf')
        self._expires_monotonic = float('inf')
        self.io = CheckedCounters({'read_bytes': 0, 'hashed_bytes': 0, 'written_bytes': 0,
                   'serialization_seconds': 0.0,
                   'validation_seconds': 0.0, 'fsync_calls': 0, 'opens': 0, 'stats': 0,
                   'directory_scans': 0})
        self._identity = {'schema': SCHEMA, 'root': str(self.root), 'sources': self.sources,
                          'config': self.config, 'cap': self.cap, 'storage_limit': self.storage_limit,
                          'deadline_seconds': self.deadline_seconds, 'control_dir': str(self.control_dir),
                          'metadata_limit': self.metadata_limit, 'index_limit': self.index_limit,
                          'max_calls': self.max_calls, 'max_stages': self.max_stages,
                          'snapshot_limits': self.pool.limits}
        self._sources_hash = _digest(_json(self.sources))
        self._config_hash = _digest(_json(self.config))
        if self._access_mode == 'live':
            self._execution.claim_journal(self, self.root, self.sources, self.config, self._identity)
        else:
            self._authority.check_access(self, mutating=False)
        self._environment()
        self._check_sources()
        for parent in self.root.parents:
            if (parent / 'cohort.json').exists():
                raise Blocked('nested cohort would bypass a parent journal')
        if self._access_mode == 'live':
            durable_makedirs(self.root)
        elif not self.root.is_dir():
            raise Blocked('audit/results cannot create a missing cohort')
        with self._locked():
            path = self.root / 'cohort.json'
            if not path.exists():
                if self._access_mode != 'live':
                    raise Blocked('audit/results cannot initialize an incomplete cohort')
                if set(p.name for p in self._children(self.root)) != {'.journal.lock'}:
                    raise Blocked('nonempty unenrolled root; preserve orphan evidence')
                now = time.time()
                self._atomic(path, _json({'identity': self._identity, 'created_epoch': now,
                                         'deadline_epoch': now + self.deadline_seconds}))
                self._atomic(self.root / 'registry.json', _json({'schema': SCHEMA, 'entries': []}))
                self._atomic(self.root / 'stage_registry.json', _json({'schema': SCHEMA, 'entries': []}))
                durable_makedirs(self.root / 'calls')
                durable_makedirs(self.root / 'stages')
                self.pool.initialize()
                self._sync_dir(self.root / 'objects')
                self._sync_dir(self.root)
            cohort, cohort_bytes = self._read(path)
            if not isinstance(cohort, dict) or cohort.get('identity') != self._identity:
                raise Blocked('cohort source/config/root/resource identity mismatch')
            self._cohort_hash = self._hash(cohort_bytes)
            self._deadline_at = cohort.get('deadline_epoch')
            created = cohort.get('created_epoch')
            if (not isinstance(created, (int, float)) or not math.isfinite(created) or
                    not isinstance(self._deadline_at, (int, float)) or not math.isfinite(self._deadline_at) or
                    self._deadline_at != created + self.deadline_seconds):
                raise Blocked('invalid persisted deadline')
            self._expires_monotonic = time.monotonic() + max(0, self._deadline_at - time.time())
            if self._access_mode != 'audit':
                self._validate()

    def _environment(self):
        EVENTS.take('journal_environment')
        if self._access_mode != 'live':
            return  # Read-only evidence inspection does not admit scientific work.
        self.io['stats'] += 1
        if (self.control_dir / 'STOP.json').exists():
            raise Stop('STOP.json is present')
        try:
            control = json.loads(self._bytes(self.control_dir / 'CONTROL.json'))
        except Exception as exc:
            raise Stop('CONTROL.json missing or unreadable') from exc
        if control.get('mode') != 'active' or control.get('round') != 'round04':
            raise Stop('CONTROL is not active round04')
        if time.time() >= self._deadline_at or time.monotonic() >= self._expires_monotonic:
            raise Deadline('persisted cohort deadline reached')

    def _check_sources(self, *, force=False):
        # E15 versioned startup/final cadence; NOT old per-minibatch identity.
        if self._access_mode == "live" and self._sources_checked and not force:
            return
        for name, expected in self.sources.items():
            path = Path(name)
            raw = self._bytes(path)
            if self._hash(raw) != expected:
                raise Blocked('source bytes changed or missing: ' + name)
            self._source_sizes.setdefault(name, len(raw))
        self._sources_checked = True

    @contextmanager
    def _locked(self):
        if self._active:
            raise Blocked('nested/reentrant Journal operation')
        path = self.root / '.journal.lock'
        if path.is_symlink():
            raise Blocked('symlink journal lock')
        flags = os.O_CREAT | os.O_RDWR if self._access_mode == 'live' else os.O_RDONLY
        fd = os.open(path, flags | getattr(os, 'O_NOFOLLOW', 0), 0o600)
        primary = None
        try:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as exc:
                raise Blocked('cohort is active in another caller') from exc
            self._active = True
            self.io['opens'] += 1
            # One fresh directory scan per exclusive public operation. Own atomic
            # writes below keep exact temporary/replacement byte accounting.
            if self._known_file_bytes is None:
                self._refresh_size()
            yield
        except BaseException as exc:
            primary = exc
            self._poison(exc)
            raise
        finally:
            self._active = False
            # Preserve exclusively-owned committed bytes and typed live view.
            # Final external fresh census/hash checks every historical byte.
            try:
                os.close(fd)
            except BaseException as secondary:
                if primary is None:
                    raise
                try:
                    primary.add_note('secondary journal lock-close failure: ' + type(secondary).__name__)
                except BaseException:
                    pass

    def _bytes(self, path):
        path = Path(path).absolute()
        expected_size = None
        if str(path) in self.sources:
            cap = SOURCE_BYTES
            expected_size = self._source_sizes.get(str(path))
        elif path == self.control_dir / 'CONTROL.json':
            EVENTS.take('control_read')
            cap = CONTROL_BYTES
        elif self.root in path.parents:
            cap = self.index_limit if path.name in {'registry.json', 'completion.json'} else self.metadata_limit
        else:
            raise Blocked('unclassified Journal read')
        def observed(key, value):
            self.io[key] += value
        try:
            return bounded_read(path, cap, expected_size=expected_size,
                on_open=lambda: observed('opens', 1),
                on_stat=lambda: observed('stats', 1),
                on_read=lambda count: observed('read_bytes', count))
        except (OSError, BoundExceeded) as exc:
            if self._io_failure is None:
                self._io_failure = {'operation': 'bounded_read', 'failure_class': type(exc).__name__,
                                    'unknown_failed_operation_residual': True}
            raise Blocked('bounded Journal read failed: ' + str(path)) from exc

    def _hash(self, payload):
        codec_bounds.take('array_hash')
        self.io['hashed_bytes'] += len(payload)
        return _digest(payload)

    def _read(self, path):
        payload = self._bytes(path)
        self._metadata_quota(path, payload)
        try:
            return json.loads(payload, parse_constant=_reject_constant, object_pairs_hook=_pairs), payload
        except Exception as exc:
            raise Blocked('corrupt JSON: ' + str(path)) from exc

    def _children(self, path):
        self.io['directory_scans'] += 1
        with os.scandir(path) as entries:
            return [Path(entry.path) for entry in entries]

    def _refresh_size(self):
        """Fresh stat sizes, using DirEntry metadata instead of repeated rglob.

        Under E15-live-prefix-v1 the size map survives exclusive operations. A write
        exception invalidates this map, forcing a new scan before emergency IO.
        The exclusive-writer contract forbids callback/external artifact writes.
        """
        files = {}
        stack = [str(self.root)]
        while stack:
            self.io['directory_scans'] += 1
            with os.scandir(stack.pop()) as entries:
                for entry in entries:
                    if entry.is_symlink():
                        raise Blocked('symlink artifact')
                    if entry.is_dir(follow_symlinks=False):
                        stack.append(entry.path)
                    elif entry.is_file(follow_symlinks=False):
                        files[entry.path] = entry.stat(follow_symlinks=False).st_size
                        self.io['stats'] += 1
                    else:
                        raise Blocked('nonregular artifact')
        self._known_file_bytes = files
        self._known_size_bytes = sum(files.values())

    def _size(self):
        if not self._active or self._known_size_bytes is None:
            self._refresh_size()
        return self._known_size_bytes

    def _space(self, extra=0):
        if self._size() + extra > self.storage_limit:
            raise StorageExceeded('cohort storage ceiling including atomic temporary peak')

    def _sync_dir(self, path):
        fd = os.open(path, os.O_RDONLY)
        self.io['opens'] += 1
        primary = None
        try:
            os.fsync(fd)
            self.io['fsync_calls'] += 1
        except BaseException as exc:
            primary = exc
            raise
        finally:
            _close_preserving(lambda: os.close(fd), primary)

    def _atomic(self, path, payload, *, emergency=False):
        # Always inspect STOP/control/deadline before a save. Emergency writes may
        # preserve failure evidence under Stop/Deadline; they never run a learner.
        try:
            self._environment()
        except Stop:
            if not emergency:
                raise
        self._metadata_quota(path, payload)
        self._space(len(payload))
        if self.aggregate:
            try:
                self.aggregate.before_write(path, len(payload))
            except AggregateQuotaExceeded as exc:
                raise StorageExceeded(exception_summary(exc)) from exc
        destination = str(path)
        old_bytes = self._known_file_bytes.get(destination, 0)
        try:
            handle = tempfile.NamedTemporaryFile(dir=path.parent, prefix='.' + path.name + '.', suffix='.tmp', delete=False)
            primary = None
            try:
                self.io['opens'] += 1
                temporary = handle.name
                written = handle.write(payload)
                if written != len(payload):
                    raise OSError('short atomic write')
                handle.flush()
                os.fsync(handle.fileno())
                self.io['fsync_calls'] += 1
                self.io['written_bytes'] += len(payload)
            except BaseException as exc:
                primary = exc
                raise
            finally:
                _close_preserving(handle.close, primary)
            self._known_file_bytes[temporary] = len(payload)
            self._known_size_bytes += len(payload)
            # Both old target and complete temporary coexist at this point.
            self._space()
            os.replace(temporary, path)
            del self._known_file_bytes[temporary]
            self._known_file_bytes[destination] = len(payload)
            self._known_size_bytes -= old_bytes
            if self.aggregate:
                self.aggregate.after_write(path, len(payload) - old_bytes)
            self._sync_dir(path.parent)
            self._space()
        except BaseException:
            # A short write, replace or fsync failure can leave partial/temporary
            # evidence. Re-scan its actual bytes before any failure dump write.
            self._known_file_bytes = None
            self._known_size_bytes = None
            raise

    def observed_io(self):
        if self._io_failure is not None:
            raise BoundExceeded('failed I/O has unknown residual')
        result = self.io.checked_snapshot()
        for key, value in self.pool.io.checked_snapshot().items():
            result['pool_' + key] = checked_scalar(value)
            if key in {'read_bytes', 'hashed_bytes', 'written_bytes', 'opens', 'stats', 'fsync_calls', 'directory_scans'}:
                result[key] = checked_scalar(result.get(key, 0) + value)
        return result

    def _failure_io(self):
        try:
            return self.observed_io()
        except BoundExceeded:
            # Preserve last completed scalar values, plus explicit lost residual.
            # No overflow can become a successful or saturated cost receipt.
            return {'accounting_complete': False, 'unknown_rejected_residual': True,
                    'journal': self.io.failure_snapshot(),
                    'pool': self.pool.io.failure_snapshot(),
                    'failed_operation': self._io_failure}

    def _metadata_quota(self, path, payload):
        limit = self.index_limit if path.name in {'registry.json', 'completion.json'} else self.metadata_limit
        if len(payload) > limit:
            raise SerializationError('metadata record quota before write: ' + path.name)

    def _pool_check(self):
        try:
            self._environment()
        except Stop:
            if not self._pool_emergency:
                raise

    def _pool_before_write(self, path, additional_bytes):
        self._space(additional_bytes)
        if self.aggregate:
            try:
                self.aggregate.before_write(path, additional_bytes)
            except AggregateQuotaExceeded as exc:
                raise StorageExceeded(exception_summary(exc)) from exc

    def _pool_after_write(self, path, delta):
        key = str(path)
        self._known_file_bytes[key] = self._known_file_bytes.get(key, 0) + delta
        self._known_size_bytes += delta
        if self.aggregate:
            self.aggregate.after_write(path, delta)

    def _pool_fault(self, point, context):
        self._fault(point, context)

    def _snapshot(self, value, *, emergency=False):
        self._pool_emergency = emergency
        start = time.perf_counter()
        try:
            if self._pool_view is None:
                self._pool_view = self.pool.strict_guard()
            remaining_refs = self.pool.limits['max_guard_references'] - len(self._validated_refs) - self._pending_refs
            envelope = self.pool.encode(value, self._pool_view, reference_budget=max(0, remaining_refs))
            self._pending_refs += len(collect_references(envelope, self.pool.limits))
            metadata = _json(envelope)
            self._metadata_quota(Path('snapshot.json'), metadata)
            return metadata
        except BaseException as exc:
            # A pool append may be short or interrupted before its settlement.
            # Recount actual files before any emergency preservation write.
            self._known_file_bytes = None
            self._known_size_bytes = None
            if isinstance(exc, PoolError):
                raise SerializationError(exception_summary(exc)) from exc
            raise
        finally:
            self._pool_emergency = False
            self.io['serialization_seconds'] += time.perf_counter() - start

    def _checked_bundle(self, directory, stem, hashes):
        metadata = self._bytes(directory / (stem + '.json'))
        if set(hashes) != {'json'} or self._hash(metadata) != hashes['json']:
            raise Blocked('snapshot byte hash mismatch: ' + stem)
        self._metadata_quota(directory / (stem + '.json'), metadata)
        envelope = json.loads(metadata, parse_constant=_reject_constant, object_pairs_hook=_pairs)
        return envelope

    def _verify_bundle(self, directory, stem, hashes, *, output=False):
        # Cache only parsed immutable metadata, after freshly reading and hashing
        # its exact bytes. Current references still meet this guard's fresh pool
        # view in validate_references/validate_tail below. No historical byte,
        # pathname, stat result, PoolView or decoded array is trusted from cache.
        metadata = self._bytes(directory / (stem + '.json'))
        self._metadata_quota(directory / (stem + '.json'), metadata)
        if set(hashes) != {'json'}:
            raise Blocked('snapshot hash schema mismatch: ' + stem)
        summary = self.pool.summarize_bytes(metadata, expected_sha256=hashes['json'])
        if output and (summary.root_kind != 'dict' or summary.root_keys != ('state', 'value')):
            raise Blocked('invalid output envelope')
        self._validated_refs.extend(summary.refs)

    def _bundle(self, directory, stem, hashes):
        # The entry guard read fresh pool bytes; every logical ref is detached here.
        return self.pool.decode(self._checked_bundle(directory, stem, hashes), self._pool_view)

    def _validate(self, *, environment=True, prefix=None):
        if self._access_mode == "live" and prefix is None and self._committed_records is not None:
            prefix = self._committed_records
        start = time.perf_counter()
        try:
            if environment:
                self._environment()
            self._check_sources()
            self._space()
            allowed = {'.journal.lock', 'cohort.json', 'registry.json', 'calls', 'stage_registry.json',
                       'stages', 'plan.json', 'completion.json', 'objects'}
            if any(p.name not in allowed for p in self._children(self.root)):
                raise Blocked('orphan root artifact or failure admission')
            cohort, raw = self._read(self.root / 'cohort.json')
            if self._hash(raw) != self._cohort_hash or cohort['identity'] != self._identity:
                raise Blocked('cohort enrollment changed')
            plan_hash = None
            if (self.root / 'plan.json').exists():
                plan, raw_plan = self._read(self.root / 'plan.json')
                if plan['cohort_sha256'] != self._cohort_hash:
                    raise Blocked('plan belongs to another cohort')
                plan_hash = self._hash(raw_plan)
            if prefix is None:
                self._pool_view = self.pool.strict_guard()
                self._validated_refs = []
            elif self._pool_view is None:
                raise Blocked('tail validation requires this operation entry view')
            calls = self.root / 'calls'
            if not calls.is_dir() or calls.is_symlink():
                raise Blocked('missing calls directory')
            registry, registry_bytes = self._read(self.root / 'registry.json')
            if registry['schema'] != SCHEMA or not isinstance(registry['entries'], list):
                raise Blocked('invalid append-only admission registry')
            directories = sorted(self._children(calls))
            if len(registry['entries']) > self.max_calls:
                raise Blocked('call member quota')
            if len(registry['entries']) != len(directories):
                raise Blocked('registered call missing or orphan call directory')
            total, previous, records, names = 0, self._cohort_hash, [], set()
            for seq, directory in enumerate(directories, 1):
                if prefix is not None and seq <= len(prefix):
                    row = prefix[seq - 1]
                    expected = {'sequence': seq, 'name': row['name'], 'core_sha256': row['receipt']['core_sha256']}
                    if directory != row['directory'] or registry['entries'][seq - 1] != expected:
                        raise Blocked('entry-validated registry prefix changed')
                    records.append(row)
                    names.add(row['name'])
                    total += row['receipt']['actual_charge']
                    previous = row['closed_intent_sha256']
                    continue
                if not directory.is_dir() or directory.is_symlink():
                    raise Blocked('orphan call artifact')
                file_names = {p.name for p in self._children(directory)}
                if any(name.startswith('failure') or name.startswith('partial') for name in file_names):
                    raise Blocked('retained failure/partial state blocks entire cohort')
                intent, raw_intent = self._read(directory / 'intent.json')
                core = intent['core']
                if registry['entries'][seq - 1] != {'sequence': seq, 'name': core['name'], 'core_sha256': intent['core_sha256']}:
                    raise Blocked('intent differs from durable admission registry')
                if intent['phase'] != 'closed':
                    raise Blocked('outstanding intent; in-flight residual is not free work')
                if core['sequence'] != seq or directory.name != f'{seq:08d}_{_digest(core["name"].encode())[:16]}':
                    raise Blocked('noncontiguous intent sequence or renamed call')
                if core['name'] in names:
                    raise Blocked('duplicate call name')
                names.add(core['name'])
                if (core['cohort_sha256'] != self._cohort_hash or core['plan_sha256'] != plan_hash or
                        core['sources_sha256'] != self._sources_hash or core['config_sha256'] != self._config_hash or
                        core['previous_closed_intent_sha256'] != previous or core['committed_before'] != total or
                        core['request_sha256'] != self._hash(_json(core['request'])) or
                        intent['core_sha256'] != self._hash(_json(core))):
                    raise Blocked('intent identity/hash chain mismatch')
                expected_files = {'intent.json', 'before.json', 'output.json', 'receipt.json'}
                if file_names != expected_files:
                    raise Blocked('missing/orphan call output')
                receipt, raw_receipt = self._read(directory / 'receipt.json')
                charge = _integer(receipt['actual_charge'], 'receipt actual_charge')
                reserved = _integer(core['reserved'], 'intent reserved')
                lower = _integer(intent['completed_lower_bound'], 'intent lower bound')
                if not lower <= charge <= reserved or total + reserved > self.cap:
                    raise Blocked('receipt/reservation budget mismatch')
                if (receipt['core_sha256'] != intent['core_sha256'] or receipt['sequence'] != seq or
                        receipt['name'] != core['name'] or receipt['completed_before'] != total or
                        receipt['completed_after'] != total + charge or
                        self._hash(raw_receipt) != intent['receipt_sha256']):
                    raise Blocked('receipt does not match intent')
                self._verify_bundle(directory, 'before', core['before'])
                self._verify_bundle(directory, 'output', receipt['output'], output=True)
                total += charge
                previous = self._hash(raw_intent)
                records.append({'name': core['name'], 'directory': directory, 'receipt': receipt, 'core': core,
                                'receipt_sha256': self._hash(raw_receipt), 'closed_intent_sha256': previous})
            if prefix is not None and len(records) < len(prefix):
                raise Blocked('entry-validated prefix disappeared')
            if prefix is None:
                self.pool.validate_references(self._pool_view, self._validated_refs)
            else:
                self.pool.validate_tail(self._pool_view, self._validated_refs)
            stage_registry_hash = self._validate_stages(records, plan_hash)
            completion_path = self.root / 'completion.json'
            if completion_path.exists():
                completion, _ = self._read(completion_path)
                if (completion['cohort_sha256'] != self._cohort_hash or completion['plan_sha256'] != plan_hash or
                        completion['registry_sha256'] != self._hash(registry_bytes) or
                        completion['stage_registry_sha256'] != stage_registry_hash or self._live_stage is not None or
                        completion['last_closed_intent_sha256'] != previous or completion['total'] != total or
                        completion['receipts'] != {r['name']: r['receipt_sha256'] for r in records} or
                        not set(completion['required_calls']).issubset(names)):
                    raise Blocked('cohort completion mismatch')
            if self._access_mode == "live":
                self.pool.commit_verified_tail(self._pool_view)
                self._committed_records = records
                self._pending_refs = 0
            return total, previous, records, plan_hash
        except JournalError:
            raise
        except Exception as exc:
            raise Blocked('invalid/missing cohort artifact') from exc
        finally:
            self.io['validation_seconds'] += time.perf_counter() - start

    def _validate_stages(self, records, plan_hash):
        registry, raw_registry = self._read(self.root / 'stage_registry.json')
        if registry['schema'] != SCHEMA or not isinstance(registry['entries'], list):
            raise Blocked('invalid stage admission registry')
        parent = self.root / 'stages'
        if not parent.is_dir() or parent.is_symlink():
            raise Blocked('missing stage directory')
        directories = sorted(self._children(parent))
        if len(registry['entries']) > self.max_stages:
            raise Blocked('stage member quota')
        if len(directories) != len(registry['entries']):
            raise Blocked('missing registered stage or orphan stage directory')
        self._stage_mode = bool(directories)
        completed, seen, previous = {}, set(), self._cohort_hash
        assigned = set()
        by_stage = {}
        cumulative = [0]
        for row in records:
            by_stage.setdefault(row['core'].get('stage'), []).append(row)
            cumulative.append(cumulative[-1] + row['receipt']['actual_charge'])
        live_seen = False
        for seq, directory in enumerate(directories, 1):
            if not directory.is_dir() or directory.is_symlink():
                raise Blocked('invalid stage artifact')
            intent, raw_intent = self._read(directory / 'intent.json')
            core = intent['core']
            name = core['name']
            if (name in seen or core['sequence'] != seq or
                    directory.name != f'{seq:08d}_{_digest(name.encode())[:16]}' or
                    registry['entries'][seq - 1] != {'sequence': seq, 'name': name, 'core_sha256': intent['core_sha256']} or
                    intent['core_sha256'] != self._hash(_json(core)) or
                    core['cohort_sha256'] != self._cohort_hash or core['plan_sha256'] != plan_hash or
                    core['sources_sha256'] != self._sources_hash or core['config_sha256'] != self._config_hash or
                    core['request_sha256'] != self._hash(_json(core['request'])) or
                    core['previous_closed_stage_sha256'] != previous):
                raise Blocked('stage identity/hash chain mismatch')
            seen.add(name)
            first = _integer(core['first_call_sequence'], 'stage first call')
            if first < 1 or first > len(records) + 1:
                raise Blocked('invalid stage starting sequence')
            before = cumulative[first - 1]
            if core['committed_before'] != before:
                raise Blocked('stage starting charge mismatch')
            stage_rows = by_stage.get(name, [])
            indices = [r['core']['sequence'] for r in stage_rows]
            if indices and indices != list(range(first, first + len(indices))):
                raise Blocked('stage numerical calls are not contiguous')
            if any(not r['name'].startswith(name + '/') for r in stage_rows):
                raise Blocked('numerical call escaped its stage prefix')
            assigned.update(indices)
            files = {p.name for p in self._children(directory)}
            if intent['phase'] == 'open':
                if files != {'intent.json'}:
                    raise Blocked('stage failure, orphan, or unresolved stage receipt')
                if self._live_stage != (directory.name, intent['core_sha256'], name) or seq != len(directories):
                    raise Blocked('incomplete stage from another instance/restart')
                if indices and indices[-1] != len(records):
                    raise Blocked('call after unfinished stage')
                live_seen = True
            elif intent['phase'] == 'closed':
                if files != {'intent.json', 'receipt.json'} or not stage_rows:
                    raise Blocked('missing/orphan closed-stage artifact or empty stage')
                receipt, raw_receipt = self._read(directory / 'receipt.json')
                last = stage_rows[-1]
                charge = sum(r['receipt']['actual_charge'] for r in stage_rows)
                if (receipt['core_sha256'] != intent['core_sha256'] or receipt['name'] != name or
                        receipt['terminal_call'] != last['name'] or receipt['terminal_receipt_sha256'] != last['receipt_sha256'] or
                        receipt['call_names'] != [r['name'] for r in stage_rows] or receipt['actual_charge'] != charge or
                        receipt['completed_before'] != before or receipt['completed_after'] != before + charge or
                        intent['receipt_sha256'] != self._hash(raw_receipt)):
                    raise Blocked('stage receipt mismatch')
                completed[name] = {'request': copy.deepcopy(core['request']), **copy.deepcopy(receipt)}
                previous = self._hash(raw_intent)
            else:
                raise Blocked('unknown stage phase')
        if self._live_stage is not None and not live_seen:
            raise Blocked('live stage intent disappeared or changed')
        if any(r['core'].get('stage') is not None and r['core']['sequence'] not in assigned for r in records):
            raise Blocked('numerical call has no enrolled stage')
        if directories:
            first_enrolled = self._read(directories[0] / 'intent.json')[0]['core']['first_call_sequence']
            if any(r['core']['sequence'] >= first_enrolled and r['core'].get('stage') is None for r in records):
                raise Blocked('unstaged numerical call after stage enrollment')
        self._validated_stages = completed
        return self._hash(raw_registry)

    @property
    @_operation()
    def completed_stages(self):
        self.guard()
        return copy.deepcopy(self._validated_stages)

    @_operation(mutating=True)
    def begin_stage(self, name, request):
        """Durably open one fit/utility stage before any initialization operation."""
        if not isinstance(name, str) or not name or len(name.encode('utf-8')) > 512:
            raise Blocked('invalid stage name')
        request = _plain(request)
        if len(_json(request)) > self.metadata_limit // 4:
            raise SerializationError('request metadata quota')
        with self._locked():
            total, _, records, plan_hash = self._validate()
            if self._live_stage is not None or (self.root / 'completion.json').exists():
                raise Blocked('another stage is open or cohort complete')
            if name in self._validated_stages:
                raise Blocked('stage already completed; no automatic retry')
            registry, _ = self._read(self.root / 'stage_registry.json')
            seq = len(registry['entries']) + 1
            if seq > self.max_stages:
                raise Blocked('stage member quota before write')
            previous = self._cohort_hash
            if seq > 1:
                last_directory = sorted(self._children(self.root / 'stages'))[-1]
                previous = self._hash(self._bytes(last_directory / 'intent.json'))
            core = {'schema': SCHEMA, 'sequence': seq, 'name': name, 'request': request,
                    'request_sha256': self._hash(_json(request)), 'cohort_sha256': self._cohort_hash,
                    'plan_sha256': plan_hash, 'sources_sha256': self._sources_hash,
                    'config_sha256': self._config_hash, 'committed_before': total,
                    'first_call_sequence': len(records) + 1, 'previous_closed_stage_sha256': previous}
            intent = {'core': core, 'core_sha256': self._hash(_json(core)), 'phase': 'open'}
            registry['entries'].append({'sequence': seq, 'name': name, 'core_sha256': intent['core_sha256']})
            self._space(len(_json(registry)) + len(_json(intent)) + 8192)
            self._atomic(self.root / 'stage_registry.json', _json(registry))
            directory = self.root / 'stages' / f'{seq:08d}_{_digest(name.encode())[:16]}'
            self._environment()
            directory.mkdir()
            self._sync_dir(directory)
            self._sync_dir(directory.parent)
            self._atomic(directory / 'intent.json', _json(intent))
            self._live_stage = (directory.name, intent['core_sha256'], name)
            self._validate(prefix=records)

    @_operation(mutating=True)
    def finish_stage(self, name, terminal_call):
        """Close only after the final, durable, same-prefix terminal call receipt."""
        with self._locked():
            total, _, records, _ = self._validate()
            if self._live_stage is None or self._live_stage[2] != name:
                raise Blocked('stage is not owned by this live instance')
            if not records or records[-1]['name'] != terminal_call or records[-1]['core'].get('stage') != name:
                raise Blocked('terminal call is not the last complete call in this stage')
            directory = self.root / 'stages' / self._live_stage[0]
            intent, _ = self._read(directory / 'intent.json')
            stage_rows = [r for r in records if r['core'].get('stage') == name]
            receipt = {'schema': SCHEMA, 'name': name, 'core_sha256': intent['core_sha256'],
                       'terminal_call': terminal_call, 'terminal_receipt_sha256': records[-1]['receipt_sha256'],
                       'call_names': [r['name'] for r in stage_rows],
                       'actual_charge': total - intent['core']['committed_before'],
                       'completed_before': intent['core']['committed_before'], 'completed_after': total}
            payload = _json(receipt)
            try:
                self._fault('before_stage_receipt', {'name': name})
                self._atomic(directory / 'receipt.json', payload)
                self._fault('after_stage_receipt_before_close', {'name': name})
                intent['phase'] = 'closed'
                intent['receipt_sha256'] = self._hash(payload)
                self._atomic(directory / 'intent.json', _json(intent))
                self._live_stage = None
                self._validate(prefix=records)
                return copy.deepcopy(receipt)
            except BaseException as exc:
                self._poison(exc)
                try:
                    self._atomic(directory / 'failure.json', _json({
                        'name': name, 'core_sha256': intent['core_sha256'],
                        'failure_class': type(exc).__name__,
                        'work_status': 'stage close failed; retain all numerical receipts and stage intent'}), emergency=True)
                except BaseException:
                    pass
                raise

    @_operation(mutating=True)
    def fail_stage(self, exc, state_provider=lambda: {}):
        """Latch an engine exception between calls; keep its original open intent.

        Call in the engine's outer except clause, then re-raise the original error.
        Unknown in-flight *numerical* work is already reserved in a failed call;
        unwrapped mutable/numerical work is forbidden by this interface.
        """
        with self._locked():
            if self._live_stage is None:
                raise Blocked('no live stage to fail')
            live = self._live_stage
            self._poison(exc)
            directory = self.root / 'stages' / live[0]
            marker = {'schema': SCHEMA, 'name': live[2], 'core_sha256': live[1],
                      'failure_class': type(exc).__name__, 'error': exception_summary(exc),
                      'work_status': 'consult all numerical call intents/receipts; no exact failure total inferred'}
            try:
                self._fault('stage_failure_before_marker', marker)
                self._atomic(directory / 'failure.json', _json(marker), emergency=True)
                self._fault('stage_failure_before_state', marker)
                metadata = self._snapshot(_failure_state(exc, state_provider), emergency=True)
                self._space(len(metadata))
                self._atomic(directory / 'partial.json', metadata, emergency=True)
            except BaseException:
                pass
            finally:
                # Even a completely failed failure dump loses live continuation
                # privilege, so this same process cannot continue the open stage.
                self._poison(exc)

    @_operation()
    def guard(self):
        with self._locked():
            total, _, records, _ = self._validate()
            return {'total': total, 'completed_names': [r['name'] for r in records],
                    'complete': (self.root / 'completion.json').exists()}

    @property
    def total(self):
        """Verified committed numerical charge. Raises on every global blocker."""
        return self.guard()['total']

    @_operation(mutating=True)
    def enroll(self, plan):
        """Optionally freeze high-level plan metadata before the first call.

        Does not require impossible advance knowledge of dynamic branch names.
        Scientific fit/utility completeness remains a caller obligation.
        """
        with self._locked():
            _, _, records, _ = self._validate()
            if records or self._stage_mode or (self.root / 'completion.json').exists():
                raise Blocked('plan enrollment must precede calls')
            payload = _json({'cohort_sha256': self._cohort_hash, 'plan': _plain(plan)})
            path = self.root / 'plan.json'
            if path.exists():
                if self._bytes(path) != payload:
                    raise Blocked('cohort plan mismatch')
            else:
                self._atomic(path, payload)

    def _fault(self, point, context):
        if self.fault_hook is not None:
            self.fault_hook(point, copy.deepcopy(context))

    def _failure(self, directory, intent, exc, state_provider, returned_charge):
        """Best effort; never delete/resolve intent or hide the original error."""
        core = intent['core']
        lower = intent['completed_lower_bound']
        marker = {'schema': SCHEMA, 'core_sha256': intent['core_sha256'],
                  'name': core['name'], 'failure_class': type(exc).__name__, 'error': exception_summary(exc),
                  'completed_before': core['committed_before'], 'completed_lower_bound': lower,
                  'reserved': core['reserved'], 'unknown_inflight_residual_upper': core['reserved'] - lower,
                  'conservative_call_charge': core['reserved'],
                  'conservative_cohort_charge': core['committed_before'] + core['reserved'],
                  'returned_charge_if_known': returned_charge,
                  'work_status': 'lower bound plus conservative residual; not exact paid failure work',
                  'io_observed_before_failure_dump': self._failure_io()}
        try:
            self._fault('failure_before_marker', marker)
            self._atomic(directory / 'failure.json', _json(marker), emergency=True)
            self._fault('failure_before_state', marker)
            metadata = self._snapshot(_failure_state(exc, state_provider), emergency=True)
            self._space(len(metadata))
            self._atomic(directory / 'partial.json', metadata, emergency=True)
            self._fault('failure_after_state', marker)
        except BaseException:
            # Even failure serialization/STOP/disk/fsync failure leaves the durable
            # original intent (and possibly stronger failure/orphan evidence).
            pass

    @_operation(mutating=True)
    def call(self, name, reserved, request, fn, state_provider=lambda: {}):
        if not isinstance(name, str) or not name or len(name.encode('utf-8')) > 512:
            raise Blocked('call name must be a nonempty string of at most 512 characters')
        reserved = _integer(reserved, 'reserved')
        request = _plain(request)
        if len(_json(request)) > self.metadata_limit // 4:
            raise SerializationError('request metadata quota')
        with self._locked():
            call_io_start = self.observed_io()
            # Validate old evidence even when STOP/deadline prevents a new call.
            total, previous, records, plan_hash = self._validate(environment=False)
            if (self.root / 'completion.json').exists():
                raise Blocked('cohort already complete')
            if name in {row['name'] for row in records}:
                raise Blocked('duplicate call: no silent retry/reuse')
            if self._stage_mode and (self._live_stage is None or not name.startswith(self._live_stage[2] + '/')):
                raise Blocked('numerical call requires its live enrolled stage prefix')
            try:
                self._environment()
            except Stop as exc:
                context = {'schema': SCHEMA, 'name': name, 'request': request,
                           'reserved': reserved, 'completed_before': total, 'numerical_work_started': False,
                           'completed_lower_bound': 0, 'unknown_inflight_residual_upper': 0,
                           'failure_class': type(exc).__name__, 'error': exception_summary(exc)}
                # Global root blocker, even if the operator later removes STOP.
                try:
                    self._atomic(self.root / 'admission_failure.json', _json(context), emergency=True)
                except BaseException:
                    pass
                raise
            if total + reserved > self.cap:
                raise BudgetExceeded('cannot reserve whole call; fn was not invoked')
            if len(records) >= self.max_calls:
                raise Blocked('call member quota before write')
            metadata = self._snapshot(state_provider())
            seq = len(records) + 1
            core = {'schema': SCHEMA, 'sequence': seq, 'name': name, 'request': request,
                    'stage': self._live_stage[2] if self._live_stage else None,
                    'request_sha256': self._hash(_json(request)), 'reserved': reserved,
                    'committed_before': total, 'cohort_sha256': self._cohort_hash,
                    'plan_sha256': plan_hash, 'sources_sha256': self._sources_hash,
                    'config_sha256': self._config_hash, 'previous_closed_intent_sha256': previous,
                    'before': {'json': self._hash(metadata)}}
            intent = {'core': core, 'core_sha256': self._hash(_json(core)),
                      'phase': 'open', 'completed_lower_bound': 0}
            directory = self.root / 'calls' / f'{seq:08d}_{_digest(name.encode())[:16]}'
            # Include all known initial blobs plus a small failure marker allowance.
            self._space(len(metadata) + len(_json(intent)) + 8192)
            self._environment()
            returned_charge = None
            try:
                registry, _ = self._read(self.root / 'registry.json')
                registry['entries'].append({'sequence': seq, 'name': name, 'core_sha256': intent['core_sha256']})
                # A separate durable admission list also detects deletion of an
                # entire last call directory. A crash in this gap blocks restart.
                self._atomic(self.root / 'registry.json', _json(registry))
                directory.mkdir()
                self._sync_dir(directory)
                self._sync_dir(directory.parent)
                self._atomic(directory / 'intent.json', _json(intent))
                self._atomic(directory / 'before.json', metadata)
                context = {'name': name, 'sequence': seq, 'reserved': reserved}
                self._fault('before_call', context)
                self._environment()
                self._check_sources()

                def progress(completed):
                    self._access(mutating=True)
                    completed = _integer(completed, 'progress')
                    if not intent['completed_lower_bound'] <= completed <= reserved:
                        raise Blocked('progress must be monotone and within reservation')
                    intent['completed_lower_bound'] = completed
                    self._atomic(directory / 'intent.json', _json(intent))
                    self._fault('mid_call', {**context, 'completed_lower_bound': completed})
                    self._environment()
                    self._check_sources()

                self._access(mutating=True)
                value, charge = fn(progress)
                self._access(mutating=True)  # A caught nested failure cannot resume execution.
                returned_charge = _integer(charge, 'actual_charge')
                if not intent['completed_lower_bound'] <= returned_charge <= reserved:
                    raise Blocked('actual charge is below progress or above reservation')
                intent['completed_lower_bound'] = returned_charge
                self._atomic(directory / 'intent.json', _json(intent))
                self._fault('after_call_before_output', context)
                self._environment()
                self._check_sources()
                out_metadata = self._snapshot({'value': value, 'state': state_provider()})
                self._space(len(out_metadata) + 8192)
                self._atomic(directory / 'output.json', out_metadata)
                self._fault('before_receipt', context)
                new_refs = collect_references(json.loads(metadata), self.pool.limits) + collect_references(json.loads(out_metadata), self.pool.limits)
                self.pool.validate_tail(self._pool_view, self._validated_refs + new_refs)
                receipt = {'schema': SCHEMA, 'core_sha256': intent['core_sha256'], 'name': name,
                           'sequence': seq, 'actual_charge': returned_charge,
                           'completed_before': total, 'completed_after': total + returned_charge,
                           'output': {'json': self._hash(out_metadata)},
                           'io_call_delta_through_before_receipt': {key: value - call_io_start[key] for key, value in self.observed_io().items()},
                           'io_observed_through_before_receipt': self.observed_io(),
                           'io_scope': 'cumulative this process; excludes this receipt and subsequent close/fsync/validation; not numerical proxy work'}
                receipt_bytes = _json(receipt)
                self._atomic(directory / 'receipt.json', receipt_bytes)
                self._fault('after_receipt_before_close', context)
                intent['phase'] = 'closed'
                intent['receipt_sha256'] = self._hash(receipt_bytes)
                self._atomic(directory / 'intent.json', _json(intent))
                self._validate(prefix=records)
                return value
            except BaseException as exc:
                self._poison(exc)
                try:
                    self._failure(directory, intent, exc, state_provider, returned_charge)
                except BaseException:
                    pass
                if isinstance(exc, JournalError):
                    raise
                raise CallFailed(f'{name} failed: '+exception_summary(exc,2048)) from exc

    @_operation()
    def load(self, name):
        """Read a complete value/state only after the global cohort guard."""
        with self._locked():
            _, _, records, _ = self._validate()
            if self._live_stage is not None and not str(name).startswith(self._live_stage[2] + '/'):
                raise Blocked('load outside the active stage prefix')
            for row in records:
                if row['name'] == name:
                    return self._bundle(row['directory'], 'output', row['receipt']['output'])
            raise Blocked('no complete call named ' + str(name))

    @_operation(mutating=True)
    def complete(self, required_calls=()):
        """Close enrollment after caller-owned scientific completeness checks."""
        required = list(required_calls)
        if not all(isinstance(name, str) for name in required) or len(set(required)) != len(required):
            raise Blocked('required_calls must contain unique names')
        with self._locked():
            self._check_sources(force=True)
            total, previous, records, plan_hash = self._validate()
            if self._live_stage is not None:
                raise Blocked('unfinished stage prevents cohort completion')
            receipts = {r['name']: r['receipt_sha256'] for r in records}
            if not set(required).issubset(receipts):
                raise Blocked('required terminal fit/utility receipt is missing')
            path = self.root / 'completion.json'
            if path.exists():
                old, _ = self._read(path)
                if old['required_calls'] != required:
                    raise Blocked('completion requirements changed')
                return old
            completion = {'schema': SCHEMA, 'cohort_sha256': self._cohort_hash,
                          'plan_sha256': plan_hash, 'last_closed_intent_sha256': previous,
                          'registry_sha256': self._hash(self._bytes(self.root / 'registry.json')),
                          'stage_registry_sha256': self._hash(self._bytes(self.root / 'stage_registry.json')),
                          'receipts': receipts, 'required_calls': required, 'total': total,
                          'io_observed_before_completion': self.observed_io()}
            self._atomic(path, _json(completion))
            self._validate(prefix=records)
            return copy.deepcopy(completion)

    @_operation(audit=True)
    def audit_snapshot(self):
        """Fresh evidence for a bound validator, never a normal scientific load."""
        with self._locked():
            total, _, records, _ = self._validate(environment=False)
            path = self.root / 'completion.json'
            completion = self._read(path)[0] if path.exists() else None
            return {'complete': completion is not None, 'total': total,
                    'records': copy.deepcopy(records), 'stages': copy.deepcopy(self._validated_stages),
                    'completion': copy.deepcopy(completion), 'identity': copy.deepcopy(self._identity)}

    @_operation(audit=True)
    def audit_load(self, name):
        with self._locked():
            _, _, records, _ = self._validate(environment=False)
            for row in records:
                if row['name'] == name:
                    return self._bundle(row['directory'], 'output', row['receipt']['output'])
            raise Blocked('no complete evidence call named ' + str(name))

    @_operation(audit=True)
    def audit_status(self):
        """An error is inspectable evidence, never an acceptance verdict."""
        try:
            snapshot = self.audit_snapshot()
            return {'validation_ok': True, 'complete': snapshot['complete'],
                    'total': snapshot['total'], 'scientific_use_authorized': False}
        except Exception as exc:
            return {'validation_ok': False, 'error_class': type(exc).__name__,
                    'error': exception_summary(exc), 'scientific_use_authorized': False}
