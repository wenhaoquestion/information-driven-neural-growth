# R04-F05 bounded integration handoff

Completed: 224 registered source records, 30 complete original-source proofs, one checked refutation, 193 unfinished records, 993 scoped declarations, and 59 frozen proof modules. The semantic denominator and both global acceptance gates remain incomplete.

Immutable checkpoint: `round4/checkpoints/integrated_224_993_R04_F05_20261013T073131Z/MANIFEST.json`.
Manifest SHA-256: `743bc925a9c6ac514613115e5609bfc267ed9f7212c17dce1eff438b87545360`.

All 745 packaged files were rehashed after finalization. All 30 complete-source canonical texts are present inside the package. The accepted 734-declaration checkpoint remains byte-identical across its 329 files. Paper source/PDF are retained unchanged; this integration claims no new paper compilation or visual inspection.

## Actual execution evidence

The unified command ledger `round4/audits/integrated_R04_F05_20261013T0820Z/build_commands.json` contains 64 commands, all with exit code 0. The build used exact frozen-manifest scope and warnings-as-errors; it was incremental, not a clean rebuild.
Fresh replay: `lake env leanchecker --fresh VerifyAll`; exit code 0; elapsed 462.383565 seconds; started 2026-10-13T07:17:43.807989+00:00; completed 2026-10-13T07:25:26.191967+00:00. All 60 bound source hashes were unchanged. This is a fresh replay by the same Lean kernel, not an independent implementation.

Actual compiler-exported types, standard-axiom checks, direct dependencies, per-command logs, both metadata snapshots before build/integration, the B2 blocker amendment, and the exact frozen mapping/review hashes are included in the checkpoint.

## Complete original source records

| Original source ID | Added in this batch | Canonical source | SHA-256 |
|---|---|---|---|
| `F01-general-losses-prop-gen-curvature` | no | `phase4/publication/finite/manuscript/general_losses.tex` lines 220–242 | `d46c9a589a482d85836510454a4e68c77d6a5350e56ac787863200236f6f83a0` |
| `F01-main-thm-main` | yes | `phase4/publication/finite/manuscript/main.tex` lines 265–281 | `44f9cd48f56b6b81a713789749b852f0046ffaf45c112444d6a017534d29b58e` |
| `F01-main-lem-enumeration` | no | `phase4/publication/finite/manuscript/main.tex` lines 321–325 | `44f9cd48f56b6b81a713789749b852f0046ffaf45c112444d6a017534d29b58e` |
| `F01-main-lem-asymptotics` | no | `phase4/publication/finite/manuscript/main.tex` lines 336–345 | `44f9cd48f56b6b81a713789749b852f0046ffaf45c112444d6a017534d29b58e` |
| `F01-main-prop-pareto` | no | `phase4/publication/finite/manuscript/main.tex` lines 404–414 | `44f9cd48f56b6b81a713789749b852f0046ffaf45c112444d6a017534d29b58e` |
| `F01-main-prop-randomized` | no | `phase4/publication/finite/manuscript/main.tex` lines 455–466 | `44f9cd48f56b6b81a713789749b852f0046ffaf45c112444d6a017534d29b58e` |
| `F01-main-lem-stoch-lower` | yes | `phase4/publication/finite/manuscript/main.tex` lines 484–490 | `44f9cd48f56b6b81a713789749b852f0046ffaf45c112444d6a017534d29b58e` |
| `F01-main-prop-stoch-upper` | yes | `phase4/publication/finite/manuscript/main.tex` lines 518–525 | `44f9cd48f56b6b81a713789749b852f0046ffaf45c112444d6a017534d29b58e` |
| `F01-main-prop-recourse` | yes | `phase4/publication/finite/manuscript/main.tex` lines 607–616 | `44f9cd48f56b6b81a713789749b852f0046ffaf45c112444d6a017534d29b58e` |
| `F01-sharp-source-mass-lem-log-moment` | no | `phase4/publication/finite/manuscript/sharp_source_mass.tex` lines 8–14 | `612b8796921f0828aba1f5db56847227e9c90b1f17eda6c739c33c1363a13e82` |
| `F01-sharp-source-mass-lem-entropy-lipschitz` | no | `phase4/publication/finite/manuscript/sharp_source_mass.tex` lines 29–46 | `612b8796921f0828aba1f5db56847227e9c90b1f17eda6c739c33c1363a13e82` |
| `F01-sharp-source-mass-thm-mass-bound` | no | `phase4/publication/finite/manuscript/sharp_source_mass.tex` lines 81–92 | `612b8796921f0828aba1f5db56847227e9c90b1f17eda6c739c33c1363a13e82` |
| `F01-sharp-source-mass-cor-sharp-mass-order` | yes | `phase4/publication/finite/manuscript/sharp_source_mass.tex` lines 177–184 | `612b8796921f0828aba1f5db56847227e9c90b1f17eda6c739c33c1363a13e82` |
| `F01-main-thm-mass-bound` | no | `manuscript/main.tex` lines 556–566 | `b4da7ccc71e6685074bd87dbdb5756c3a0c04442180f04f0f0c589455ec3bb51` |
| `F09-structural-recourse-lem-risk` | no | `theory_line_20261011/manuscript/structural_recourse.tex` lines 79–93 | `59e64160d25701ce4b1f91fcdaf1c12d14131f2fb8174f3c232fcd3836f00270` |
| `F09-structural-recourse-thm-exchange` | no | `theory_line_20261011/manuscript/structural_recourse.tex` lines 120–134 | `59e64160d25701ce4b1f91fcdaf1c12d14131f2fb8174f3c232fcd3836f00270` |
| `F09-structural-recourse-thm-path` | no | `theory_line_20261011/manuscript/structural_recourse.tex` lines 218–228 | `59e64160d25701ce4b1f91fcdaf1c12d14131f2fb8174f3c232fcd3836f00270` |
| `F09-finite-adam-deletion-thm-bound` | no | `theory_line_20261011/round2/manuscript/finite_adam_deletion.tex` lines 47–66 | `58ef142afad32868aa82c2ac0c5b710d88350af4a31078c27554f42f2b90b8dc` |
| `F09-adam-nonlinear-enclosure` | no | `theory_line_20261011/round2/manuscript/finite_adam_deletion.tex` lines 82–96 | `58ef142afad32868aa82c2ac0c5b710d88350af4a31078c27554f42f2b90b8dc` |
| `F09-round3-C0` | no | `theory_line_20261011/round3/FORMALIZATION_INTERFACE.md` lines 23–38 | `a0638cf1d5b2ceb47ceecd114f5a51f3e2c39ddf9131031fb3a5871a80facd07` |
| `F09-round3-C1` | no | `theory_line_20261011/round3/FORMALIZATION_INTERFACE.md` lines 39–74 | `a0638cf1d5b2ceb47ceecd114f5a51f3e2c39ddf9131031fb3a5871a80facd07` |
| `F09-round3-C2` | no | `theory_line_20261011/round3/FORMALIZATION_INTERFACE.md` lines 75–112 | `a0638cf1d5b2ceb47ceecd114f5a51f3e2c39ddf9131031fb3a5871a80facd07` |
| `F09-round3-C3` | no | `theory_line_20261011/round3/FORMALIZATION_INTERFACE.md` lines 113–135 | `a0638cf1d5b2ceb47ceecd114f5a51f3e2c39ddf9131031fb3a5871a80facd07` |
| `F09-round3-C4` | no | `theory_line_20261011/round3/FORMALIZATION_INTERFACE.md` lines 136–154 | `a0638cf1d5b2ceb47ceecd114f5a51f3e2c39ddf9131031fb3a5871a80facd07` |
| `F09-round3-C5` | no | `theory_line_20261011/round3/FORMALIZATION_INTERFACE.md` lines 155–166 | `a0638cf1d5b2ceb47ceecd114f5a51f3e2c39ddf9131031fb3a5871a80facd07` |
| `F09-round4-C1` | no | `theory_line_20261011/round4/FORMALIZATION_INTERFACE.md` lines 56–89 | `c522029ddf669f9d84c56838db912bd231ef0bafa111688f465ead8ae55ac773` |
| `F09-round4-C2` | no | `theory_line_20261011/round4/FORMALIZATION_INTERFACE.md` lines 90–111 | `c522029ddf669f9d84c56838db912bd231ef0bafa111688f465ead8ae55ac773` |
| `F09-round4-C3` | no | `theory_line_20261011/round4/FORMALIZATION_INTERFACE.md` lines 112–136 | `c522029ddf669f9d84c56838db912bd231ef0bafa111688f465ead8ae55ac773` |
| `F09-round4-O1` | yes | `theory_line_20261011/round4/FORMALIZATION_DELTA_ORIENTATION.md` lines 9–21 | `af8d212e5a5c65629411ef7bae6f673460e3dad43a739dfcc3d8c291dfe641ba` |
| `F09-round4-O2` | yes | `theory_line_20261011/round4/FORMALIZATION_DELTA_ORIENTATION.md` lines 22–31 | `af8d212e5a5c65629411ef7bae6f673460e3dad43a739dfcc3d8c291dfe641ba` |

## Priority gaps retained

- F09-round4-B1: generic fixed-outgoing-norm SGD top singular-direction maximizer remains open.
- F09-round4-B2: exact tanh second-derivative supremum and finite attainment are proved; arbitrary-outgoing-vector rank-one Hessian and associated operator-norm statements remain open.
- F09-round4-B3: root witness draft is excluded; the complete original initialized witness and spectral package is not credited.
- F09-round4-O3: design only; no completed Lean proof is credited.
- The other unfinished source records, stochastic/experimental adoption claims, and new cost-contract records receive no additional proof credit here. Pending R1 source intake must occur after this immutable224-record snapshot.

## Handoff state

Compiler slot #1 is released; no compiler process remains active from this agent. Corpus metadata freeze was released only after immutable packaging and rechecks. The parent owns shared status/formal.json and source-only research intake. No paper assets or shared control were changed.

Durable receipts: `round4/R04_F05_INTEGRATION_STATUS.json`, `R04_F05_POSTINTEGRATION_VERIFICATION.json`, and `R04_F05_CHECKPOINT_VERIFICATION.json`. The completed status and this handoff are post-freeze companion records; the checkpoint itself has not been amended.
