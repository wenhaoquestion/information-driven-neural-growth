# Phase 6 — historical information and final risk under a fixed work budget

This is a local, reproducible research increment for Wenyu Huang's existing project. It extends the earlier quadratic diagnostic without replacing Phase 1–5. The study tests four complete algorithms in a narrow Gaussian quadratic setting; it does not establish autonomous architecture selection or a general neural-network principle.

**Completed result:** the prespecified 256-seed mean-AUC conjunction passed (IUT p=0.00311735). H-minus-random128 and H-minus-random138 mean differences were −0.00058145 and −0.00043108. The fixed-width contrast is strongly tail-sensitive: H wins on only 118/256 paired seeds. Random growth is better at the smallest evaluated budget; the threshold endpoint does not demonstrate minimum-cost savings. See [Chinese decision](PHASE6_DECISION_ZH.md), [English paper](output/pdf/phase6_working_paper.pdf) and [evidence index](FILE_INDEX.md).

Exactly 7,040 confirmation/sensitivity trajectories and 960 development trajectories completed, with two 32-trajectory smoke runs retained. Independent saved-state validation checked all 49,280 confirmation events and 112,640 parameter-risk pairs. Read `experiments/PROTOCOL_CLARIFICATIONS.md` for precise API-access and timing terminology; the original frozen protocol remains intact.

Read `experiments/PROTOCOL.md` first. The protocol and candidate grid were locked before smoke/development outcomes. `experiments/design_freeze.json`, `development_freeze.json` and `confirmation_freeze.json` record successive pre-execution identities. These are local prospective records, not an externally registered study. Scientific randomness does not depend on timestamps.

## Deliverables and evidence

* `code/frontier.py`: streaming learner, complete cost/access ledger, evaluator separation, immutable raw artifacts and matching resume.
* `code/phase5_reference.py`: byte-for-byte frozen Phase 5 numerical primitives; its SHA-256 is recorded in manifests.
* `code/test_frontier.py`: targeted algorithm/optimizer tests.
* `code/run_stage.py`: bounded invocation wrapper with exclusive stdout log.
* `configs/`: original locked configurations plus explicitly selected confirmation configurations. The latter add only the development-selected method learning rates.
* `experiments/`: raw per-seed NPZ and JSON, configurations, source hashes, completion indexes, stdout and source snapshots. Both initial and repaired smoke runs are preserved.
* `analysis/analyze.py`: development selection and strict complete-case confirmation analysis. It verifies planned seeds, configurations, runner identities, result-index hashes, NPZ hashes, selected learning rates and reconstructed final risks before inference.
* `analysis/development_selection/`: all development scores and selected rates, with cost provenance.
* `analysis/confirmation/`: final seed-level CSVs, primary decision, sensitivity tables, PDF/PNG figures and generated LaTeX tables.
* `reviews/`: independent formula, optimizer, data-access, cost, memory, corruption and saved-artifact audits.
* `manuscript/`: English LaTeX working paper and bibliography; `output/pdf/` contains rendered deliverables.
* `qa/`: original-project preservation manifest and artifact checks.

The historical-moment arm uses 128 replay rows and a full 12×12 matrix. Random controls use 128 or 138 rows; fixed width seven uses 138. H128 and R138 differ by 32 retained bytes, so they are approximately, not exactly, matched. Costs are declared scalar-work units, not measured hardware FLOPs. Reported named-array storage excludes Python/BLAS internals and the data owner's archive. Wall-clock measurements are local observations, not a controlled systems benchmark.

## Existing environment

Executed on an Apple M1 Pro, 8 CPUs, 16 GiB RAM, using the pre-existing project environment: Python 3.12.14, NumPy 2.3.5, SciPy 1.18.1 and Matplotlib 3.11.2. No dependency was installed. Each runner manifest includes the exact environment and thread settings. Two worker processes were used; BLAS/OpenMP thread counts were one. No GPU or cloud compute was used.

The existing environment path on the originating Mac is:

```text
/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应/.venv/bin/python
```

Use an equivalent already provisioned environment elsewhere. The repository does not include the virtual environment. Float64 values should agree closely on another BLAS/CPU; wall time and byte-level NPZ identities need not be portable.

## Reproduce without overwriting evidence

From the Phase 6 directory, set `PHASE6_PYTHON` to that environment's Python executable. Set `PYTHONDONTWRITEBYTECODE=1`, `OPENBLAS_NUM_THREADS=1`, `VECLIB_MAXIMUM_THREADS=1`, `OMP_NUM_THREADS=1` and `MKL_NUM_THREADS=1`. Always use a **new** output directory; existing raw destinations are deliberately refused.

```sh
"$PHASE6_PYTHON" -B -m unittest discover -s code -p 'test_frontier.py' -v
"$PHASE6_PYTHON" -B analysis/analyze.py --self-test
"$PHASE6_PYTHON" -B code/run_stage.py --config configs/smoke.json --output-dir reproduce/smoke --workers 2
```

To rerun the balanced development stage, run `configs/development_lr0075.json`, `development_lr015.json` and `development_lr03.json` into three new directories, then:

```sh
"$PHASE6_PYTHON" -B analysis/analyze.py --select-development reproduce/development_lr0075 reproduce/development_lr015 reproduce/development_lr03 --output-dir reproduce/development_selection
```

All four originally selected learning rates were 0.0075. For exact replication of the frozen confirmation, use the three `*_selected.json` files:

```sh
"$PHASE6_PYTHON" -B code/run_stage.py --config configs/confirmation_primary_selected.json --output-dir reproduce/confirmation_primary --workers 2
"$PHASE6_PYTHON" -B code/run_stage.py --config configs/confirmation_secondary_selected.json --output-dir reproduce/confirmation_secondary --workers 2
"$PHASE6_PYTHON" -B code/run_stage.py --config configs/age_sensitivity_selected.json --output-dir reproduce/age_sensitivity --workers 2
"$PHASE6_PYTHON" -B analysis/analyze.py --primary reproduce/confirmation_primary --secondary reproduce/confirmation_secondary --age reproduce/age_sensitivity --development-selection analysis/development_selection/selected_lrs.json --output-dir reproduce/analysis
```

The last command intentionally uses the archived original selection to reproduce the original frozen confirmatory question. A different newly selected rate is a new study and needs separate configuration and interpretation. To reanalyse the archived results without training, replace the three `reproduce/` experiment paths with `experiments/` and keep a new output directory. The original `analysis/confirmation/` is not overwritten.

For independent read-only saved-state checking:

```sh
"$PHASE6_PYTHON" -B reviews/audit_saved_results.py --run-dir experiments/confirmation_primary --output reproduce/saved_primary_audit.json
```

Repeat for the secondary and age directories. The audit reconstructs every saved risk and historical moment and checks access, optimizer and work ledgers. This is validation of stored results, not a new training run.

The existing TeX installation can rebuild the English paper into a new directory with `python3 qa/build_working_paper.py --output-dir reproduce/paper`. The Chinese build uses the existing Pandoc/XeLaTeX and macOS fonts through `python3 qa/build_decision_pdf.py`; that renderer writes the document outputs under `output/pdf/`, so use a working copy when preserving the delivered PDF bytes.

## Interpretation and execution provenance

The primary independent unit is one teacher/data seed (N=256), not an arrival, budget or method. Success requires all three one-sided paired-t upper bounds for H-minus-comparator AUC to be below zero. Only the budget coordinate is logged; the AUC integrates raw excess risk. Secondary targets are the first successful evaluated final-budget point, without interpolation or a monotonicity assumption. Nonattainers are retained. Local optimizer-age sensitivity reuses 32 primary seeds and does not increase N.

The requested Astra/Ultra settings were explicitly supplied to newly delegated agents and accepted by the orchestration control plane. The local execution tools do not expose independent model-runtime metadata; acceptance of those requested settings is the available verification, not a hardware/runtime attestation. The code, results and author attribution are not evidence of model identity.

Original source files are protected by `qa/preexisting_manifest.json` (1,936 files, excluding the existing environment, caches, system metadata and new Phase 6 directory). All edits were staged separately and only the new Phase 6 directory is installed. No commit, push, public publication, paper submission or third-party contact forms part of this work.
