import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import types

def sha(raw):return hashlib.sha256(raw).hexdigest()
def check(ok,msg):
    if not ok:raise AssertionError(msg)
def reject(fn,typ=Exception):
    try:fn()
    except typ as exc:return type(exc).__name__+':'+str(exc)[:256]
    raise AssertionError('expected reject')
pp=Path(sys.argv[1]);raw=pp.read_bytes();check(sha(raw)==sys.argv[2] and len(raw)<=65536,'plan pin');plan=json.loads(raw)
check(sha(Path(__file__).read_bytes())==plan['harness']['sha256'],'harness pin')
check(dict(os.environ)==plan['environment'] and sys.executable==plan['runtime']['path'],'exact environment/runtime')
check(sha(Path(sys.executable).read_bytes())==plan['runtime']['sha256'],'runtime pin')
src=Path(plan['source']['path']).read_bytes();check(sha(src)==plan['source']['sha256'],'source pin')
h=types.ModuleType('_e22_fixture_parent');h.__file__=plan['source']['path'];exec(compile(src,h.__file__,'exec'),h.__dict__)
root=Path(plan['output']);root.mkdir(mode=0o700);results=[]
def new(name):
    p=root/name;p.mkdir(mode=0o700);return p
def run(p,mode='prepare',sync=os.fsync):
    report=h.blank(mode);h.prepare(str(p),mode,report,sync);return report
def no_leaves(p):return all(not (p/n/h.LEAF).exists() for n in h.NAMES)
def case(name,fn):results.append({'name':name,'pass':True,'evidence':fn()})
def missing():
    p=new('missing');r=run(p);check(r['created']==list(h.NAMES),'three fixed creations')
    check(set(x.name for x in p.iterdir())==set(h.NAMES) and no_leaves(p),'no other paths')
    check(all(stat.S_IMODE((p/n).lstat().st_mode)==0o700 for n in h.NAMES),'permissions')
    v=run(p,'verify');check(v['parents']==r['parents'] and not v['created'] and v['counts']['fsync_attempts']==0,'read-only verify same identity');return {'prepare':r,'verify':v}
def existing():
    p=new('existing')
    for n in h.NAMES:(p/n).mkdir(mode=0o700);(p/n/'harmless.txt').write_bytes(b'fixture-data')
    before={n:((p/n).stat().st_ino,sha((p/n/'harmless.txt').read_bytes())) for n in h.NAMES};r=run(p)
    check(not r['created'] and before=={n:((p/n).stat().st_ino,sha((p/n/'harmless.txt').read_bytes())) for n in h.NAMES} and no_leaves(p),'existing preserved');return r
def conflicts():
    out=[]
    for kind in ('file','symlink','wrong-mode'):
        p=new('conflict-'+kind);q=p/'runs'
        if kind=='file':q.write_bytes(b'fixed-conflict')
        elif kind=='symlink':(p/'fake-target').mkdir(mode=0o700);q.symlink_to(p/'fake-target',target_is_directory=True)
        else:q.mkdir(mode=0o755);q.chmod(0o755)
        before=q.lstat();report=h.blank('prepare');why=reject(lambda:h.prepare(str(p),'prepare',report))
        after=q.lstat();check((before.st_dev,before.st_ino,before.st_mode)==(after.st_dev,after.st_ino,after.st_mode),'conflict unchanged')
        check((p/'outer_runs').is_dir() and not (p/'overhead').exists() and not report['prepared_or_verified'] and no_leaves(p),'partial retained no leaf')
        out.append({'kind':kind,'failure':why,'report':report})
    return out
def sync_failure():
    p=new('sync-failure');report=h.blank('prepare')
    def fail(fd):raise OSError('FROZEN_FAKE_FSYNC_FAILURE')
    why=reject(lambda:h.prepare(str(p),'prepare',report,fail),OSError)
    check(report['created']==['outer_runs'] and (p/'outer_runs').is_dir() and not (p/'runs').exists() and not report['prepared_or_verified'],'retained partial sync failure')
    verify=h.blank('verify');why2=reject(lambda:h.prepare(str(p),'verify',verify),RuntimeError)
    check(not verify['created'] and not (p/'runs').exists(),'missing verify does not create');return {'failure':why,'report':report,'verify_failure':why2,'verify':verify}
def bad_roots():
    out=[]
    for kind in ('missing','file','symlink'):
        p=root/('bad-'+kind)
        if kind=='file':p.write_bytes(b'fake-file')
        elif kind=='symlink':target=new('fake-root-target');p.symlink_to(target,target_is_directory=True)
        report=h.blank('prepare');why=reject(lambda:h.prepare(str(p),'prepare',report))
        check(not report['created'],'no creation under bad root')
        if kind=='symlink':check(not list(target.iterdir()),'symlink target untouched')
        out.append({'kind':kind,'failure':why,'report':report})
    return out
def history():
    p=new('fake-coordination');fd=os.open(p,h.FLAGS)
    try:
        for name in h.ONCE_NAMES:
            sentinel=p/name;sentinel.write_bytes(b'fixture-once-do-not-reset');digest=sha(sentinel.read_bytes())
            why=reject(lambda:h.absent_at(fd,name),RuntimeError);check(sha(sentinel.read_bytes())==digest,'once unchanged')
        link=p/'dangling-once';link.symlink_to(p/'absent-target');reject(lambda:h.absent_at(fd,link.name),RuntimeError)
    finally:os.close(fd)
    return {'only_generic_absence_predicate':True,'genuine_history_not_tested':True,'preserved_names':list(h.ONCE_NAMES),'no_commit_called':True}
failed=None
try:
    case('missing_three_and_verify',missing)
    case('qualified_existing_preserved',existing)
    case('three_conflicts_and_partial_retention',conflicts)
    case('fsync_failure_then_readonly_rejection',sync_failure)
    case('bad_roots',bad_roots)
    case('fake_once_conflicts_preserved',history)
except BaseException as exc:failed=type(exc).__name__+':'+str(exc)[:512]
report={'schema':'E22-fake-directory-fixture-result-v1','fixture_only':True,'source':plan['source'],'plan_sha256':sys.argv[2],'cases':results,'failure':failed,'pass':failed is None and len(results)==6,'production_main_called':False,'target_executed':False,'genuine_authority_tested':False,'signals_or_children':False}
raw=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode();check(len(raw)<=65536,'result cap')
with (root/'RESULTS.json').open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
print(json.dumps({'fixture_only':True,'pass':report['pass'],'cases':len(results),'failure':failed,'result_sha256':sha(raw)}));sys.exit(0 if report['pass'] else 1)
