#!/usr/bin/env python3
"""Discover candidates in the latest appended delta without duplicating source claims.

The four stable Round 3 source environments were reviewed manually; only those
known IDs map automatically here. All other candidates remain unclassified.
"""
import ast,hashlib,json,re
from pathlib import Path
from registry_build import ROOT,AUDIT,write_json,THEOREM,DISPLAY
p=sorted(AUDIT.glob('source_snapshot_delta_*.json'))[-1]
snapshot=json.loads(p.read_text());r=json.loads((AUDIT/'claim_registry.json').read_text())
by={c['id']:c for c in r['claims']};rows=[]
for entry in snapshot['files']:
    if entry['change_from_initial']=='unchanged':continue
    path=Path(entry['path'])
    if path.suffix not in {'.md','.tex','.py'}:continue
    try:text=(ROOT/path).read_text()
    except UnicodeError:continue
    digest=hashlib.sha256(text.encode()).hexdigest()
    if digest!=entry['sha256']:raise RuntimeError('Source changed after snapshot: '+str(path))
    if path.suffix=='.tex':
        for m in THEOREM.finditer(text):
            row={'path':str(path),'sha256':digest,'kind':'assertion_environment','line_start':text.count('\n',0,m.start())+1,'line_end':text.count('\n',0,m.end())+1,'text':m[0]}
            stable=re.search(r'R3-(C[0-5])',m[0]);row['claim_id']='F09-round3-'+stable[1] if stable else None
            if row['claim_id']:
                c=by[row['claim_id']];occ={k:row[k] for k in ['path','sha256','line_start','line_end']};occ.update(anchor=None,mapping='reviewed_round3_manuscript_statement',review_notes='Strict manuscript C5 discard threshold specializes the weak interface threshold; both originals retained.')
                if not any(x['path']==occ['path'] and x['line_start']==occ['line_start'] for x in c['source_occurrences']):c['source_occurrences'].append(occ)
            rows.append(row)
    for m in DISPLAY.finditer(text):rows.append({'path':str(path),'sha256':digest,'kind':'displayed_math_pending_semantic_classification','line_start':text.count('\n',0,m.start())+1,'line_end':text.count('\n',0,m.end())+1,'text':m[0]})
    if path.suffix=='.py':
        try:tree=ast.parse(text)
        except SyntaxError:continue
        for n in ast.walk(tree):
            if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):rows.append({'path':str(path),'sha256':digest,'kind':'function_contract_pending_classification','line_start':n.lineno,'line_end':n.end_lineno,'function':n.name})
target=AUDIT/('candidate_inventory_'+p.stem+'.jsonl')
target.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows))
r['delta_candidate_inventory']={'snapshot':p.name,'locations':len(rows),'registered_assertions':sum(bool(x.get('claim_id')) for x in rows),'not_exhaustive_inline_math':True}
write_json(AUDIT/'claim_registry.json',r)
print(json.dumps(r['delta_candidate_inventory']))
