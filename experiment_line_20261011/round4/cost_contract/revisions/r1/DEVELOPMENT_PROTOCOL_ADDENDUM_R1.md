# R1 clarification of the all-unit diagnostic trigger

This is a narrow authoritative clarification of `../../DEVELOPMENT_PROTOCOL_v1.md` (SHA256 `869bcd6cb4f8f22217dbfefd9a322d3c8424cccbadf12fab5b85a340903f536e`). That contingent protocol remains unexecuted and requires a separate coordinator assignment and reviewed adapter. All seeds, arms, thresholds, endpoints, resource ceilings and no-replacement/no-extension rules remain unchanged.

Replace the ambiguous phrase “After successful complete fitting” in the operational unit contribution section with:

> After **every complete, failure-free fitting cohort**, perform the specified immediate deletion and paired two-epoch recovery diagnostics for every selected candidate unit and every matched-width scratch unit across all four seeds. This includes complete cohorts that fail any quality, cost, size or edit-use feasibility criterion. Passing feasibility is not a condition for reporting unit diagnostics.

Each complete cohort still pays for all continuation and per-unit deletion branches and evaluations under the separate preapproved diagnostics reservation. A feasibility failure closes this candidate's rollout at its frozen setting, but does not selectively omit these already specified diagnostics. Report unfavorable fitting and utility findings together; diagnostic results cannot reopen tuning, replace seeds or trigger extra fits.

Partial, interrupted or numerically failed fitting cohorts do **not** automatically trigger this utility stage, replacement fits or a complete-case report. Preserve their states, completed charges and unresolved residual reservations, and report the blocker. Human STOP, unresolved intent/failure guards and approved resource limits take precedence over diagnostic execution. If an independently interrupted utility stage is incomplete, retain its work and label it incomplete; do not silently omit its cohort or claim all-unit completion.

This clarification changes the conditional execution domain of a later descriptive endpoint, not the definition of immediate or recovered contribution. There is no new fit, seed, recovery budget or learner operation in R1.
