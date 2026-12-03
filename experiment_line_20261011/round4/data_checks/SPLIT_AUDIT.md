# Independent R04 split and preprocessing audit

**Pass:** 24 checks independently reconstruct the frozen training split and normalization in about 0.04 seconds. The audit imports no model code, initializes/trains no model, and never opens `sat.tst`. It writes only this new `data_checks/` directory. Reproduce from the project root with `.venv/bin/python experiment_line_20261011/round4/data_checks/audit_split.py`.

The single NumPy PCG64 generator seeded with **20114001**, processing class labels `[1,2,3,4,5,7]` in order, independently permutes each class's training indices. Taking the first `floor(.70*n)`, next `floor(.15*n)`, and remaining examples, then sorting each combined partition, reproduces every saved index exactly.

| Official label | All training | Fit | Gate | Outer development |
|---|---:|---:|---:|---:|
| 1 | 1072 | 750 | 160 | 162 |
| 2 | 479 | 335 | 71 | 73 |
| 3 | 961 | 672 | 144 | 145 |
| 4 | 415 | 290 | 62 | 63 |
| 5 | 470 | 329 | 70 | 71 |
| 7 | 1038 | 726 | 155 | 157 |
| Total | **4435** | **3102** | **662** | **671** |

The partitions cover all official training rows exactly once and are pairwise disjoint by row index. The raw table has 4,435 rows and 37 columns: 36 finite integer features, observed range 27–157, and the six declared labels. Encoding maps those labels bijectively to 0–5.

All 36 stored means match the reconstructed fit-only means exactly; all 36 stored standard deviations match fit-only population standard deviations (`ddof=0`) exactly. No zero-standard-deviation replacement is needed. All standardized fit, gate and outer-development arrays are finite. Fit standardized feature means and standard-deviation errors are below `1e-12`. Gate/development observations do not contribute to the fitted normalization statistics. Label access for all official training rows is part of the declared stratification, not a normalization fit.

The raw training SHA256 is `e896dc88a960fa2404160fc4c3cb3dc53fcf4afd80ba920bf2d261bd42d12613`. The split SHA256 is `181c14c40cb0da915fbc5328a9b8a7b080530261aeb943b77703e3a4de295160`, matching both the `pretest_snapshot_v2/MANIFEST.json` signature and inventory, and the archived split copy is byte-identical. The manifest directly seals the split JSON; the split's `source_sha256` seals the raw training bytes. The manifest does not separately enumerate raw training. All four audited inputs remained byte-identical during the audit. Full input hashes and independently reconstructed array hashes are in `SPLIT_AUDIT.json`.

Shape-only counting gives `P = 36h + h + 6h + 6 = 43h + 6`, verified for representative widths 4–48. The growth cap identity is deterministic: for row-normalized softmax probabilities and one-hot labels, `R = P−Y` satisfies `R·1₆ = 0`, hence `1₆ᵀRᵀX = 0` and `rank(RᵀX) ≤ 5`. This does not assert that any observed proposal has rank exactly five and uses no model predictions.

Row disjointness does not establish spatial independence: the source consists of neighboring 3×3 patches from one scene, with randomized rows and no recoverable coordinates. This audit verifies frozen preprocessing and hash consistency. It makes no predictive-quality or new-scene-generalization claim, and does not validate official-test content. Array byte hashes describe the local NumPy float64 computation; another platform may be numerically equivalent without byte-identical reduction results.
