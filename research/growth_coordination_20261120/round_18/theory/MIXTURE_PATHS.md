# The two-expert bound on the issued forecasts

The delayed Bayesian mixture finished **24.311 nats above the better fixed stream on replacement** (mean over 24 seeds) and **0.620 nats above it on the public case**. It finished 16.931 nats below the better stream on the delayed pulse law and 38.102 below it on the delayed weak law. The comparator chooses either the original reference or the original adaptive proposal for the whole scored prefix. Each seed and clock has its own comparator. [Batch proof](MIXTURE.md) · [Archive checker](check_mix_paths.py)

## Exact accounting on every prefix

For a panel, let \(g=L_r-L_p\) and \(v=L_r-L_m\) be summed valid-row log-loss gains over the reference of the proposal and the issued mixture, respectively. The original issue weight \(w\) is the logistic of the earlier same-lane cumulative \(g/M\). Generalized Hölder, including a factor of one for each unused row up to \(M\), gives a nonnegative panel slack

\[
s=v-M\log\{1+w[\exp(g/M)-1]\}.
\]

Let \(G_k\) be cumulative \(g\) in lane \(k\) through the issue prefix, including its eventual valid labels. Summing the logarithm telescopes on each lane. With \(x_+=\max(0,x)\), the measured excess has the identity

\[
L_m-\min(L_r,L_p)
=\underbrace{M\sum_k\log\frac{2}{1+\exp(-|G_k|/M)}}_{\text{lane prior cost}}
-\underbrace{\left[\sum_k(G_k)_+-(\textstyle\sum_kG_k)_+\right]}_{\text{advantage of choosing an expert per lane}}
-\underbrace{\sum_t s_t}_{\text{within-panel slack}}.
\]

The prior cost is bounded by \(dM\log 2\). The advantage is zero for a single lane and also when both lanes prefer the same expert. Larger within-panel slack means the rowwise probability average scored better than the tempered whole-panel bound. These three quantities measure different contributions, even if the mixture beats both original streams.

| Archive law | Delay | Prior cost | Lane advantage | Within-panel slack | Mix minus best |
|---|---:|---:|---:|---:|---:|
| Replacement | 2 | 88.067 | 0.000 | 63.755 | +24.311 |
| Replacement | 1 | 44.359 | 0.000 | 32.907 | +11.452 |
| Persistence | 2 | 2.462 | 0.347 | 2.008 | +0.106 |
| Persistence | 1 | 2.646 | 0.000 | 2.182 | +0.464 |
| Reversal | 2 | 88.720 | 0.000 | 61.070 | +27.650 |
| Reversal | 1 | 44.361 | 0.000 | 27.855 | +16.507 |
| Pulse | 2 | 7.423 | 0.934 | 23.421 | −16.931 |
| Pulse | 1 | 9.073 | 0.000 | 21.318 | −12.246 |
| Weak | 2 | 24.842 | 0.408 | 62.536 | −38.102 |
| Weak | 1 | 22.998 | 0.000 | 57.635 | −34.637 |
| Public | 2 | 1.871 | 0.000 | 1.251 | +0.620 |
| Public | 1 | 3.090 | 0.000 | 1.707 | +1.383 |

All entries are final cumulative nats, averaged after evaluating each controlled path separately. The checker independently scores the three archived probabilities against each original revealed label, reconstructs the pre-issue weight, checks the stored blend, and verifies the identity and both upper bounds at every scored issue prefix. It checks the release clock and the identical warm forecasts that leave the equal priors intact. All 46,080 controlled prefixes (5 laws × 24 seeds × 2 clocks × 192 blocks, \(M=64\)) and 16 public prefixes (2 clocks × 8 months, \(M=1{,}488\)) passed. The largest absolute identity errors were \(1.25\times10^{-11}\) and \(9.44\times10^{-13}\) nats respectively. All 11,662 scored public rows per clock had valid labels. A separate six-panel fixture exercises an entirely missing panel and different lane winners. The prefix scores use eventual eligible labels. The issue weights use only releases already available in the corresponding lane. [Controlled archive manifest](../prototype/results/controlled.json) · [Public release receipt](../evaluation/execution_receipt.json)

## Work paid by the mixture

The mixture commissions two independently maintained endpoint heads, reads both forecasts on every intended row, blends once, and scores both endpoints on each eligible row at release. Only the proposal opens fresh structural reviews. The counts below come from the final native work ledgers. The cutoff fit occurs once per endpoint and is separate from the scored search costs. Replacement counts are per-seed means.

| Case | Delay | Served rows per endpoint | Cut derivative evaluations, both heads | Scored proposal fits | Scored proposal derivative evaluations | Proposal shadow rows | Blends | Eligible expert-row scores | Lane updates |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Replacement | 2 | 12,288 | 18,920 | 26.875 | 254,223.8 | 11,194.7 | 12,288 | 24,576 | 192 |
| Replacement | 1 | 12,288 | 18,920 | 32.333 | 305,859.7 | 12,288 | 12,288 | 24,576 | 192 |
| Public | 2 | 11,662 | 5,934 | 3 | 8,901 | 11,662 | 11,662 | 23,324 | 8 |
| Public | 1 | 11,662 | 5,934 | 3 | 8,901 | 11,662 | 11,662 | 23,324 | 8 |

Each blend read two endpoint probabilities. Cumulative scored pending-buffer writes were 294,912 bytes per replacement path and 279,888 bytes per public clock. The last \(d\) updates in each path came from terminal releases. [Controlled event archive](../prototype/results/replace.jsonl.gz) · [Public work counts](../evaluation/work.json)

On the shared controlled runner, the sum of the two endpoint and wrapper issue times averaged **10.34 µs per replacement row** under delayed feedback and **11.99 µs** under prompt feedback, including the first scored issue. The public standalone profile, including one common calendar and amortizing commissioning over all intended scored rows, measured **138.27 µs to issue and 1.13 µs to release per row** under delayed feedback. Prompt feedback measured **85.17 and 0.45 µs**, respectively. These are machine- and run-dependent costs. [Public standalone costs](../evaluation/costs.csv)

From the repository root, run `.venv/bin/python research/growth_coordination_20261120/round_18/theory/check_mix_paths.py`. Add `--fixture` to run only the six-panel example.
