from pathlib import Path
import hashlib,json,datetime,shutil
w=Path(__file__).resolve().parents[2];r=w/'cross_stage_audit_work';dest=r/'historical_snapshot'
assert not dest.exists()
files=set()
for phase in [8,9,10]:
 root=w/f'phase{phase}_research_work'
 for p in (root/'manuscript').rglob('*'):
  if p.is_file() and p.suffix in {'.tex','.bib','.sty','.cls','.md','.sh'}:files.add(p)
 for p in (root/'research/experiments').rglob('*'):
  if p.is_file() and not any(c in {'__pycache__','matplotlib_cache','cache'} for c in p.parts):files.add(p)
 for p in root.glob('PHASE*_*.md'):files.add(p)
for rel in ['phase8_research_work/research/audit','phase9_research_work/research/prior_art','phase8_research_work/imports/v1/curvature_hierarchy_v1_source']:
 for p in (w/rel).rglob('*'):
  if p.is_file() and p.suffix not in {'.zip','.pdf','.aux','.log','.out','.png'} and '__pycache__' not in p.parts:files.add(p)
rows={}
for p in sorted(files):
 rel=p.relative_to(w);target=dest/rel;target.parent.mkdir(parents=True,exist_ok=True)
 with target.open('xb') as f:f.write(p.read_bytes())
 h=hashlib.sha256(p.read_bytes()).hexdigest();assert hashlib.sha256(target.read_bytes()).hexdigest()==h
 rows[str(rel)]={'bytes':target.stat().st_size,'sha256':h}
(r/'qa/historical_snapshot_manifest.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'note':'Read-only exact byte copies of selected old evidence, not rerun or amended. ZIP maps these paths beside cross_stage_audit_work for existing relative-path replay.','files':rows,'count':len(rows)},ensure_ascii=False,indent=2)+'\n')
print({'files':len(rows),'bytes':sum(v['bytes'] for v in rows.values())})
