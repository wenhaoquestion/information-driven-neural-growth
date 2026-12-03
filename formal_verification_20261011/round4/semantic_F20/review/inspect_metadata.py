"""Independent F20 metadata inspection; never imports or runs project/science code."""
from pathlib import Path
from collections import Counter
import gzip
import hashlib
import json

ROOT = Path(__file__).resolve().parents[4]
BASE = ROOT / 'formal_verification_20261011/round4/semantic_F20'
OUT = Path(__file__).resolve().parent
TARGET = 'phase9/research_20261007/research/adversarial/coordinate_obstructions.tex'
TARGET_SHA = '2b7556bea8f30f567c14450f4600664c47421b052a43ca3abaf8eeaeeb6f016e'
checks = []

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def check(name, value, details=None):
    checks.append({'check': name, 'pass': bool(value), 'details': details})

def bound(path, expected):
    p = ROOT/path
    raw = p.read_bytes()
    check('bound bytes: '+path, digest(raw) == expected)
    return raw

def load(path):
    return json.loads((ROOT/path).read_bytes())

control = load('research/continuous_20261012/CONTROL.json')
if control.get('mode') != 'active' or (ROOT/'research/continuous_20261012/STOP.json').exists():
    raise SystemExit('STOP_OR_INACTIVE')
manifest_raw = (BASE/'CANDIDATE_MANIFEST_v2.json').read_bytes()
manifest_sha = digest(manifest_raw)
check('exact final v2 candidate identity',manifest_sha=='bd48aac635221a0552effee386541af4c13dd985f95cc6494fd34b1d4b3a4703')
manifest = json.loads(manifest_raw)
before,after,changed = {},{},{}
for item in manifest['changes']:
    path = item['path']
    values = []
    for side in ['before','after']:
        binding = item[side+'_snapshot']
        compressed = bound(binding['path'],binding['sha256'])
        raw = gzip.decompress(compressed)
        check(side+' raw digest and length: '+path,
              digest(raw)==item[side+'_sha256'] and len(raw)==item[side+'_bytes'])
        values.append(json.loads(raw) if path.endswith('.json') else raw.decode())
    check('canonical still equals preapplication bytes: '+path,
          digest((ROOT/path).read_bytes())==item['before_sha256'])
    before[path],after[path]=values
    changed[path] = {'before_sha256':item['before_sha256'],'after_sha256':item['after_sha256']}
for key in ['normalized_record','count_reconciliation','retired_history','preparation_script']:
    x=manifest[key]
    bound(x['path'],x['sha256'])
n=load(manifest['normalized_record']['path'])
h=load(manifest['retired_history']['path'])
counts=load(manifest['count_reconciliation']['path'])
prefix='formal_verification_20261011/round4/'
bm,bi,bg,bc,bp=[before[prefix+x] for x in ['manual_semantic_reviews.json','source_semantic_inventory.json','source_dependency_graph.json','corpus_coverage.json','audit_progress.json']]
am,ai,ag,ac,ap=[after[prefix+x] for x in ['manual_semantic_reviews.json','source_semantic_inventory.json','source_dependency_graph.json','corpus_coverage.json','audit_progress.json']]

check('exact107 preexisting source objects preserved in both arrays',
      len(bm['sources'])==len(bi['sources'])==107 and am['sources'][:-1]==bm['sources'] and ai['sources'][:-1]==bi['sources'])
check('only one new normalized full record in each array',
      len(am['sources'])==len(ai['sources'])==108 and am['sources'][-1]==ai['sources'][-1]==n)
check('single target and single content hash in full inventory',
      sum(x['path']==TARGET for x in ai['sources'])==1 and sum(x['sha256']==TARGET_SHA for x in ai['sources'])==1)
check('target full-read metadata distinct from correctness/proof credit',
      n['sha256']==TARGET_SHA and n['line_count']==214 and n['reviewed_intervals']==[[1,214]] and n['unread_intervals']==[]
      and n['full_file_semantic_inventory_pass'] is True and n['mathematical_correctness_certified'] is False
      and n['source_record_credit']==n['proof_credit']==0 and n['recursive_dependency_closure'] is False)

segs=n['segments']; ids=[s['id'] for s in segs]
intervals=[s['lines'] for s in segs]
check('eleven distinct IDs partition214lines contiguously exactly once',
      len(segs)==len(set(ids))==11 and intervals[0][0]==1 and intervals[-1][1]==214
      and all(a<=b for a,b in intervals) and all(intervals[j][1]+1==intervals[j+1][0] for j in range(10)))
joined=''.join(s['original_passage'] for s in segs).encode()
check('passage concatenation matches entire known frozen source hash, without source reread',
      digest(joined)==TARGET_SHA and len(joined.splitlines())==214)
for s in segs:
    a,b=s['lines']; src=s['source']
    check('passage hash/range/zero-credit metadata: '+s['id'],
          digest(s['original_passage'].encode())==s['passage_sha256'] and len(s['original_passage'].splitlines())==b-a+1
          and src['path']==TARGET and src['sha256']==TARGET_SHA and [src['line_start'],src['line_end']]==[a,b]
          and s['proof_credit']==s['source_record_credit']==0 and s['standalone_registry_candidate'] is False)
check('retained F18 IDs/passages stay identical',
      all(all(new[k]==old[k] for k in ['id','lines','original_passage','passage_sha256'])
          for new,old in zip(segs[:5],bi['partial_staged_obligations'])))
old_ids={s['id'] for x in bi['sources'] for s in x['segments'] if 'id' in s}
check('target IDs do not duplicate an old full source segment',not(set(ids)&old_ids))
check('every new dependency resolves to accepted old segment metadata',
      all(d in old_ids for s in segs for d in s['dependencies']))
check('2038 old staged objects unchanged; append11 only',
      len(bi['staged_obligations'])==2038 and ai['staged_obligations']==bi['staged_obligations']+segs)
check('old flattened2151 and staged2038 populations not globally rebuilt',
      sum(len(x['segments']) for x in bi['sources'])==2151 and sum(len(x['segments']) for x in ai['sources'])==2162)
expected_counts=dict(Counter(bi['staged_counts'])+Counter(s['classification'] for s in segs))
check('classification counts append11 and progress agrees',ai['staged_counts']==expected_counts==ap['staged_obligations'])
check('active partial arrays/counts empty',am['partial_sources']==ai['partial_sources']==ai['partial_staged_obligations']==[]
      and ai['partial_staged_counts']=={} and ap['partial_semantic_coverage']=={'source_entries':0,'path_entries':0,'reviewed_unique_lines':0,'segments':0})
check('exact partial history retained',
      h['partial_sources']==bm['partial_sources']==bi['partial_sources']
      and h['partial_staged_obligations']==bi['partial_staged_obligations']
      and h['partial_staged_counts']==bi['partial_staged_counts']
      and h['partial_semantic_coverage']==bp['partial_semantic_coverage']
      and h['F18_partial_semantic_tranche']==bi['F18_partial_semantic_tranche']
      and h['old_next_unprocessed_segment']==bi['next_unprocessed_segment'])
check('live target unread pointers retired',am['next_priority_paths']==ai['next_priority_paths']==ap['next_unresolved_sources']==[] and ai['next_unprocessed_segment'] is None)
old_partial_ids={s['id'] for s in bi['partial_staged_obligations']}
old_partial_edges=[e for e in bg['edges'] if e.get('dependent') in old_partial_ids]
check('exact six old partial graph edges archived',len(old_partial_edges)==6 and h['partial_dependency_edges']==old_partial_edges)
unrelated_before=[e for e in bg['edges'] if e.get('dependent') not in old_partial_ids]
unrelated_after=[e for e in ag['edges'] if e.get('dependent') not in set(ids)]
check('all unrelated graph edges unchanged',unrelated_before==unrelated_after)
target_edges=[e for e in ag['edges'] if e.get('dependent') in set(ids)]
expected_pairs=Counter((s['id'],d) for s in segs for d in s['dependencies'])
actual_pairs=Counter((e['dependent'],e['prerequisite']) for e in target_edges)
check('target graph exact27 unique edges =6 retained +21 added',
      actual_pairs==expected_pairs and len(target_edges)==len(actual_pairs)==27 and len(ag['edges'])==len(bg['edges'])+21)
for a,b,label in [(bm,am,'manual'),(bi,ai,'inventory'),(bg,ag,'graph'),(bc,ac,'corpus'),(bp,ap,'progress')]:
    keys=[k for k in a if k.startswith(('F10','F11','F12','F14','F15','F16','F17','F18')) or k=='pending_orientation_intake']
    check('all old tranche/orientation fields unchanged: '+label, all(a[k]==b[k] for k in keys))

def derive(inv,corpus):
    sources=inv['sources']; hashes={s['sha256'] for s in sources}
    paths={p['path'] if isinstance(p,dict) else p for s in sources for p in s.get('exact_byte_copy_paths',s.get('exact_byte_paths',[]))}
    matched=[g for g in corpus['frozen_groups'] if g['sha256'] in hashes]
    return {'full_source_groups':len(hashes),'full_path_copies':len(paths),
            'full_source_lines':sum(s['line_count'] for s in sources),
            'pending_frozen_groups':sum(g['status']=='pending_individual_pass' for g in corpus['frozen_groups'])},matched
derived_before,mb=derive(bi,bc);derived_after,ma=derive(ai,ac)
check('independent before and after content-group/path/line counts',
      derived_before==counts['before']=={'full_source_groups':107,'full_path_copies':153,'full_source_lines':24481,'pending_frozen_groups':33}
      and derived_after==counts['after']=={'full_source_groups':108,'full_path_copies':154,'full_source_lines':24695,'pending_frozen_groups':32})
check('full groups correspond to exact corpus groups and paths',len(ma)==108 and sum(len(g['paths']) for g in ma)==154)
changed_groups=[(x,y) for x,y in zip(bc['frozen_groups'],ac['frozen_groups']) if x!=y]
check('only target frozen group changes status',len(bc['frozen_groups'])==len(ac['frozen_groups'])==140 and len(changed_groups)==1
      and changed_groups[0][0]['sha256']==changed_groups[0][1]['sha256']==TARGET_SHA)
check('exact target frozen group count metadata',changed_groups[0][0]==counts['exact_group_target_before'] and changed_groups[0][1]==counts['exact_group_target_after'])
check('809 unfrozen files unchanged and denominator incomplete',bc['unfrozen_initial_text_files']==ac['unfrozen_initial_text_files']
      and len(ac['unfrozen_initial_text_files'])==809 and all(x['semantic_denominator_complete'] is False for x in [bi,ai,bc,ac,bp,ap]))
check('progress live counts equal independent counts',[ap[k] for k in ['frozen_groups_fully_read_in_round4','frozen_path_copies_covered_in_round4','frozen_source_lines_read_in_round4','pending_frozen_exact_byte_groups']]==[108,154,24695,32])

evidence=load('formal_verification_20261011/round4/semantic_F20/EVIDENCE_BINDINGS_v2.json')
for x in evidence.values():bound(x['path'],x['sha256'])
accept=load(evidence['F19_coordinator_acceptance']['path'])
check('accepted F19 full read supports normalization only',accept['semantic_intake']['full_file_semantic_read_acceptable'] is True
      and accept['semantic_intake']['target_full_lines_read']==[1,214]
      and accept['canonical_partition_unchanged']==[242,38,1,4,199] and accept['no_original_proof_credit'] is True)
f19binding=accept['package_manifest'];f19= json.loads(bound(f19binding['path'],f19binding['sha256']))
for x in f19['files']:bound(x['path'],x['sha256'])
check('all108 frozen F19 payloads unchanged',len(f19['files'])==108)
f18m=json.loads(bound(evidence['F18_partial_manifest']['path'],evidence['F18_partial_manifest']['sha256']))
f18base=Path(evidence['F18_partial_manifest']['path']).parent
for x in f18m['files']:bound(str(f18base/x['path']),x['sha256'])
before_bindings=load('formal_verification_20261011/round4/semantic_F20/BEFORE_BINDINGS.json')
for x in before_bindings['bindings']:bound(x['path'],x['sha256'])
check('registry/paper outside ten changed paths',not any(p.endswith(('claim_registry.json','unified_research_paper.tex','unified_research_paper.pdf')) for p in changed))
check('zero original/component credit and unchanged partition',all(x['F20_semantic_normalization']['partition']==[242,38,1,4,199]
      and x['F20_semantic_normalization']['independent_original_credit']==0 and x['F20_semantic_normalization']['component_credit']==0
      for x in [am,ai,ag,ac,ap]))
check('candidate did not change during independent inspection',digest((BASE/'CANDIDATE_MANIFEST_v2.json').read_bytes())==manifest_sha)
result={'kind':'independent_metadata_only_inspection','candidate_manifest_sha256':manifest_sha,
        'checks':checks,'failed':[x for x in checks if not x['pass']],
        'derived_before':derived_before,'derived_after':derived_after,'changed_hashes':changed,
        'new_mathematical_source_read_lines':0,'scientific_or_project_code_executions':0,
        'candidate_applied':False,'manual_editorial_review_required_separately':True}
(OUT/'STRUCTURAL_INSPECTION.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({'candidate':manifest_sha,'checks':len(checks),'failed':result['failed'],'derived_after':derived_after}))
