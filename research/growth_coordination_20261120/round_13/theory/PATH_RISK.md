# Where the controlled loss difference came from

With two-block feedback, retaining the warm \(+AB\) term and allowing a second term gave protected growth a **900.56-nat structural advantage per seed** on the additive law. The observed advantage was **859.34 nats**. The largest difference was the 44.05 nats protected growth spent serving a residual that fell short of its best available choice. When \(-CD\) replaced \(+AB\), protecting the old term imposed a **933.04-nat structural cost**. The single-slot arm incurred 104.55 nats of selection cost while it found what to serve, compared with 55.17 for the protected arm. The observed disadvantage narrowed to **884.83 nats**. [Registered paired contrasts](../prototype/results/seed_contrasts.csv) · [Executable decomposition](check_path_risk.py)

## The two clocks on all five laws

Each value is a mean over the same 24 seeds of cumulative natural-log loss across all 192 scored blocks, 64 rows per block. All 24 seeds commissioned the true warm \(+AB\) entry at both delays. “Structure” compares the two best possible states on the current law, keeping each seed's actual commissioned anchor fixed in the protected class. Each selection penalty measures loss above that arm's own structural minimum on the state it actually served. Read each row as **structure + protected penalty − single penalty + input residual + label residual = observed**. Positive observed values favor single-slot repair.

| Law | Lag, blocks | Structure | Protected penalty | Single penalty | Input residual | Label residual | Observed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Add \(-CD\) | 2 | −900.56 | 44.05 | 1.73 | −0.07 | −1.03 | −859.34 |
| Add \(-CD\) | 1 | −900.56 | 31.39 | 0.84 | +0.05 | −1.34 | −871.29 |
| Replace \(+AB\) with \(-CD\) | 2 | +933.04 | 55.17 | 104.55 | −0.05 | +1.22 | +884.83 |
| Replace \(+AB\) with \(-CD\) | 1 | +933.04 | 35.95 | 72.47 | −0.45 | +2.30 | +898.37 |
| Reverse \(AB\) | 2 | +4,249.24 | 138.67 | 185.15 | −3.31 | +6.62 | +4,206.07 |
| Reverse \(AB\) | 1 | +4,249.24 | 160.03 | 124.71 | −1.39 | +2.38 | +4,285.55 |
| Remove \(AB\) | 2 | +1,091.49 | 37.36 | 58.97 | +0.45 | −9.66 | +1,060.67 |
| Remove \(AB\) | 1 | +1,091.49 | 40.38 | 42.53 | +0.45 | −9.13 | +1,080.66 |
| Keep \(+AB\) only | 2 | 0.00 | 6.59 | 0.00 | +0.01 | +0.62 | +7.22 |
| Keep \(+AB\) only | 1 | 0.00 | 3.39 | 0.00 | −0.02 | +0.88 | +4.25 |

Before the change, both classes can serve the true \(+AB\), so the structural term is zero. All terms on the delayed clock are zero over those first 32 scored blocks. On the prompt clock the common prefix contributes a mean +0.75506 observed nats per seed, retained in each full-window row. Under the stationary law the single arm pays zero selection penalty throughout, while the protected arm sometimes departs from the correct warm-only forecast. The five rows per clock reuse the seed's inputs, label uniforms and pre-change path.

## Blockwise identity

For a given block let \(R(A,B)\) be expected row log loss on the full uniform 12-sign cube and the independent exogenous offset, under the law in force for that block. The finite reduction relabels each seed's hidden anchor and edges to canonical coordinates and handles all 265 entry IDs. The protected architecture fixes its historical choice \(A\) and serves residual \(B\); single-slot repair serves \(S\). Define \(K_A=\min_{b\text{ legal for }A}R(A,b)\) and \(K_0=\min_sR(0,s)\). The population difference for \(n=64\) rows is

\[
D_{\rm pop}=n(K_A-K_0)+n[R(A,B)-K_A]-n[R(0,S)-K_0].
\]

This is the conditional expectation before drawing that block's independent inputs, given the history and the issued entry IDs. In the controlled experiment those IDs depend only on prior releases. Later choices can depend on the present labels, so this interpretation conditions only on history available then. The two nonnegative penalties include every issued departure from the regime's best legal state, including waiting, wrong terms and wrong magnitudes. The identity does not assign a causal effect to a particular review. [Risk reduction and class minima](CAPACITY.md)

For realized input \(x_i\), let \(\theta_i\) be its known label probability and \(p_{Pi},p_{Si}\) the two served probabilities. With \(\ell(\theta,p)\) denoting Bernoulli cross-entropy, define \(D_X=\sum_i[\ell(\theta_i,p_{Pi})-\ell(\theta_i,p_{Si})]\). The two residuals are

\[
D_{\rm input}=D_X-D_{\rm pop},\qquad
D_{\rm label}=\sum_i(\theta_i-Y_i)\,[\operatorname{logit}(p_{Pi})-\operatorname{logit}(p_{Si})].
\]

The first captures the sampled input mix relative to its full-cube expectation, holding the issued states fixed. The second captures the realized label draw conditional on those inputs. Their sum with \(D_{\rm pop}\) equals the observed block loss difference. The study's archived “expected loss” integrates labels on realized inputs and therefore corresponds to \(D_X\). [Study ledger layout](../prototype/study.py)

The checker verifies the freeze, all five archive digests and the original input and forecast hashes. It maps each native ID into the seed's canonical coordinates, checks eligibility and on-duty terms, reconstructs both forecasts from their signed terms, and verifies the archived truth and conditional losses. It checks the displayed identity on all 46,080 scored block comparisons within \(10^{-12}\) nats per block and reconciles all 240 paired seed/clock/law totals with the seed contrast CSV within \(2\times10^{-10}\) nats. It also prints the pre-change and changed portions separately. [Issued occupancy by seed](../prototype/results/seed_occupancy.csv)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_13/theory/check_path_risk.py
~~~
