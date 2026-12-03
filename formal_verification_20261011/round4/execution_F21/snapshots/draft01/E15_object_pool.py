"""Cohort-local typed-array CAS with the R04-E05 snapshot-summary proposal.

Persisted bytes retain the v2 format; see SOURCE_CACHE_DESIGN.md.

The owner supplies an exclusive operation and checks the full retained reference
set. Public strict guards never trust a preceding guard's hashes. No learner,
legacy journal, dataset, or numerical kernel is imported here.
"""
from dataclasses import asdict, dataclass
from collections import OrderedDict
from pathlib import Path
import copy
import hashlib
import json
import math
import os
import stat
import struct

import numpy as np


class PoolError(RuntimeError):
    pass


class PoolCorrupt(PoolError):
    pass


class PoolQuota(PoolError):
    pass


class PoolReference(PoolError):
    pass


@dataclass(frozen=True)
class Limits:
    max_objects: int = 8192
    max_array_bytes: int = 8 * 1024**2
    max_blob_bytes: int = 96 * 1024**2
    max_admission_bytes: int = 16 * 1024**2
    max_record_bytes: int = 16 * 1024
    max_tree_bytes: int = 1024**2
    max_metadata_bytes: int = 512 * 1024
    max_members: int = 4096
    max_nodes: int = 32768
    max_depth: int = 32
    max_key_utf8_bytes: int = 256
    max_string_utf8_bytes: int = 16384
    max_path_bytes: int = 4096
    max_dtype_bytes: int = 16
    max_ndim: int = 8
    max_dim: int = 2**31 - 1
    max_guard_references: int = 1048576
    max_int_bits: int = 256

    def __post_init__(self):
        for name, value in asdict(self).items():
            if type(value) is not int or value < 0:
                raise PoolQuota('Invalid nonnegative integer limit: ' + name)


_DOMAIN = b'R04-E04-TYPED-ARRAY-v2\0'
_FILES = frozenset(('FORMAT.json', 'objects.pack', 'admissions.jsonl'))
_COUNTERS = ('read_bytes', 'hashed_bytes', 'written_bytes', 'opens', 'stats',
             'fsync_calls', 'directory_scans', 'entry_type_checks',
             'strict_guards', 'unique_objects_hashed', 'object_bytes_hashed',
             'encoded_objects_hashed', 'encoded_array_bytes', 'new_objects',
             'reused_objects', 'detached_array_bytes', 'retained_bytes',
             'max_retained_bytes', 'append_peak_bytes', 'temporary_peak_bytes',
             'snapshot_metadata_hash_bytes', 'metadata_cache_hits',
             'metadata_cache_misses', 'metadata_cache_parses', 'snapshot_schema_walks',
             'metadata_cache_evictions', 'metadata_cache_oversize',
             'metadata_cache_entries', 'metadata_cache_ref_slots')

# In-memory policy only; persisted v2 byte format and Limits are unchanged.
SNAPSHOT_CACHE_DOMAIN = 'R04-E05-SNAPSHOT-SUMMARY-v1'
SNAPSHOT_CACHE_MAX_ENTRIES = 2 * 6400
SNAPSHOT_CACHE_MAX_REF_SLOTS = 1048576


def _canonical(value):
    try:
        return json.dumps(value, sort_keys=True, separators=(',', ':'),
                          ensure_ascii=False, allow_nan=False).encode('utf-8')
    except (TypeError, ValueError, UnicodeError, RecursionError) as exc:
        raise PoolCorrupt('Invalid canonical JSON metadata') from exc


def _pairs(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise PoolCorrupt('Duplicate JSON key')
        out[key] = value
    return out


def _parse(raw):
    try:
        result = json.loads(raw.decode('utf-8'), object_pairs_hook=_pairs,
                            parse_constant=lambda value: (_ for _ in ()).throw(
                                PoolCorrupt('Nonfinite JSON token')))
    except (ValueError, UnicodeError, RecursionError) as exc:
        raise PoolCorrupt('Malformed JSON') from exc
    if _canonical(result) != raw:
        raise PoolCorrupt('Noncanonical JSON')
    return result


def _keys(value, expected):
    if type(value) is not dict or set(value) != set(expected):
        raise PoolCorrupt('Unexpected metadata fields')


def _integer(value, maximum, label):
    if type(value) is not int or value < 0 or value > maximum:
        raise PoolQuota('Invalid or excessive ' + label)
    return value


def _hex(value):
    if type(value) is not str or len(value) != 64 or any(c not in '0123456789abcdef' for c in value):
        raise PoolCorrupt('Invalid SHA256 spelling')
    return value


def _text(value, bound, label):
    if type(value) is not str:
        raise PoolCorrupt('Non-string ' + label)
    try:
        size = len(value.encode('utf-8'))
    except UnicodeError as exc:
        raise PoolCorrupt('Invalid UTF-8 ' + label) from exc
    if size > bound:
        raise PoolQuota(label + ' limit exceeded')
    return value


def _header(value, limits):
    _keys(value, ('dtype', 'shape', 'order', 'nbytes'))
    dtype_text = _text(value['dtype'], limits.max_dtype_bytes, 'dtype')
    try:
        dtype = np.dtype(dtype_text)
    except (TypeError, ValueError) as exc:
        raise PoolCorrupt('Invalid dtype') from exc
    if (dtype.str != dtype_text or dtype.fields is not None or dtype.subdtype is not None
            or dtype.kind not in 'biufcSU' or dtype.hasobject or dtype.itemsize <= 0):
        raise PoolCorrupt('Unsupported or noncanonical primitive dtype')
    shape = value['shape']
    if type(shape) is not list or len(shape) > limits.max_ndim:
        raise PoolQuota('Invalid or excessive rank')
    elements = 1
    for dim in shape:
        elements *= _integer(dim, limits.max_dim, 'dimension')
    nbytes = _integer(value['nbytes'], limits.max_array_bytes, 'array bytes')
    if value['order'] != 'C' or elements * dtype.itemsize != nbytes:
        raise PoolCorrupt('Typed shape/byte mismatch')
    return dtype, tuple(shape), nbytes


def _ref_header(ref, limits):
    _keys(ref, ('id', 'dtype', 'shape', 'nbytes'))
    _hex(ref['id'])
    header = {'dtype': ref['dtype'], 'shape': ref['shape'], 'nbytes': ref['nbytes'], 'order': 'C'}
    _header(header, limits)
    return header


def _limits(value):
    if value is None:
        return Limits()
    if isinstance(value, Limits):
        return value
    try:
        return Limits(**value)
    except (TypeError, ValueError) as exc:
        raise PoolQuota('Invalid limit configuration') from exc


def _walk_envelope(envelope, limits):
    """Validate metadata without reconstructing arrays; return detached refs."""
    _keys(envelope, ('version', 'tree'))
    if type(envelope['version']) is not int or envelope['version'] != 2:
        raise PoolCorrupt('Unknown snapshot version')
    refs = []
    nodes = 0
    active = set()

    def walk(node, depth):
        nonlocal nodes
        nodes += 1
        if nodes > limits.max_nodes or depth > limits.max_depth:
            raise PoolQuota('Tree node/depth limit exceeded')
        if type(node) is not dict or type(node.get('t')) is not str:
            raise PoolCorrupt('Invalid tagged node')
        identity = id(node)
        if identity in active:
            raise PoolCorrupt('Cyclic metadata')
        active.add(identity)
        try:
            kind = node['t']
            if kind == 'atom':
                _keys(node, ('t', 'v'))
                value = node['v']
                if value is None or type(value) is bool:
                    pass
                elif type(value) is int:
                    if value.bit_length() > limits.max_int_bits:
                        raise PoolQuota('Integer bit limit exceeded')
                elif type(value) is float:
                    if not math.isfinite(value):
                        raise PoolCorrupt('Nonfinite inline float')
                elif type(value) is str:
                    _text(value, limits.max_string_utf8_bytes, 'string')
                else:
                    raise PoolCorrupt('Unsupported inline atom')
            elif kind == 'special_float':
                _keys(node, ('t', 'v'))
                if node['v'] not in ('nan', 'inf', '-inf') or type(node['v']) is not str:
                    raise PoolCorrupt('Unknown special float')
            elif kind in ('array', 'scalar'):
                _keys(node, ('t', 'ref'))
                _ref_header(node['ref'], limits)
                if kind == 'scalar' and node['ref']['shape'] != []:
                    raise PoolCorrupt('Nonzero-dimensional scalar reference')
                refs.append(copy.deepcopy(node['ref']))
                if len(refs) > limits.max_members:
                    raise PoolQuota('Logical array member limit exceeded')
            elif kind in ('dict', 'list', 'tuple'):
                _keys(node, ('t', 'v'))
                if type(node['v']) is not list:
                    raise PoolCorrupt('Invalid container metadata')
                if len(node['v']) > limits.max_nodes:
                    raise PoolQuota('Container node limit exceeded')
                if kind == 'dict':
                    prior = None
                    for pair in node['v']:
                        if type(pair) is not list or len(pair) != 2:
                            raise PoolCorrupt('Invalid dictionary entry')
                        key = _text(pair[0], limits.max_key_utf8_bytes, 'key')
                        if prior is not None and key <= prior:
                            raise PoolCorrupt('Unsorted or duplicate dictionary key')
                        prior = key
                        walk(pair[1], depth + 1)
                else:
                    for child in node['v']:
                        walk(child, depth + 1)
            else:
                raise PoolCorrupt('Unknown node tag')
        finally:
            active.remove(identity)

    walk(envelope['tree'], 0)
    if len(_canonical(envelope)) > min(limits.max_tree_bytes, limits.max_metadata_bytes):
        raise PoolQuota('Serialized snapshot metadata limit exceeded')
    return refs


def collect_references(envelope, limits=None):
    return _walk_envelope(envelope, _limits(limits))


@dataclass(frozen=True, slots=True)
class TypedRef:
    """Immutable metadata only; existence/content must match the fresh view."""
    id: str
    dtype: str
    shape: tuple
    nbytes: int


@dataclass(frozen=True, slots=True)
class SnapshotSummary:
    """No arrays, raw bytes, mutable tree, or old view validation is stored."""
    digest: str
    domain: str
    limits_key: tuple
    raw_length: int
    refs: tuple
    root_kind: str
    # Exact only for dictionaries with <=2 keys. None cannot be an output wrapper.
    root_keys: tuple | None


@dataclass(frozen=True)
class _Entry:
    identifier: str
    dtype: str
    shape: tuple
    nbytes: int
    offset: int
    seq: int
    header_bytes: bytes

    @property
    def ref(self):
        return {'id': self.identifier, 'dtype': self.dtype, 'shape': list(self.shape), 'nbytes': self.nbytes}


class PoolView:
    """Private operation capability, immutable bytes, no decoded ndarray cache."""
    def __init__(self, pool, generation, entries, pack, log_size, chain, report):
        self._pool = pool
        self._generation = generation
        self._entries = dict(entries)
        self._pack = pack
        self._new_data = {}
        self._entry_pack_size = len(pack)
        self._entry_log_size = log_size
        self._entry_chain = chain
        self._pack_size = len(pack)
        self._log_size = log_size
        self._chain = chain
        self._log_tail = bytearray()
        self._new_ids = []
        self._failed = False
        self.report = dict(report)

    @property
    def entries(self):
        return {key: value.ref | {'offset': value.offset, 'seq': value.seq}
                for key, value in self._entries.items()}

    @property
    def object_count(self):
        return len(self._entries)

    def _raw(self, entry):
        if entry.identifier in self._new_data:
            return self._new_data[entry.identifier]
        return self._pack[entry.offset:entry.offset + entry.nbytes]


class ObjectPool:
    def __init__(self, directory, *, check=None, before_write=None, after_write=None,
                 limits=None, fault_hook=None):
        self.directory = Path(directory).absolute()
        self._limits = _limits(limits)
        _text(str(self.directory), self._limits.max_path_bytes, 'pool path')
        for name in _FILES:
            _text(str(self.directory / name), self._limits.max_path_bytes, 'file path')
        self._check = check or (lambda: None)
        self._before_write = before_write or (lambda path, additional_bytes: None)
        self._after_write = after_write or (lambda path, delta: None)
        self.fault_hook = fault_hook
        self.io = {key: 0 for key in _COUNTERS}
        self._generation = 0
        self._metadata_cache = OrderedDict()
        self._metadata_cache_ref_slots = 0
        self._summary_limits_key = tuple(sorted(asdict(self._limits).items()))
        self._format = {'version': 2, 'directory': str(self.directory),
                        'limits': asdict(self._limits), 'domain': 'R04-E04-TYPED-ARRAY-v2-NUL'}
        self._format_bytes = _canonical(self._format)
        if len(self._format_bytes) > self._limits.max_record_bytes:
            raise PoolQuota('Format metadata exceeds record limit')

    @property
    def limits(self):
        return asdict(self._limits)

    def reset_io(self):
        retained = self.io['retained_bytes']
        self.io = {key: 0 for key in _COUNTERS}
        self.io['retained_bytes'] = self.io['max_retained_bytes'] = retained
        # Counter reset is neither a cache reset nor an old-byte trust grant.
        self.io['metadata_cache_entries'] = len(self._metadata_cache)
        self.io['metadata_cache_ref_slots'] = self._metadata_cache_ref_slots

    def clear_metadata_cache(self):
        """Drop only an optimization; fresh durable validation remains mandatory."""
        self._metadata_cache.clear()
        self._metadata_cache_ref_slots = 0
        self.io['metadata_cache_entries'] = 0
        self.io['metadata_cache_ref_slots'] = 0

    def summarize_bytes(self, raw, *, expected_sha256):
        """Fresh hash first, then reuse immutable schema interpretation only.

        The Journal supplies freshly read current bytes and its receipt hash.
        Every returned TypedRef must still be checked against the current view.
        Unlike _parse for admission lines, raw snapshot JSON need not itself be
        canonical: the v2 parser accepted alternate whitespace with a bound hash.
        """
        if type(raw) is not bytes:
            raise PoolCorrupt('Snapshot summary input must be immutable bytes')
        digest = self._hash(raw)
        self.io['snapshot_metadata_hash_bytes'] += len(raw)
        if digest != _hex(expected_sha256):
            raise PoolCorrupt('Snapshot byte hash mismatch before summary lookup')
        if len(raw) > self._limits.max_metadata_bytes:
            raise PoolQuota('Snapshot metadata byte limit exceeded')
        key = (SNAPSHOT_CACHE_DOMAIN, self._summary_limits_key, digest, len(raw))
        cached = self._metadata_cache.get(key)
        if cached is not None:
            self._metadata_cache.move_to_end(key)
            self.io['metadata_cache_hits'] += 1
            return cached
        self.io['metadata_cache_misses'] += 1
        self.io['metadata_cache_parses'] += 1
        try:
            envelope = json.loads(raw, object_pairs_hook=_pairs,
                                  parse_constant=lambda value: (_ for _ in ()).throw(
                                      PoolCorrupt('Nonfinite JSON token')))
        except (ValueError, UnicodeError, RecursionError) as exc:
            raise PoolCorrupt('Malformed snapshot JSON') from exc
        self.io['snapshot_schema_walks'] += 1
        refs = _walk_envelope(envelope, self._limits)
        immutable_refs = tuple(TypedRef(ref['id'], ref['dtype'], tuple(ref['shape']), ref['nbytes'])
                               for ref in refs)
        root = envelope['tree']
        root_keys = (tuple(pair[0] for pair in root['v'])
                     if root['t'] == 'dict' and len(root['v']) <= 2 else None)
        summary = SnapshotSummary(digest, SNAPSHOT_CACHE_DOMAIN, self._summary_limits_key,
                                  len(raw), immutable_refs, root['t'], root_keys)
        # Failed schema parses never reach insertion. Logical limits are not RSS.
        slots = len(immutable_refs)
        if SNAPSHOT_CACHE_MAX_ENTRIES <= 0 or slots > SNAPSHOT_CACHE_MAX_REF_SLOTS:
            self.io['metadata_cache_oversize'] += 1
            return summary
        while self._metadata_cache and (len(self._metadata_cache) >= SNAPSHOT_CACHE_MAX_ENTRIES
                or self._metadata_cache_ref_slots + slots > SNAPSHOT_CACHE_MAX_REF_SLOTS):
            _, removed = self._metadata_cache.popitem(last=False)
            self._metadata_cache_ref_slots -= len(removed.refs)
            self.io['metadata_cache_evictions'] += 1
        self._metadata_cache[key] = summary
        self._metadata_cache_ref_slots += slots
        self.io['metadata_cache_entries'] = len(self._metadata_cache)
        self.io['metadata_cache_ref_slots'] = self._metadata_cache_ref_slots
        return summary

    def _hash(self, payload):
        self.io['hashed_bytes'] += len(payload)
        return hashlib.sha256(payload).hexdigest()

    def _object_hash(self, header, raw, *, verify):
        prefix = _DOMAIN + struct.pack('>Q', len(header)) + header
        self.io['hashed_bytes'] += len(prefix) + len(raw)
        digest = hashlib.sha256(prefix)
        digest.update(raw)
        if verify:
            self.io['unique_objects_hashed'] += 1
            self.io['object_bytes_hashed'] += len(raw)
        else:
            self.io['encoded_objects_hashed'] += 1
            self.io['encoded_array_bytes'] += len(raw)
        return digest.hexdigest()

    def _inventory(self, *, empty_allowed=False):
        self.io['stats'] += 1
        try:
            mode = os.lstat(self.directory).st_mode
        except FileNotFoundError:
            if empty_allowed:
                return None
            raise PoolCorrupt('Missing object pool')
        if not stat.S_ISDIR(mode):
            raise PoolCorrupt('Pool directory is not a real directory')
        self.io['directory_scans'] += 1
        names = set()
        with os.scandir(self.directory) as entries:
            for entry in entries:
                self.io['entry_type_checks'] += 1
                if not entry.is_file(follow_symlinks=False):
                    raise PoolCorrupt('Nonregular pool entry')
                names.add(entry.name)
        if empty_allowed and not names:
            return names
        if names != _FILES:
            raise PoolCorrupt('Missing or unexpected pool files')
        return names

    def _fd(self, path, flags):
        self.io['opens'] += 1
        try:
            fd = os.open(path, flags | getattr(os, 'O_NOFOLLOW', 0), 0o600)
        except OSError as exc:
            raise PoolCorrupt('Unable to open regular pool file: ' + path.name) from exc
        try:
            self.io['stats'] += 1
            info = os.fstat(fd)
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise PoolCorrupt('Nonregular or hard-linked pool file')
            return fd, info.st_size
        except BaseException:
            os.close(fd)
            raise

    def _read(self, name, bound, *, offset=0, expected_size=None):
        fd, size = self._fd(self.directory / name, os.O_RDONLY)
        try:
            if size > bound or size < offset:
                raise PoolQuota('Pool file size exceeds limit or invalid tail')
            if expected_size is not None and size != expected_size:
                raise PoolCorrupt('Unexpected pool file size')
            os.lseek(fd, offset, os.SEEK_SET)
            chunks = []
            remaining = size - offset
            while remaining:
                raw = os.read(fd, min(1024 * 1024, remaining))
                self.io['read_bytes'] += len(raw)
                if not raw:
                    raise PoolCorrupt('Truncated pool read')
                chunks.append(raw)
                remaining -= len(raw)
            extra = os.read(fd, 1)
            self.io['read_bytes'] += len(extra)
            if extra:
                raise PoolCorrupt('Pool changed during read')
            return b''.join(chunks)
        finally:
            os.close(fd)

    def _sync(self, fd):
        self.io['fsync_calls'] += 1
        os.fsync(fd)

    def _retained(self, delta):
        self.io['retained_bytes'] += delta
        self.io['max_retained_bytes'] = max(self.io['max_retained_bytes'], self.io['retained_bytes'])
        self.io['append_peak_bytes'] = max(self.io['append_peak_bytes'], self.io['retained_bytes'])

    def _append(self, name, raw, expected, *, create=False):
        self._check()
        path = self.directory / name
        self._before_write(path, len(raw))
        flags = os.O_WRONLY | (os.O_CREAT | os.O_EXCL if create else os.O_APPEND)
        fd = None
        actual = 0
        original = None
        try:
            fd, size = self._fd(path, flags)
            if size != expected:
                raise PoolCorrupt('Unexpected append offset')
            cursor = 0
            while cursor < len(raw):
                written = os.write(fd, memoryview(raw)[cursor:])
                if written <= 0:
                    raise OSError('Zero-length pool write')
                cursor += written
                self.io['written_bytes'] += written
            self._sync(fd)
        except BaseException as exc:
            original = exc
            raise
        finally:
            if fd is not None:
                try:
                    self.io['stats'] += 1
                    actual = os.fstat(fd).st_size - expected
                    if actual >= 0:
                        self._retained(actual)
                    else:
                        raise PoolCorrupt('Pool shrank during append')
                except BaseException:
                    if original is None:
                        raise
                finally:
                    os.close(fd)
                try:
                    self._after_write(path, max(0, actual))
                except BaseException:
                    if original is None:
                        raise

    def initialize(self):
        names = self._inventory(empty_allowed=True)
        if names is not None and names:
            raise PoolCorrupt('Pool already initialized or partially initialized')
        self._check()
        self.directory.mkdir(parents=True, exist_ok=True)
        self._append('objects.pack', b'', 0, create=True)
        self._append('admissions.jsonl', b'', 0, create=True)
        self._append('FORMAT.json', self._format_bytes, 0, create=True)
        self.io['opens'] += 1
        fd = os.open(self.directory, os.O_RDONLY | getattr(os, 'O_DIRECTORY', 0))
        try:
            self._sync(fd)
        finally:
            os.close(fd)

    def _view(self, view):
        if (not isinstance(view, PoolView) or view._pool is not self
                or view._generation != self._generation or view._failed):
            raise PoolCorrupt('Invalid, stale or failed operation view')
        return view

    def strict_guard(self, references=None):
        self._generation += 1
        before = dict(self.io)
        self.io['strict_guards'] += 1
        self._inventory()
        fmt = self._read('FORMAT.json', self._limits.max_record_bytes)
        if fmt != self._format_bytes:
            raise PoolCorrupt('Pool source, identity or limits mismatch')
        chain = self._hash(fmt)
        log = self._read('admissions.jsonl', self._limits.max_admission_bytes)
        pack = self._read('objects.pack', self._limits.max_blob_bytes)
        self.io['retained_bytes'] = len(fmt) + len(log) + len(pack)
        self.io['max_retained_bytes'] = max(self.io['max_retained_bytes'], self.io['retained_bytes'])
        entries = {}
        offset = 0
        pending = None
        for line in log.splitlines(keepends=True):
            if not line.endswith(b'\n') or len(line) > self._limits.max_record_bytes:
                raise PoolCorrupt('Torn or excessive admission record')
            record = _parse(line[:-1])
            if type(record) is not dict:
                raise PoolCorrupt('Invalid admission record')
            if pending is None:
                _keys(record, ('version', 'event', 'seq', 'id', 'offset', 'header', 'previous_record_sha256'))
                if (record['version'] != 2 or type(record['version']) is not int
                        or record['event'] != 'open' or type(record['seq']) is not int
                        or record['seq'] != len(entries) + 1
                        or type(record['offset']) is not int or record['offset'] != offset
                        or record['previous_record_sha256'] != chain):
                    raise PoolCorrupt('Invalid open admission chain')
                identifier = _hex(record['id'])
                if identifier in entries or len(entries) >= self._limits.max_objects:
                    raise PoolCorrupt('Duplicate or excessive object admission')
                dtype, shape, nbytes = _header(record['header'], self._limits)
                if offset + nbytes > len(pack):
                    raise PoolCorrupt('Dangling object span')
                header_bytes = _canonical(record['header'])
                if self._object_hash(header_bytes, memoryview(pack)[offset:offset + nbytes], verify=True) != identifier:
                    raise PoolCorrupt('Typed object content hash mismatch')
                pending = _Entry(identifier, dtype.str, shape, nbytes, offset, record['seq'], header_bytes)
            else:
                _keys(record, ('version', 'event', 'seq', 'id', 'open_record_sha256', 'previous_record_sha256'))
                if (record['version'] != 2 or type(record['version']) is not int
                        or record['event'] != 'close' or type(record['seq']) is not int
                        or record['seq'] != pending.seq or record['id'] != pending.identifier
                        or record['previous_record_sha256'] != chain or record['open_record_sha256'] != chain):
                    raise PoolCorrupt('Invalid closed admission chain')
                entries[pending.identifier] = pending
                offset += pending.nbytes
                pending = None
            chain = self._hash(line)
        if pending is not None:
            raise PoolCorrupt('Outstanding object admission')
        if offset != len(pack):
            raise PoolCorrupt('Unindexed pack tail')
        report = {key: self.io[key] - before[key] for key in _COUNTERS if key not in ('retained_bytes', 'max_retained_bytes', 'append_peak_bytes', 'temporary_peak_bytes')}
        report.update(objects=len(entries), pack_bytes=len(pack), admission_bytes=len(log))
        view = PoolView(self, self._generation, entries, pack, len(log), chain, report)
        if references is not None:
            self.validate_references(view, references)
        return view

    def _validate_ref(self, view, ref):
        if type(ref) is TypedRef:
            # Frozen schema is not proof about this fresh object table. Check
            # exact field types and all values on every logical occurrence.
            if (type(ref.id) is not str or type(ref.dtype) is not str
                    or type(ref.shape) is not tuple or type(ref.nbytes) is not int
                    or any(type(dim) is not int for dim in ref.shape)):
                raise PoolReference('Noncanonical immutable reference field types')
            entry = view._entries.get(ref.id)
            if entry is None:
                raise PoolReference('Dangling typed object reference')
            if (ref.dtype != entry.dtype or ref.shape != entry.shape or ref.nbytes != entry.nbytes):
                raise PoolReference('Typed reference disagrees with freshly admitted object')
            return entry
        header = _ref_header(ref, self._limits)
        entry = view._entries.get(ref['id'])
        if entry is None:
            raise PoolReference('Dangling typed object reference')
        if _canonical(header) != entry.header_bytes:
            raise PoolReference('Typed reference disagrees with admitted object')
        return entry

    def validate_tree(self, envelope, view):
        self._view(view)
        refs = _walk_envelope(envelope, self._limits)
        for ref in refs:
            self._validate_ref(view, ref)
        return refs

    def validate_references(self, view, references):
        self._view(view)
        seen = set()
        for index, ref in enumerate(references):
            if index >= self._limits.max_guard_references:
                raise PoolQuota('Whole-cohort reference limit exceeded')
            entry = self._validate_ref(view, ref)
            seen.add(entry.identifier)
        if seen != set(view._entries):
            raise PoolReference('Unreferenced admitted object (orphan)')
        return {'objects': len(seen), 'pack_bytes': view._pack_size, 'admission_bytes': view._log_size}

    def _hook(self, point, context):
        if self.fault_hook is not None:
            self.fault_hook(point, copy.deepcopy(context))

    def encode(self, value, view, *, reference_budget=None):
        self._view(view)
        self._check()
        planned = {}
        active = set()
        node_count = 0
        members = 0
        reused = 0
        planned_bytes = 0

        def walk(item, depth):
            nonlocal node_count, members, reused, planned_bytes
            node_count += 1
            if node_count > self._limits.max_nodes or depth > self._limits.max_depth:
                raise PoolQuota('Encoding tree node/depth limit exceeded')
            if isinstance(item, (np.ndarray, np.generic)):
                members += 1
                if members > self._limits.max_members:
                    raise PoolQuota('Logical array member limit exceeded')
                if isinstance(item, np.ndarray) and type(item) is not np.ndarray:
                    raise PoolCorrupt('Array subclasses unsupported')
                header = {'dtype': item.dtype.str, 'shape': list(item.shape), 'order': 'C', 'nbytes': int(item.nbytes)}
                _header(header, self._limits)
                raw = item.tobytes(order='C')
                if len(raw) != header['nbytes']:
                    raise PoolCorrupt('Array changed during encoding')
                hb = _canonical(header)
                identifier = self._object_hash(hb, raw, verify=False)
                ref = {'id': identifier, 'dtype': header['dtype'], 'shape': header['shape'], 'nbytes': header['nbytes']}
                if identifier in view._entries:
                    self._validate_ref(view, ref)
                    reused += 1
                elif identifier in planned:
                    reused += 1
                else:
                    planned_bytes += len(raw)
                    if view._pack_size + planned_bytes > self._limits.max_blob_bytes:
                        raise PoolQuota('Planned object bytes exceed pool limit')
                    planned[identifier] = (header, hb, raw)
                    if len(view._entries) + len(planned) > self._limits.max_objects:
                        raise PoolQuota('Object count limit exceeded')
                return {'t': 'array' if isinstance(item, np.ndarray) else 'scalar', 'ref': ref}
            if item is None or type(item) in (str, int, bool, float):
                if type(item) is float and not math.isfinite(item):
                    return {'t': 'special_float', 'v': 'nan' if math.isnan(item) else 'inf' if item > 0 else '-inf'}
                return {'t': 'atom', 'v': item}
            if type(item) not in (dict, list, tuple):
                raise PoolCorrupt('Unsupported snapshot value: ' + type(item).__name__)
            identity = id(item)
            if identity in active:
                raise PoolCorrupt('Cyclic snapshot value')
            active.add(identity)
            try:
                if type(item) is dict:
                    for key in item:
                        _text(key, self._limits.max_key_utf8_bytes, 'key')
                    return {'t': 'dict', 'v': [[key, walk(item[key], depth + 1)] for key in sorted(item)]}
                return {'t': 'list' if type(item) is list else 'tuple', 'v': [walk(child, depth + 1) for child in item]}
            finally:
                active.remove(identity)

        envelope = {'version': 2, 'tree': walk(value, 0)}
        refs = _walk_envelope(envelope, self._limits)
        if reference_budget is not None:
            if type(reference_budget) is not int or reference_budget < 0:
                raise PoolQuota('Invalid remaining whole-cohort reference budget')
            if len(refs) > reference_budget:
                raise PoolQuota('Remaining whole-cohort reference budget exceeded')
        # Prepare every record before any write, including exact chain bytes.
        writes = []
        chain, offset, log_size = view._chain, view._pack_size, view._log_size
        for identifier, (header, hb, raw) in planned.items():
            seq = len(view._entries) + len(writes) + 1
            opened = _canonical({'version': 2, 'event': 'open', 'seq': seq, 'id': identifier,
                                 'offset': offset, 'header': header, 'previous_record_sha256': chain}) + b'\n'
            open_hash = self._hash(opened)
            closed = _canonical({'version': 2, 'event': 'close', 'seq': seq, 'id': identifier,
                                 'open_record_sha256': open_hash, 'previous_record_sha256': open_hash}) + b'\n'
            chain = self._hash(closed)
            if max(len(opened), len(closed)) > self._limits.max_record_bytes:
                raise PoolQuota('Admission record limit exceeded')
            entry = _Entry(identifier, header['dtype'], tuple(header['shape']), len(raw), offset, seq, hb)
            writes.append((entry, raw, opened, closed, chain))
            offset += len(raw)
            log_size += len(opened) + len(closed)
        if offset > self._limits.max_blob_bytes or log_size > self._limits.max_admission_bytes:
            raise PoolQuota('Whole-pool pack/admission byte limit exceeded')
        try:
            for entry, raw, opened, closed, chain in writes:
                context = entry.ref | {'offset': entry.offset, 'seq': entry.seq}
                self._hook('before_open_admission', context)
                self._append('admissions.jsonl', opened, view._log_size)
                view._log_size += len(opened)
                view._log_tail.extend(opened)
                self._hook('after_open_admission', context)
                if self.fault_hook is not None and len(raw) > 1:
                    middle = len(raw) // 2
                    self._append('objects.pack', raw[:middle], view._pack_size)
                    view._pack_size += middle
                    self._hook('mid_blob_append', context)
                    self._append('objects.pack', raw[middle:], view._pack_size)
                    view._pack_size += len(raw) - middle
                else:
                    self._append('objects.pack', raw, view._pack_size)
                    view._pack_size += len(raw)
                    self._hook('mid_blob_append', context)
                self._hook('after_blob_before_close', context)
                self._append('admissions.jsonl', closed, view._log_size)
                view._log_size += len(closed)
                view._log_tail.extend(closed)
                view._chain = chain
                view._entries[entry.identifier] = entry
                view._new_data[entry.identifier] = raw
                view._new_ids.append(entry.identifier)
                self.io['new_objects'] += 1
                self._hook('after_close_before_reference', context)
        except BaseException:
            view._failed = True
            raise
        self.io['reused_objects'] += reused
        return envelope

    def validate_tail(self, view, references):
        self._view(view)
        try:
            self._inventory()
            log = self._read('admissions.jsonl', self._limits.max_admission_bytes,
                             offset=view._entry_log_size, expected_size=view._log_size)
            pack = self._read('objects.pack', self._limits.max_blob_bytes,
                              offset=view._entry_pack_size, expected_size=view._pack_size)
            if log != bytes(view._log_tail):
                raise PoolCorrupt('New admission tail changed during operation')
            # Freshly hash every complete newly added object on every tail check.
            for identifier in view._new_ids:
                entry = view._entries[identifier]
                start = entry.offset - view._entry_pack_size
                raw = memoryview(pack)[start:start + entry.nbytes]
                if self._object_hash(entry.header_bytes, raw, verify=True) != identifier:
                    raise PoolCorrupt('New object tail changed during operation')
            # Original entry watermarks deliberately do not advance here.
            return self.validate_references(view, references)
        except BaseException:
            view._failed = True
            raise

    def commit_verified_tail(self, view):
        """E15 exclusive-writer watermark after complete Journal validation.

        validate_tail freshly checks every appended byte before this method.
        Historical in-memory bytes remain available for detached restores. Old
        on-disk prefix mutation is detected at final independent full readback,
        not continuously; this is not the old per-operation full-guard contract.
        """
        self._view(view)
        if view._failed:
            raise PoolCorrupt('failed view cannot advance')
        view._entry_pack_size = view._pack_size
        view._entry_log_size = view._log_size
        view._entry_chain = view._chain
        view._log_tail.clear()
        view._new_ids.clear()

    def decode(self, envelope, view):
        self.validate_tree(envelope, view)

        def walk(node):
            kind = node['t']
            if kind == 'atom':
                return node['v']
            if kind == 'special_float':
                return float(node['v'])
            if kind == 'dict':
                return {key: walk(child) for key, child in node['v']}
            if kind in ('list', 'tuple'):
                result = [walk(child) for child in node['v']]
                return result if kind == 'list' else tuple(result)
            entry = self._validate_ref(view, node['ref'])
            array = np.frombuffer(view._raw(entry), dtype=np.dtype(entry.dtype)).reshape(entry.shape).copy(order='C')
            self.io['detached_array_bytes'] += entry.nbytes
            return array if kind == 'array' else array[()]

        return walk(envelope['tree'])
