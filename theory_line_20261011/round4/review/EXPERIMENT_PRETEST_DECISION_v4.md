# Prospective pilot v4: exact amendment clearance

Decision: **CLEARED** for the exact resource and receipt-I/O amendment requested in R04-E01-M006, supplemented by M007. This replaces the operational v3 signature for future stages after installation of the exact proposed files. It retains the four completed v3 tuning stages under their original signatures. The frozen scientific study is unchanged.

The experiment owner may install the exact proposed runner/protocol and the accompanying `EXPERIMENT_CLEARANCE_v4.json`, then continue the remaining predetermined stages and guarded single locked test evaluation. No further acknowledgement is required. Changed source, lineage, criteria or resource limits require a separately bound decision; this clearance supplies no implicit permission to relabel earlier work or retry failed work.

## Exact identity and authority

- Proposed 32-file manifest: `experiment_line_20261011/round4/pretest_snapshot_v4/MANIFEST.json`, SHA-256 `0bf609791b9ac402319f84a34507d0218a96a1725396f7b12f4d0280f1540fc6`.
- Seven-file supplemental manifest: `experiment_line_20261011/round4/pretest_supplement_v4/MANIFEST.json`, SHA-256 `469009288f87d79369c153a9467504aeaef35b517e0177e824cc5bbdf646e27d`.
- Runner: `2d89331def7175b5e6eece4173951bb9f6d558397511caa9095525c67bf6e344`; protocol: `c8bd6b57cd241fe6acb2edbcd43bb23474452b0230dd2335e855bcd3bafb003f`.
- Exact four-stage lineage: `7adbca7ff51cedb9ec9ee52d88cf2b1cb3c84f446af3a995eaca9c9f42aea786`.
- Coordinator capacity decision HB02-RESOURCE-01: `bed7fc9882d1c2e1731d53b8ebd4a10a206405ad050281ba2de5f72eba51ac14`.

The accompanying machine-readable clearance contains the complete source/split/test-declaration/lineage signature from the proposed manifest. The old v3 clearance remains archived at its original hash; all legacy trial/freeze/completion artifacts remain unchanged. This review executes the coordinator's required technical/lineage check under the existing human authorization. It does not change the two overall research/formal acceptance gates.

## Findings supporting clearance

All 32 proposed snapshot entries and all seven supplemental entries match their saved hashes. Live canonical runner and clearance were still v3 during review. All original numerical/analyzer/dependency source hashes and the data split remain unchanged. Independent AST comparison confirms all original top-level assignments and 23 original functions remain identical. The complete changed-function diff was inspected: scientific training calls, 120-epoch horizons, requests, seeds, tuning/selection rules, loss criteria, work formulas, margins and single-test policy are preserved.

The storage path counts retained evidence and temporary replacement payloads before writes; final summary/completion are jointly preflighted. The limits are 2 GiB cumulative and 1 GiB per stage, with 32 MiB failure headroom inside those limits. Emergency writes cannot bypass either limit. Cumulative work remains 1.5 trillion proxy units; the existing trial/stage time caps remain 300/1800 seconds. Forecasts and cache timing projections are operational estimates, not guarantees or algorithmic efficiency evidence.

The cache is used only for six receipt guard/accounting fields. Every access reads and hashes complete current receipt bytes; changed bytes force reparsing regardless of size/mtime. Returned metadata is deep-copied. Intent matching, positive reserved work bounds, fresh model/checkpoint hashes, partial/failure scans and uncached selector guards remain. Thirty additional independent synthetic checks passed, including warm-cache mutations and new unresolved work. No model or training code was invoked by those checks.

The independent lineage review rehashed all 300 original stage members and checked all 96 complete request tuples, four exact freeze/completion pairs and the old source snapshot. All matched. Eight bounded invalid lineage mappings were rejected. Only the four declared v3 tuning stages are accepted; old stages cannot be restarted or relabeled. The final-lock code binds the current v4 signature/clearance, original v3 signature/clearance/review/snapshot, actual lineage, coordinator decision and all stage artifacts. Those bindings are rechecked before the existing test-loading path. No lock has yet been created or certified by this review.

## Evidence and limits

The following component artifacts, under `theory_line_20261011/round4/review/`, support this decision:

| Artifact | SHA-256 |
|---|---|
| `EXPERIMENT_V4_STORAGE_REVIEW.md` | `80ac2d86fafec801424c1a3f162526e4a559630ea4aa4c2670557d73930b7139` |
| `EXPERIMENT_V4_CACHE_REVIEW.md` | `2ee83b57ed9807602a1b1d00a0bed4132644b5b5829d2b2ce7eb136e62d90ef5` |
| `EXPERIMENT_V4_LINEAGE_REVIEW.md` | `562be74cbfc9c2510ce7ad8b6e56b82680ac8883713c5d4a368a0d03f6c05bf7` |
| `EXPERIMENT_V4_HASH_CHECK.json` | `4684c47b849f2a801251321cccd75b4c402f6f32e082263debac164cc49d8b42` |
| `EXPERIMENT_V4_AST_CHECK.json` | `203866bd0f6d0d68c2515249c634839fe87ba3e7cf8f88e8becc1e87d9aef26c` |
| `EXPERIMENT_V4_CACHE_CHECK.json` | `cde4a653bd88b002689d02772491cbe3ba198c6aee44dde45ab84aebc9399a86` |

The unchanged protocol/analyzer review and v3 clearance remain applicable to the preserved scientific components. The supplemental exact-source resource and cache audits also pass; historical draft reviews retain their original scope and are not reclassified as current-source reviews.

This theory review opened no official test bytes, performed no fit or numerical replay, and did not select models from outcomes. The independent cache test recorded 0.034998 seconds and synthetic byte counts separately; other hash/static/lineage review overhead is not fully metered. The initial supplemental-hash harness path error is retained in its QA record and changed no scientific artifact. Original stage receipt totals and prior numerical audits were inspected as bound evidence, not represented as a fresh numerical reconstruction of 96 fits.

There is no unresolved blocker within this exact amendment. Scientific performance, final all-in cost and the eventual locked result still require the original evaluation and independent reconstruction. A storage failure or other failed stage remains an incomplete study under the unchanged stop/review policy. Across-version runtime measurements must keep their source provenance.
