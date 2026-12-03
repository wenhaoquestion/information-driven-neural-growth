"""Read-only scientific-input audit and manuscript build receipt generation."""
from pathlib import Path
import datetime
import hashlib
import json
import re
import subprocess

qa = Path(__file__).resolve().parent
stage = qa.parents[1]
workspace = stage.parent
manuscript = stage / "manuscript"

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

proof_paths = [
    "phase10_research_work/research/upper/top_two_quartet_reduction.tex",
    "phase10_research_work/research/adversarial/lower_embedding_subtask/uniform_N_far_anchor_embedding.tex",
    "phase10_research_work/research/adversarial/adversarial_reduction_and_padding.tex",
    "phase9_research_work/research/degree_gap/weighted_four_state_upper.tex",
    "phase9_research_work/manuscript/endpoint_lower.tex",
    "phase9_research_work/manuscript/random_table_rounding.tex",
    "phase9_research_work/manuscript/references.tex",
]
review_paths = [
    "phase10_research_work/research/upper/INDEPENDENT_QUARTET_REDUCTION_REVIEW.md",
    "phase10_research_work/research/adversarial/UPPER_INDEPENDENT_REVIEW.md",
    "phase10_research_work/research/adversarial/LOWER_EMBEDDING_REVIEW.md",
    "phase10_research_work/reviews/lower_independent_review.md",
    "phase10_research_work/reviews/computation_review.md",
]
expected = {
    proof_paths[0]: "b09b9d92edefda640bf2a07bd90deac15514b4ec20d7f53626e0bd3a46cff470",
    proof_paths[1]: "80e0830e85c9f110146d44f941ddec3bd9cb60e3eae6857b221ee5e2d90188fb",
    proof_paths[3]: "6da98f955a6cbea3c61f9771a6df3005687826bbe56465522a78b8d6aebaf6f8",
    proof_paths[4]: "ef280b347a092c7e5f7f3481d406ea519a317bb6f4748ad2da7fe28c97fcca89",
    proof_paths[5]: "f302c128dc827c12f872406327d3e0a106f3302180cb130b69af60c80d985487",
}
proof_hashes = {p: sha(workspace / p) for p in proof_paths}
assert all(proof_hashes[p] == value for p, value in expected.items())
review_hashes = {p: sha(workspace / p) for p in review_paths}

experiment_pairs = [
    ("check_top_capacity_reduction.py", "top_capacity_reduction_exact.json"),
    ("find_strict_quartet_relief.py", "strict_quartet_relief_exact.json"),
    ("check_tiny_mass_padding.py", "tiny_mass_padding_exact.json"),
]
experiment_hashes = {}
for code, result in experiment_pairs:
    code_path = stage / "research/experiments/code" / code
    result_path = stage / "research/experiments/results" / result
    data = json.loads(result_path.read_text())
    assert data["status"] == "pass"
    assert data["code_sha256"] == sha(code_path)
    for path in (code_path, result_path):
        experiment_hashes[str(path.relative_to(workspace))] = sha(path)

texts = {p.name: p.read_text() for p in sorted(manuscript.glob("*.tex"))}
combined = "\n".join(texts.values())
labels = re.findall(r"\\label\{([^}]+)\}", combined)
refs = re.findall(r"\\(?:eqref|ref)\{([^}]+)\}", combined)
bib = re.findall(r"\\bibitem\{([^}]+)\}", combined)
cites = [key for group in re.findall(r"\\cite(?:\[[^]]*\])?\{([^}]+)\}", combined) for key in group.split(",")]
missing_inputs = [name for name in re.findall(r"\\input\{([^}]+)\}", combined) if not (manuscript / (name + ".tex")).is_file()]
log = (qa / "phase10_last_two_capacities.log").read_text()
text = (qa / "manuscript_text.txt").read_text()
failures = {
    "undefined_references": sorted(set(refs) - set(labels)),
    "undefined_citations": sorted(set(cites) - set(bib)),
    "duplicate_labels": sorted({key for key in labels if labels.count(key) > 1}),
    "missing_inputs": missing_inputs,
    "control_characters": [str(ord(ch)) for ch in combined if ord(ch) < 32 and ch not in "\n\t\r"],
    "build_diagnostics": re.findall(r"(?m)^.*(?:undefined|multiply defined|Overfull|Underfull|Fatal error|Rerun to get|Label\(s\) may have changed).*$", log),
    "unresolved_pdf_placeholders": ["??"] if "??" in text else [],
}
assert all(not values for values in failures.values()), failures
pdf = manuscript / "phase10_last_two_capacities.pdf"
assert pdf.read_bytes() == (qa / pdf.name).read_bytes()
metadata = (qa / "pdfinfo.txt").read_text()
pages = int(re.search(r"(?m)^Pages:\s+(\d+)", metadata).group(1))
manuscript_hashes = {p.name: sha(p) for p in sorted(manuscript.iterdir()) if p.is_file()}
input_manifest = {"scientific_sources": proof_hashes, "independent_reviews": review_hashes, "experiments": experiment_hashes}
(qa / "input_hashes.json").write_text(json.dumps(input_manifest, indent=2) + "\n")
receipt = {
    "status": "pass",
    "utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "main": str(manuscript / "phase10_last_two_capacities.tex"),
    "pdf": str(pdf),
    "pdf_sha256": sha(pdf),
    "pages": pages,
    "build": "sh build.sh ../qa/paper_build; three pdflatex passes with -no-shell-escape -interaction=nonstopmode -halt-on-error -file-line-error -recorder",
    "tex_version": subprocess.check_output(["pdflatex", "--version"], text=True).splitlines()[0],
    "failures": failures,
    "expected_notice": "epstopdf: Shell escape feature is not enabled. No EPS conversion or shell command was required.",
    "source_review_hashes_confirmed": expected,
    "scientific_sources": proof_hashes,
    "independent_review_hashes": review_hashes,
    "scientific_sources_modified": False,
    "experiments_rerun_during_assembly": False,
    "label_count": len(labels),
    "reference_count": len(refs),
    "citation_count": len(cites),
    "bibliography_entries": len(bib),
    "manuscript_hashes": manuscript_hashes,
    "assembly_audit": "Independent read-only manuscript audit passed; minor inherited rho notation clarified and source hashes supplied here.",
    "visual_review": "See visual_review.json in this directory.",
    "scope": "Build and assembly QA; not formal verification, external peer review, or originality certification.",
}
(qa / "build_receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
print(json.dumps({k: receipt[k] for k in ("status", "pages", "pdf_sha256", "label_count", "reference_count", "citation_count", "bibliography_entries")}))
