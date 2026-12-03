"""Prospective cooperative pre-write bounds. Source only; no execution grant.

The sole writer must use this API. The audit hook closes ordinary Python write
escapes, not arbitrary native code or a hostile process. Stage2 delegates exactly
one pre-reserved subtree to the separately pinned legacy AggregateBudget.
"""
from contextlib import contextmanager
from pathlib import Path
import hashlib
import os
import stat
import sys
import threading
import uuid
from resource_limits import AGGREGATE_BYTES


class BoundsError(RuntimeError):
    pass


def nofollow(path, *, missing_leaf=False, directory=False):
    """Reject symlinks at every component, including ancestors and the leaf."""
    p = Path(path)
    if not p.is_absolute() or '..' in p.parts:
        raise BoundsError('absolute normalized path required')
    current = Path(p.anchor)
    for index, part in enumerate(p.parts[1:]):
        current /= part
        try:
            s = current.lstat()
        except FileNotFoundError:
            if missing_leaf and index == len(p.parts) - 2:
                return p
            raise
        if stat.S_ISLNK(s.st_mode):
            raise BoundsError('symlink component: ' + str(current))
        if index < len(p.parts) - 2 and not stat.S_ISDIR(s.st_mode):
            raise BoundsError('non-directory ancestor')
    if directory and not stat.S_ISDIR(p.lstat().st_mode):
        raise BoundsError('directory required')
    return p


def read_file(path, maximum=16 * 1024 * 1024):
    p = nofollow(path)
    fd = os.open(p, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        s = os.fstat(fd)
        if not stat.S_ISREG(s.st_mode) or s.st_nlink != 1 or s.st_size > maximum:
            raise BoundsError('read file type/link/size')
        chunks, remaining = [], maximum + 1
        while remaining:
            piece = os.read(fd, min(65536, remaining))
            if not piece:
                break
            chunks.append(piece)
            remaining -= len(piece)
        result = b''.join(chunks)
        if len(result) > maximum or len(result) != s.st_size:
            raise BoundsError('read changed or exceeded bound')
        return result
    finally:
        os.close(fd)


def census(root, *, max_files=20000, max_dirs=4096):
    """No-follow complete census, including temporary, failure and closure files."""
    root = nofollow(root, directory=True)
    files, dirs = [], []
    stack = [root]
    while stack:
        directory = stack.pop()
        for item in sorted(os.scandir(directory), key=lambda x: x.name):
            s = item.stat(follow_symlinks=False)
            p = Path(item.path)
            relative = p.relative_to(root).as_posix()
            if stat.S_ISDIR(s.st_mode):
                dirs.append(relative)
                stack.append(p)
            elif stat.S_ISREG(s.st_mode) and s.st_nlink == 1:
                files.append({'path': relative, 'bytes': s.st_size})
            else:
                raise BoundsError('non-regular or linked census member: ' + relative)
            if len(files) > max_files or len(dirs) > max_dirs:
                raise BoundsError('census item ceiling')
    return {'files': sorted(files, key=lambda x: x['path']),
            'directories': sorted(dirs), 'bytes': sum(x['bytes'] for x in files)}


_local = threading.local()
_tree = None


@contextmanager
def _permit():
    depth = getattr(_local, 'depth', 0)
    _local.depth = depth + 1
    try:
        yield
    finally:
        _local.depth = depth


class BoundedTree:
    def __init__(self, root, limit=33554432, closure_reserve=1048576,
                 create=False, legacy_reservations=None, allow_existing=False,
                 max_files=20000, max_dirs=4096):
        if type(limit) is not int or type(closure_reserve) is not int or not 0 < closure_reserve < limit:
            raise BoundsError('invalid byte bounds')
        self.root = Path(root)
        self.limit, self.closure_reserve = limit, closure_reserve
        self.max_files, self.max_dirs = max_files, max_dirs
        self.legacy = dict(legacy_reservations or {})
        if self.legacy not in ({}, {'attempt': AGGREGATE_BYTES}):
            raise BoundsError('only exact E15 attempt reservation is supported')
        nofollow(self.root, missing_leaf=create)
        if create:
            with _permit():
                self.root.mkdir(mode=0o700)
        nofollow(self.root, directory=True)
        initial = census(self.root, max_files=max_files, max_dirs=max_dirs)
        if initial['files'] or initial['directories']:
            if not allow_existing:
                raise BoundsError('fresh root required; retries/resumes forbidden')
        self._used = initial['bytes'] - sum(row['bytes'] for row in initial['files']
            if any(row['path'].startswith(prefix + '/') for prefix in self.legacy))
        self._files = len(initial['files'])
        self._dirs = len(initial['directories'])
        self._reserved_legacy = sum(self.legacy.values())
        if self._used + self._reserved_legacy > limit - closure_reserve:
            raise BoundsError('initial reservation exceeds normal bound')
        self._lock = threading.RLock()
        self.failed = False

    def _path(self, relative, *, legacy_ok=False):
        p = Path(relative)
        if p.is_absolute() or not p.parts or any(x in ('..', '.') for x in p.parts):
            raise BoundsError('relative member path required')
        if not legacy_ok and p.parts[0] in self.legacy:
            raise BoundsError('legacy subtree is separately reserved; use its pinned budget')
        result = self.root / p
        nofollow(result, missing_leaf=True)
        return result

    def _reserve(self, size, closure):
        if type(size) is not int or size < 0 or type(closure) is not bool:
            raise BoundsError('reservation types')
        ceiling = self.limit if closure else self.limit - self.closure_reserve
        if (self.failed and not closure) or self._used + self._reserved_legacy + size > ceiling:
            self.failed = True
            raise BoundsError('pre-write aggregate ceiling')
        self._used += size  # Never refund an uncertain/partial failed write.

    def mkdir(self, relative):
        with self._lock:
            p = self._path(relative, legacy_ok=True)
            if self._dirs + 1 > self.max_dirs:
                raise BoundsError('directory ceiling')
            with _permit():
                p.mkdir(mode=0o700)
            self._dirs += 1
        return p

    def write_bytes(self, relative, data, *, closure=False):
        if type(data) is not bytes:
            raise BoundsError('write requires exact bytes')
        with self._lock:
            p = self._path(relative)
            old = 0
            exists = p.exists()
            if exists:
                s = p.lstat()
                if not stat.S_ISREG(s.st_mode) or s.st_nlink != 1:
                    raise BoundsError('replacement target type')
                old = s.st_size
            if self._files + 1 > self.max_files - (0 if closure else 4):
                raise BoundsError('file ceiling including temporary')
            self._reserve(len(data), closure)  # Old file plus complete temporary.
            temp = p.with_name(p.name + '.part-' + uuid.uuid4().hex)
            self._files += 1
            with _permit():
                fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
                try:
                    view = memoryview(data)
                    while view:
                        n = os.write(fd, view)
                        if n <= 0:
                            raise BoundsError('short write')
                        view = view[n:]
                    os.fsync(fd)
                finally:
                    os.close(fd)
                nofollow(p, missing_leaf=True)
                os.replace(temp, p)
                directory = os.open(p.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
                try:
                    os.fsync(directory)
                finally:
                    os.close(directory)
            self._used -= old
            if exists:
                self._files -= 1
        return p

    def append_bytes(self, relative, data, *, closure=False):
        if type(data) is not bytes:
            raise BoundsError('append requires exact bytes')
        with self._lock:
            p = self._path(relative)
            exists = p.exists()
            if exists:
                s = p.lstat()
                if not stat.S_ISREG(s.st_mode) or s.st_nlink != 1:
                    raise BoundsError('append target type')
            elif self._files + 1 > self.max_files - (0 if closure else 4):
                raise BoundsError('file ceiling')
            self._reserve(len(data), closure)
            if not exists:
                self._files += 1
            with _permit():
                fd = os.open(p, os.O_WRONLY | os.O_APPEND | os.O_CREAT | os.O_NOFOLLOW, 0o600)
                try:
                    view = memoryview(data)
                    while view:
                        n = os.write(fd, view)
                        if n <= 0:
                            raise BoundsError('short append')
                        view = view[n:]
                    os.fsync(fd)
                finally:
                    os.close(fd)
        return p

    def copy_file(self, source, relative):
        return self.write_bytes(relative, read_file(source, self.limit))

    def copy_tree(self, source, relative):
        source = nofollow(source, directory=True)
        inventory = census(source, max_files=self.max_files, max_dirs=self.max_dirs)
        # Check the entire copy before creating any of it; individual writes
        # still reserve, including the transient copy peak.
        if self._used + self._reserved_legacy + inventory['bytes'] > self.limit - self.closure_reserve:
            raise BoundsError('whole-copy reservation cannot fit')
        self.mkdir(relative)
        for name in sorted(inventory['directories'], key=lambda x: (x.count('/'), x)):
            self.mkdir(str(Path(relative) / name))
        for item in inventory['files']:
            self.copy_file(source / item['path'], str(Path(relative) / item['path']))

    def unlink(self, relative):
        with self._lock:
            p = self._path(relative)
            s = p.lstat()
            if not stat.S_ISREG(s.st_mode) or s.st_nlink != 1:
                raise BoundsError('unlink target type')
            with _permit():
                p.unlink()
            self._used -= s.st_size
            self._files -= 1

    def rename(self, source, destination):
        with self._lock:
            source, destination = self._path(source), self._path(destination)
            s = source.lstat()
            if not stat.S_ISREG(s.st_mode) or s.st_nlink != 1 or destination.exists():
                raise BoundsError('rename requires regular source and absent destination')
            with _permit():
                source.rename(destination)

    def rmtree(self, relative):
        """Explicit fixture cut only; caller preserves the separate positive root."""
        with self._lock:
            root = self._path(relative)
            inventory = census(root, max_files=self.max_files, max_dirs=self.max_dirs)
            with _permit():
                for item in inventory['files']:
                    (root / item['path']).unlink()
                for name in sorted(inventory['directories'], key=lambda x: (x.count('/'), x), reverse=True):
                    (root / name).rmdir()
                root.rmdir()
            self._used -= inventory['bytes']
            self._files -= len(inventory['files'])
            self._dirs -= len(inventory['directories']) + 1

    def census(self):
        result = census(self.root, max_files=self.max_files, max_dirs=self.max_dirs)
        if result['bytes'] > self.limit:
            raise BoundsError('final aggregate ceiling')
        for prefix, ceiling in self.legacy.items():
            used = sum(x['bytes'] for x in result['files'] if x['path'].startswith(prefix + '/'))
            if used > ceiling:
                raise BoundsError('legacy subtree ceiling')
        return result


def configure_worker(tree, *, allowed_subprocess=None):
    """Install once before target import. The sole Stage2 subprocess is exact."""
    global _tree
    if _tree is not None or not isinstance(tree, BoundedTree):
        raise BoundsError('worker budget already configured or invalid')
    _tree = tree
    calls = [0]

    def inside_legacy(value):
        if not isinstance(value, (str, bytes, os.PathLike)):
            return False
        p = Path(os.fsdecode(value))
        if not p.is_absolute():
            p = Path.cwd() / p
        if '..' in p.parts:
            return False
        for name in tree.legacy:
            root = tree.root / name
            if p == root or root in p.parents:
                nofollow(p, missing_leaf=True)
                return True
        return False

    def audit(event, args):
        if getattr(_local, 'depth', 0):
            return
        if event == 'subprocess.Popen':
            executable, argv, cwd, env = args
            if allowed_subprocess is None or calls[0] != 0:
                raise BoundsError('unadmitted child')
            expected = allowed_subprocess
            if list(argv) != expected['argv'] or str(executable) != expected['argv'][0] or cwd != expected['cwd']:
                raise BoundsError('child argv/cwd mismatch')
            child_env = dict(env or {})
            handoff_fd = child_env.pop('ADAPTER_ATTEMPT_FD', None)
            if (type(handoff_fd) is not str or not handoff_fd.isdecimal()
                    or not stat.S_ISFIFO(os.fstat(int(handoff_fd)).st_mode)
                    or child_env != expected['environment']
                    or child_env.get('E08_OWNED_PGID') != str(os.getpgrp())):
                raise BoundsError('child environment mismatch')
            # Python audit arguments omit process_group/start_new_session.
            # Source-pinned attempts.py must enforce inherited exact PGID;
            # outside census also requires every permitted child in that group.
            calls[0] += 1
            return
        if event in ('os.fork', 'os.forkpty', 'os.posix_spawn', 'os.system', 'pty.spawn') or event.startswith('os.exec'):
            raise BoundsError('unadmitted process primitive')
        paths = None
        if event == 'open':
            path, mode, flags = args
            writable = bool(flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND)) if type(flags) is int else False
            writable = writable or (isinstance(mode, str) and any(x in mode for x in 'wax+'))
            if writable:
                paths = [path]
        elif event in ('os.mkdir', 'os.remove', 'os.rmdir', 'os.chmod', 'os.chown', 'os.truncate', 'os.utime'):
            paths = [args[0]]
        elif event in ('os.rename', 'os.link', 'os.symlink'):
            paths = list(args[:2])
        if paths is not None and not all(inside_legacy(x) for x in paths):
            raise BoundsError('write outside pre-reserved API')
        if event in ('os.link', 'os.symlink'):
            raise BoundsError('links forbidden')

    sys.addaudithook(audit)


def worker_tree():
    if _tree is None:
        raise BoundsError('no outside-supervised worker budget')
    return _tree
