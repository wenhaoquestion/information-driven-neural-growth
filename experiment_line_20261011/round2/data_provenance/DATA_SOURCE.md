# Pendigits transfer-task provenance and format audit

Date: 2026-10-11 (America/Los_Angeles). Status: selected and downloaded; **no model was trained and no predictive evaluation was performed by this data audit**. The selection rationale was saved in [SELECTION.md](SELECTION.md) before the download or any transfer-task model outcomes.

## Primary source and licensing

Alpaydin, E. and Alimoglu, F. (1996), *Pen-Based Recognition of Handwritten Digits*, UCI Machine Learning Repository, DOI [10.24432/C5MG6K](https://doi.org/10.24432/C5MG6K). The [official dataset page](https://archive.ics.uci.edu/dataset/81/pen+based+recognition+of+handwritten+digits) identifies CC BY 4.0 licensing. The [official archive](https://archive.ics.uci.edu/static/public/81/pen%2Bbased%2Brecognition%2Bof%2Bhandwritten%2Bdigits.zip) is retained unmodified as `pendigits.zip`; `pendigits.names`, `pendigits.tra`, and `pendigits.tes` are exact extracted members.

The source describes online pen trajectories transformed to eight spatially resampled two-dimensional points: 16 integer inputs in 0--100 and ten digit labels 0--9. Thirty writers contributed the official 7,494-row training file, and fourteen different writers the official 3,498-row test file. The original authors used half the training file for fitting and quarters for validation/writer-dependent testing. The official test is writer-independent. This study may repartition only the official training file under its own disclosed fit/structure/development protocol; it preserves the official test boundary. The compact numeric files do not provide a writer-ID column. Source preprocessing and selection of eight points preceded this study.

The archived metadata also includes historical source-authors' kNN test scores. These were incidentally present when reading the full metadata; they were not used for task selection, algorithm design, tuning, margins, or evaluation, and are not transcribed here. No current controller predictive results were accessed by the data agent.

## Why this task was selected

Selection uses suitability and feasibility, before outcomes: 16 numeric features and ten classes fit the existing single-hidden-layer NumPy classifier with only its input dimension changed; official files are small; no added packages, GPU, image decoder, or paid service are needed. The independent writer partition supplies a meaningful held-out source. The subject remains digit recognition, so this is a narrow transfer from Optical Digits, not broad cross-domain confirmation. The existing Optical Digits test has already influenced research direction and is not treated as pristine confirmation.

Float64 data arrays including labels occupy 1,019,184 training bytes and 475,728 test bytes. Data storage does not threaten the measured 16-GB host limit. Actual model/candidate memory and runtime must still be measured by the experiment runner. Scaling features by the documented constant 100 is available without estimating preprocessing statistics from evaluation data; final preprocessing belongs in the experiment protocol.

## Recorded prior-use search

[PRIOR_USE_SEARCH.json](PRIOR_USE_SEARCH.json) saves command arguments, exit status, stdout/stderr, file count, and ZIP member-name checks. The search covers the accessible project excluding `.venv`, `.git`, and both new round2 directories. Case-insensitive full-text matching for `pendigits`, pen-based digit-name variants, and letter-recognition variants returned no matches (normal `rg` exit 1). No Pendigits/letter-named path occurred. All 29 accessible ZIP archives had their member names checked, with no read errors or matching names. Existing first-milestone public data are `optdigits.*`; [the first protocol](../../PROTOCOL.md) specifies Optical Digits.

This establishes no recorded prior use in the inspected project. It does not prove absence of unrecorded external experiments, anonymous binary arrays, or a differently named nested archive payload. We did not infer freshness from a new random split of old data. Download proceeded only after this check and the prospective selection note.

## Executed format audit

The standalone [audit_data.py](audit_data.py) reads no model code or model artifacts. Its [FORMAT_AUDIT.json](FORMAT_AUDIT.json) records complete class counts, per-feature ranges, archive member names, and SHA-256 values. Observed results:

| Property | Official training file | Official test file |
|---|---:|---:|
| Rows | 7,494 | 3,498 |
| Columns, including label | 17 | 17 |
| Feature range in every column | 0--100 | 0--100 |
| Label set | 0--9 | 0--9 |
| Missing/nonfinite values | 0 | 0 |
| Noninteger values | 0 | 0 |
| Distinct feature rows | 7,494 | 3,498 |

Exact feature-row overlap between official files: **0**. Exact feature-plus-label overlap: **0**. These are format/integrity checks only. Test labels were accessed only for the declared label-domain, class-count, and duplicate checks; no predictions or losses were computed. Known class-count expectations agree with the original `.names` metadata.

| File | SHA-256 |
|---|---|
| `pendigits.zip` | `1e02bea023613c2b11c9492f6f34caf975420455934f3527d270cee9a1f03b64` |
| `pendigits.names` | `a90a76e1edac6f1b50f4b44db80587d7b92601fcbb153c83c2c3210c21b34f60` |
| `pendigits.tra` | `e2b9eb9f0d0467e2b64a4816a3420edf2b8043447576f4b84337aba44a9f97d3` |
| `pendigits.tes` | `8bd03229c5c5291fefe43e45465dd948d2645bf23328b9d993e0b777666b2015` |

The first sandboxed download failed DNS resolution. The same public URL succeeded through an authorized `require_escalated` curl call. No files were uploaded, no package was installed, and no other data task was tried. Reproduce the format audit from the project root with `.venv/bin/python experiment_line_20261011/round2/data_provenance/audit_data.py`; rerunning changes the audit timestamp/search inventory, so preserve this first audit as the evidence record.

## Boundary for the transfer pilot

The experiment lead must freeze the mechanism and primary endpoints/margins before predictive official-test evaluation; save all methods' training-side tuning costs, every planned seed, and the final trained artifacts before an evaluator receives test arrays. Pendigits-specific tuning is confined to its training file and applies comparable effort to control arms. Conditional optimization-seed uncertainty on this one fixed dataset is not task-population confirmation. An unfavorable result remains part of this task; data selection does not reopen in response to performance.
