# What the monthly guard guarantees

**Verdict for the lead.** Score each target hour with the probability sealed at issue. The likelihood corresponding to that score is a **product of hourly mixtures**. The one-bit guarantee from immediate-feedback updating concerns a **mixture of trajectory likelihoods**. On one panel with a newly opened, equal-weight gate, the production model lost **0.79263 nats relative to fixed after seven synthetic hours**, above \(\ln2=0.69315\). Historical odds at a real issue can also differ from one half. [Identities and proof](MARGINALS.md)

For a panel of \(m\) hours, let \(\pi_i\) be an arm's weight at issue and \(L_i\) its total loss on the sealed probabilities. The applicable sharp bound given those totals is

\[
 L_{\rm issued}\le -m\log\sum_i\pi_i e^{-L_i/m}
            \le \min_i\{L_i+m\log(1/\pi_i)\}.
\]

For a local pruning, each gate-weight charge applies on *each hour that reaches that choice*. No charge is needed on other routes. For the primary **local minus fixed** contrast, a sharper bound uses only the two probabilities in each sealed row. Sum the smaller of \(\log(f_t/l_t)\) and \(\log[(1-f_t)/(1-l_t)]\) over pending labels for the lower endpoint, and the larger for the upper endpoint. Add the observed signed loss difference on settled rows. Both endpoints are attainable over binary label completions. Report missing issues separately. [Pruning proof and settlement calculation](MARGINALS.md)

## Numerical checks

| Synthetic panel | Sealed marginal loss | One shared arm or pruning for the panel, joint loss | Chronological model replay loss |
|---|---:|---:|---:|
| Fresh production gate, 744 repeated covariates with successes | 184.03960 | 100.48780 | — |
| Trained nested gates, 96 varying rows | 95.09372 | 92.68874 | 90.89199 |

In the first case the fixed arm lost 99.79466 nats. The **+84.24495** local-minus-fixed excess attained the upper endpoint of its sealed range. All failures attain the lower endpoint of −414.57081 nats. The nested check independently rebuilt three pruning forecasts and verified each visited gate's contribution. Both checks confirmed that issuing a panel left the trained state unchanged. The examples use synthetic inputs and contain no live trial outcomes. [Checker](check_panel.py) · [Recorded results](check_panel.json)

**A delayed alternative.** A separate guard could update expert weights from sealed, settled panel losses scaled by \(1/M\), with \(M\) the longest panel on its feedback chain. That buys a cumulative \(M\log(1/\pi_i)\) allowance per chain. December and February can share a chain only if December's settlement is available and admissible at February issue. Even ordinary full-likelihood updates between panels can incur linear excess when the scored forecasts remain frozen within a panel. The registered trial uses its chronological replay policy. [Timing proof, release scenarios and counterexample](DELAYED_COMPARATOR.md)

## Reproduce

Run from the project root. The first command prints the recorded JSON. The second uses only the Python standard library.

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_05/theory/check_panel.py
python3 -B research/growth_coordination_20261120/round_05/theory/check_chains.py
~~~
