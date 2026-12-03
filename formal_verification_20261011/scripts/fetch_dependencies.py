"""Fetch exactly pinned, official proof dependencies into this task only."""
import json, pathlib, subprocess, datetime
root=pathlib.Path(__file__).resolve().parents[1]
m=json.loads((root/'lean/lake-manifest.json').read_text())
logs=[]
for pkg in m['packages']:
 p=root/'lean/.lake/packages'/pkg['name']
 if not p.exists():
  for args in [['git','init',str(p)],['git','-C',str(p),'remote','add','origin',pkg['url']],['git','-C',str(p),'fetch','--depth','1','origin',pkg['rev']],['git','-C',str(p),'checkout','--detach','FETCH_HEAD']]:
   r=subprocess.run(args,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
   logs.append({'command':args,'exit_code':r.returncode,'output':r.stdout})
   if r.returncode:
    (root/'logs/dependency_fetch.json').write_text(json.dumps(logs,indent=2));raise SystemExit(r.returncode)
 got=subprocess.check_output(['git','-C',str(p),'rev-parse','HEAD'],text=True).strip()
 assert got==pkg['rev'],(got,pkg['rev'])
 print(pkg['name'],got,flush=True)
(root/'logs/dependency_fetch.json').write_text(json.dumps(logs,indent=2))
