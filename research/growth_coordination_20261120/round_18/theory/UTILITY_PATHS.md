# How much useful exposure did the allowance give up?

On the 24 delayed replacement streams, the primary wrapper saved **674.21 expected nats per seed** over the fixed warm model, conditional on the original issued cases and generating probabilities. An oracle restricted to mixing those same two issued forecasts could have saved **721.98 nats**. Of the **47.77 nats** left, **45.55** came from the cap on exposure and **2.21** from accepting more of the proposal than the conditional risk optimum. The registered realized primary saving was **664.36 nats**, with paired 95% interval **629.60–699.13**. These figures distinguish the conditional forecast calculation from the outcomes that happened to be observed. [Read-only checker](check_utility_paths.py) · [All 200 law, clock, policy and phase combinations](utility_paths.csv) · [Registered realized contrasts](../prototype/results/paired_intervals.csv)

## Holding the issued opportunity fixed

For each original synthetic issue, use its stored reference \(r\), unrestricted proposal \(p\), and true conditional probabilities \(\theta\) at the actual inputs. All 64 rows are valid. Define \(R(a)=\sum_iD(\theta_i\Vert r_i+a(p_i-r_i))\), the expected excess over predicting the truth, and minimize \(R\) over \([0,1]\) to obtain \(a_*\). The monotone derivative and endpoints give the solution by scalar bisection. On an equality panel set \(a_*=0\); all exposures have exactly the same risk. Each original wrapper permits \(a\) only up to its own issued exposure \(a_t\). Its best affordable choice is therefore \(a_f=\min(a_*,a_t)\). [Expected loss and derivative](UTILITY.md)

The check evaluates the actual emitted probability \(m_t\), including binary64 rounding. Its gap to the oracle splits into two nonnegative quantities in exact arithmetic,

\[
 R(m_t)-R(a_*)=
 \underbrace{R(a_f)-R(a_*)}_{\text{useful exposure above the current cap}}+
 \underbrace{R(m_t)-R(a_f)}_{\text{cost of taking the full feasible exposure}}.
\]

Here \(R(m_t)\) applies the same Bernoulli KL sum to the actual probability vector. The distinction conditions on the archive's current pair and capital. The oracle knows the generating probabilities at issue and can choose a different exposure for each panel. It never searches for a better tuple. Its hypothetical decision is not carried forward to recompute capital, model training, future releases or available funds. Thus the second term diagnoses oversized exposure on that issued opportunity. Its sum is not a deployable policy saving.

## All scored issues on the delayed clock

Each number is the mean total in nats per registered seed. Positive gain favors the predictor over the fixed warm reference. Every seed contributes 192 issues, including equality panels and all 32 stable blocks.

| Law, primary budget | Served gain | Unrestricted proposal gain | Oracle gain on the same line | Loss to cap | Loss within cap |
|---|---:|---:|---:|---:|---:|
| Replacement | 674.21 | 717.95 | 721.98 | 45.55 | 2.21 |
| Persistence | 1.58 | −2.22 | 2.04 | 0.30 | 0.16 |
| Reversal | 1,367.87 | 1,465.19 | 1,469.21 | 98.74 | 2.60 |
| Temporary replacement | 8.91 | −2.16 | 45.20 | 30.41 | 5.89 |
| Weak emergence | 39.88 | −31.44 | 63.12 | 7.33 | 15.92 |

On persistent replacement the first 16 changed issues account for 30.40 of the 45.55 nats lost to the cap. The late phase accounts for 15.15. On the pulse the early path is identical, but after reversion the primary wrapper lost 2.96 expected nats against the fixed model. The unrestricted proposal lost 43.38 over that late phase. On the weak law, choosing the full affordable share cost more than the cap itself. In those histories, relaxing the allowance alone cannot remove the cost of overexposure.

| Delayed replacement wrapper | Served gain | Loss to cap | Loss within cap |
|---|---:|---:|---:|
| \(B=.01M\) | 633.82 | 86.21 | 1.95 |
| \(B=.05M\) | 674.21 | 45.55 | 2.21 |
| \(B=.20M\) | 703.95 | 15.30 | 2.72 |
| \(B=.05M\), discard positive panel gains | 102.58 | 619.35 | 0.04 |

All four wrappers consume the same reference and proposal streams. Under prompt feedback, the primary saved 704.79 conditional expected nats and lost 20.87 to the cap and 1.99 within the cap. Changes of clock also change the original reference and proposal histories. The CSV retains all five phases, both clocks, four protected policies, signed gains and seed-level standard errors for the decomposition. The checker authenticates the manifest and original probability archives with their SHA-256 receipts. The public measurements supply no conditional generating probabilities for an equivalent oracle calculation.
