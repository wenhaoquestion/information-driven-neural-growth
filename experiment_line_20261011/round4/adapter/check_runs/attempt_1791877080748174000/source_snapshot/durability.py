"""Durable, fail-closed synthetic cohort journal; no learner or dataset imports.

The caller owns scientific completeness and numerical finite checks. This module
owns pre-call reservations, full snapshots, crash evidence, and cohort integrity.
No call is automatically retried, including a call with a verified old receipt.
"""
from contextlib import contextmanager
from pathlib import Path
import copy
import fcntl
import hashlib
import io
import json
import math
import os
import tempfile
import time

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
SCHEMA = 1


def _integer(value, name):
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, (int, np.integer)) or value < 0:
        raise Blocked(f'{name} must be a nonnegative integer')
    return int(value)


def _json(value):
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


def _pack(value):
    """Encode every container with a tag; array-like user dicts cannot collide.

    Object arrays are forbidden. Nonfinite numeric payloads are preserved so
    failure snapshots can retain the actual bad state, never silently sanitize it.
    """
    arrays = {}
    copied = 0

    def encode(item):
        nonlocal copied
        if isinstance(item, (np.ndarray, np.generic)):
            array = np.asarray(item)
            if array.dtype.hasobject or array.dtype.fields is not None:
                raise SerializationError('object/structured arrays are unsupported')
            key = 'a' + str(len(arrays))
            arrays[key] = array.copy()
            copied += array.nbytes
            return {'t': 'scalar' if isinstance(item, np.generic) else 'array',
                    'key': key, 'dtype': array.dtype.str, 'shape': list(array.shape)}
        if item is None or isinstance(item, (str, bool, int)):
            return {'t': 'atom', 'v': item}
        if isinstance(item, float):
            if math.isfinite(item):
                return {'t': 'atom', 'v': item}
            return {'t': 'special_float', 'v': 'nan' if math.isnan(item) else ('inf' if item > 0 else '-inf')}
        if isinstance(item, dict):
            if not all(isinstance(key, str) for key in item):
                raise SerializationError('snapshot dictionary keys must be strings')
            return {'t': 'dict', 'v': [[key, encode(item[key])] for key in sorted(item)]}
        if isinstance(item, (list, tuple)):
            return {'t': 'tuple' if isinstance(item, tuple) else 'list', 'v': [encode(x) for x in item]}
        raise SerializationError('unsupported snapshot type: ' + type(item).__name__)

    tree = encode(value)
    buffer = io.BytesIO()
    # np.savez has no allow_pickle argument. Reject object dtype above; the reader
    # always sets allow_pickle=False. No executable object deserialization exists.
    np.savez(buffer, **arrays)
    return _json({'schema': SCHEMA, 'tree': tree}), buffer.getvalue(), copied


def _unpack(metadata, payload):
    try:
        record = json.loads(metadata, parse_constant=_reject_constant, object_pairs_hook=_pairs)
        if record['schema'] != SCHEMA:
            raise ValueError('unknown bundle schema')
        used = set()
        with np.load(io.BytesIO(payload), allow_pickle=False) as archive:
            def decode(node):
                kind = node['t']
                if kind == 'atom':
                    value = node['v']
                    if value is not None and not isinstance(value, (str, bool, int, float)):
                        raise ValueError('invalid atom')
                    return value
                if kind == 'special_float':
                    return {'nan': float('nan'), 'inf': float('inf'), '-inf': -float('inf')}[node['v']]
                if kind in ('array', 'scalar'):
                    key = node['key']
                    if key in used:
                        raise ValueError('duplicate array reference')
                    used.add(key)
                    value = archive[key]
                    if value.dtype.hasobject or value.dtype.fields is not None or value.dtype.str != node['dtype'] or list(value.shape) != node['shape']:
                        raise ValueError('array metadata mismatch')
                    if kind == 'scalar':
                        if value.shape != ():
                            raise ValueError('scalar shape mismatch')
                        return value[()]
                    return value.copy()
                if kind == 'dict':
                    pairs = node['v']
                    if not all(isinstance(key, str) for key, _ in pairs) or len({key for key, _ in pairs}) != len(pairs):
                        raise ValueError('invalid dictionary keys')
                    return {key: decode(val) for key, val in pairs}
                if kind in ('list', 'tuple'):
                    values = [decode(x) for x in node['v']]
                    return tuple(values) if kind == 'tuple' else values
                raise ValueError('unknown snapshot tag')
            result = decode(record['tree'])
            if used != set(archive.files):
                raise ValueError('unreferenced array in archive')
            return result
    except Exception as exc:
        raise SerializationError('invalid JSON/NPZ snapshot') from exc


class Journal:
    """One root is one cohort, including fits, stages, and subsequent utilities.

    ``sources`` maps existing source file paths to expected SHA256 hex digests.
    ``progress(n)`` records cumulative completed work within one call. ``fn``
    returns (value, actual_charge); ``call`` returns value after durable closure.
    Deadline is persisted cohort lifetime and cooperative, not signal preemption.
    """

    def __init__(self, root, sources, config, *, control_dir=DEFAULT_CONTROL,
                 cap, storage_limit=256 * 1024**2, deadline_seconds=300, fault_hook=None):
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
        if not isinstance(sources, dict) or not isinstance(self.config, dict):
            raise Blocked('sources and config must be dictionaries')
        self.sources = {}
        for key, value in sources.items():
            if not isinstance(key, (str, os.PathLike)) or not isinstance(value, str) or len(value) != 64 or any(x not in '0123456789abcdef' for x in value):
                raise Blocked('sources must map file paths to lowercase SHA256')
            path = str(Path(key).resolve())
            if path in self.sources:
                raise Blocked('duplicate canonical source path')
            self.sources[path] = value
        self.fault_hook = fault_hook
        self._active = False
        self._live_stage = None
        self._stage_mode = False
        self._validated_stages = {}
        # Exact-content successful schema checks only; never retain array values.
        # Every guard still reads and hashes both entire blobs before consulting it.
        self._bundle_schema_cache = {}
        self._known_file_bytes = None
        self._known_size_bytes = None
        self._deadline_at = float('inf')
        self._expires_monotonic = float('inf')
        self.io = {'read_bytes': 0, 'hashed_bytes': 0, 'written_bytes': 0,
                   'snapshot_array_bytes': 0, 'serialization_seconds': 0.0,
                   'validation_seconds': 0.0, 'fsync_calls': 0}
        self._identity = {'schema': SCHEMA, 'root': str(self.root), 'sources': self.sources,
                          'config': self.config, 'cap': self.cap, 'storage_limit': self.storage_limit,
                          'deadline_seconds': self.deadline_seconds, 'control_dir': str(self.control_dir)}
        self._sources_hash = _digest(_json(self.sources))
        self._config_hash = _digest(_json(self.config))
        self._environment()
        self._check_sources()
        for parent in self.root.parents:
            if (parent / 'cohort.json').exists():
                raise Blocked('nested cohort would bypass a parent journal')
        self.root.mkdir(parents=True, exist_ok=True)
        with self._locked():
            path = self.root / 'cohort.json'
            if not path.exists():
                if set(p.name for p in self.root.iterdir()) != {'.journal.lock'}:
                    raise Blocked('nonempty unenrolled root; preserve orphan evidence')
                now = time.time()
                self._atomic(path, _json({'identity': self._identity, 'created_epoch': now,
                                         'deadline_epoch': now + self.deadline_seconds}))
                self._atomic(self.root / 'registry.json', _json({'schema': SCHEMA, 'entries': []}))
                self._atomic(self.root / 'stage_registry.json', _json({'schema': SCHEMA, 'entries': []}))
                (self.root / 'calls').mkdir()
                (self.root / 'stages').mkdir()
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
            self._validate()

    def _environment(self):
        if (self.control_dir / 'STOP.json').exists():
            raise Stop('STOP.json is present')
        try:
            control = json.loads((self.control_dir / 'CONTROL.json').read_bytes())
        except Exception as exc:
            raise Stop('CONTROL.json missing or unreadable') from exc
        if control.get('mode') != 'active' or control.get('round') != 'round04':
            raise Stop('CONTROL is not active round04')
        if time.time() >= self._deadline_at or time.monotonic() >= self._expires_monotonic:
            raise Deadline('persisted cohort deadline reached')

    def _check_sources(self):
        for name, expected in self.sources.items():
            path = Path(name)
            if not path.is_file() or path.is_symlink() or self._hash(self._bytes(path)) != expected:
                raise Blocked('source bytes changed or missing: ' + name)

    @contextmanager
    def _locked(self):
        if self._active:
            raise Blocked('nested/reentrant Journal operation')
        path = self.root / '.journal.lock'
        if path.is_symlink():
            raise Blocked('symlink journal lock')
        fd = os.open(path, os.O_CREAT | os.O_RDWR | getattr(os, 'O_NOFOLLOW', 0), 0o600)
        try:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as exc:
                raise Blocked('cohort is active in another caller') from exc
            self._active = True
            # One fresh directory scan per exclusive public operation. Own atomic
            # writes below keep exact temporary/replacement byte accounting.
            self._refresh_size()
            yield
        finally:
            self._active = False
            self._known_file_bytes = None
            self._known_size_bytes = None
            os.close(fd)

    def _bytes(self, path):
        if path.is_symlink() or not path.is_file():
            raise Blocked('missing/nonregular artifact: ' + str(path))
        payload = path.read_bytes()
        self.io['read_bytes'] += len(payload)
        return payload

    def _hash(self, payload):
        self.io['hashed_bytes'] += len(payload)
        return _digest(payload)

    def _read(self, path):
        payload = self._bytes(path)
        try:
            return json.loads(payload, parse_constant=_reject_constant, object_pairs_hook=_pairs), payload
        except Exception as exc:
            raise Blocked('corrupt JSON: ' + str(path)) from exc

    def _refresh_size(self):
        """Fresh stat sizes, using DirEntry metadata instead of repeated rglob.

        No filesystem size/stat result survives the exclusive operation. A write
        exception invalidates this map, forcing a new scan before emergency IO.
        The exclusive-writer contract forbids callback/external artifact writes.
        """
        files = {}
        stack = [str(self.root)]
        while stack:
            with os.scandir(stack.pop()) as entries:
                for entry in entries:
                    if entry.is_symlink():
                        raise Blocked('symlink artifact')
                    if entry.is_dir(follow_symlinks=False):
                        stack.append(entry.path)
                    elif entry.is_file(follow_symlinks=False):
                        files[entry.path] = entry.stat(follow_symlinks=False).st_size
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
        try:
            os.fsync(fd)
            self.io['fsync_calls'] += 1
        finally:
            os.close(fd)

    def _atomic(self, path, payload, *, emergency=False):
        # Always inspect STOP/control/deadline before a save. Emergency writes may
        # preserve failure evidence under Stop/Deadline; they never run a learner.
        try:
            self._environment()
        except Stop:
            if not emergency:
                raise
        self._space(len(payload))
        destination = str(path)
        old_bytes = self._known_file_bytes.get(destination, 0)
        try:
            with tempfile.NamedTemporaryFile(dir=path.parent, prefix='.' + path.name + '.', suffix='.tmp', delete=False) as handle:
                temporary = handle.name
                written = handle.write(payload)
                if written != len(payload):
                    raise OSError('short atomic write')
                handle.flush()
                os.fsync(handle.fileno())
                self.io['fsync_calls'] += 1
                self.io['written_bytes'] += len(payload)
            self._known_file_bytes[temporary] = len(payload)
            self._known_size_bytes += len(payload)
            # Both old target and complete temporary coexist at this point.
            self._space()
            os.replace(temporary, path)
            del self._known_file_bytes[temporary]
            self._known_file_bytes[destination] = len(payload)
            self._known_size_bytes -= old_bytes
            self._sync_dir(path.parent)
            self._space()
        except BaseException:
            # A short write, replace or fsync failure can leave partial/temporary
            # evidence. Re-scan its actual bytes before any failure dump write.
            self._known_file_bytes = None
            self._known_size_bytes = None
            raise

    def _snapshot(self, value):
        start = time.perf_counter()
        metadata, payload, copied = _pack(value)
        self.io['snapshot_array_bytes'] += copied
        self.io['serialization_seconds'] += time.perf_counter() - start
        return metadata, payload

    def _checked_bundle_bytes(self, directory, stem, hashes):
        metadata = self._bytes(directory / (stem + '.json'))
        payload = self._bytes(directory / (stem + '.npz'))
        if self._hash(metadata) != hashes['json'] or self._hash(payload) != hashes['npz']:
            raise Blocked('snapshot byte hash mismatch: ' + stem)
        return metadata, payload

    def _verify_bundle(self, directory, stem, hashes, *, output=False):
        metadata, payload = self._checked_bundle_bytes(directory, stem, hashes)
        key = (hashes['json'], hashes['npz'])
        summary = self._bundle_schema_cache.get(key)
        if summary is None:
            value = _unpack(metadata, payload)
            summary = (type(value).__name__, isinstance(value, dict) and set(value) == {'value', 'state'})
            self._bundle_schema_cache[key] = summary
        if output and not summary[1]:
            raise Blocked('invalid output envelope')

    def _bundle(self, directory, stem, hashes):
        # Explicit reads always return a fresh decode, never a cached mutable value.
        metadata, payload = self._checked_bundle_bytes(directory, stem, hashes)
        return _unpack(metadata, payload)

    def _validate(self, *, environment=True):
        start = time.perf_counter()
        try:
            if environment:
                self._environment()
            self._check_sources()
            self._space()
            allowed = {'.journal.lock', 'cohort.json', 'registry.json', 'calls', 'stage_registry.json',
                       'stages', 'plan.json', 'completion.json'}
            if any(p.name not in allowed for p in self.root.iterdir()):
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
            calls = self.root / 'calls'
            if not calls.is_dir() or calls.is_symlink():
                raise Blocked('missing calls directory')
            registry, registry_bytes = self._read(self.root / 'registry.json')
            if registry['schema'] != SCHEMA or not isinstance(registry['entries'], list):
                raise Blocked('invalid append-only admission registry')
            directories = sorted(calls.iterdir())
            if len(registry['entries']) != len(directories):
                raise Blocked('registered call missing or orphan call directory')
            total, previous, records, names = 0, self._cohort_hash, [], set()
            for seq, directory in enumerate(directories, 1):
                if not directory.is_dir() or directory.is_symlink():
                    raise Blocked('orphan call artifact')
                if any(p.name.startswith('failure') or p.name.startswith('partial') for p in directory.iterdir()):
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
                expected_files = {'intent.json', 'before.json', 'before.npz', 'output.json', 'output.npz', 'receipt.json'}
                if {p.name for p in directory.iterdir()} != expected_files:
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
                                'receipt_sha256': self._hash(raw_receipt)})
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
        directories = sorted(parent.iterdir())
        if len(directories) != len(registry['entries']):
            raise Blocked('missing registered stage or orphan stage directory')
        self._stage_mode = bool(directories)
        completed, seen, previous = {}, set(), self._cohort_hash
        assigned = set()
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
            before = sum(r['receipt']['actual_charge'] for r in records[:first - 1])
            if core['committed_before'] != before:
                raise Blocked('stage starting charge mismatch')
            stage_rows = [r for r in records if r['core'].get('stage') == name]
            indices = [r['core']['sequence'] for r in stage_rows]
            if indices and indices != list(range(first, first + len(indices))):
                raise Blocked('stage numerical calls are not contiguous')
            if any(not r['name'].startswith(name + '/') for r in stage_rows):
                raise Blocked('numerical call escaped its stage prefix')
            assigned.update(indices)
            files = {p.name for p in directory.iterdir()}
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
    def completed_stages(self):
        self.guard()
        return copy.deepcopy(self._validated_stages)

    def begin_stage(self, name, request):
        """Durably open one fit/utility stage before any initialization operation."""
        if not isinstance(name, str) or not name or len(name) > 512:
            raise Blocked('invalid stage name')
        request = _plain(request)
        with self._locked():
            total, _, records, plan_hash = self._validate()
            if self._live_stage is not None or (self.root / 'completion.json').exists():
                raise Blocked('another stage is open or cohort complete')
            if name in self._validated_stages:
                raise Blocked('stage already completed; no automatic retry')
            registry, _ = self._read(self.root / 'stage_registry.json')
            seq = len(registry['entries']) + 1
            previous = self._cohort_hash
            if seq > 1:
                last_directory = sorted((self.root / 'stages').iterdir())[-1]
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
            self._sync_dir(directory.parent)
            self._atomic(directory / 'intent.json', _json(intent))
            self._live_stage = (directory.name, intent['core_sha256'], name)
            self._validate()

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
                self._validate()
                return copy.deepcopy(receipt)
            except BaseException as exc:
                self._live_stage = None
                try:
                    self._atomic(directory / 'failure.json', _json({
                        'name': name, 'core_sha256': intent['core_sha256'],
                        'failure_class': type(exc).__name__,
                        'work_status': 'stage close failed; retain all numerical receipts and stage intent'}), emergency=True)
                except BaseException:
                    pass
                raise

    def fail_stage(self, exc, state_provider=lambda: {}):
        """Latch an engine exception between calls; keep its original open intent.

        Call in the engine's outer except clause, then re-raise the original error.
        Unknown in-flight *numerical* work is already reserved in a failed call;
        unwrapped mutable/numerical work is forbidden by this interface.
        """
        with self._locked():
            if self._live_stage is None:
                raise Blocked('no live stage to fail')
            directory = self.root / 'stages' / self._live_stage[0]
            marker = {'schema': SCHEMA, 'name': self._live_stage[2], 'core_sha256': self._live_stage[1],
                      'failure_class': type(exc).__name__, 'error': str(exc),
                      'work_status': 'consult all numerical call intents/receipts; no exact failure total inferred'}
            try:
                self._fault('stage_failure_before_marker', marker)
                self._atomic(directory / 'failure.json', _json(marker), emergency=True)
                self._fault('stage_failure_before_state', marker)
                metadata, payload = self._snapshot(_failure_state(exc, state_provider))
                self._space(len(metadata) + len(payload))
                self._atomic(directory / 'partial.npz', payload, emergency=True)
                self._atomic(directory / 'partial.json', metadata, emergency=True)
            except BaseException:
                pass
            finally:
                # Even a completely failed failure dump loses live continuation
                # privilege, so this same process cannot continue the open stage.
                self._live_stage = None

    def guard(self):
        with self._locked():
            total, _, records, _ = self._validate()
            return {'total': total, 'completed_names': [r['name'] for r in records],
                    'complete': (self.root / 'completion.json').exists()}

    @property
    def total(self):
        """Verified committed numerical charge. Raises on every global blocker."""
        return self.guard()['total']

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
                  'name': core['name'], 'failure_class': type(exc).__name__, 'error': str(exc),
                  'completed_before': core['committed_before'], 'completed_lower_bound': lower,
                  'reserved': core['reserved'], 'unknown_inflight_residual_upper': core['reserved'] - lower,
                  'conservative_call_charge': core['reserved'],
                  'conservative_cohort_charge': core['committed_before'] + core['reserved'],
                  'returned_charge_if_known': returned_charge,
                  'work_status': 'lower bound plus conservative residual; not exact paid failure work',
                  'io_observed_before_failure_dump': copy.deepcopy(self.io)}
        try:
            self._fault('failure_before_marker', marker)
            self._atomic(directory / 'failure.json', _json(marker), emergency=True)
            self._fault('failure_before_state', marker)
            metadata, payload = self._snapshot(_failure_state(exc, state_provider))
            self._space(len(metadata) + len(payload))
            self._atomic(directory / 'partial.npz', payload, emergency=True)
            self._atomic(directory / 'partial.json', metadata, emergency=True)
            self._fault('failure_after_state', marker)
        except BaseException:
            # Even failure serialization/STOP/disk/fsync failure leaves the durable
            # original intent (and possibly stronger failure/orphan evidence).
            pass

    def call(self, name, reserved, request, fn, state_provider=lambda: {}):
        if not isinstance(name, str) or not name or len(name) > 512:
            raise Blocked('call name must be a nonempty string of at most 512 characters')
        reserved = _integer(reserved, 'reserved')
        request = _plain(request)
        with self._locked():
            call_io_start = copy.deepcopy(self.io)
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
                           'failure_class': type(exc).__name__, 'error': str(exc)}
                # Global root blocker, even if the operator later removes STOP.
                try:
                    self._atomic(self.root / 'admission_failure.json', _json(context), emergency=True)
                except BaseException:
                    pass
                raise
            if total + reserved > self.cap:
                raise BudgetExceeded('cannot reserve whole call; fn was not invoked')
            metadata, payload = self._snapshot(state_provider())
            seq = len(records) + 1
            core = {'schema': SCHEMA, 'sequence': seq, 'name': name, 'request': request,
                    'stage': self._live_stage[2] if self._live_stage else None,
                    'request_sha256': self._hash(_json(request)), 'reserved': reserved,
                    'committed_before': total, 'cohort_sha256': self._cohort_hash,
                    'plan_sha256': plan_hash, 'sources_sha256': self._sources_hash,
                    'config_sha256': self._config_hash, 'previous_closed_intent_sha256': previous,
                    'before': {'json': self._hash(metadata), 'npz': self._hash(payload)}}
            intent = {'core': core, 'core_sha256': self._hash(_json(core)),
                      'phase': 'open', 'completed_lower_bound': 0}
            directory = self.root / 'calls' / f'{seq:08d}_{_digest(name.encode())[:16]}'
            # Include all known initial blobs plus a small failure marker allowance.
            self._space(len(metadata) + len(payload) + len(_json(intent)) + 8192)
            self._environment()
            returned_charge = None
            try:
                registry, _ = self._read(self.root / 'registry.json')
                registry['entries'].append({'sequence': seq, 'name': name, 'core_sha256': intent['core_sha256']})
                # A separate durable admission list also detects deletion of an
                # entire last call directory. A crash in this gap blocks restart.
                self._atomic(self.root / 'registry.json', _json(registry))
                directory.mkdir()
                self._sync_dir(directory.parent)
                self._atomic(directory / 'intent.json', _json(intent))
                self._atomic(directory / 'before.npz', payload)
                self._atomic(directory / 'before.json', metadata)
                context = {'name': name, 'sequence': seq, 'reserved': reserved}
                self._fault('before_call', context)
                self._environment()
                self._check_sources()

                def progress(completed):
                    completed = _integer(completed, 'progress')
                    if not intent['completed_lower_bound'] <= completed <= reserved:
                        raise Blocked('progress must be monotone and within reservation')
                    intent['completed_lower_bound'] = completed
                    self._atomic(directory / 'intent.json', _json(intent))
                    self._fault('mid_call', {**context, 'completed_lower_bound': completed})
                    self._environment()
                    self._check_sources()

                value, charge = fn(progress)
                returned_charge = _integer(charge, 'actual_charge')
                if not intent['completed_lower_bound'] <= returned_charge <= reserved:
                    raise Blocked('actual charge is below progress or above reservation')
                intent['completed_lower_bound'] = returned_charge
                self._atomic(directory / 'intent.json', _json(intent))
                self._fault('after_call_before_output', context)
                self._environment()
                self._check_sources()
                out_metadata, out_payload = self._snapshot({'value': value, 'state': state_provider()})
                self._space(len(out_metadata) + len(out_payload) + 8192)
                self._atomic(directory / 'output.npz', out_payload)
                self._atomic(directory / 'output.json', out_metadata)
                self._fault('before_receipt', context)
                receipt = {'schema': SCHEMA, 'core_sha256': intent['core_sha256'], 'name': name,
                           'sequence': seq, 'actual_charge': returned_charge,
                           'completed_before': total, 'completed_after': total + returned_charge,
                           'output': {'json': self._hash(out_metadata), 'npz': self._hash(out_payload)},
                           'io_call_delta_through_before_receipt': {key: value - call_io_start[key] for key, value in self.io.items()},
                           'io_observed_through_before_receipt': copy.deepcopy(self.io),
                           'io_scope': 'cumulative this process; excludes this receipt and subsequent close/fsync/validation; not numerical proxy work'}
                receipt_bytes = _json(receipt)
                self._atomic(directory / 'receipt.json', receipt_bytes)
                self._fault('after_receipt_before_close', context)
                intent['phase'] = 'closed'
                intent['receipt_sha256'] = self._hash(receipt_bytes)
                self._atomic(directory / 'intent.json', _json(intent))
                self._validate()
                return value
            except BaseException as exc:
                try:
                    self._failure(directory, intent, exc, state_provider, returned_charge)
                except BaseException:
                    pass
                if isinstance(exc, JournalError):
                    raise
                raise CallFailed(f'{name} failed: {type(exc).__name__}: {exc}') from exc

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

    def complete(self, required_calls=()):
        """Close enrollment after caller-owned scientific completeness checks."""
        required = list(required_calls)
        if not all(isinstance(name, str) for name in required) or len(set(required)) != len(required):
            raise Blocked('required_calls must contain unique names')
        with self._locked():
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
                          'io_observed_before_completion': copy.deepcopy(self.io)}
            self._atomic(path, _json(completion))
            self._validate()
            return copy.deepcopy(completion)
