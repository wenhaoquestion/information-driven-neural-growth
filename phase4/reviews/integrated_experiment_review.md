# Integrated experimental section: bounded final review

Reviewed 2026-09-15. Scope: `phase4/new_research/evidence/manuscript/main.tex` and `neural_experiments.tex`, compared with the frozen experiment configuration, raw-summary/audit records, original generated table and figures. This is an integration check by the experiment workstream agent, not a new independent run or author approval. The retained-moment theory and R1/R2 mathematics were outside this bounded review.

## Finding

**No substantive experimental mismatch found.** The integrated text preserves the delayed-release/independent-current-audit distinction and labels its validity as standard. Removing the repeated corollary proof is appropriate: the preceding proposition supplies it and the neural section retains the implemented product and error allocation.

The seven arms, 48 paired configurations, 336 trajectories, 8,064 events, 24-event horizon, seeds, sample sizes, task formulas, Adam settings and budget accounting match the frozen design. Reported means, paired intervals, adverse fixed-model comparisons and post-tail qualifications match the generated summaries. The distinction between the new persistent-minibatch runner and the inherited full-batch/reset implementation remains explicit. Per-trajectory alpha allocation is not presented as a simultaneous guarantee over experiments.

All three copied neural figures are byte-identical to the final checked originals. `neural_table.tex` is byte-identical to the generated 28-row outcome table, and copied `author.tex` is byte-identical to the supplied author block. The actual build log resolves all three local neural-figure paths and contains no warnings or overfull/underfull reports. The 13-page PDF's experimental pages 9–13 were text-inspected; pages 10–13 were also visually inspected. Figure labels, units, legends, tail markers and SE-versus-CI captions are consistent with the plotting code and saved data.

## One final presentation improvement

The implemented gate cites Waudby-Smith and Ramdas and links arXiv:2010.09686v7 in the body, but that work is absent from the final References list. Add a full bibliographic entry, including the paper title and the precise version actually read, and connect the neural paragraph to that entry. This is bibliographic completeness, not a missing attribution or an experimental-validity problem. A suitable identified source is:

Ian Waudby-Smith and Aaditya Ramdas, *Estimating means of bounded random variables by betting*, arXiv:2010.09686v7, 25 August 2022; published in *Journal of the Royal Statistical Society Series B*, 86(1):1–27, 2024, DOI 10.1093/jrsssb/qkad009. The proof version inspected by this workstream is explicitly v7; direct journal opening was unavailable. See `phase4/experiments/BETTING_SOURCE_CHECK.md`.

No raw, frozen, manuscript or figure artifact was changed during this review. No further experiment is required by the integration check.
