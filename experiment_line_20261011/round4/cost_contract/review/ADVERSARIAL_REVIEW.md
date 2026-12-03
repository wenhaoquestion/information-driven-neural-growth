# R04-E02 independent adversarial review

Disposition: **the single candidate is ready for scoped independent design review as a declared-proxy cost contract; it is not ready to train on this review alone.** No blocking arithmetic inconsistency was found in the current scalar contract. No quality, useful-unit, hardware-resource, or selected-width relative-cost guarantee is established.

This review reads source text, the fixed design intent, both source reviews, and the two retained scalar attempts. It imports only the reviewed standard-library scalar contract. It does not load the learner, optimizer, numerical libraries, model arrays, raw training/test data, saved predictions, or completed-pilot numerical outputs. No competing candidate or trigger family was introduced; tighter caps below are isolated fault injections into the existing budget condition.

## Cost and reservation checks

The independent expansions give the following final shared-cost primitives at six classes, 3102 fit rows, 662 gate rows, and 671 development rows:

- Full epoch including the newly declared guards: `877638 h + 374336`.
- Shared-forward checkpoint, checks, copy, and selection: `61634 h + 60467`.
- Final gate query: `60242 h + 55621`.
- Initialization and input validation: `696 h + 346170`.
- Chosen-state restoration, check, and development scoring: `62805 h + 61412`.
- Full fixed-width constant-schedule reference: **`106920911 h + 48708577`**.

Thus `R16=1,759,443,153`, integer total cap `floor(1.15 R16)=2,023,359,625`, and extra-contest cap `floor(.15 R16)=263,916,472`. These are new declared accounting units with explicit guard/reduction allowances. They are not measured training costs or exact hardware FLOPs. Inherited coarse optimizer costs and added guards may conservatively overlap; a future adapter must use the same convention for every applicable control. Hashing, serialization, source development, HPO, architecture discovery, independent audit, and wall time remain separately disclosed costs.

All 64 hypothetical acceptance histories were independently reconstructed from expanded formulas, including all per-category ledgers, 120 epoch-stream charges, physical unit-ID changes, rejected challengers, 25 checkpoint choices, and chosen-state output costs. Proposal/deletion work, two branch copies/checks, two challenger epochs, both final gates, selection, and all decision opportunities are charged. Continuation's two epochs are charged once as ordinary mandatory training, not also as extra contest work. No midpoint/initial diagnostic query or cached ablation fallback is silently charged to this new norm-deletion rule. The generic checkpoint/development forward reuse and new checks also enter fixed/scratch denominators.

The reserve uses the larger of parent/challenger width for the immediate checkpoint and continuation-only tail, while retaining the largest previously possible selected checkpoint for final restore/development. Monotonicity of the positive-coefficient formulas makes that envelope dominate either acceptance or rejection. Each later edit must buy a fresh envelope before it is launched. I checked **24,288** such outcome inequalities over legal shape/output-history combinations. Three tighter-budget fault regimes exercised total-budget refusal, extra-budget refusal, and both together over **192** histories. Every refusal skipped expensive proposal/challenger work, retained all 120 epochs and 25 checkpoints, and stayed under the injected caps. Exact equality was affordable; a one-unit excess in either cap was rejected.

The current default caps admit all six contests in every simulated history. Consequently the demonstrated structural-work reduction comes from the fixed six-opportunity cadence and one challenger per opportunity; the default budget is a protective envelope, not an observed selective detector. This distinction should remain visible in the English contract.

## Selected-width and causal limits

The absolute cap does **not** imply `W <= 1.15 S(h_selected)`. The simulation exposes this correctly: 12 of 64 terminal-width scenarios fail that comparison, and 708 of 1600 checkpoint choices fail. Those enumerated choices are correlated hypothetical cases, not success probabilities or an empirical prior.

Concrete counterexamples are retained:

- Accept all deletions and no births: returned terminal width 5, proxy ratio **1.5564683**.
- Accept all births and no deletions, but select the epoch-0 width-8 checkpoint: proxy ratio **1.9243630**.
- The same growth history selecting its width-20 terminal checkpoint has ratio **0.7958038**. A favorable terminal ratio cannot be assigned to the actually selected earlier checkpoint.

The primary shape/cadence rule is causal: fixed alternating opportunities, current metadata legality, current eligible outgoing squared norms with stable-ID ties for deletion, and the current fit residual proposal for birth. No future loss or retrospective winning action is used for admission. I checked probation exclusion, exact norm ties, and nonfinite norm failure. The revised code now chooses the challenger and charges proposal/copies before continuation/challenger refitting. The future numerical adapter must compute all these inputs from the shared **pre-refit** parent state, after budget permission; it must not reuse norms from a subsequently trained continuation. Hypothetical flags in the simulator stand only for possible post-fit accept/reject outcomes, not a proposed predictor.

Reducing the candidate set and changing deletion ranking can change the entire learning path, later widths, checkpoints, and optimizer states. The historical perfect-oracle ratios and quality cannot be transferred to this path. The proposed fixed cadence and norm rule supply no premise that skipped contests are harmless or deleted units are useless.

## Failure and future implementation boundary

`Ledger.fail` correctly records completed work as a lower bound, retains an unknown in-flight residual with a conservative reservation charge, and blocks further in-memory additions. Partial completions of 0, 1, 59, and 60 units inside a 60-unit reservation all preserve the same conservative total. Invalid norms/gate summaries must be failures rather than ordinary rejections.

The current dataclass is **not a durable numerical runner**. Its `reservations` field is not an on-disk intent protocol, and the simulator does not execute or capture partially mutated optimizer arrays. Before any rollout, a reviewed adapter must reserve before calls, fsync intent/receipt boundaries, retain complete partial state and unknown residuals, validate source/cohort hashes, block unresolved intents and partial/failure receipts globally, and prohibit silent retries or seed replacement. Passing these scalar tests cannot certify those unimplemented behaviors.

Removing unused diagnostic forwards also removes their precise early numerical-failure observations. New parameter/intermediate/gradient/moment/genuine-gate checks are explicitly charged, but this is a changed failure policy—not a proof of identical exception timing. Global clipping, coordinate Adam moments/ages, IDs/births, absolute learning-rate/minibatch clocks, full-horizon checkpoint opportunities, and earliest exact ties remain implementation obligations from the state-source review.

The future development-only protocol must remain frozen before execution, include the existing screened procedure and conditional same-width scratch under the same generic optimizations, preserve the .005/1.15 objective criteria, disclose discovery/HPO separately, and define an ablation/recovery utility endpoint. No experiment, fresh test, new seed rollout, or parameter search is authorized by this review. The scientific and whole-project research gates remain unmet.

## Evidence and resources

`ADVERSARIAL_CHECKS.json` records **26,894 scalar assertion groups**, all passed, and exact source hashes. Primary reviewed source: `contract.py` SHA256 `d178f0c6130414cc4de4f6b9688db17d0b9130e26f13b4780d0d072e62079144`; `simulate.py` SHA256 `8d0a8cca345b4399a3340f2f0171429997449eb3164e92316ea12f655084ece0`. Initial cost allowances and attempt001 remain preserved; conclusions use attempt002.

One independent scalar diagnostic invocation took **0.147599 seconds wall / 0.143541 seconds CPU**, one Python process, peak RSS **28,721,152 bytes**. It made zero learner/optimizer/forward calls, zero array loads, zero raw/test decodes, and zero prediction reads. No failed independent diagnostic attempt occurred. Source/text reads, hashing, formatting, reasoning, and communication are additional overhead, not zero. All new artifacts are within `cost_contract/review/`; no E01 frozen file was edited. The final JSON records artifact sizes and CONTROL/STOP status. These small checks remain well inside the shared 600-second / 50-MiB task limits; the parent must aggregate peer and simulation attempts in its resource ledger.
