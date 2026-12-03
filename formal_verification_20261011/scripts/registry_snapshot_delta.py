#!/usr/bin/env python3
"""Append an immutable source snapshot delta; never rewrite initial inventory."""
import hashlib,json,re
from collections import Counter
from datetime import datetime,timezone
from pathlib import Path
from registry_build import ROOT,AUDIT,files,family,provenance,write_json
start=datetime.now(timezone.utc); stamp=start.strftime('%Y%m%dT%H%M%S%fZ')
initial=json.loads((AUDIT/'source_snapshot_initial.json').read_text())
old={x['path']:x for x in initial['files']}; rows=[]; aliases=set();envs=Counter();includes=[]
for rel in files():
    p=ROOT/rel; before=p.stat(); h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    after=p.stat(); digest=h.hexdigest(); prev=old.get(str(rel))
    state='new' if prev is None else ('unchanged' if prev['sha256']==digest else 'changed')
    rows.append({'path':str(rel),'sha256':digest,'bytes':after.st_size,'mtime_ns':after.st_mtime_ns,'stable_during_hash':(before.st_size,before.st_mtime_ns)==(after.st_size,after.st_mtime_ns),'change_from_initial':state,'initial_sha256':prev['sha256'] if prev else None,'family':family(rel),'provenance':provenance(rel)})
    if rel.suffix=='.tex':
        try:s=p.read_text()
        except UnicodeError:continue
        # Scan the whole file, including include-ready fragments without document environments.
        aliases.update(re.findall(r'\\newtheorem\*?\{([^}]+)\}',s))
        envs.update(re.findall(r'\\begin\{([^}]+)\}',s))
        for m in re.finditer(r'\\(input|include)\s*\{([^}]+)\}',s):
            target=m[2]; candidates=[rel.parent/target,Path(target)]
            candidates=[q if q.suffix else q.with_suffix('.tex') for q in candidates]
            resolved=[str(q) for q in candidates if (ROOT/q).is_file()]
            includes.append({'source':str(rel),'line':s.count('\n',0,m.start())+1,'command':m[1],'literal_target':target,'resolved_candidates':list(dict.fromkeys(resolved)),'status':'literal_resolved' if resolved else 'unresolved_literal_or_macro'})
current={x['path'] for x in rows}; removed=[x for x in old if x not in current]
out=AUDIT/f'source_snapshot_delta_{stamp}.json'
write_json(out,{'schema_version':1,'snapshot_started_utc':start.isoformat(),'snapshot_finished_utc':datetime.now(timezone.utc).isoformat(),'initial_snapshot':'source_snapshot_initial.json','scope':initial['scope'],'not_a_completeness_claim':True,'files':rows,'removed_since_initial':removed,'summary':dict(Counter(x['change_from_initial'] for x in rows))})
write_json(AUDIT/f'tex_inclusion_audit_{stamp}.json',{'snapshot':out.name,'whole_files_scanned':sum(x['path'].endswith('.tex') for x in rows),'declared_environment_names':sorted(aliases),'all_environment_occurrences':dict(envs),'includes':includes,'warnings':['Literal include graph is not TeX macro execution. Unresolved macro-generated and external paths require manual inspection.','Regex occurrence counts are not counts of distinct mathematical claims; prose and unnumbered formulas require semantic inventory.','No begin-document filter: include-ready fragments and preamble content both scanned.']})
print(json.dumps({'snapshot':out.name,'files':len(rows),'changes':dict(Counter(x['change_from_initial'] for x in rows)),'removed':len(removed),'unstable':sum(not x['stable_during_hash'] for x in rows),'declared_environments':sorted(aliases),'include_count':len(includes),'unresolved_includes':sum(x['status']!='literal_resolved' for x in includes)}))
