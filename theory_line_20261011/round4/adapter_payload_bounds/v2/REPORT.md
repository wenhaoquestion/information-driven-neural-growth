# Frozen E05 natural-pipeline payload certificate

Task: R04-E05-PAYLOAD-THEORY-02. Disposition: **conditional successful-path byte bound; current execution remains held**.

The source-bound one-seed workload has at most **1,579 journal calls**, **219,140 logical typed references**, **11,579 distinct typed objects**, and **9,336,208 raw pool bytes**. With the explicit text, counter, and harness premises below, the retained journal is at most **128,369,672 bytes** and the successful atomic/precheck envelope is at most **128,676,319 bytes** (about 122.7 MiB). A future reviewed **256 MiB logical journal allowance** therefore has substantial byte margin. This is a bound on logical file contents, not filesystem allocation, RAM, runtime, or a collection of failed roots.

The default **8,192-object** quota is **not certified** by this proof. The derived upper bound exceeding a quota does not establish that the particular seed will exhaust it. A future explicitly reviewed capacity of **12,288 objects** covers the successful-path object bound. The 96 MiB pack, 16 MiB admission log, 512 KiB snapshot metadata, per-snapshot reference/node/depth limits, 6,400 calls, and 32 stages are large enough under the stated premises. No quota or frozen source has been changed here.

## Scope and identity

The workload is generator seed 91, model seed 17, synthetic n=2, g=2, v=2, d=5, c=6, batch 128. It includes complete 120-epoch candidate, screened, and same-selected-width scratch fits, followed by immediate deletion and recovery at absolute epochs 120 and 121 for **every selected candidate and scratch unit**. Candidate and scratch selected widths are bounded by 20; screened width by 48. Every legal accepted/refused branch and every checkpoint winner is included. A checkpoint at epoch zero does not shorten the fitting tail. There is one internal zero-numerical-proxy `cohort/fitting_complete` call, separate from any future external supervisor.

All clauses refer to the copies under `../source/`, checked against owner `adapter_io_v3/MANIFEST_v1.json` SHA-256 **9259c3d6ecd0c4dcaabece7a635498b3648cee31ddebc4e42cf4a5334d1a20d6**. `../INTAKE.json` records the ten individually checked text files. `SOURCE_BINDINGS.md` identifies the exact code clauses. The new arithmetic program imports only the Python standard library and never imports or executes the target modules. This is source analysis plus two recorded integer-count attempts across the pause; the first attempt is preserved and superseded, not an observed workload or a formal kernel proof.

## Counts that must remain separate

| Quantity | Successful one-seed upper bound | Meaning |
|---|---:|---|
| Calls / stages | 1,579 / 6 | Three fits, two utilities, one cohort certificate |
| Full-state occurrences across before/output trees | 12,132 | Repeated logical embedding; aliases counted each time |
| Auxiliary typed references | 764 | Returned arrays and ranking-tolerance scalars |
| Logical typed references | 219,140 | `18 * 12,132 + 764`; not the number of objects |
| Maximum references in a reachable snapshot | 163 | Nine screened states plus one loss vector |
| Distinct typed objects | 11,579 | Source-guaranteed clone/content invariance only |
| Raw pool pack | 9,336,208 bytes | No repeated bytes charged for exact clones |
| Admission log | 6,738,978 bytes | Both records for each potentially new object |
| All retained journal files | 128,369,672 bytes | Includes typed metadata and ordinary journal JSON |
| Successful peak plus precheck margin | 128,676,319 bytes | Adds the largest old atomic target and 8,192-byte margin |
| Files with optional plan | 6,337 | `4N + 2S + 9`; directories excluded |

`PAYLOAD_CENSUS.md` gives the reachable payload and call-position census. `SERIALIZER_ACCOUNTING.md` derives typed-node and admission grammars. `METADATA_AND_PREMISES.md` specifies the non-numerical conditions behind the total. `BOUNDS_v2.json` and `../runs/attempt_002/receipt.json` retain the arithmetic result and exact run identity.

## Recommended next decision

Prepare a newly frozen, independently reviewed natural-workload harness with object capacity **12,288**, a **256 MiB journal** logical-byte ceiling, and explicit text/counter/plan limits from `METADATA_AND_PREMISES.md`. A separate **64 MiB wrapper/source/emergency reserve** is a planning proposal only; this report does not prove the size or completeness of the forthcoming lifecycle/supervisor artifacts. The resulting proposed 320 MiB package ceiling is below 1 GiB, but it is not an authorization to allocate or execute it.

The minimal remaining source work is to bind those harness premises and compare the forthcoming lifecycle representation against this frozen contract. Any added state snapshot, progress snapshot, retained local partial, call, source enrollment, supervisor output, or failure artifact must be added to the census. Existing cache-negative coverage and lifecycle repair obligations remain with their owners. No measurement is needed to establish the conditional arithmetic here. A later authorized measurement would be useful for actual object counts and I/O time; it cannot replace source coverage or failure-first review.

## Limits of the result

This covers the complete specified **finite engineered synthetic fixture**, including its full training tails and all selected-unit utilities. It does not cover the complete scientific research pipeline, real data, additional seeds, larger dimensions, algorithm adoption, or evidence of model improvement. `R1_CARRY_FORWARD.md` and `R1_SCOPE_CHECK.json` identify the unchanged payload contract and the new R1 representation that needs separate accounting.

The failure path has separately bounded numerical partial shapes, but arbitrary error/traceback text, failed atomic temporaries, multiple failed roots, and the future outer supervisor are not covered by the successful-total theorem. I/O failure can also prevent an attempted emergency dump from being retained. `FAILURE_AND_READ_SCOPE.md` records those gaps.

Historical byte validation remains cumulative and quadratic in a growing history. A byte bound does not provide a wall-time bound. The existing four-seed single-root **6,313-call** envelope remains conditional (`4 * 1,578 + 1`); this document does not multiply the one-seed metadata result and claim a four-seed certificate, because identities, root-wide quotas, source/counter premises, and utility widths need their own binding.

Both research and full-formal acceptance remain **not_met**. The 32 accepted original proofs and all scientific thresholds, exposure rules, and negative outcomes are unchanged. No experiment/formal file, target source, current resource admission, or previous frozen review was modified. Delivery is through these shared files; no peer message or retry was attempted.
