# Paired finite-Adam allocation — completed negative milestone

Start with `DECISION_ZH.md` for the decision, `CLAIMS.md` for scope, or the eight-page English note `output/pdf/paired_allocation.pdf`. No proposed screen is adopted; this finite-step screening-theory branch stops. Generic structural learning and separately authorized fixed-width controls are not ruled out.

## Reproduce using the existing environment

From the project root:

```sh
.venv/bin/python theory_line_20261011/round3/code/paired_allocation_diagnostic.py
.venv/bin/python theory_line_20261011/round3/code/summarize_failures.py
.venv/bin/python -B theory_line_20261011/round3/research/audit_shadow_provenance.py
.venv/bin/python theory_line_20261011/round3/research/check_coupled_lemmas.py
.venv/bin/python theory_line_20261011/round3/review/independent_checks.py
.venv/bin/python theory_line_20261011/round3/review/check_saved_diagnostic.py
```

No installation is required. Main diagnostic sets numerical thread variables to1 before NumPy import and uses a600-second wall guard. The final run took17.36seconds with137.2MB peak RSS on the existing M1 Pro; timings are descriptive. Python3.12.14, NumPy2.3.5, SciPy1.18.1 were available. Floating checks are not directed-rounding interval certificates.

The main script writes only `round3/results`, including120 compressed event snapshots. Formula/check scripts write their own JSON under `research/` or `review/`; the provenance audit only prints. Rerunning replaces derived results, whose time-bearing hashes may change. Preserve copies if comparing byte hashes. Historical first/second milestones and experiment files are not modified. The independent proof-source snapshot has stable hashes in `FORMALIZATION_INTERFACE.md`.

The main loader reads ONLY the official training files, the saved Optical/Pendigits split manifests, the10allowlisted q1 shadow JSON/state files, and frozen source metadata. It extracts only fit/structure rows. It does not import an evaluation runner, load official-test examples or open test-metric files. The original required report exposed aggregate test results; these do not tune formulas or thresholds. This is retrospective training-side mechanism analysis, not fresh confirmation.

## Evidence and source map

- `PROTOCOL.md`: frozen before new diagnostics; known parent-reported miss/exposure disclosed.
- `reference/code/controller.py`, `reference/stage_a/code/{cached_rank,adaptive_original}.py`: verbatim frozen reference copies, hashes in `reference/SHA256.json`.
- `code/paired_allocation_diagnostic.py`: full replay with observational hooks; coupled gradient replay, direct CE-contrast intervals, paired secant/curvature forecast, exact eligible-incumbent allocation.
- `results/diagnostic_summary.json`: input/source/protocol hashes, provenance, scientific summaries and times.
- `results/candidate_diagnostics.csv`:460 structural candidates×5 methods, interval coverage, forecast errors and cost proxies.
- `results/allocation_events.csv`:120 events×5 methods×2fixed regret tolerances, exclusions, retained winner, local regret and remaining-work accounting.
- `results/replayed_states/{task}_{seed}_event{event}.npz`:580 candidate midpoint states across120events. Keys contain `candidate{order}_{p,m,v,age}_{w,b,v,c}`, IDs/born/step/next_id, initial/half/mid/final loss vectors, and each forecast's prediction/lower/upper arrays. Order0 is continuation. No post-hoc local selection is fed back into later original paths.
- `code/summarize_failures.py`, `results/failure_witnesses_and_cost.json`: one concrete curvature violation, worst point-secant misses, negative CE upper endpoints, revision comparison and research-work model.
- `results/first_execution/`: first code/CSV/JSON/stdout preserved before the direct-anchor numerical correction and additional common-gradient-storage charge. Archived code is a source snapshot, not a separate executable entry point. Main scientific counts are unchanged.
- `research/COUPLED_PROOF.md`: full conditional arguments, stable R3-C0–C5 IDs.
- `research/PROVENANCE_PRIOR_ART.md`: source audit and exact primary-source comparisons, including finite-terminal Hyperband and unknown-envelope limitations.
- `review/INDEPENDENT_REVIEW.md`, `review/RESOLUTION.md`: independent criticism and dispositions; associated executable checks and saved outputs are adjacent.
- `FORMALIZATION_INTERFACE.md`: exact declarations, hypotheses, dependency graph, source links, status and completed source hashes for the separate formalizer. Paper-proved does not mean Lean-verified.
- `manuscript/paired_allocation.tex`: standalone native-editor source with inline bibliography; no additional project files required.
- `results/QA.json`: final build, visual inspection, preservation and artifact hashes.

## Interpretation and costs

24Optical development events and96Pendigits training-side transfer events contain92/368structural candidates. Optical q2 duplicates are excluded. Midpoint/end update counts are21/42 and41/82. All saved parameter hashes/losses/streams match exact replay; final full optimizer state matches old NPZs. Old per-event optimizer states were not independently saved, so new midpoints are explicitly reconstructed states, now separately hashed.

The already-paid prefix and completed continuation are separated from remaining candidate work. Main epsilon0 and sensitivity epsilon.001 were fixed without new outcome tuning. Growth eligibility retains paired SE and strict threshold. Only actually completed candidates can become incumbent. Reported regret is conditional local score regret, not subsequent-policy or test regret.

Universal and oracle coupled intervals refit all460candidates. Prefix Chat fails containment for every candidate vector and also causes all refits. Point-only variants omit winners. No empirically inflated radius or threshold is selected after these failures. Median interval width means median across candidate vectors of each vector's mean per-example width.

Declared work includes gradient anchors, mapping/replay, shared continuation-gradient recording, extra half-prefix forwards, bounds and decision work; retained candidates restart at midpoint, so anchor work is conservatively additional rather than reused. Remaining-fit baseline includes endpoint evaluation and a state copy. Oracle future-residual information costs the full branch and cannot generate operational savings. Original trajectory replay, shadows, observational state copies and validations are charged as research; operation proxies are not actual FLOPs, and Python/compression/I/O appear in elapsed time. The two completed execution times are both retained. Point-policy modeled savings are not adoptable certified savings.

## Prior-scope correction

The round2 Adam pair had identical instantaneous observables but different executed continuation losses; the current paid-continuation interface distinguishes it. Full actual-network reachability of those initialized states remains unproved. This correction is recorded without rewriting or rehashing old scientific artifacts.
