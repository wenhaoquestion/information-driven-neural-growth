# HB04 — follow-up semantic-inventory audit

Snapshot captured **2026-10-13 05:41:48 UTC**. Bounded read-only follow-up to HB03; `CONTROL.json` was active and `STOP.json` absent. No builds, training, web access, or worker-thread messages. Only this report and the companion JSON were written.

**Decision:** the three concrete HB03 requests have received substantial, verifiable responses. Original-manuscript classification and candidate adjudication are resolved at the reviewed source-disposition level. Proof/paper integration has begun but remains incomplete and partly stale across active versions. The whole-project semantic denominator remains explicitly incomplete. This audit neither accepts the live proof count nor authorizes a canonical registry merge.

## Bound evidence

All paths below are under `formal_verification_20261011/`; complete input bindings and mechanical results are in `HB04_SEMANTIC_INVENTORY_AUDIT.json`.

| Input | SHA-256 |
|---|---|
| `round4/source_semantic_inventory.json` | `803a938549890751094b268e4b99ffc0fbaa7dc0ba22855a1a1a6f456b0bb180` |
| `round4/manual_semantic_reviews.json` | `38625187ba5478c5db508d0b07bbb252478eaddca657aee356ea856240df39df` |
| `audit/claim_registry.json` | `7d5625204e9ed65ff02fbb162eed239692d31ba71d0ca86adff645352d986f6a` |
| `round4/standalone_adjudications.json` | `3b8763c28d01b490b98d4eba3d816a98e52ee23691d3af29770b6bb3b5598388` |
| `round4/source_delta_proposals/semantic_20261013T053951Z/MANIFEST.json` | `1d7183686e0b13a568e5c7a0f8bf3ccda1bd5c1245bcc1af3b0e15f05eb8810f` |

The inventory was generated at 05:32:56 UTC. It now contains **24 files, 8,102 lines, 809 classified segments and 696 staged items**, compared with the bound HB03 snapshot's 17 files. The seven additional files have complete line partitions; a consistency scan also confirms no regressions in the earlier files. All actual source hashes, original passages, passage hashes, and supplied manual classifications match, with no line gaps or overlaps. This mechanical check does not independently certify the mathematical classification of every added passage.

## HB03 issue resolution

### Original 853-line manuscript: disposition gap resolved; original proof route remains pending

`manuscript/main.tex` is now its own source entry, SHA-256 `b4da7ccc71e6685074bd87dbdb5756c3a0c04442180f04f0f0c589455ec3bb51`, with a complete partition of all 853 lines. It is correctly **not** treated as a whole-file alias of the canonical 802-line manuscript.

The historical proof is now separated faithfully:

- Lines 556–566: existing theorem `F01-main-thm-mass-bound`, retaining the old factor `10(2+log(1/gamma))`, exact two/three-cell budgets, total/excess risk, and zero-optimum cases.
- Lines 569–576: `SRC-HIST-main-kl-hellinger`, the two-sided dominated KL/Hellinger comparison. The existing lower comparison is marked partial; the logarithmic upper comparison is not credited from the newer hierarchy theorem.
- Lines 577–607: scalar lower/upper steps, zero-coordinate conversion, square-root posterior geometry, and the variance/distortion comparison are separate dependency nodes.
- Lines 609–638: `SRC-HIST-main-five-hierarchy`, the minimum-pair construction, pair lower bound, lighter-point move, and empty-cell repair retain their actual geometric obligations.
- Lines 640–645: the old optimization and common-baseline transfer remains a distinct proof component.

I checked these passages against the original source and their stated domains. They answer the HB03 concern that the new stronger theorem could silently stand in for every historical derivation.

The later live registry labels the old theorem's **conclusion** faithful using `Project.SourceMassCorollaries.historical_source_mass_bound` and the stronger theorem. This audit does not re-review that proof. Its existence does not close the older KL/Euclidean proof route, which the inventory correctly retains separately. The inventory's direct theorem mapping has not yet caught up with this later registry update.

### Original 32 candidate assertions: individually adjudicated; merge still pending

All **32** HB03 candidate IDs have individual adjudications. Three further candidates bring the working adjudication set to 35: the two historical assertions above and an unresolved polynomial-curvature scope claim. Its dispositions are:

| Disposition | Count |
|---|---:|
| Independent assertion within the reviewed corpus | 29 |
| Parent consequence | 3 |
| Semantic duplicate or parent consequence | 1 |
| Semantic duplicate | 1 |
| Unresolved scope | 1 |

The new immutable proposal `SEMANTIC-DRAFT-20261013T053951Z` selects **27 mathematical source assertions** from the 29 independent items, excluding two mixed code/cost contracts. The other six dispositions are retained as exclusions. Every one of the 35 candidates occurs in either the proposed or excluded list. Both proposal-manifest file hashes, all three referenced input hashes, and all 27 exact source passages/hashes were checked successfully.

The proposal states **`proposal_only_not_merged`, no canonical record-count change, zero kernel-completion credit**. The current registry still has 188 records. Do not report 215 accepted records or add these staging nodes to proved counts.

The three priority HB03 examples received appropriate distinct treatment:

1. `SRC-F01-expected-maximum-randomization`: retained as a separate assertion about expectation of the maximum, with a finite nonempty hierarchy set and positive benchmarks; it does not inherit the maximum-of-expectations result.
2. `SRC-F06-memory-randomized-bits`: retains dataset-independent coins and per-dataset simultaneous success, rather than a per-query guarantee. The averaging/pigeonhole argument is recorded.
3. `SRC-F06-memory-quantized-upper`: retains an explicit grid code and finite-query error propagation, a fixed local radius, optional exact side information, and no requirement that grid vectors themselves be realizable data moments.

These are sound source-disposition responses. The proposal still requires the owner's stipulated independent grouping/context review before canonical merge; global deduplication remains false.

### Lean/paper connections: advanced, but not complete

Previously every staged mapping array was empty. There is now an explicit disposition for every one of the 696 staged items, consistent between the inventory and `staged_fidelity_dispositions.json`. All listed Lean declaration names resolve in `technical/verified_declarations.json`; this is a reference check, not an independent proof-fidelity or kernel check.

- 13 items have nonempty Lean mappings: 10 full-source annotations, two scoped proof components, one partial source assertion.
- 40 items explicitly say a closed parent does not yet establish the source proof component.
- 604 items still have no direct declaration/fidelity join; 39 are classified as not standalone kernel theorems.
- 155 items have direct paper source anchors; 541 have no direct passage anchor. Parent context is explicitly not treated as passage-level coverage.

Active versions are not fully synchronized. Four source IDs are now faithful in the live registry but still say `no_direct_declaration_fidelity_join_yet` in the 05:32 inventory: `F01-main-lem-asymptotics`, `F01-main-prop-pareto`, `F01-main-prop-randomized`, and `F01-main-thm-mass-bound`. This is a checkpoint synchronization issue, not evidence that their proofs are missing. Refresh the dispositions against one accepted registry/declaration snapshot before using the combined counts.

The paper reconciliation queue separately reports **139 mapped registered records and 49 unreconciled**. An unreconciled entry may be metadata or an actual omission and is not an omission finding without reading the paper. These counts concern registered source records and should not be combined with staged-passage counts.

## Whole-corpus cutoff and next concrete work

Both `scope_complete` and `semantic_denominator_complete` remain false. Registry `coverage_cutoff_utc` is still `2026-10-11T19:51:17.294735+00:00`; its newer `latest_registered_source_cutoff_utc` is `2026-10-13T04:45:07.770426+00:00`. The scope explicitly says a file-identity cutoff is not complete semantic classification. Inventory generation at 05:32 and a proposal at 05:39 likewise do not constitute a new complete corpus census.

The live registry's 25 faithful statuses are working metadata observed here, not an accepted proof total from this audit. The accepted checkpoint/registry must retain its own counts until the coordinator's separate proof and manifest review closes.

Continue with these bounded dependencies:

1. Independently review and then merge or revise the 27-record proposal, preserving the eight excluded candidate dispositions and historical aliases. Never promote proof components merely to increase the denominator.
2. Refresh staged Lean/paper dispositions against a stable accepted snapshot, resolving the four stale direct theorem joins while preserving pending historical proof routes.
3. Continue the whole-corpus inventory and dependency graph under a new explicit file cutoff, including unresolved auxiliary variants and mathematical code contracts. The 24-file pass is progress, not a global completion percentage.

No new worker task or proof rebuild is required by this audit. The existing owner can incorporate these dependencies into its next stable checkpoint. **Full mathematical coverage remains unmet.**
