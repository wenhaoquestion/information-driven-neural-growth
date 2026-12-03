"""E15 seedless byte integrity helpers; no numerical/data imports."""
from pathlib import Path
import hashlib
import os
import stat

class IntegrityError(RuntimeError):
    pass

def signature(view):
    return (view._pack_size, view._log_size, view._chain, tuple(view._new_ids))

def mark_verified(view):
    if view._failed:
        raise IntegrityError('failed tail cannot be verified')
    view._tail_verified_at = signature(view)

def advance_verified(view):
    if view._failed or getattr(view, '_tail_verified_at', None) != signature(view):
        raise IntegrityError('tail lacks an exact successful byte/reference verification')
    view._entry_pack_size = view._pack_size
    view._entry_log_size = view._log_size
    view._entry_chain = view._chain
    view._log_tail.clear()
    view._new_ids.clear()
    view._tail_verified_at = None

def stream_digest(path, ceiling):
    path = Path(path)
    if str(path.absolute()) != str(path.resolve()) or any(p.is_symlink() for p in (path,*path.parents)):
        raise IntegrityError('noncanonical file')
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        before = os.fstat(fd)
        if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1 or before.st_size > ceiling:
            raise IntegrityError('stream envelope')
        h = hashlib.sha256(); count = 0
        while True:
            raw = os.read(fd, 1048576)
            if not raw: break
            count += len(raw)
            if count > ceiling: raise IntegrityError('stream grew past bound')
            h.update(raw)
        after = os.fstat(fd)
        if count != before.st_size or (before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns) != (after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns):
            raise IntegrityError('file changed during seal')
        return h.hexdigest()
    finally: os.close(fd)

def full_seal(root, *, max_bytes, max_files, max_dirs):
    root = Path(root).absolute()
    if str(root) != str(root.resolve()) or not root.is_dir():
        raise IntegrityError('seal root differs')
    rows = {}; directories = []; total = 0
    for parent, dirs, files in os.walk(root, followlinks=False):
        for name in dirs:
            p = Path(parent)/name
            if p.is_symlink(): raise IntegrityError('seal directory symlink')
            directories.append(str(p.relative_to(root)))
        for name in files:
            p = Path(parent)/name
            total += p.lstat().st_size
            if total > max_bytes or len(rows) >= max_files or len(directories) > max_dirs:
                raise IntegrityError('seal aggregate quota')
            rows[str(p.relative_to(root))] = stream_digest(p, max_bytes)
    if len(directories) > max_dirs: raise IntegrityError('seal directory count')
    return dict(files=rows, bytes=total, directories=sorted(directories))

def verify_seal(root, expected, **limits):
    actual = full_seal(root, **limits)
    if actual != expected:
        raise IntegrityError('final full history/source census or bytes changed')
    return actual
