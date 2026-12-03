# Prospective Landsat pilot: final pre-outcome decision

**Decision: CLEARED for the complete frozen signature below.** The reviewed bounded pilot may proceed through its specified training/search stages, final model lock, single held-out evaluation and frozen analysis. The first two decisions and their immutable snapshots remain historical evidence. This pass supersedes their outstanding implementation restrictions only for this exact amended signature.

The original user authorization covers the scoped project work. This is the required independent scientific/implementation review, not a request to change the user's authorization or the experiment design.

## Exact reviewed scope

Immutable bundle: `experiment_line_20261011/round4/pretest_snapshot_v3/MANIFEST.json`, SHA-256 `78e114df381a5fc1961a94b765b5ea7a5073613ccec9e4aeba9f6830a933d355`.

| Source | SHA-256 |
|---|---|
| `round4/PROTOCOL.md` | `c2b4b34ce80652084bbbb84af7a9e6da04a1b661e939638a5f6aa5b4686f3162` |
| `round4/code/kernel.py` | `221ae546ba0f37c8de8aaf722ddf56479712d348d7cbd4c86f7a7c983969806b` |
| `round4/code/study.py` | `f51805a2430be89b4b6af21cb622392af9828e03392f579a8bad141d2cff4a51` |
| `round4/code/analyze.py` | `14c58b9f660f59446e82dc4b713ea91e151f2b0a7cd9e8d4be90c301b18f6a05` |
| `round2/code/controller.py` | `d84189630bfe0f88a9a330262f14d4ecb9bc04f3a54c91d06fb53dad14fe29fe` |
| `round2/stage_a/code/cached_rank.py` | `e6a4b2694f0ed040e2169e0a2e75fdc4f91bedf6e81fe3feba5e02a4c08d68a9` |
| `round2/stage_a/code/adaptive_original.py` | `f39cc01147953a3ebe924dc01df6a07464ff8f6b410cd469c788c7a210e49849` |
| `round4/configs/satellite_split.json` | `181c14c40cb0da915fbc5328a9b8a7b080530261aeb943b77703e3a4de295160` |

All paths in the table are relative to `experiment_line_20261011/`. The fixed declared test-byte SHA-256 is `4b9167b8a92baafafed7c8809aef86d0683a5e685c19d98d119fa6974f0f2479`. The review copied that declaration from the manifest; it did not open or decode the raw test. `EXPERIMENT_V3_HASH_CHECK.json` records successful verification of all 16 bundle files and six live numerical sources. `EXPERIMENT_CLEARANCE_v3.json` carries the exact machine-readable signature and this review's hash for the experiment owner to install in the prescribed clearance location.

## Resolution of the final issue

The root reviewer inspected the complete v2-to-v3 study diff and the actual current guard, reservation, serialization, stage, freeze and evaluation call paths. Durable affordable trial reservations now identify their request, seed and stem before model work. Atomic JSON writes flush and fsync the temporary file before replace, then fsync the parent directory. Model/checkpoint archives are synced before writing their successful terminal receipt. A malformed or missing record fails closed.

`require_resolved_work` globally rejects any root failure, orphan partial receipt, or affordable trial reservation without a matching successful receipt. It verifies request/seed/stem, both model and full-checkpoint archive hashes, and positive work no larger than the reserved upper bound. A receipt for one intent does not resolve another. Affordable selection reservations likewise require matching completed selection work and hashed artifacts. Unknown interrupted work therefore cannot silently become a zero-cost retry.

The guard is reached before every reviewed stage, final freeze and evaluation, and again before another new trial. In normal execution it runs before persisting the current intent, so it does not reject the live trial merely because its own receipt has not yet been written. The current trial or selector resolves its intent only after its outputs are saved. This closes the precise process-loss residue identified in v2 without changing the numerical learner, protocol, analysis or cohort.

The supplied independent synthetic residue audit (`5e37ccb2a1c2bcc2ca419049a0272fa73a9c86b3ec6eb175352cb80413bb57a8`) checks 29 cases, including same/other-stage rejection, pre-new-trial rejection, freeze/evaluate rejection before decoding, invalid/mismatched receipts, orphan partials, selection residue, successful matching resolution, and actual fsync/replace ordering. It reports zero numerical-model and data-decode calls. It simulates crash residues; it is not a hardware power-loss experiment. The refreshed prior guard checks (`9a632fbc791c16b53e835ad92a5b821ddde3a507aa8ed685fc8c41e87f6973f0`) retain the cap, caught-failure, stage-hash/cohort and selection checks.

## Scientific conditions retained by this clearance

The complete protocol/analyzer review in `ANALYSIS_PROTOCOL_REVIEW_v2.md` remains applicable because their hashes are unchanged. The primary paired eight-seed CE contrast, predeclared 0.005 margin, ratio-of-mean complete-fitting costs, fixed cohorts, common 120-epoch schedule/checkpoint opportunities, conditional architecture-discovery accounting and descriptive secondary comparisons remain as frozen. The complete-trial shape bound and completed-stage lineage fixes reviewed in v2 remain intact.

This is one fixed-task pilot, with intervals over optimization seeds conditional on the fixed dataset/split. It does not establish a general growth advantage, spatial independence, equal gate-query adaptivity, a uniquely causal capacity mechanism or unit indispensability. A numerical or operational failure invokes the preserved failure/recovery rule; it does not authorize seed replacement, silent reruns, alternate tasks, altered margins or complete-case success claims.

The experiment owner should now install the supplied exact clearance record, execute within the frozen resource limits, preserve the final lock before test decoding, and request independent reconstruction of metrics, selections and cost ledgers from the saved artifacts. No additional mechanism arm from the theory diagnostics is included. The project's overall research and full-formal-assurance acceptance gates remain unmet.
