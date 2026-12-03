"""F24-OPEN01 fixed three-parent preparation; not target or authority.
Production CLI is usable only under the exact reviewed coordinator contract.
Generic prepare() exists solely for the pinned fake-root metadata fixtures.
"""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import stat
import sys

BASE=Path(__file__).absolute().parent
COORD=BASE.parent/'real_fair_execution_v2/coordination'
NAMES=('outer_runs','runs','overhead')
LEAF='FAIR01_main_20114300_candidate_attempt01'
ONCE_NAMES=('CANDIDATE_20114300_HOST_ONCE','CANDIDATE_20114300_ONCE','ACTIVE_CANDIDATE_20114300.json')
HISTORY_SHA='c4985e0a6702f0e907ee143c4d1a21b02b93461f73328decd54260818ce79b91'
FLAGS=os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW

def need(ok,msg):
    if not ok:raise RuntimeError(msg)

def absent_at(fd,name):
    try:os.stat(name,dir_fd=fd,follow_symlinks=False)
    except FileNotFoundError:return
    raise RuntimeError('existing or ambiguous original-attempt path: '+name)

def open_root(root,counts):
    p=Path(root);need(p.is_absolute() and str(p)==str(root) and '..' not in p.parts and len(str(p).encode())<=4096 and len(p.parts)<=64,'fixed root shape')
    fd=os.open(p.anchor,FLAGS);counts['opens']+=1
    try:
        for component in p.parts[1:]:
            nxt=os.open(component,FLAGS,dir_fd=fd);counts['opens']+=1;os.close(fd);fd=nxt
        st=os.fstat(fd);counts['stats']+=1
        need(st.st_uid==os.geteuid() and stat.S_ISDIR(st.st_mode) and not (stat.S_IMODE(st.st_mode)&0o022),'root owner/type/write permissions')
        return fd
    except BaseException:os.close(fd);raise

def checked_parent(fd,name,counts):
    before=os.stat(name,dir_fd=fd,follow_symlinks=False);counts['stats']+=1
    need(stat.S_ISDIR(before.st_mode) and before.st_uid==os.geteuid() and stat.S_IMODE(before.st_mode)==0o700,'parent must be owned nonlinked0700 directory')
    child=os.open(name,FLAGS,dir_fd=fd);counts['opens']+=1
    try:
        after=os.fstat(child);counts['stats']+=1
        need((before.st_dev,before.st_ino,before.st_mode,before.st_uid)==(after.st_dev,after.st_ino,after.st_mode,after.st_uid),'directory changed while opening')
        absent_at(child,LEAF);counts['stats']+=1
        return child,{'name':name,'device':after.st_dev,'inode':after.st_ino,'mode':stat.S_IMODE(after.st_mode),'owner':after.st_uid}
    except BaseException:os.close(child);raise

def prepare(root,mode,report,sync=os.fsync):
    """No mkdir of root or leaves, no scan/chmod/delete/rename, no runtime code."""
    need(mode in ('prepare','verify'),'fixed mode');counts=report['counts'];fd=open_root(root,counts);rows=[]
    try:
        for name in NAMES:
            try:os.stat(name,dir_fd=fd,follow_symlinks=False);counts['stats']+=1
            except FileNotFoundError:
                counts['stats']+=1;need(mode=='prepare','required parent missing before commit')
                counts['mkdir_attempts']+=1;os.mkdir(name,0o700,dir_fd=fd);report['created'].append(name)
            child,row=checked_parent(fd,name,counts)
            try:
                if mode=='prepare':
                    counts['fsync_attempts']+=1;sync(child)
                    counts['fsync_attempts']+=1;sync(fd)
            finally:os.close(child)
            rows.append(row)
        for name,expected in zip(NAMES,rows):
            child,row=checked_parent(fd,name,counts)
            try:need(row==expected,'parent changed before completion')
            finally:os.close(child)
        report['parents']=rows;report['prepared_or_verified']=True
        return report
    finally:os.close(fd)

def blank(mode):
    return {'schema':'E22-three-parent-result-v1','mode':mode,'prepared_or_verified':False,'created':[],'parents':[],
            'counts':{'opens':0,'stats':0,'mkdir_attempts':0,'fsync_attempts':0},'target_consumed_by_this_step':False,'execution_admission':False}

def main():
    need(len(sys.argv)==2 and sys.argv[1] in ('prepare','verify'),'exact fixed CLI');mode=sys.argv[1];report=blank(mode);locks=[]
    try:
        # Only existing original locks; never nested under another holder.
        for name in ('phase.lock','slot0.lock','slot1.lock'):
            fd=os.open(COORD/name,os.O_RDWR|os.O_NOFOLLOW);locks.append(fd)
            st=os.fstat(fd);need(stat.S_ISREG(st.st_mode) and st.st_nlink==1,'original lock type')
            fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        fd=os.open(COORD/'PHASE.json',os.O_RDONLY|os.O_NOFOLLOW)
        try:
            st=os.fstat(fd);need(stat.S_ISREG(st.st_mode) and st.st_nlink==1 and st.st_size<=65536,'history file')
            with os.fdopen(fd,'rb',closefd=False) as stream:raw=stream.read(65537)
        finally:os.close(fd)
        need(len(raw)<=65536 and hashlib.sha256(raw).hexdigest()==HISTORY_SHA,'immutable failed phase')
        need(json.loads(raw).get('phase')=='target_failed_unknown','history state')
        cfd=os.open(COORD,FLAGS)
        try:
            for name in ONCE_NAMES:absent_at(cfd,name)
        finally:os.close(cfd)
        report=prepare(str(BASE),mode,report)
        report['scope']='Only three parents. Trusted coordinator verified genuine future F26/ENTRY/coordinator/spec/grant and persistent once history; this result does not certify them.'
    except BaseException as exc:
        report['failure']=type(exc).__name__+':'+str(exc)[:512]
        report['unknown_native_effects_possible']=True
    finally:
        for fd in reversed(locks):os.close(fd)
    raw=(json.dumps(report,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode()
    need(len(raw)<=8192,'bounded result');sys.stdout.buffer.write(raw);sys.stdout.buffer.flush()
    return 0 if report['prepared_or_verified'] else 125

if __name__=='__main__':sys.exit(main())
