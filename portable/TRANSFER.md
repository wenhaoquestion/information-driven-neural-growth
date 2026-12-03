# Transfer verification for December 3, 2026

The Git history begins with the existing public research archive. The working import adds the material already present on the original computer. The Git checkpoint dates describe the transfer. Dates in the original protocols and receipts describe the research.

| Checkpoint | What the commit contains |
|---|---|
| `eeb7baf` | Earlier public release across phases 1–10 |
| `b5a19f3` | Main handoff, agent instructions and reusable prompts |
| `3f853486` | Original working sources, formal proofs, experimental evidence and phase history |
| `fbeb0eb7` | Forecast application and research rounds 1–27, including paused and partial work |
| `7fb20d7d` | Path and SHA-256 inventories, release restore tools, permissions and recovery sources |
| `608f935a` (`workspace-import-20261203`) | Complete, verified import with all 83 release assets indexed |

The subsequent live handoff on main reconciles the pause receipts in STATUS. Use the tagged snapshot for checks against the original byte manifest.

## Fresh-clone checks

A new checkout was downloaded from GitHub into a separate directory on macOS. All **52,041** original Git-managed working files matched their original lengths, SHA-256 digests, and executable bits. This covered **914,128,607 bytes** across 34,378 distinct Git blobs. Checking the three scientific inventories found no overlapping paths.

The checkout recreated and verified **491 empty directories**, **nine symlinks** and **two hardlink pairs**. Three symlinks are intentionally dangling. The test resolved rebased internal symlink targets in the fresh directory.

The two December 2026 forecast files matched their detached receipts byte for byte. This transfer check reads the files and does not run an issuance or settlement.

| Jersey City ledger | Bytes | SHA-256 |
|---|---:|---|
| Primary | 245,737 | `7dbcecbce66569b56866336feda0fe832db042d36865434ea87c7540d2fc0b5a` |
| Companion | 77,346 | `8b9d0a3cf56526e2ad2981252d6302d006d56fe5d7ef78c7360c74a300969b51` |

The portable inventories matched all 14 model-lock entries and all 45 Round 27 freeze entries. They also matched the original fingerprints of the four sealed Round 27 issue archives and the eight R25 and R26 archives those issues reference. The [controlled pause receipt](../research/growth_coordination_20261120/round_27/prototype/PAUSE_CHECKPOINT.md) records the assessment stage interrupted on the original host.

The original Git and bulk inventories contained no case-folding collisions or reserved Windows filename components. Sixteen relative paths exceed 240 characters, and the longest is 256. Native Windows and Linux scientific execution remain untested. The current controlled research runner imports the Unix Python `resource` module, so use a Linux environment such as WSL for that runner on a Windows computer.

## Release storage

Every asset’s server-reported SHA-256 and byte length matched the completed restore index. GitHub reports **83** completed release assets totalling **15,988,575,656 compressed bytes**. Their member manifests cover 3,242 original files and 22,577,761,832 uncompressed bytes. Every published asset name embeds its SHA-256. The index records each archive’s size and links its members to their original file hashes and lengths in the bulk inventory. [Release](https://github.com/wenhaoquestion/information-driven-neural-growth/releases/tag/workspace-data-20261203)

## Release download check

All 3,242 local bulk inputs matched the published file inventory. In the fresh clone, the documented Round 27 restore command fetched two bundles, recreated all 25 large Round 27 files (71,764,427 bytes), and reverified their SHA-256 values. Each of the four controlled issue archives also matched its original scientific issuance manifest. The subset restore ran on macOS.

The 537,768,996-byte Round 15 controlled result was downloaded from GitHub as a release asset, restored at its original path in the fresh checkout, and hashed again. Its SHA-256 matched the owner workspace, `613ff95298b98cefba6f3e42209bdf9efd49ba3aa4f33b4023e34b44e62ed124`. This exercises the recovery path for a file that exceeds GitHub's ordinary Git file size limit.

[Full coverage and recovery instructions](README.md) · [Original Git byte verifier](../tools/verify_workspace_git.py)
