# What the four-block probability bank guarantees

The bank has a pathwise loss bound for each issued panel. A 192-block example using the actual 1,761 components and priors incurs **20.25335 nats** more loss than one fixed component on the prompt clock and **20.65354** on the delayed clock. That component's entire log-prior cost is **8.16622** nats. [Native bank](../prototype/amplitude_head.py) · [Executable counterexample](check_bank.py)

## The valid panel comparison

Let \(W_t\) contain the four most recent arrived panels at issue \(t\), or all available panels when there are fewer than four. With lag \(d\), once four have arrived their original indices are \(t-d-3,\ldots,t-d\). Let \(L_{js}\) be expert \(j\)'s summed loss on the valid rows of panel \(s\), with its original base and features and the frozen anchor. At commission the bank also evaluates available warm panels at this anchor. The actual warm issues served the original base. Define
\[
 H_{jt}=\sum_{s\in W_t}L_{js},\qquad
 w_{jt}=\frac{\pi_j e^{-H_{jt}}}{\sum_k\pi_ke^{-H_{kt}}}.
\]
The current panel's base may change across rows and issues. On each of its \(m\) valid rows let \(a_{ij}\) be expert \(j\)'s probability of the realized label at that row's original issue. The loss actually scored is \(L_{B,t}=-\sum_i\log(\sum_j w_{jt}a_{ij})\). For \(m>0\), generalized Hölder gives
\[
 \sum_j w_{jt}\left(\prod_i a_{ij}\right)^{1/m}
 \le \prod_i\left(\sum_j w_{jt}a_{ij}\right)^{1/m}.
\]
Equivalently,
\[
 L_{B,t}\le -m\log\sum_jw_{jt}e^{-L_{jt}/m}
  =\min_\rho\left\{\sum_j\rho_jL_{jt}+m\,\mathrm{KL}(\rho\|w_t)\right\}
  \le L_{kt}+m\log(1/w_{kt})
\]
for each component \(k\). The middle identity follows by normalizing \(w_{jt}e^{-L_{jt}/m}\). Equality in the first inequality is possible when each component's achieved probability is constant across the panel, as with repeated identical inputs and outcomes. No conditional label independence is required. An all-missing panel incurs zero loss and still uses a slot when it arrives.

The single joint likelihood \(\sum_j w_{jt}\prod_i a_{ij}\) assigns one latent component to the whole outcome vector. Its logarithmic score differs from that of the issued row probabilities. On two identical inputs, two successes give joint probability \(E_w[p_j^2]\ge (E_w p_j)^2\). One success and one failure give \(E_w[p_j(1-p_j)]\le (E_w p_j)(1-E_w p_j)\). The inequalities are strict when the component probabilities vary. Across issues, adding a new arrival also removes its oldest predecessor from the weight calculation. Summing the valid bound gives allowances involving each current \(w_{kt}\). The usual cumulative all-history likelihood normalization does not telescope here. [Panel inequality and feedback chronology](../../round_05/theory/DELAYED_COMPARATOR.md)

## A fully observed finite counterexample

Use the prescribed 24 warm and 192 scored panels of 64 rows. On every row set all twelve features to −1 and the exogenous sign to +1, so the original base logit is \(-0.25\). Every pair product is +1 and every triple product is −1. Give each warm panel 28 positives and each scored panel 32, taking the positives first within each panel. All these specific inputs and labels have positive probability under the controlled generator. They provide a pathwise counterexample, with no claim about their frequency in the seeded study.

The warm positive fraction \(28/64\) makes empty strictly better than each of the four warm coefficients. Thus both clocks commission empty. Across the 220 triples, all experts of coefficient \(b\) now have the same probability \(p_b=\sigma(-0.25-b)\). Combining their prior masses gives empty a mass of \(1/2\), and each of the eight nonzero coefficient groups a mass of \(1/16\). One specific \(-0.25\) triple has individual prior \(1/3520\). It predicts \(1/2\) on every row, achieving the smallest possible loss among constant predictions on every scored panel.

Write \(\ell_r(p)=-r\log p-(64-r)\log(1-p)\). Once all four arrived panels are scored, the weights are proportional to \(\pi_b\exp[-4\ell_{32}(p_b)]\). Their mixture is **0.472124456599**, and its excess over that fixed expert is
\[
 \ell_{32}(0.472124456599)-64\log2=0.099616771680
\]
per panel. Every subsequent identical panel incurs this same positive loss difference. The checker uses the earlier mixture of warm and scored loss vectors at each issue, verifies the weights and forecasts through the native issue/release interface, and settles the terminal releases. The two finite totals above each exceed \(\log3520\). Extending the same sequence makes the excess grow linearly, even against a comparator fixed before the stream.

There is an expected-loss consequence on the stationary IID law as well. Condition on commissioning the correct \(+AB\). After the last warm vector leaves the window, the rolling history always has the same distribution. Conditional on any such history, all fine-grid experts have positive weight in real arithmetic. At a fixed vector of feature signs, some corrections differ. For weights fixed before seeing the new input, the logit of \(f(h)=\sum_j w_j\sigma(h+c_j)\) has derivative \(1-\operatorname{Var}_w[\sigma(h+c_j)]/[f(h)(1-f(h))]<1\). It cannot match the empty residual's slope-one true logit at both allowed exogenous offsets. Hence its conditional expected KL excess over the true empty component is strictly positive. Averaging over the stationary four-block history gives a positive constant per subsequent block. This argument supplies the sign of the expected gap. The explicit numerical gap above belongs to the specified finite path. [Full-support mixture identity](../../round_13/theory/CAPACITY.md)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_17/theory/check_bank.py
~~~
