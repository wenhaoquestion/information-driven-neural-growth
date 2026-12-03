#!/usr/bin/env python3
"""Freeze only referenced textual inputs; do not mutate source IDs or cutoff.

A recorded historical digest that differs from the available bytes remains an
explicit unavailable variant. No file is synthesized to pretend it matches an
unavailable original, and existing frozen bytes are never overwritten.
"""
import hashlib,json
from collections import defaultdict
from datetime import datetime,timezone
from pathlib import Path
BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parent;AUDIT=BASE/'audit'
def sha(b):return hashlib.sha256(b).hexdigest()
r=json.loads((AUDIT/'claim_registry.json').read_text())
paper=json.loads((BASE/'paper_support/mappings.json').read_text())
refs=defaultdict(lambda:defaultdict(list))
for claim in r['claims']:
    for s in claim['source_occurrences']:
        refs[s['path']][s['sha256']].append({'kind':'claim_source_occurrence','claim_id':claim['id'],'line_start':s['line_start'],'line_end':s['line_end']})
for path,digest in paper['sources'].items():refs[path][digest].append({'kind':'paper_source_map'})
started=datetime.now(timezone.utc).isoformat();records=[];total=0;missing=0
for original,variants in sorted(refs.items()):
    rel=Path(original)
    if rel.is_absolute() or '..' in rel.parts:raise ValueError('Non-relative source path: '+original)
    source=ROOT/rel
    if not source.exists():
        records.append({'original_path':original,'status':'original_unavailable','recorded_variants':[{'sha256':h,'references':v,'availability':'not_available'} for h,v in variants.items()]});missing+=1;continue
    before=source.stat();data=source.read_bytes();after=source.stat();digest=sha(data)
    if (before.st_size,before.st_mtime_ns)!=(after.st_size,after.st_mtime_ns):raise RuntimeError('Source changed while reading: '+original)
    data.decode('utf-8') # This freeze intentionally excludes binary evidence.
    target=AUDIT/'frozen_sources'/rel
    if target.exists() and sha(target.read_bytes())!=digest:
        target=AUDIT/'frozen_source_variants'/digest/rel
    target.parent.mkdir(parents=True,exist_ok=True)
    if not target.exists():target.write_bytes(data)
    assert target.read_bytes()==data
    historical=[]
    for expected,where in sorted(variants.items()):
        available=expected==digest
        # On a repeated run, an older immutable frozen copy may supply the variant.
        prior=AUDIT/'frozen_sources'/rel
        old_variant=prior if prior.exists() and sha(prior.read_bytes())==expected else AUDIT/'frozen_source_variants'/expected/rel
        if available:
            path=str(target.relative_to(BASE));state='exact_recorded_bytes_frozen'
        elif old_variant.exists() and sha(old_variant.read_bytes())==expected:
            path=str(old_variant.relative_to(BASE));state='exact_recorded_prior_variant_frozen'
        else:
            path=None;state='historical_recorded_hash_not_available_in_current_original'
        historical.append({'sha256':expected,'availability':state,'frozen_path':path,'references':where})
    records.append({'original_path':original,'frozen_path':str(target.relative_to(BASE)),'sha256':digest,'bytes':len(data),'utf8_text':True,'stable_during_read':True,'matches_at_least_one_recorded_hash':digest in variants,'status':'current_recorded_source_frozen' if digest in variants else 'current_unrecorded_variant_frozen_explicit_mismatch','recorded_variants':historical})
    total+=len(data)
manifest={'schema_version':1,'started_utc':started,'finished_utc':datetime.now(timezone.utc).isoformat(),'source_cutoff_utc_preserved':r['coverage_cutoff_utc'],'scope':'Union of every claim.source_occurrences path and every paper_support/mappings.json sources path; UTF-8 textual bytes only. Registry IDs, statement text and source cutoff unchanged.','files':records,'summary':{'referenced_files':len(refs),'frozen_current_files':len(records)-missing,'total_current_bytes':total,'recorded_hash_variants':sum(len(v) for v in refs.values()),'current_files_matching_no_recorded_hash':sum(x.get('matches_at_least_one_recorded_hash') is False for x in records),'unavailable_recorded_variants':sum(v['availability']=='historical_recorded_hash_not_available_in_current_original' for x in records for v in x.get('recorded_variants',[])),'missing_original_files':missing},'limitations':['A source statement stored in the registry does not reconstruct every byte of a historical full file. Unavailable historical hashes remain listed rather than replaced.','This freezes cited textual inputs, not the entire project or binary empirical evidence.']}
(AUDIT/'frozen_source_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(manifest['summary']))
for x in records:
    unavailable=[v['sha256'] for v in x.get('recorded_variants',[]) if v['availability']=='historical_recorded_hash_not_available_in_current_original']
    if unavailable:print(json.dumps({'original_path':x['original_path'],'frozen_current_sha256':x.get('sha256'),'unavailable_historical_sha256':unavailable}))
