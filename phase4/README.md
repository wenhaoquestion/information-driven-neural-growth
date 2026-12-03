# Phase IV: research and author-review package

**Wenyu Huang — University of California San Diego**

The completed work has two coordinated parts: preparation of coherent preprint candidates, and new theoretical/experimental research. The strongest new result closes the four-state source-mass exponent gap at `Theta(sqrt(log(1/gamma)))`. A separate 336-trajectory neural diagnostic shows benefits from releasing completed audit labels into later fitting, but does not establish residual-guided growth superiority.

## Start here

1. [Chinese explanation](中文说明.md)
2. [Publication map and theorem-level decisions](PUBLICATION_MAP.md)
3. [New-contribution ledger](NEW_CONTRIBUTIONS.md)
4. [Exact execution status and remaining work](STATUS.md)
5. [Scientific author-review checklist](AUTHOR_REVIEW_REQUIRED.md)

## Manuscripts

| Artifact | PDF | English LaTeX | Minimal source ZIP |
|---|---|---|---|
| Finite-representation candidate, including the new sharp-order theorem | [19-page PDF](output/pdf/finite_representation_growth.pdf) | [Main source](publication/finite/manuscript/main.tex) | [11-file ZIP](publication/finite/output/source/finite_source.zip) |
| Evidence/realizable-neural-learning candidate, prepared from existing results | [20-page PDF](output/pdf/evidence_interfaces.pdf) | [Main source](publication/evidence/manuscript/main.tex) | [18-file ZIP](publication/evidence/output/source/evidence_source.zip) |
| New retained-evidence and neural-diagnostic research report | [14-page PDF](output/pdf/retained_evidence_research.pdf) | [Main source](new_research/evidence/manuscript/main.tex) | [11-file ZIP](new_research/evidence/output/source/retained_evidence_source.zip) |

The third row is a research report within the evidence line, **not a third recommended preprint**. The finite candidate preserves its editorial-only predecessor in `publication/finite/research/editorial_snapshot/`, making the new theorem's provenance explicit. Local source bundles contain manuscript assets, not the large raw experimental record. Full code and data are provided below in this workspace.

## Code, raw evidence and primary sources

- **Finite theorem and historical population calculations:** [README](publication/finite/README.md), `publication/finite/research/sharp_rate_check.py`, `research/plot_sharp_rate.py` within that directory, and its raw JSONL/high-precision files.
- **Actual neural training:** [experiment README](experiments/README.md), [frozen protocol](experiments/PROTOCOL.md), `experiments/code/recycling.py`, `experiments/results/confirmation/*.json`, and `experiments/results/data/*.npz`. These include parameters, decisions, labels and access ledgers.
- **Retained moments:** [frozen protocol](research/RETENTION_EXPERIMENT_PROTOCOL.md), [post-hoc addendum](research/RETENTION_PROTOCOL_ADDENDUM.md), `code/retention_experiment.py`, `code/retention_supplement.py`, `results/retention_raw.jsonl`, `results/retention_counts.npz`, and supplement outputs.
- **Plots:** `code/plot_retention.py`, `experiments/code/summarize.py`, `publication/finite/code/plot_results.py`, and `publication/finite/research/plot_sharp_rate.py`; all figure data are saved locally.
- **Independent mathematics and review:** `research/independent_*` and `reviews/`. See [primary evidence-source audit](reviews/evidence_primary_source_audit.md) and [finite citation audit](reviews/finite_citation_audit.md).
- **Primary-source records:** `sources/`, plus the original project source directories identified in the audit. Downloads were read-only; source-specific inspection limits are recorded.
- **Preservation and packaging:** `baseline_manifest.json`, `qa/final_integrity.json`, `qa/package_verification.json`, `ARTIFACT_MANIFEST.json`.

## Reproduce safely

Commands below run from the project root. The existing `.venv` was used; [environment record](ENVIRONMENT.json) and [requirements](requirements.txt) describe it. No additional paid service is required.

Build the three final manuscripts:

```sh
latexmk -cd -pdf -interaction=nonstopmode -halt-on-error phase4/publication/finite/manuscript/main.tex
latexmk -cd -pdf -interaction=nonstopmode -halt-on-error phase4/publication/evidence/manuscript/main.tex
latexmk -cd -pdf -interaction=nonstopmode -halt-on-error phase4/new_research/evidence/manuscript/main.tex
```

Run the complete retained-moment study, its post-hoc controls, plots and reconstruction checks into a **new directory**. The wrapper refuses an existing destination and compares seeded outputs with the delivered record:

```sh
.venv/bin/python phase4/code/reproduce_retention.py --output-dir phase4/replays/retention_new
```

The delivered full replay is already in `replays/retention/`. For the actual neural study, use a new output path (the main simulator itself does not reject an existing directory):

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 .venv/bin/python phase4/experiments/code/recycling.py --config phase4/experiments/config.json --output-dir phase4/experiments/reproduction_new/results --workers 2
```

See `experiments/README.md` for saved-run audits and representative replay commands. The finite reproduction writes inside its candidate directory; copy that directory first if preserving its delivered execution metadata is important:

```sh
.venv/bin/python phase4/publication/finite/code/reproduce.py
```

Regenerate the two root-managed source bundles and verify their clean builds:

```sh
.venv/bin/python phase4/code/package_and_verify.py
```

This packaging command replaces only its own derived archives/clean-build directories and PDF convenience copies. It does not modify raw results or original research files. Candidate assembly scripts preserve final editorial templates and are separate from experiment runners.

## Scientific and release status

Complete proofs and substantial internal verification are supplied. Author verification, worldwide priority, and publication readiness are not asserted. The data-release corollary and statistical building blocks are treated as standard. No upload, submission, public release, binding license, outside contact, or paid computation was performed. The author retains the separate public-release decision.
