"""Exact runtime dependency consistency and checked NumPy import boundaries.

No import of NumPy is performed by this module. Native extension loading uses
its ordinary loader after hash validation and assumes immutable dependencies;
OS/dyld and the already running interpreter/stdlib are startup trust anchors.
"""
from bounded_events import (EVENTS, EventBudget, checked_name, MODULE_TABLE_LIMIT,
                            MAX_PATH_CHARS, MAX_RUNTIME_MEMBERS)
import hashlib
import importlib.abc
import importlib.machinery
import importlib.util
import os
from pathlib import Path
import stat
import sys

_INSTALLED=None

def _need(ok,message):
    if not ok:raise RuntimeError(message)

def _numpy_name(name):
    checked_name(name)
    parts=name.split('.')
    _need(parts[0]=='numpy' and all(part.isidentifier() for part in parts),'NumPy module name grammar')
    return name

def _digest(path,cap,expected_size=None):
    _need(type(path) is str and len(path)<=MAX_PATH_CHARS,'runtime dependency path length')
    p=Path(path)
    _need(p.is_absolute() and str(p)==str(p.resolve()),'runtime dependency canonical path')
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        before=os.fstat(fd)
        _need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and 0<=before.st_size<=cap,'runtime dependency envelope')
        limit=before.st_size if expected_size is None else expected_size
        _need(type(limit) is int and 0<=limit<=cap and before.st_size==limit,'runtime dependency fixed size')
        h=hashlib.sha256();count=0
        while True:
            raw=os.read(fd,min(1048576,limit-count+1))
            if not raw:break
            count+=len(raw);_need(count<=limit,'runtime dependency grew')
            h.update(raw)
        after=os.fstat(fd)
        fields=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
        _need(count==before.st_size and fields(before)==fields(after),'runtime dependency changed')
        return h.hexdigest(),count
    finally:os.close(fd)

def manifest(pin):
    EVENTS.take('runtime_manifest_parse')
    from runtime_contract import read,parse
    _need(type(pin) is dict and set(pin)=={'path','sha256'},'runtime manifest pin')
    raw=read(pin['path'],1048576)
    _need(hashlib.sha256(raw).hexdigest()==pin['sha256'],'runtime manifest hash')
    m=parse(raw)
    _need(m['schema']=='E15-runtime-dependencies-v1' and m['numpy_version']=='2.3.5' and
          type(m['files']) is dict and 0<len(m['files'])<=MAX_RUNTIME_MEMBERS and m['max_file_bytes']==134217728,
          'runtime dependency schema/quota')
    for p,row in m['files'].items():
        _need(type(p) is str and len(p)<=MAX_PATH_CHARS,'runtime dependency path envelope')
        _need(type(row) is dict and set(row)=={'sha256','bytes'} and type(row['bytes']) is int and
              0<=row['bytes']<=m['max_file_bytes'] and type(row['sha256']) is str and len(row['sha256'])==64,
              'runtime dependency member')
    _need(sum(r['bytes'] for r in m['files'].values())==m['total_bytes']<=128*1024**2,
          'runtime dependency aggregate bytes')
    return m

def verify_manifest(pin):
    EVENTS.take('runtime_manifest_verify')
    m=manifest(pin)
    for path,row in m['files'].items():
        _need(_digest(path,m['max_file_bytes'],row['bytes'])==(row['sha256'],row['bytes']),'runtime dependency differs: '+path)
    return dict(files=len(m['files']),bytes=m['total_bytes'],manifest_sha256=pin['sha256'])

class CheckedNumpyLoader(importlib.abc.Loader):
    def __init__(self,name,origin,row,package,wrapped):
        self.name,self.origin,self.row,self.package,self.wrapped=name,origin,row,package,wrapped
    def create_module(self,spec):
        EVENTS.take('numpy_create');_numpy_name(self.name)
        _need(_digest(self.origin,134217728,self.row['bytes'])==(self.row['sha256'],self.row['bytes']), 'NumPy member changed before load')
        return self.wrapped.create_module(spec) if self.origin.endswith(('.so','.dylib')) else None
    def exec_module(self,module):
        EVENTS.take('numpy_exec');_numpy_name(self.name)
        if self.origin.endswith('.py'):
            from runtime_contract import read
            raw=read(self.origin,2*1024**2)
            _need(len(raw)==self.row['bytes'] and hashlib.sha256(raw).hexdigest()==self.row['sha256'],
                  'NumPy source changed at actual import')
            module.__file__=self.origin;module.__cached__=None
            if self.package:module.__path__=[str(Path(self.origin).parent)]
            exec(compile(raw,self.origin,'exec',dont_inherit=True),module.__dict__)
        else:
            _need(_digest(self.origin,134217728,self.row['bytes'])==(self.row['sha256'],self.row['bytes']), 'NumPy extension changed before execution')
            self.wrapped.exec_module(module)

class CheckedNumpyFinder(importlib.abc.MetaPathFinder):
    def __init__(self,m,pin):self.m,self.pin=m,dict(pin)
    def find_spec(self,fullname,path=None,target=None):
        checked_name(fullname)
        if fullname.split('.')[0]!='numpy':return None
        EVENTS.take('numpy_find')
        _numpy_name(fullname)
        found=importlib.machinery.PathFinder.find_spec(fullname,path)
        _need(found is not None and found.origin not in (None,'built-in','frozen'),'unbound NumPy origin')
        origin=str(Path(found.origin).absolute())
        _need(Path(origin).is_relative_to(Path(self.m['numpy_root'])) and origin in self.m['files'] and
              (origin.endswith('.py') or origin.endswith('.so')),'NumPy import outside exact runtime inventory')
        loader=CheckedNumpyLoader(fullname,origin,self.m['files'][origin],found.submodule_search_locations is not None,found.loader)
        return importlib.util.spec_from_loader(fullname,loader,origin=origin,
            is_package=found.submodule_search_locations is not None)

def install_for_numeric(pin):
    global _INSTALLED
    EVENTS.take('numpy_install')
    if _INSTALLED is not None:
        _need(_INSTALLED.pin==pin,'NumPy import binding changed');return
    _need(len(sys.modules)<=MODULE_TABLE_LIMIT,'module table envelope')
    EVENTS.take('module_table_name',len(sys.modules))
    for name in sys.modules:
        checked_name(name)
        _need(name.split('.')[0]!='numpy','NumPy imported before approved guarded entry')
    _need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'isolated runtime required')
    m=manifest(pin)
    _INSTALLED=CheckedNumpyFinder(m,pin)
    sys.meta_path.insert(0,_INSTALLED)

def verify_loaded_numeric(pin):
    EVENTS.take('numpy_final_scan')
    _need(len(sys.modules)<=MODULE_TABLE_LIMIT,'module table envelope before copy')
    EVENTS.take('module_table_name',len(sys.modules))
    m=manifest(pin);rows=[]
    local=EventBudget({'rows': MAX_RUNTIME_MEMBERS})
    for name,module in tuple(sys.modules.items()):
        checked_name(name)
        if name.split('.')[0]!='numpy':continue
        EVENTS.take('numpy_final_alias')
        _numpy_name(name)
        file=getattr(module,'__file__',None)
        if file is None:continue  # Counted even for pure in-memory compatibility aliases.
        _need(type(file) is str and len(file)<=MAX_PATH_CHARS,'loaded NumPy path envelope')
        origin=str(Path(file).absolute());row=m['files'].get(origin)
        _need(row is not None and Path(origin).is_relative_to(Path(m['numpy_root'])), 'loaded NumPy module origin differs')
        # Both counters are charged before hashing or growing the returned list.
        local.take('rows');EVENTS.take('numpy_final_row')
        _need(_digest(origin,134217728,row['bytes'])==(row['sha256'],row['bytes']), 'loaded NumPy member changed')
        rows.append(dict(module=name,path=origin,sha256=row['sha256']))
    _need(rows,'numeric audit has no NumPy imports')
    return rows
