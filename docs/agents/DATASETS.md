# Reuse datasets on scratch

Use [scratch storage](STORAGE.md) for downloads, caches, extraction, conversions and build environments. The [private Hugging Face dataset](https://huggingface.co/datasets/wenhaoquestion/information-driven-neural-growth-data) holds selected reusable files. The existing release bundles and [recovery manifest](../../portable/README.md) remain the source for recovering the archive. The public Git checkout alone suffices for the first example below.

## Reproduce the first snapshot

The [published fixture](../../research/growth_coordination_20261120/round_27/prototype/allocator_fixture.json) at Git commit `d22f1a9b331c6758cfc2ac85e2a341c91a8c0d06` contains three synthetic stress panels. The [extraction tool](../../tools/round27_dataset.py) reads only that fixture, validates its hash and exports the stress array in order.

| Receipt | Value |
| --- | --- |
| Git source SHA-256 | `a0e7843f23648246a2acc04d5a0cf5d1c8f5ae67ddea6403b8c874b7c538520d` |
| Dataset ID | `wenhaoquestion/information-driven-neural-growth-data` |
| Hub revision | `d5d173352c79a3d6f7afdd58759e57ef469a4c8a` |
| Path | `data/round27-stress-v1.jsonl` |
| Shape | 192 rows, 16,354 bytes, ASCII JSON Lines, LF |
| File SHA-256 | `2338ac94881f54ab5249d0a9334ba9c490948ef69f06587843989c7d4047e1ed` |

Run from the checkout using Python 3.10 or later. The first command checks the reconstruction in memory. The second creates the file under `GROWTH_HOME` and refuses to overwrite an existing copy.

```bash
python3 -B tools/round27_dataset.py check
python3 -B tools/round27_dataset.py export
```

For a private readback, use an authorized Hub credential via a local secret manager or set `HF_TOKEN_PATH` to a protected token file outside Git. Keep the secret out of shell history, prompts, logs and PRs. The tool requests exactly one path at the recorded commit and compares every byte with the offline export. A cached copy can satisfy this check. Use a fresh scratch cache for a transfer audit.

```bash
: "${GROWTH_HOME:?Configure scratch first}"
export HF_HOME="$GROWTH_HOME/cache/huggingface"
python3 -m venv "$GROWTH_HOME/venv-dataset"
"$GROWTH_HOME/venv-dataset/bin/python" -m pip install 'huggingface_hub==2.8.0'
"$GROWTH_HOME/venv-dataset/bin/python" -B tools/round27_dataset.py download
```

Each panel has hours 0 through 63. The learner receives only the ordered `bank` and `grower` probabilities. The assessor uses `generating_rate` and the `panel` ID, which reveals the scenario. Never feed either to the learner. Both rare panels must give the same emitted forecast. Their generating probabilities differ. See the [original test design](../../research/growth_coordination_20261120/round_27/prototype/FIXTURE.md). This is an exposed debugging fixture with no independent test sample or prospective evidence.

## Decide what to reuse next

1. Search the Git inventory, prior issues, Hub receipts and scratch before downloading. Explain which live hypothesis the data can discriminate. Check provenance, consent, access terms, licensing, target timing and redistribution rights. Record exclusions and retention obligations.
2. Pin the upstream revision, split, relative path, size and SHA-256. Stage into a fresh scratch path. Record preprocessing code, filters, row counts, seeds, grouping keys, missing values and overlap checks. Keep evaluation inputs in separate custody when blindness matters.
3. For a permitted download without redistribution rights, retain a source recipe and only permitted receipts. Never put restricted material, credentials or unreleased assessor data in the shared Hub, even when private.
4. For an explicitly authorized upload, assign one publisher. Inspect an allowlist of files and the dataset card, verify owner and visibility, check for existing paths and commit against the expected parent. Use a new versioned path for revisions. Avoid recursive directory uploads. Document limitations, provenance and recovery.
5. Download at the returned full commit in fresh scratch. Check the bytes, schema and decisive rows. Add the verified receipt and reproduction command to the research PR. Report unavailable access separately from a hash mismatch. Keep private metadata out of public issues.
