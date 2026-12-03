# Resource-only prospective amendment request

R04-E01. Prepared during cleared development-only tuning; official Landsat test remains undecoded. The scientific protocol, numerical kernel, analyzer, cohorts, hyperparameter menu, all120epoch horizons, comparison criteria, 1.5T work ceiling and per-stage30minute limits remain unchanged.

## Concrete issue and evidence

The runner/protocol v3 enforce a cumulative1GiB round4 artifact ceiling, stricter than the collaboration protocol's default1GiB newly generated artifacts per bounded batch. Complete candidate-loss and checkpoint evidence plus duplicated human-readable stage summaries consume more storage than the earlier <600MiB study estimate. This is a serialization/storage forecast error, not a proposal to run more models.

Completed cached tuning occupies about171MiB and screened tuning233MiB for12trials each. These two batches took36.01s and77.68s respectively and consumed57.487B and45.442B proxy units. The third dynamic arm is finishing. Fixed tuning, the predetermined24dynamic evaluation-seed fits, exact-width tuning and fixed fits are still required. Based on actual per-trial file sizes, the complete frozen plan is likely to cross the cumulative1GiB guard despite every individual batch remaining well below1GiB. No test outcome informed this calculation.

## Requested decision

Authorize up to2GiB cumulative round4 artifacts, retaining <=1GiB new artifacts per individual stage/batch and the original30minute/work ceilings. Preserve all evidence; do not drop candidate vectors, checkpoints, failed logs or prior versions to fit an optimistic estimate. This changes storage capacity only, not trial count or scientific decisions.

After coordinator agreement, submit an exact source/protocol delta for theory clearance before any stage that would approach the old limit. Proposed implementation: retain1GiB per-stage checks; add explicit2GiB cumulative checks, including preflight for the full summary write. Numerical kernel and frozen analysis remain bitwise unchanged. Preserve v3 completed stages with their original signatures and hashes; enumerate exactly those stages in a review-bound lineage record rather than relabeling them as v4. The final evaluation lock must bind both source versions and the lineage amendment. Prior clearance/snapshots remain archived.

The current dynamic tuning batch can finish within the old ceiling. Other stages known to fit may proceed under the existing v3 clearance, with actual sizes checked before starting. If authorization/re-review is not complete before the cap becomes binding, stop before launching an unaffordable stage; no silent limit bypass or automatic retry.
