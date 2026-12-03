#!/usr/bin/env python3
"""Read-only discovery of the historical corpus; writes only this audit directory.

Extraction is a coverage aid, never a claim of semantic completeness or proof.
The registry preserves full source statements and unresolved context explicitly.
"""
from __future__ import annotations
import ast
import hashlib
import json
import re
import subprocess
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
ROOT = BASE.parent
AUDIT = BASE / "audit"
STAMP = datetime.now(timezone.utc).isoformat()
TEXT_EXT = {".tex", ".md", ".py", ".bib", ".sh", ".txt"}
THEOREM = re.compile(r"\\begin\{(theorem|lemma|proposition|corollary|remark|example|conjecture)\}(?:\[([^\]]*)\])?([\s\S]*?)\\end\{\1\}")
DISPLAY = re.compile(r"\\begin\{(equation\*?|align\*?|gather\*?|multline\*?)\}[\s\S]*?\\end\{\1\}|\\\[[\s\S]*?\\\]|\$\$[\s\S]*?\$\$")
CANONICAL = {
 "F01": ["phase4/publication/finite/manuscript", "manuscript"],
 "F02": ["phase2/manuscript"],
 "F03": ["phase3/manuscript"],
 "F04": ["phase4/new_research/evidence/manuscript"],
 "F05": ["phase5/manuscript", "phase6/manuscript"],
 "F06": ["phase7/manuscript"],
 "F07": ["phase8/research_20261007_v2/manuscript", "phase9/research_20261007/manuscript", "phase10/research_20261007/manuscript"],
 "F08": ["additive_pilot_20261007/theory", "additive_pilot_20261007/statistics", "additive_pilot_20261007/code"],
 "F09": ["theory_line_20261011/manuscript", "theory_line_20261011/round2/manuscript", "theory_line_20261011/round3"],
 "F10": ["experiment_line_20261011/code", "experiment_line_20261011/round2/code", "experiment_line_20261011/round2/stage_a/code", "experiment_line_20261011/round3"],
}
FAMILY_NAMES = {
 "F01":"Finite representations and irreversible growth",
 "F02":"Realizable observation and splitting",
 "F03":"Sequential structural evidence",
 "F04":"Retained moments and released evidence",
 "F05":"Quadratic neural algebra and inference",
 "F06":"Information and query requirements",
 "F07":"Polynomial-curvature hierarchy rates",
 "F08":"Additive-risk and statistical pilot certificates",
 "F09":"Recent structure and Adam theory",
 "F10":"Experimental mathematical contracts",
}

def sha(b): return hashlib.sha256(b).hexdigest()
def slug(s): return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
def line(s, i): return s.count("\n", 0, i)+1
def write_json(path, obj): path.write_text(json.dumps(obj, ensure_ascii=False, indent=2)+"\n")
def files():
    # rg honors project exclusions; explicitly include dotfiles, but not runtime caches.
    result = subprocess.run(["rg", "--files", "--hidden", "-g", "!.venv/**", "-g", "!formal_verification_20261011/**", "-g", "!**/.git/**", "-g", "!**/__pycache__/**", "-g", "!**/.DS_Store"], cwd=ROOT, check=True, capture_output=True, text=True)
    return sorted(Path(x) for x in result.stdout.splitlines())

def family(path):
    s=str(path)
    for f, roots in CANONICAL.items():
        if any(s.startswith(r+"/") for r in roots): return f
    if s.startswith("additive_pilot_") or s.startswith("final_research_closure_"): return "F08"
    if s.startswith("theory_line_"): return "F09"
    if s.startswith("experiment_line_"): return "F10"
    if s.startswith(("phase8/","phase9/","phase10/","audit_20261007_phase8_10/")): return "F07"
    if s.startswith("phase7/"): return "F06"
    if s.startswith(("phase5/","phase6/")): return "F05"
    if s.startswith("phase4/"): return "F04" if "evidence" in s or "experiment" in s else "F01"
    if s.startswith("phase3/"): return "F03"
    if s.startswith("phase2/"): return "F02"
    return "F01" if s.startswith(("manuscript/","code/")) else "SCOPE"

def provenance(path):
    s=str(path)
    if any(t in path.parts for t in ["imports","historical_snapshot","inputs"]) or "/import_" in s: return "historical_import_or_snapshot"
    if any(t in path.parts for t in ["qa","tmp"]) or path.suffix in {".aux",".log",".out",".fls",".fdb_latexmk"}: return "build_or_qa_artifact"
    if "sources" in path.parts: return "source_archive_or_external_literature"
    if any(t in path.parts for t in ["review","reviews","audit","corrections"]): return "review_or_correction"
    if any(str(path).startswith(r+"/") for roots in CANONICAL.values() for r in roots): return "canonical_candidate"
    if any(t in path.parts for t in ["results","analysis","figures","data"]): return "empirical_or_derived_artifact"
    return "supporting_or_historical_source"

def make_snapshot(paths):
    target = AUDIT/"source_snapshot_initial.json"
    if target.exists(): return json.loads(target.read_text())
    rows=[]
    for rel in paths:
        p=ROOT/rel
        pre=p.stat()
        h=hashlib.sha256()
        with p.open("rb") as f:
            for b in iter(lambda:f.read(1024*1024),b""): h.update(b)
        post=p.stat()
        rows.append({"path":str(rel),"sha256":h.hexdigest(),"bytes":post.st_size,"mtime_ns":post.st_mtime_ns,"stable_during_hash":(pre.st_size,pre.st_mtime_ns)==(post.st_size,post.st_mtime_ns),"family":family(rel),"provenance":provenance(rel)})
    data={"schema_version":1,"snapshot_started_utc":STAMP,"snapshot_finished_utc":datetime.now(timezone.utc).isoformat(),"project_root":str(ROOT),"scope":"All rg-visible project files including dotfiles; excluded .venv, this deliverable, .git, __pycache__, .DS_Store. Hashes freeze identities; originals are read-only and are not copied.","not_a_completeness_claim":True,"files":rows}
    write_json(target,data)
    (AUDIT/"SOURCE_SHA256SUMS.txt").write_text("".join(f"{x['sha256']}  {x['path']}\n" for x in rows))
    return data

def claim_from_match(rel, s, m, digest, ordinal):
    body=m[0]
    labels=re.findall(r"\\label\{([^}]+)\}", body)
    anchor=labels[0] if labels else m[2] or f"{m[1]}-{ordinal}"
    cid=f"{family(rel)}-{slug(rel.stem)}-{slug(anchor)}"
    proof=re.match(r"\s*\\begin\{proof\}([\s\S]*?)\\end\{proof\}",s[m.end():])
    title=m[2] or anchor
    return {"id":cid,"family":family(rel),"title":title,"kind":m[1],"original_statement":body,"statement_sha256":sha(re.sub(r"\s+"," ",body).encode()),"canonical_source":{"path":str(rel),"line_start":line(s,m.start()),"line_end":line(s,m.end()),"sha256":digest,"anchor":labels[0] if labels else None},"source_occurrences":[],"definitions":{"status":"source_context_preserved_not_fully_normalized","source_path":str(rel),"context_line_start":max(1,line(s,m.start())-45),"inherited_context_must_be_read":True},"hypotheses":{"status":"not_independently_normalized","verbatim_in_statement":True,"additional_preceding_hypotheses_possible":True},"conclusion":{"status":"verbatim_source_only","text":body},"quantifier_order":{"status":"pending_fidelity_review","warning":"Do not infer quantifiers or domain constraints from the title."},"dependencies":{"status":"incomplete_syntactic_references_only","source_labels":sorted(set(re.findall(r"\\(?:eqref|ref)\{([^}]+)\}",body+(proof[0] if proof else "")))),"claim_ids":[],"unresolved_labels":[]},"source_proof":{"immediately_following_proof":bool(proof),"proof_sha256":sha(proof[0].encode()) if proof else None},"provenance_status":"canonical_statement_pending_review","status":"unformalized_source_statement","lean":{"module":None,"declaration":None,"compilation_status":"not_attempted","axiom_status":"not_audited","transitive_axioms":None},"fidelity":{"status":"unreviewed","reviewer":None,"findings":[]},"paper":{"section":None,"label":None,"status":"unmapped"},"blocker":"Faithful formal statement, mathematical dependency proofs, compilation and axiom audit remain required.","supersedes":[],"superseded_by":[],"notes":[]}

def main():
    AUDIT.mkdir(parents=True,exist_ok=True)
    if (AUDIT/'claim_registry.json').exists():
        current=json.loads((AUDIT/'claim_registry.json').read_text())
        print(json.dumps({'status':'existing_reviewed_registry_preserved','source_records':len(current['claims']),'next_step':'Use registry_snapshot_delta.py for new sources; reviewed semantic IDs must not be recreated from regex discovery.'}))
        return
    paths=files()
    snapshot=make_snapshot(paths)
    hashed={r['path']:r for r in snapshot['files']}
    texts={}
    for rel in paths:
        if rel.suffix in TEXT_EXT:
            try: texts[str(rel)]=(ROOT/rel).read_text()
            except UnicodeError: pass
    # Prefer updated publication sources to root historical statements.
    ordered=[]
    for f, roots in CANONICAL.items():
        for r in roots:
            ordered.extend(p for p in paths if str(p).startswith(r+"/") and p.suffix==".tex" and "figures" not in p.parts)
    claims=[]; seen={}; used_ids=set(); occupied=defaultdict(list)
    for rel in ordered:
        s=texts.get(str(rel),"")
        digest=sha(s.encode())
        for ordinal,m in enumerate(THEOREM.finditer(s),1):
            c=claim_from_match(rel,s,m,digest,ordinal)
            key=c['statement_sha256']
            occ=c['canonical_source']
            occupied[str(rel)].append((m.start(),m.end(),c['id']))
            if key in seen:
                seen[key]['source_occurrences'].append({**occ,"mapping":"normalized_verbatim_duplicate"})
                continue
            if c['id'] in used_ids: c['id']+='-'+sha(str(rel).encode())[:8]
            used_ids.add(c['id']); c['source_occurrences']=[{**occ,"mapping":"canonical_occurrence"}]
            seen[key]=c;claims.append(c)
    # Map exact theorem duplicates outside the canonical selection too.
    candidates=[]; dispositions=[]
    for path,s in sorted(texts.items()):
        rel=Path(path); digest=sha(s.encode()); locs=[]
        for ordinal,m in enumerate(THEOREM.finditer(s),1):
            key=sha(re.sub(r"\s+"," ",m[0]).encode())
            found=seen.get(key)
            cid=found['id'] if found else None
            occ={"path":path,"line_start":line(s,m.start()),"line_end":line(s,m.end()),"sha256":digest,"anchor":None,"mapping":"normalized_verbatim_duplicate"}
            if found and not any(x['path']==path and x['line_start']==occ['line_start'] for x in found['source_occurrences']): found['source_occurrences'].append(occ)
            locs.append((m.start(),m.end(),cid))
            if not found:
                candidates.append({"id":"CAND-"+sha((path+':theorem:'+str(ordinal)).encode())[:14],"family":family(rel),"path":path,"line_start":occ['line_start'],"line_end":occ['line_end'],"sha256":digest,"kind":"unmapped_theorem_environment","text":m[0],"status":"pending_classification_or_deduplication"})
        for ordinal,m in enumerate(DISPLAY.finditer(s),1):
            parent=next((c for a,b,c in locs if a<=m.start() and m.end()<=b),None)
            if parent: continue
            candidates.append({"id":"CAND-"+sha((path+':display:'+str(ordinal)).encode())[:14],"family":family(rel),"path":path,"line_start":line(s,m.start()),"line_end":line(s,m.end()),"sha256":digest,"kind":"displayed_derivation_or_definition","text":m[0],"status":"pending_manual_assertion_classification","claim_id":None})
        if rel.suffix=='.py':
            try: tree=ast.parse(s)
            except SyntaxError: tree=None
            if tree:
                for node in ast.walk(tree):
                    if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):
                        candidates.append({"id":"CAND-"+sha((path+':function:'+node.name+':'+str(node.lineno)).encode())[:14],"family":family(rel),"path":path,"line_start":node.lineno,"line_end":node.end_lineno,"sha256":digest,"kind":"program_function_contract_candidate","name":node.name,"docstring":ast.get_docstring(node),"status":"pending_mathematical_relevance_review","claim_id":None})
        dispositions.append({"path":path,"sha256":digest,"family":family(rel),"provenance":provenance(rel),"line_count":len(s.splitlines()),"mapped_claim_ids":sorted({c for _,_,c in locs if c}),"source_coverage_status":"extracted_not_exhaustively_reviewed","unmapped_prose_warning":"Consequential inline mathematics, unnumbered prose claims, nested displays and code semantics require review; extraction is not an exhaustive denominator."})
    # Resolve references only where exactly one canonical claim in the same family matches.
    for c in claims:
        for label in c['dependencies']['source_labels']:
            matches=[x['id'] for x in claims if x['family']==c['family'] and any(o.get('anchor')==label for o in x['source_occurrences']) and x['id']!=c['id']]
            if len(matches)==1: c['dependencies']['claim_ids'].append(matches[0])
            else: c['dependencies']['unresolved_labels'].append(label)
    registry={"schema_version":1,"created_utc":STAMP,"source_snapshot":"source_snapshot_initial.json","coverage_cutoff_utc":snapshot['snapshot_finished_utc'],"scope_complete":False,"semantic_denominator_complete":False,"global_status":"partial","families":FAMILY_NAMES,"coverage_limitations":["The numbered-statement set is extracted and deduplicated, but is not the full claim denominator.","Unnumbered derivations, inline mathematical assertions, archived variants, definitions, and program contracts are separately inventoried and remain to be semantically adjudicated.","A source proof present in prose is not a kernel-checked proof.","Round 3 inputs can change; append a source delta before making any completeness assertion."],"claims":claims}
    out=AUDIT/'claim_registry.json'
    if out.exists():
        # Preserve all human/prover changes if discovery is repeated.
        old=json.loads(out.read_text()); oldby={c['id']:c for c in old['claims']}
        registry['claims']=[oldby.pop(c['id'],c) for c in claims]+list(oldby.values())
        registry['created_utc']=old['created_utc']
    write_json(out,registry)
    write_json(AUDIT/'source_dispositions.json',dispositions)
    with (AUDIT/'candidate_inventory.jsonl').open('w') as f:
        for c in candidates: f.write(json.dumps(c,ensure_ascii=False)+'\n')
    write_json(AUDIT/'discovery_summary.json',{"created_utc":STAMP,"snapshot_files":len(snapshot['files']),"text_sources":len(texts),"registered_statements":len(registry['claims']),"registered_occurrences":sum(len(c['source_occurrences']) for c in claims),"candidate_locations":len(candidates),"candidate_kinds":dict(Counter(c['kind'] for c in candidates)),"semantic_completeness":False})
    print(json.dumps({"statements":len(registry['claims']),"source_files":len(snapshot['files']),"candidate_locations":len(candidates)}))

if __name__=='__main__': main()
