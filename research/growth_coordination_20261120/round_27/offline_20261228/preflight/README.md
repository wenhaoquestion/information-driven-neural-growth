# Round 27 issuance transfer check

All four archive hashes matched the [sealed receipt](../../prototype/results/issuance.json) on December 28, 2026. The receipt registers four law and delay combinations and the same 24 seeds (92500–92523) for each. The [study interface](../../prototype/STUDY_API.md) therefore describes **96 streams**. The check treats the archives as opaque bytes. It cannot independently count their internal arrays, reproduce a forecast, validate a score or establish that assessment finished.

## Reproduce

From a checkout with the four issue archives [restored](../../../../../portable/README.md), run the following from the repository root with Python 3.12. A sparse worktree can instead pass the path to the restored checkout's Round 27 `prototype/results` directory.

```sh
python3 -B -S research/growth_coordination_20261120/round_27/offline_20261228/preflight/issuance_preflight.py research/growth_coordination_20261120/round_27/prototype/results
```

The check pins the [pause checkpoint](../../prototype/PAUSE_CHECKPOINT.md) SHA-256 before parsing the manifest, validates the complete registration and expected filenames, then streams each archive in read-only mode. It never lists the results directory or opens other entries. All comparisons are exact. Any failure exits nonzero. Keep divergent files intact and use a separate clean checkout for recovery.

| Input | Verified SHA-256 |
| --- | --- |
| issuance.json | `3b6d30269e0a9cb09642b691c9c0acb1cbf9bb613658984c16575ab81c2fb60a` |
| band_d2_issues.npz | `2837c43fedb5528e1721a8396152dbbb1d82dc596426ce87892fbba0ec430958` |
| band_d1_issues.npz | `2503b98b0b8691b7a73b77b105242a8a12562b39ddd97133253b5482d8419663` |
| threshold_d2_issues.npz | `58b595a0f463574ce55a850229b32e5fa13080a2ecde6a8377e3cc541c614491` |
| stationary_d2_issues.npz | `c3d486a9d90f52fd2ccf8eb45eaa3f141d18de490eabebd0d1b3463a2ebc1a9c` |

## Test the failure cases

These standard-library tests use disposable byte fixtures. They require no released archives, labels or model dependencies.

```sh
python3 -B -S -m unittest discover -s research/growth_coordination_20261120/round_27/offline_20261228/preflight -v
```
