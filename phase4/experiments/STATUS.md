# Experiment status and handoff

## Complete

- Both commissioning documents read in full; original P3 manuscript, relevant code, raw output, protocols and data flow inspected.
- One original full P3 interaction seed 63000 recovered with all methods/controls, without modifying originals.
- Frozen seven-arm, four-task, 12-seed, 24-event experiment fully executed: 48 paired configurations, 336 trajectories, 8,064 events. Main wall time 330.7 seconds, two local CPU workers.
- Config/protocol/runner frozen before seed 750000 began; all four frozen-file hashes still match.
- Raw JSON histories, exact NPZ data and per-label fitting-access counts, event/run/paired CSVs, summaries and plotting scripts delivered.
- Full independent reconstruction passes 8,064 events and 14,976 tests; maximum log-e discrepancy 9.95e-13.
- Inventory and conservation checks pass 48 run files and 336 access ledgers. Current/future audit-label exclusion and final-block timing verified.
- One separate complete seven-arm interaction seed 750000 replay matches all 168 events (rtol 1e-10, atol 1e-12; timings excluded).
- English findings, Chinese explanation, standard release-corollary proof, manuscript-compatible section, generated tables and three figure sets delivered.
- `output/supplement.pdf` compiled from English LaTeX using the supplied author block and correct PDF author metadata. All six rendered pages were visually inspected; there are no remaining LaTeX warnings or overfull boxes. It is an experimental supplement, not a proposed fourth independent preprint.

## Principal finding

Delayed release reduces final measured risk in this implementation, for both residual and random proposals. The residual proposal has no resolved advantage over random under release. A strong same-arrival fixed26 online learner, and even its gated variant, remain better in risk on interaction/radial tasks, at greater inference capacity. The conditional validity of delayed release is standard; no old evidence product is transferred to an adaptive new candidate.

## Paths for integration

- `experiments_section.tex`: standalone section, with default `\experimentroot=../experiments`; define that macro to adapt inclusion paths.
- `FINDINGS.md`: exact effects, intervals, controls, resource quantities and limits.
- `results/summary.json`, `paired_contrasts.csv`, `run_summary.csv`: all quantitative values.
- `figures/risk_trajectories.pdf`, `paired_diagnostics.pdf`, `risk_capacity_tail.pdf`.
- `PROTOCOL.md`, `protocol_frozen.json`, `README.md`: complete protocol and safe reproduction commands.
- `results/audit.json`, `integrity.json`, `replay/results/replay_report.json`: actual checks.
- `BETTING_SOURCE_CHECK.md`: identified primary version, statement/proof locations and direct-open limitation.

## Remaining scientific author review

- [ ] Inspect the delayed-release assumptions and distinction from reuse as certification evidence.
- [ ] Inspect the candidate/committed optimizer-state flow and audit-ID timing assertions.
- [ ] Assess the synthetic-task scope and 24-event/32m-tail horizon.
- [ ] Assess proxy-compute matching, saved random-search budget, fixed26 capacity, and separate gate overhead.
- [ ] Review all negative fixed-model/proposal controls and unadjusted paired intervals.
- [ ] Review source-version attribution and actual code/results; no author verification is asserted here.

Precise next integration step: include `experiments_section.tex` in the internal evidence-retention research report, retaining the standard-corollary classification and adverse fixed-capacity results. Cross-reference stronger new theory without claiming that these trained networks implement any retained-summary theorem. Public-release preparation remains a separate workstream and requires author approval.

No additional main runs are pending, no unattended process is promised, and no public upload, submission, account action, paid service or license choice has occurred. The development path-serialization failure and font-cache warnings remain in execution logs; they did not alter the frozen main run.
