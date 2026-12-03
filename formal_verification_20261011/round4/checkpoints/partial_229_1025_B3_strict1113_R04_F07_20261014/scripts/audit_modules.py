"""Export actual types and transitive axioms for a stable subset while other modules evolve."""
from pathlib import Path
import argparse,datetime,hashlib,json,os,re,subprocess

args=argparse.ArgumentParser();args.add_argument('--name',required=True);args.add_argument('modules',nargs='+');a=args.parse_args()
root=Path(__file__).resolve().parents[1];project=root.parent
assert not (project/'research/continuous_20261012/STOP.json').exists()
assert json.loads((project/'research/continuous_20261012/CONTROL.json').read_text())['mode']=='active'
assert re.fullmatch(r'[A-Za-z0-9_]+',a.name)
decl=[]
for m in a.modules:
    assert re.fullmatch(r'Project\.[A-Za-z0-9_]+',m)
    p=root/'lean'/Path(*m.split('.')).with_suffix('.lean');s=p.read_text();ns=re.search(r'^namespace (\S+)',s,re.M).group(1)
    for match in re.finditer(r'^(?:theorem|lemma) (\w+)\b',s,re.M):
        decl.append({'declaration':ns+'.'+match.group(1),'module':m,'source':str(p.relative_to(root)),
                     'line':s[:match.start()].count('\n')+1,'statement':None,
                     'statement_origin':'compiler_exported_type_after_audit',
                     'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
dest=root/'round4/audits'/f'{a.name}_{stamp}';dest.mkdir(parents=True)
audit=root/'lean'/f'Round4Audit_{a.name}.lean'
audit.write_text(''.join('import '+m+'\n' for m in a.modules)+'set_option format.width 140\n'+''.join(f'#check @{d["declaration"]}\n#print axioms {d["declaration"]}\n' for d in decl))
env=os.environ.copy();env.update(PATH=str(root/'toolchain/lean-4.34.1-darwin_aarch64/bin')+os.pathsep+env['PATH'],LEAN_NUM_THREADS='2')
commands=[]
def run(cmd,log):
    start=datetime.datetime.now(datetime.timezone.utc).isoformat()
    with (dest/log).open('w') as f:r=subprocess.run(cmd,cwd=root/'lean',env=env,stdout=f,stderr=subprocess.STDOUT)
    commands.append({'command':cmd,'mode':'incremental','started_utc':start,'exit_code':r.returncode,'log':str((dest/log).relative_to(root))})
    (dest/'commands.json').write_text(json.dumps(commands,indent=2)+'\n')
    if r.returncode:print((dest/log).read_text());raise SystemExit(r.returncode)
for m in a.modules:run(['lake','--wfail','build',m],m+'.build.log')
run(['lake','env','lean',audit.name],'types_axioms.log')
output=(dest/'types_axioms.log').read_text();previous=0
for d in decl:
    match=re.search("'"+re.escape(d['declaration'])+r"' (?:depends on axioms: \[([^]]*)\]|does not depend on any axioms)",output,re.S)
    assert match,d['declaration']
    ax=[s.strip() for s in (match.group(1) or '').split(',') if s.strip()]
    assert set(ax)<={'propext','Classical.choice','Quot.sound'},(d['declaration'],ax)
    assert hashlib.sha256((root/d['source']).read_bytes()).hexdigest()==d['source_sha256']
    actual_type=output[previous:match.start()].strip()
    d.update(statement=actual_type,compilation_status='passed',axiom_audit='passed',axioms=ax,elaborated_type_output=actual_type,type_log=str((dest/'types_axioms.log').relative_to(root)))
    previous=match.end()
(dest/'verified_declarations.json').write_text(json.dumps(decl,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({'audit_directory':str(dest.relative_to(root)),'declarations':len(decl),'axioms':'standard_only','source_fidelity':'requires_separate_review'},indent=2))
