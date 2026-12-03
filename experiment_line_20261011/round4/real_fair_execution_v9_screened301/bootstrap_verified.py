"""Checked-byte project bootstrap after the CLI admission anchor is authenticated.

The interpreter, stdlib, direct CLI script and canonical command lease are the
explicit cooperative immutable-startup assumptions. Their subsequent hashes
are consistency checks, not proof of the bytes originally executed. This is
not protection against a hostile same-user process, forged in-memory modules,
or runtime/stdlib replacement. No approval or target permission is created.
"""
from pathlib import Path
import hashlib
import sys
import types

BASE=Path(__file__).absolute().parent
PROJECT=BASE.parents[2]
_CONTEXT=None
_LOADED={}
_INITIALIZATIONS=0


def _need(ok, message):
    if not ok:raise RuntimeError(message)


def _read(path,cap=2*1024**2):
    # Independent of all guarded project modules; no bounded_io import cycle.
    import os
    import stat
    p=Path(path);_need(type(cap) is int and 0<=cap<=2097152 and len(str(p).encode())<=4096 and
                       p.is_absolute() and '..' not in p.parts,'bootstrap source path')
    current=Path(p.anchor)
    for component in p.parts[1:]:
        current/=component
        _need(not stat.S_ISLNK(current.lstat().st_mode),'bootstrap source link')
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        before=os.fstat(fd)
        _need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and 0<=before.st_size<=cap,'bootstrap source envelope')
        raw=bytearray()
        while len(raw)<=cap:
            block=os.read(fd,min(65536,cap+1-len(raw)))
            if not block:break
            raw.extend(block)
        after=os.fstat(fd)
        fields=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
        _need(len(raw)==before.st_size and len(raw)<=cap and fields(before)==fields(after),'bootstrap source changed')
        return bytes(raw)
    finally:
        primary=sys.exc_info()[1]
        try:os.close(fd)
        except BaseException:
            if primary is None:raise
            primary.add_note('secondary checked bootstrap close failure')


def _load(name,bindings):
    path=str(BASE/(name+'.py'));expected=bindings.get(path)
    _need(type(expected) is str,'bootstrap missing source: '+name)
    raw=_read(path);_need(hashlib.sha256(raw).hexdigest()==expected,'bootstrap checked bytes differ: '+name)
    cached=sys.modules.get(name)
    if cached is not None:
        _need(_LOADED.get(name)==(cached,path,expected),'unverified bootstrap module already loaded: '+name)
        _need(getattr(cached,'__file__',None)==path,'bootstrap module origin changed')
        return cached
    module=types.ModuleType(name);module.__file__=path;module.__package__='';module.__cached__=None
    module._E15_CHECKED_SOURCE_SHA256=expected
    sys.modules[name]=module
    try:exec(compile(raw,path,'exec',dont_inherit=True),module.__dict__)
    except BaseException:
        sys.modules.pop(name,None)
        raise
    _LOADED[name]=(module,path,expected)
    return module


def _origins(bindings,guard=None):
    _need(len(sys.modules)<=16384,'bootstrap module table envelope')
    for name,module in tuple(sys.modules.items()):
        _need(type(name) is str and len(name)<=256 and name.isascii(),'bootstrap module name envelope')
        path=getattr(module,'__file__',None)
        if not isinstance(path,str):continue
        _need(len(path.encode())<=4096,'bootstrap origin path envelope')
        p=Path(path).absolute()
        if PROJECT not in p.parents:continue
        expected=bindings.get(str(p))
        _need(expected is not None,'unbound loaded project origin: '+name)
        if name=='__main__':
            # Direct CLI code was executed by the trusted invocation, before a
            # project verifier can run. It is explicitly not self-authenticated.
            _need(p.parent==BASE and p.name in ('outer.py','launcher.py','observer.py','real_worker.py','real_audit.py'),
                  'unexpected direct startup entry')
            continue
        if name=='bootstrap_verified':
            _need(module is sys.modules[__name__] and p==BASE/'bootstrap_verified.py' and
                  getattr(module,'_E15_CHECKED_SOURCE_SHA256',None)==expected,'bootstrap helper origin')
            continue
        if name in _LOADED:
            _need(_LOADED[name]==(module,str(p),expected),'checked module cache replaced')
            continue
        loader=getattr(module,'__loader__',None)
        _need(guard is not None and type(loader) is guard.VerifiedLoader and
              loader.origin==str(p) and loader.expected==expected and loader.fullname==name,
              'project module predates checked-byte guard: '+name)


def initialize(admission_path,admission_sha256,admission,spec):
    global _CONTEXT,_INITIALIZATIONS
    _need(_INITIALIZATIONS<8,'bootstrap initialization count')
    _INITIALIZATIONS+=1
    _need(str(admission_path)==str(BASE/'admissions/RUNTIME_ADMISSION.json') and
          admission.get('task')==spec.get('task')=='R04-E26-SCREENED301-INTEGRATION01' and
          admission.get('slot')==spec.get('slot')=='FAIR01/main/20114301/screened/attempt01',
          'bootstrap exact E19 context')
    bindings=spec['source_files']
    _need(type(bindings) is dict and 1<=len(bindings)<=128,'bootstrap bindings absent or oversized')
    context=(str(admission_path),admission_sha256,dict(bindings))
    _need(_CONTEXT is None or _CONTEXT==context,'bootstrap admission context changed')
    if _CONTEXT is None:
        _origins(bindings)
        _load('bounded_events',bindings)
        guard=_load('verified_imports',bindings)
        guard.install(bindings)
        _load('startup_env',bindings)
        runtime=_load('runtime_contract',bindings)
        _CONTEXT=context
    else:
        _load('bounded_events',bindings)
        guard=_load('verified_imports',bindings)
        runtime=_load('runtime_contract',bindings)
        _load('startup_env',bindings)
    _origins(bindings,guard)
    return runtime
