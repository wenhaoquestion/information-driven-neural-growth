# HB01 correction: checkpoint paths and distinct numerical states

2026-10-12. This versioned documentation correction implements the coordinator's `research/continuous_20261012/reviews/HB01_UNIT_UTILITY_AUDIT.md`, SHA256 `ad41b49ea844bddafc97de3802ff0ebc35af116262950a51b198c1a7ee256467`. The original report called the 48 path-deduplicated checkpoint records “unique models”, which overstated numerical distinctness. The original [v1 documents and manifest](versions/20261012_v1_before_hb01_identity_correction/PRESERVATION.json) were copied and verified before editing.

The cohort contains **48 saved checkpoint paths with 64 method labels**, but only **40 distinct parameter states and 40 distinct full numerical states**. The diagnostics performed **812 physical single-unit deletion evaluations**, corresponding to **694 distinct source-state/unit pairs**. Thus 118 performed evaluations repeat a source-state/unit intervention represented under another method path. All 812 evaluations really occurred and remain charged; this correction does not change the 3,461,197,364 corrected diagnostic-work total or any per-method count/result, including the screened cohort's 119 units.

The original algorithm deduplicated aliases referencing the same checkpoint path. It did not deduplicate equal numerical states saved at different method paths, which were evaluated as originally planned. Equal-state repetitions do not add independent evidence. Neither 40 distinct states nor 694 distinct unit pairs creates independent task/data replicates; units interact and the historical seed/holdout limitations remain.

Independent local recomputation uses only the already-read archived source NPZ arrays. `identity_audit/compute_identity.py` hashes parameters in the original sorted-key byte order and verifies all original parameter/file hashes. Its separate canonical full-state hash includes every saved array's key, dtype, shape and bytes: model parameters, Adam moments/variances/ages, unit IDs, birth indices, step and next ID. A pair is identified by full-state hash, final tensor index and persistent unit ID. No forward pass, refit, training data, Landsat data, `.tes` file or test metric is accessed. All identity groups are saved in [identity_audit_v2.json](identity_audit/identity_audit_v2.json).

Repeated full-state groups are:

| Seed | Equal numerical states |
|---|---|
| 20112200 | cached = screened |
| 20112202 | cached = grow_only = screened |
| 20112203 | cached = screened |
| 20112204 | cached = screened |
| 20112205 | cached = screened |
| 20112206 | cached = screened |
| 20112207 | cached = screened |

All frozen numerical summaries, raw records, prospective protocol and code remain unchanged. In particular, the historical frozen field `unique_models: 48` and similar model-count fields retain their original values and must now be interpreted as checkpoint-path counts. The new identity audit supplies the corrected distinct-state counts rather than silently rewriting history. Current REPORT/INTERFACE/README/STATUS wording and integrity manifests incorporate this correction. The prospective new-task `round4/code/analyze.py` is untouched.
