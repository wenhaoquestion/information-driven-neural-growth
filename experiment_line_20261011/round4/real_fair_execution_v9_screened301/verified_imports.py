"""Hash pinned project source bytes at actual import; no historical full rehash loop.

Cooperative immutable-source contract, not hostile-process isolation. Runtime
stdlib/NumPy bindings are checked separately; no new import is authorized here.
"""
from bounded_events import EVENTS, checked_name, MAX_PROJECT_SOURCES, MAX_PATH_CHARS
import hashlib
import os
import stat
import importlib.abc
import importlib.machinery
import importlib.util
from pathlib import Path
import sys

PROJECT = Path(__file__).resolve().parents[3]
MODULE_ROOT = Path(__file__).resolve().parent
_INSTALLED = None

class VerifiedLoader(importlib.abc.Loader):
    def __init__(self, fullname, origin, expected, package):
        self.fullname, self.origin, self.expected, self.package = fullname, origin, expected, package
    def create_module(self, spec):
        EVENTS.take('project_create')
        checked_name(self.fullname)
        return None
    def exec_module(self, module):
        EVENTS.take('project_exec')
        checked_name(self.fullname)
        path = Path(self.origin)
        if str(path) != str(path.resolve()) or any(p.is_symlink() for p in (path,*path.parents)):
            raise ImportError('project source symlink')
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
        try:
            before = os.fstat(fd)
            if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1 or before.st_size > 2*1024**2:
                raise ImportError('project source envelope')
            with os.fdopen(fd, 'rb', closefd=False) as f:
                raw = f.read(2*1024**2+1)
            after = os.fstat(fd)
            if len(raw) != before.st_size or (before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns) != (after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns):
                raise ImportError('source changed while loading')
        finally:
            os.close(fd)
        if hashlib.sha256(raw).hexdigest() != self.expected:
            raise ImportError('source changed before actual import: ' + self.origin)
        module.__file__ = self.origin
        module.__cached__ = None
        if self.package:
            module.__path__ = [str(Path(self.origin).parent)]
        exec(compile(raw, self.origin, 'exec', dont_inherit=True), module.__dict__)

class VerifiedFinder(importlib.abc.MetaPathFinder):
    def __init__(self, bindings):
        self.bindings = dict(bindings)
        self.flat_modules = {}
        for origin, expected in self.bindings.items():
            source = Path(origin)
            if source.parent != MODULE_ROOT or source.suffix != '.py':
                continue
            name = source.stem
            checked_name(name)
            if str(source) != origin or name == '__init__' or not name.isidentifier():
                raise ImportError('unsupported bound flat module path/name')
            if (name in sys.builtin_module_names or name in sys.stdlib_module_names or
                    importlib.machinery.FrozenImporter.find_spec(name) is not None):
                raise ImportError('bound project module shadows interpreter module')
            if name in self.flat_modules:
                raise ImportError('ambiguous bound flat module')
            self.flat_modules[name] = (origin, expected)
    def find_spec(self, fullname, path=None, target=None):
        EVENTS.take('project_find')
        checked_name(fullname)
        # The checked module's own directory defines the flat project namespace.
        # Bindings authenticate bytes; this route supplies isolated discovery.
        if path is None and '.' not in fullname and fullname in self.flat_modules:
            origin, expected = self.flat_modules[fullname]
            return importlib.util.spec_from_loader(fullname,
                VerifiedLoader(fullname, origin, expected, False), origin=origin, is_package=False)
        found = importlib.machinery.PathFinder.find_spec(fullname, path)
        if found is None or found.origin in (None, 'built-in', 'frozen'):
            return None
        origin = Path(found.origin).absolute()
        if PROJECT not in origin.parents:
            return None
        if str(origin) != str(origin.resolve()) or origin.suffix != '.py' or str(origin) not in self.bindings:
            raise ImportError('unbound project module origin: ' + str(origin))
        return importlib.util.spec_from_loader(fullname,
            VerifiedLoader(fullname, str(origin), self.bindings[str(origin)], found.submodule_search_locations is not None),
            origin=str(origin), is_package=found.submodule_search_locations is not None)

def install(bindings):
    global _INSTALLED
    EVENTS.take('project_install')
    if type(bindings) is not dict or not 0 < len(bindings) <= MAX_PROJECT_SOURCES:
        raise ImportError('project binding count envelope')
    for path, digest in bindings.items():
        if type(path) is not str or len(path) > MAX_PATH_CHARS or type(digest) is not str or len(digest) != 64:
            raise ImportError('project binding row envelope')
    if _INSTALLED is not None:
        if _INSTALLED.bindings != bindings:
            raise ImportError('verified import bindings changed')
        return
    if not sys.dont_write_bytecode or not sys.flags.isolated or not sys.flags.no_site:
        raise ImportError('verified source loading requires isolated no-site/no-bytecode runtime')
    _INSTALLED = VerifiedFinder(bindings)
    sys.meta_path.insert(0, _INSTALLED)
