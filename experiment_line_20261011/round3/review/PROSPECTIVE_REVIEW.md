# Prospective independent review for round 3

Written before round-three model outcomes. The reviewer may write only this review directory and does not author the experiment implementation or choose its results.

## Two estimands

1. Conditional trajectory value: compare each archived dynamic result with a newly initialized fixed network at that result's exact final width. This isolates inherited state/trajectory against competent scratch training conditional on a discovered width. It is not architecture-selection-free. Report scratch-only and discovery-plus-scratch costs, and disclose the coupling through both the width and optimization seed.
2. Architecture-selection value: select an independent compact width/rate/training-policy combination on training-side data, under a frozen finite search policy. Charge the complete declared search including unsuccessful trials. Compare one-off costs and explicitly parameterized amortized costs separately.

## Design checks required before execution

- Both official digit tests have been exposed. New models, seeds and splits cannot make either test fresh. All comparisons remain exploratory; no test-driven checkpoint, rate, width or schedule selection.
- Prefer the existing fit/structure/development partition. Fixed control checkpoint selection may use a specified training-side partition; its extra queries and potential advantage should be stated and charged. Fit samples must remain identical across paired arms unless a deliberately distinct question is declared.
- A longer fixed run requires a prospectively specified decaying schedule and training-side stopping/selection. Restoring an early checkpoint does not refund later training or validation. Record both returned and last trained epochs and states.
- Freeze compact width, rate and policy candidates, development seeds, checkpoint grid, tie rule, margins, maximum runs and stop criteria. Equal candidate counts are not equal work when width and trajectory complexity vary.
- Archived cached/screened/grow-only references are valid at their frozen constant-rate, 60-selected-path-epoch regime. Do not silently treat them as newly tuned for a longer schedule. Any rerun under a new policy is a separate arm.
- Same-width models should use the paired batch seed where appropriate; initialization depends on width, so paired batches do not mean paired initial arrays. If multiple methods discover the same width for one seed, reuse the one scratch result with clear dependency bookkeeping; do not count reuse as additional independent evidence.
- Report fixed60 and longer/stopped fits distinctly, then compare CE, accuracy, width/allocated and nonzero counts, inference proxy, fit work, monitoring work, search work and actual time. Do not infer speedup solely from analytical work.
- Distinguish attributable method search, shared engineering/audit overhead, historical exposed-benchmark development and current round cost. No bookkeeping policy may hide discarded trials. If discovery is amortized, explicitly state the reuse count and what is being reused.
- Small paired intervals describe optimization variation conditional on one fixed split and known benchmark. They cannot establish population noninferiority or general architecture-discovery value.

## Planned independent verification

Review the frozen protocol and sources; independently reconstruct split disjointness, candidate completeness, training-side selections, work formulas, model sizes and all saved final metrics. Check state restoration, all checkpoint evaluation charges, shared streams, source/model locks and prior manifests. Inspect every failure record. Report any unequal search-budget or stopping-policy limitation even if calculations are correct.

## Protocol review

The initial `round3/PROTOCOL.md` was reviewed before new model outcomes. It prespecifies Q1 widths 13/14/15/16/17/20, three initial rates, constant/cosine120 schedules, four global checkpoint choices, two development seeds, and the same eight pilot seeds. Q1's 72 complete tuning trajectories are substantially richer than the archived dynamic eight-trial rate searches. This is acceptable as a competence diagnostic if their full cost and unequal search policy are retained; Q1 scratch-only results cannot establish end-to-end architecture-discovery dominance.

Q2 declares an independent 8/12/16/24/32 grid, 30 initial paired trials, fixed top-two promotions, a screened-rate-search-matched work ceiling, and development-only compact/CE selections. This addresses the independent-discovery question under a bounded policy. Potential early-allocation misranking, one omitted constant schedule, rate/horizon boundary selections, and equal-work versus equal-trial differences remain interpretation limits, not retrospective reasons to enlarge the study.

The protocol appropriately uses globally selected stopping epochs in pilot fits, rather than selecting test or pilot-specific checkpoints. All 120-epoch tuning tails remain charged. The resource, reuse/amortization, exposed-test, uncertainty and no-Optical-expansion boundaries are adequately specified. The implementation and output audit remains pending.
