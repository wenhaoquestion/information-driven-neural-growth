# Final integrated manuscript review

Date: 2026-09-13. Reviewer: baseline/adversarial subagent. Scope: `main.tex`, `activation_observation.tex`, `high_order.tex`, `experiments.tex`, `learning_tables.tex`, bibliography, `score_sampling.py`, `plot_theory.py`, and representative saved results. The lead retains manuscript ownership; no manuscript edits were made by this reviewer.

## Actionable findings sent to the lead

1. **Abstract scope:** replace “no passive controller restricted to that law improves both” with wording explicitly about an **immediate split and expected loss reduction**. The theorem excludes subsequent input-dependent SGD/probing, and the experiments actually demonstrate later recovery. The present full theorem states this correctly; the abstract should preserve its quantifiers.

2. **Figure caption error:** the caption for `high_order_limits.pdf` refers to an “inset range,” but `plot_theory.py` creates two ordinary panels and no inset. Use “the right panel restricts the radius to `t<=0.02`” instead.

3. **Retain positive information-related evidence:** the fresh operation-aligned experiment's localized-task activation-contrast entropy comparison is `−0.022459 ± 0.011681` nats relative to random growth (paired 95% interval half-width). This resolved improvement should appear alongside the unresolved aligned-CMI comparisons. The learner has reported adding it. It supports that specified proxy on one task, without establishing entropy as a general growth principle.

4. **Bibliography precision:** the Ding preprint entry labels June 4, while its arXiv submission record is June 3. If the intended reference is the manuscript's internal date, identify that; otherwise “June 2026 preprint” avoids mixing submission and PDF dates. This does not affect the mathematical comparison.

No other blocking proof or central numerical discrepancy was found within this review scope. The final compiled document still requires the lead's rendering and packaging checks.

## Numeric checks against saved data

- The main text's 66 high-order evaluations and the displayed six-bit radius-0.1 changes agree with raw JSON: balanced `+4.225525366e−6`, vanishing `−3.590231578e−11`, child weight `.002861189525`.
- The corresponding eight- and ten-bit improvements are `8.472627792e−16` and `3.681671477e−20`. The common information gap is `.0457005415253` nats.
- The independent check contains 40 cases and 12 shared grouped comparisons, with maximum recorded relative discrepancy below `1.4e−60`.
- `score_sampling.json` has 507 nonpositive raw scores at `t=.1,n=1048576`, and 18 at `t=.4` with the same sample size. Its SNR proxies round to the manuscript's `1.3844e10` and `2.4928e5`.
- The neural bridge has 1280 configurations and 85.525955 seconds aggregate runtime. The reported immediate-descent counts 44/64 and 61/64 on rotated inputs, all-correct four-state directions, no-signal gate counts, and highlighted risk values agree with the saved outputs.

## Score-sampling protocol verification

For each radius and sample-size condition, `score_sampling.py` draws one matrix of multinomial counts from the 14 grouped input-label categories. Both `scores=counts@obs/n` and `oracles=counts@oracle/n` use that same matrix. Grouping is exact because both evaluated features depend only on the signed-coordinate sum and label. It is the iid sufficient-statistic law, not an importance-weighted sampling design. Population probabilities generate samples and calculate reference mean/variance; neither estimator inserts those probabilities into its sample estimate.

The main text explicitly identifies the true-parity feature as privileged information. The raw direction is also prescribed by the preceding population construction; this is a statistic-estimation experiment at a chosen direction, not a learned direction-search experiment. The derivative sign/orientation and known parity are not evidence that an autonomous controller discovers them. The current theorem and surrounding text retain this restriction.

## Boundaries verified during integration

The Ding comparison now explicitly acknowledges existing dormant-weight escape and restricts the contribution to positive normalized two-child weights, preserved incoming weighted mean, logistic risk, and quantitative joint-limit separation. The matrix-based learner is attributed to established splitting theory. The CMI section defines both the original contrast and actual aligned deformation, explains prediction quantization, and distinguishes Monte Carlo input evaluation from exact conditional label integration. Gate branch compute, validation data, maximum individual model size, and proxy-based fixed-width matching are disclosed. These qualifications should survive any last shortening of the abstract, conclusion, or Chinese explanation.
