# CLEANUP04 postcheck

**PASS for the exact cleanup and retained-file integrity scope.** CONTROL was active under RESUME04; STOP.json was absent before reading and final report writing. No target imports, tests, builds, training, app access, cleanup reruns or owner-file writes occurred.

| Recorded removal | Files independently absent | Logical bytes | Allocated file bytes |
|---|---:|---:|---:|
| `.venv` source-backed bytecode | 3,686 | 93,983,765 | 102,268,928 |
| Lean archive, Mathlib download archives, generated setup maps | 3,553 | 1,015,925,745 | 1,023,209,472 |
| Total | **7,239** | **1,109,909,510** | **1,125,478,400** |

Both compressed per-file manifest SHA-256 values match their result records. Recomputed counts and byte sums match exactly. No duplicated removal path exists within or across the lists, and every listed path is absent (including no replacement symlink). The tool-cache list has exactly one release archive, 3,486 `.ltar` files and 66 `.setup.json` files within the approved directories. It contains no source, proof, scientific result, checkpoint, PDF or runtime-identity file.

All **3,686 distinct retained Python source counterparts** were independently checked for the correct path correspondence, existence and recorded SHA-256; all match. This hashes 67,360,555 bytes of retained source. It supplies the independent counterpart check that could not be completed before the root's earlier bytecode deletion.

F10 manifest SHA-256 remains `4a9965636463f4e9d52c2a6c46fdcd6b2dfe2b4d35620a3bea1658c63d18ca9c`. All its 222 frozen package members, 24 canonical bindings, eight new Lean source/object bindings, 190 external task artifacts, five immutable references and two paper bindings were checked for existence, size and SHA-256: **451 binding records passed**, with no overlap with removed paths. Canonical registry/count metadata is unchanged. This checks storage integrity; it does not accept F10's pending semantic/proof review or award proof credit.

The canonical paper source remains `85e207bd1309b272cbdfab8c68e5ac77152aebc89990407da62efa6cb4d5e127`; the PDF remains `747c04bfef97e632d6072d34b56ffbf04910e9c98527313ef2020ea862bd8f5b`. Historical toolchain provenance, F08 cache baseline, visual-review record, bootstrap source, lake-manifest and TRACE01 runtime binding also match their pre-cleanup audit hashes.

F10's runtime-binding file hash is unchanged and its **25,277 identity paths have zero deletion-list overlap**. The coordinator's removal receipt reports all protected stat identities unchanged. I did not rehash the multi-GB dependency contents. All **66 `.c` and 66 `.c.hash` files remain**; their unchanged stat comparison is coordinator evidence, not a new independent content-hash comparison. The Mathlib cache directory remains.

The two free-space observations were +81,920,000 and +1,024,000,000 bytes. Those are filesystem-wide readings taken at different times; neither their sum nor nominal allocated bytes is an exact causal APFS space-recovery measurement.

Limits: deleted payload hashes can only be checked against preserved pre-deletion records because those payloads are now absent. This is not a universal before/after census of the entire filesystem. Within the exact removal lists, retained-source checks and all current F10 bound payloads, there is no detected proof/research-evidence loss. The manifest/member audit used approximately1.73 seconds in its measured main helper, well below the60-second allowance; all owned commands have ended. No scientific acceptance, proof-credit change or new execution permission follows.
