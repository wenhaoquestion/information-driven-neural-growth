#!/usr/bin/env python3
"""Generate human views and a dependency graph from claim_registry.json."""
import json
from collections import Counter
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
A=BASE/'audit'
r=json.loads((A/'claim_registry.json').read_text())
claims=r['claims']
aux=r.get('auxiliary_declarations',[])
aux_strict=[d for d in aux if d['status']=='kernel_checked_faithful_scoped_declaration']
counts=Counter(c['status'] for c in claims)
clarifications={}
for delta in r.get('source_clarification_deltas',[]):
 payload=json.loads((BASE/delta['path']).read_text())
 for item in payload['records']:
  assert next(c for c in claims if c['id']==item['id'])['statement_sha256']==item['original_statement_sha256']
  clarifications[item['id']]=(item,delta['path'])
strict=[c for c in claims if c['status']=='kernel_checked_faithful']
original_env=[c for c in claims if c['kind'] in ['theorem','lemma','proposition','corollary','remark']]
original_strict=[c for c in original_env if c['status']=='kernel_checked_faithful']
components=[c for c in claims if c['status']=='kernel_checked_faithful_component']
pending=[c for c in claims if c['status'] not in ['kernel_checked_faithful_component','kernel_checked_faithful','refuted_original_with_checked_counterexample','superseded_with_checked_implication','empirical_observation','heuristic','conjecture']]
discovery=json.loads((A/'discovery_summary.json').read_text()) if (A/'discovery_summary.json').exists() else {}
lines=['# Formalization audit dashboard','',f"Source cutoff (UTC): {r['coverage_cutoff_utc']}",'',f"Global status: **{r['global_status']}**. Semantic denominator complete: **{r['semantic_denominator_complete']}**.",'',f"The registry contains **{len(claims)} source records**. **{len(strict)} complete source claims** are kernel-checked with faithful statement status; **{len(pending)} source records** still require mathematical/formal work. Separately, **{len(aux_strict)} of {len(aux)} scoped Lean declarations** are kernel-checked and independently reviewed. Adding a sublemma does not reduce the unfinished source count. These are registry counts, not an exhaustive project denominator.",'',f"Initial discovery: {discovery.get('snapshot_files','?')} hashed files, {discovery.get('text_sources','?')} text sources and {discovery.get('candidate_locations','?')} additional candidate locations. Candidates are not automatically distinct theorems.",'','## Status counts','', '| Status | Count |','|---|---:|']
# The semantic-read view is separate from registry proof counts.
semantic_path=BASE/'round4/audit_progress.json'
if semantic_path.exists():
 semantic=json.loads(semantic_path.read_text())
 if 'F20_semantic_normalization' in semantic:
  a={'full_source_groups':semantic['frozen_groups_fully_read_in_round4'],'full_path_copies':semantic['frozen_path_copies_covered_in_round4'],'full_source_lines':semantic['frozen_source_lines_read_in_round4'],'pending_frozen_groups':semantic['pending_frozen_exact_byte_groups']}
  lines[6:6]=['## Semantic source coverage','',f"Full-file semantic inventory: **{a['full_source_groups']} exact-byte groups / {a['full_path_copies']} paths / {a['full_source_lines']} lines**; active partial coverage: **{semantic['partial_semantic_coverage']['reviewed_unique_lines']} lines**. Pending frozen groups: **{a['pending_frozen_groups']}**. The retired F18 partial40 is included once within the accepted214-line F20 target, with its history preserved. These are source-read counts, not faithful proof credit or a complete semantic denominator.",'','Evidence: `../round4/semantic_F20/COUNT_RECONCILIATION_v2.json` and `../round4/audit_progress.json`.','']
lines += [f'| {k} | {v} |' for k,v in sorted(counts.items())]
lines += ['', f"Closed non-independent components: **{len(components)}**, excluded from independent-original completions. The historical-style accounting remainder is {len(claims)-len(strict)-sum(c['status']=='refuted_original_with_checked_counterexample' for c in claims)} records outside independent-original proof/refutation; it includes these closed components. The unfinished list below excludes closed components."]
deltas=r.get('source_snapshot_deltas',[])
if deltas:
 last_snapshot=json.loads((A/deltas[-1]).read_text())
 lines += ['',f"Latest appended snapshot: **{len(last_snapshot['files'])} files** at {last_snapshot['snapshot_finished_utc']}; original initial manifest preserved. Delta candidate locations: {r.get('delta_candidate_inventory',{}).get('locations','not refreshed')}. Source records mapped into the current paper: {r.get('paper_mapping_summary',{}).get('source_records_mapped',0)}."]
if r.get('source_claim_deltas'):
 accepted=json.loads((BASE/'checkpoints/accepted_20261011/audit/claim_registry.json').read_text())['claims']
 historical_ids={c['id'] for c in accepted}
 historical=[c for c in claims if c['id'] in historical_ids]
 assert len(historical)==len(historical_ids), 'A historical source record was removed.'
 def source_metrics(cs):
  full=sum(c['status']=='kernel_checked_faithful' for c in cs)
  refuted=sum(c['status']=='refuted_original_with_checked_counterexample' for c in cs)
  return full,refuted,len(cs)-full-refuted
 hf,hr,hu=source_metrics(historical);af,ar,au=source_metrics(accepted)
 lines += ['', '## Versioned source claim deltas', '', f'The historical {len(historical_ids)}-record corpus is retained separately. Its current Round 4 state has {hf} full source proofs, {hr} checked refutation and {hu} unfinished records. The accepted 2026-10-11 checkpoint remains unchanged at {af} full proofs, {ar} refutation and {au} unfinished records. Counts use the immutable historical ID set, so versioned additions do not alter its denominator.']
 for d in r['source_claim_deltas']:
  lines += ['', f"- {d['id']}: {d['source_records_added']} new records at {d['snapshot_utc']}; `{d['path']}`. Paper review is not kernel evidence."]
 lines += ['', f"Latest registered source-delta cutoff: {r.get('latest_registered_source_cutoff_utc')}. The earlier file-corpus cutoff above is historical; neither cutoff asserts semantic completeness."]
if clarifications:
 lines += ['', '## Versioned source clarifications', '', f'{len(clarifications)} unchanged original records have a complete-domain and conjunction overlay. It adds no source records or proof credit. Population fixed-coefficient loss is distinguished from minimized risk; the transition telescope retains final potential and uncounted positive variation.']
 for delta in r.get('source_clarification_deltas',[]):
  lines += ['', f"- `{delta['id']}`: `{delta['path']}`; original statements and pending statuses preserved."]
lines += ['','## Family coverage','','| Family | Records | Strict verified |','|---|---:|---:|']
for f,name in r['families'].items(): lines.append(f"| {f}: {name} | {sum(c['family']==f for c in claims)} | {sum(c['family']==f for c in strict)} |")
lines += ['',f"Original extracted assertion environments: **{len(original_strict)} of {len(original_env)}** complete. Additional manually registered derivations/contracts/corrections: **{len(strict)-len(original_strict)} of {len(claims)-len(original_env)}** proved true in their full registered scope. Refuted original statements are reported separately; auxiliary declaration counts are not a completion fraction."]
lines += ['','## Scoped Lean declarations','','| Declaration | Source parent | Status |','|---|---|---|']
for d in aux: lines.append(f"| `{d['declaration']}` | `{d['source_parent_id']}` | {d['status']} |")
lines += ['','## Limits of the current inventory','']+[f'- {x}' for x in r['coverage_limitations']]
lines += ['','## Unfinished registered claims','', '| ID | Source | Status |','|---|---|---|']
for c in pending:
 s=c['canonical_source'];lines.append(f"| `{c['id']}` | `{s['path']}:{s['line_start']}` | {c['status']} |")
(A/'DASHBOARD.md').write_text('\n'.join(lines)+'\n')
human=['# Claim registry','', 'This view is generated from `claim_registry.json`. The original mathematical statements, source hashes, definitions, hypotheses, quantifiers, mapping, and unresolved obligations live in that JSON.','']
for c in claims:
 s=c['canonical_source']; human += [f"## {c['id']} — {c['title']}",'',f"- Source: `{s['path']}:{s['line_start']}`; SHA-256 `{s['sha256']}`.",f"- Status: {c['status']}; fidelity: {c['fidelity']['status']}; Lean: {c['lean']['module']} / {c['lean']['declaration']}.",f"- Provenance: {c['provenance_status']}; {len(c['source_occurrences'])} mapped occurrences.",f"- Dependency review: {c['dependencies']['status']}; mapped IDs: {', '.join(c['dependencies']['claim_ids']) or '(none yet)'}.",f"- Blocker: {c.get('blocker') or '(none recorded)'}",'']
 for n in c['notes']: human.append('- '+n)
 human += ['','```text',c['original_statement'],'```','']
 if c['id'] in clarifications:
  item,path=clarifications[c['id']]
  human += ['Versioned clarification: `'+path+'`.', '', '**Required full domain:** '+item['required_inherited_domain'], '', '**All conjunctions and limits:** '+item['all_conjuncts_and_limits'], '', '**Clarification:** '+item['clarification'], '', '**Impact:** '+item['impact'], '']
 if c.get('lean_subclaims'): human += ['Scoped proof declarations: '+', '.join('`'+d+'`' for d in c['lean_subclaims'])+'.','']
human += ['# Separate scoped proof declarations','', 'These entries do not enlarge the source-claim denominator or imply full parent completion.','']
for d in aux:
 human += [f"## {d['id']}",'',f"Source parent: `{d['source_parent_id']}`. Status: {d['status']}.",'',d.get('proved_scope') or '(scope mapping pending)','', '```lean',d.get('statement') or '(statement unavailable)','```','']
(A/'CLAIM_REGISTRY.md').write_text('\n'.join(human))
edges=[]
for c in claims:
 for d in c['dependencies']['claim_ids']: edges.append({'from':d,'to':c['id'],'kind':'source_reference_unvalidated'})
(A/'dependency_graph.json').write_text(json.dumps({'complete':False,'edge_semantics':'Source references; a reference can be illustrative or a forward pointer. This graph is not yet a proof dependency DAG.','nodes':[{'id':c['id'],'family':c['family'],'status':c['status']} for c in claims],'edges':edges},indent=2)+'\n')
dot=['digraph Claims {','  rankdir=LR;']+[f'  "{c["id"]}";' for c in claims]+[f'  "{e["from"]}" -> "{e["to"]}" [style=dashed];' for e in edges]+['}']
(A/'dependency_graph.dot').write_text('\n'.join(dot)+'\n')
(A/'UNFINISHED_IDS.txt').write_text('\n'.join(c['id'] for c in pending)+'\n')
print(json.dumps({'records':len(claims),'strict_source_verified':len(strict),'strict_scoped_declarations':len(aux_strict),'scoped_declarations':len(aux),'unfinished_records':len(pending),'semantic_denominator_complete':r['semantic_denominator_complete']}))
