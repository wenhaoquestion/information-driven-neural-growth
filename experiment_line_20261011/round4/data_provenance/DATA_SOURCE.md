# R04-E01 data provenance: Statlog (Landsat Satellite)

Local date: 2026-10-12 (America/Los_Angeles). **Selected before downloading the payload and before any predictive results.** The prospective choice, rationale, authorization-state hash, and test-access restriction are preserved in [SELECTION.json](SELECTION.json). No alternative dataset was tried. The task was selected for a compact, non-digit, multiclass numeric study, not for expected favorable method performance.

## Official source and suitability

Srinivasan, A. (1993), *Statlog (Landsat Satellite)*, UCI Machine Learning Repository, DOI [10.24432/C55887](https://doi.org/10.24432/C55887). The [official page](https://archive.ics.uci.edu/dataset/146/statlog+landsat+satellite) states **CC BY 4.0** licensing. The unmodified [official ZIP](https://archive.ics.uci.edu/static/public/146/statlog%2Blandsat%2Bsatellite.zip) and every member are retained locally.

The official description gives 6,435 observations and 36 numeric attributes: four spectral channels across a 3×3 neighborhood, predicting the central pixel's land-cover class. Inputs have a documented 0--255 domain. Present class codes are 1, 2, 3, 4, 5, and 7; class 6 has no examples. The archived `sat.doc` designates `sat.trn` as 4,435 training rows and `sat.tst` as 2,000 test rows. Those test counts are metadata, not a payload audit. [UCI source](https://archive.ics.uci.edu/dataset/146/statlog+landsat+satellite), [archived metadata](sat.doc).

The task fits the requested row/feature limits and existing CPU NumPy workflow. It adds land-cover classification beyond the previously used digit datasets, while remaining one small fixed benchmark. No new dependency or accelerator is required. It is a bounded transfer pilot, not broad evidence across tasks.

## Spatial dependence and scope of inference

The source describes neighborhoods from a single 82×100-pixel sub-area; rows are randomized and some are removed, preventing image reconstruction. Neighboring windows may therefore overlap or share local conditions. The official files do not establish a geographically independent evaluation. [UCI description](https://archive.ics.uci.edu/dataset/146/statlog+landsat+satellite).

Consequently, an eventual result on the retained official split should be described as conditional benchmark classification performance. It cannot establish transfer to unseen regions, independent image scenes, or an independent population of pixels. Optimization seeds are conditional replicates, not new spatial samples. The missing geometry limits a defensible blocked geographic split; a fresh random split would not repair this. No statement of spatial independence is inferred from the existence of two files.

## Evidence of no recorded prior project use

[PRIOR_USE_SEARCH.json](PRIOR_USE_SEARCH.json) preserves commands and full stdout/stderr for dataset-specific and broader case-insensitive searches, plus a path inventory and ZIP member-name audit. The search excludes `.venv`, `.git`, and the current experimental/theory round4 directories. It inspects **37,534 paths and 30 ZIP member lists**, with no matching dataset paths or archive members and no ZIP read errors.

Before selection, the dataset-specific search had no match. The saved later search has one match: the experiment lead's current `research/continuous_20261012/status/experiments.json` records this very selection. That is current-task status, not previous data use. The broader search has 76 lines: this status line plus 75 uses of “satellite” in Lean/mathlib concepts and implementation terminology. No previous Landsat/Statlog experiment was found. [SEARCH_CLASSIFICATION.json](SEARCH_CLASSIFICATION.json) records that distinction.

This supports no **recorded** prior use in the inspected project. It cannot exclude unrecorded external experiments, anonymously named binary arrays, or recursively embedded archive contents. The dataset is publicly known; “new” here means new to the recorded project experiment history.

## Download history, exact files and hashes

[DOWNLOAD_HISTORY.json](DOWNLOAD_HISTORY.json) records the primary-source link lookup, sandboxed curl DNS failure, and successful specifically authorized network escalation. No upload, contact, paid service, or package installation occurred. [INVENTORY.json](INVENTORY.json) records byte counts, archive members, hashes, and the training-only audit runtime (approximately 5.08 seconds).

| File | Bytes | SHA-256 |
|---|---:|---|
| `landsat_satellite.zip` | 103,388 | `7c54e0e11c872a1b0b647da370d596dcb06746159cce4121d92ccd70b7d7ce3c` |
| `sat.trn` | 525,830 | `e896dc88a960fa2404160fc4c3cb3dc53fcf4afd80ba920bf2d261bd42d12613` |
| `sat.tst` | 236,745 | `4b9167b8a92baafafed7c8809aef86d0683a5e685c19d98d119fa6974f0f2479` |
| `sat.doc` | 5,254 | `07f0312277b3bc4600548a0b75a848d72f1c88d9de416711b05cc2535d961dac` |
| `Index` | 133 | `304c3ec331e003a6eccd67a7601b1ba8d8cd190df866e1bb59969b44a377dc53` |

Every extracted file's bytes match the corresponding ZIP member. The test file was extracted and hashed as uninterpreted bytes. It has not been decoded, loaded as an array, counted by rows, inspected for labels, displayed, compared for duplicate rows, or given to a model by this agent. This distinction is preserved in [TEST_ACCESS_LOG.json](TEST_ACCESS_LOG.json).

## Executed training-only format audit

[TRAINING_FORMAT_AUDIT.json](TRAINING_FORMAT_AUDIT.json) records the checks. `np.loadtxt('sat.trn')` produces a 4,435×37 array, with 36 inputs and the final class column. Every value is finite and integer-valued. Training features range from **27 to 157**, within the documented 0--255 domain. There are no repeated complete feature rows and no repeated feature-plus-label rows in training. These do not imply an absence of spatial correlation or test overlap.

| Original code | Suggested contiguous index | Training rows |
|---|---:|---:|
| 1 | 0 | 1,072 |
| 2 | 1 | 479 |
| 3 | 2 | 961 |
| 4 | 3 | 415 |
| 5 | 4 | 470 |
| 7 | 5 | 1,038 |

The original integer labels are preserved in raw files. The explicit map `{1:0,2:1,3:2,4:3,5:4,7:5}` avoids treating missing code 6 as an observed class. No test labels were consulted for this mapping: the map follows source metadata and the training label domain. Class counts are unequal, so overall CE/accuracy should not be interpreted as equally weighting land-cover categories.

The raw training float64 array occupies 1,312,760 bytes. The downloaded/extracted payloads total less than 1 MiB. The audit used the existing environment and a single local CPU process, with no model computation. Runtime/model-search feasibility must still be measured in a training-side smoke under the lead's approved protocol.

## Implementation and review handoff

The existing digit runner hard-codes ten outputs in some interfaces. This task needs an explicitly frozen output/label policy. With six outputs, an outgoing GradMax SVD basis supplies at most six class-space directions; inherited `+8` proposals must not silently become six units because a slice is shorter than requested. The lead must document any class-limited growth-amount adaptation, or a different justified output policy, and test actual event amounts before new training. This is a prospective interface issue identified without model outcomes.

Preprocessing, training/development partitions, class weighting if any, exact candidate amounts, fair information access, hyperparameter budgets, and final metrics belong to the root experiment protocol. A fixed known-domain scaling could avoid fitted evaluation statistics; any estimated preprocessing must use its declared training subset only. No preprocessing or model setting is selected using held-out data here.

The next permitted step is training-side preparation/smoke and independent protocol review. The root must verify the raw-file hashes and obtain the required protocol review before parsing held-out payloads or computing outcomes. This audit does not authorize that access by itself. `audit_training_data.py` refuses to overwrite its saved audit outputs; use a new `--output-dir` for an independent rerun. It checks active control and the STOP override before work. All previous rounds remain read-only.
