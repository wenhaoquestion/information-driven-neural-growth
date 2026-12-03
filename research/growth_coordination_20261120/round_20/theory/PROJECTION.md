# How a misspecified aggregate forecast can make partial training harmful

The observed-reading fit targets the distribution of the bits it sees. With correct aggregate probabilities and an identifiable, correctly specified direction function, a correct observation likelihood recovers that function in population. Under aggregate misspecification a partial reading can move the fitted direction away from truth. On a two-group panel with the registered independent outage this changes all six selected hours and reduces the expected exclusive count from **1.92 to 1.80**. [Runnable counterexample and registered-law grid search](check_projection.py)

## Which direction minimizes the observed loss?

Write \(s=\sigma(z+b)\), \(m_N=c+ds\), \(m_S=c+d(1-s)\), and denote truth by stars. The model varies \(b\) only. For outcome-independent masks with known conditional rates, the expected loss derivative per intended hour is

\[
\pi_Fd_* (s-s_*)+
d\,s(1-s)\left[
\pi_N{m_N-m_{N*}\over m_N(1-m_N)}
-\pi_S{m_S-m_{S*}\over m_S(1-m_S)}\right].
\]

This follows by differentiating the binary cross-entropy of the complete discordant direction and the two separately observed busy indicators. Average these expressions within each leaf for a common offset; the registered optimizer evaluates the finite grid. When \(d=d_*,c=c_*\), every term is minimized at the true share if the model can represent it. At \(s=s_*\) with a wrong shared \(c\), the two single-meter residuals can be identical while their denominators differ. Equal outage rates for north and south then fail to cancel the gradient. A correct independent mask does not cure a misspecified calendar. For an endogenous mask, the suitable general expression is cross-entropy of the distribution obtained by applying the mask kernel to the latent law. [Observed likelihood](INFORMATION.md)

If a single north meter remains and \(c,d\) are freely variable, it identifies \(c+ds\). Even both unpaired marginal distributions identify only \(c+ds\) and \(c+d(1-s)\). Their difference identifies the favorable direction when nonzero, while distinct overlaps can change the best hour. A learner supplied with fixed \(c,d>0\) can invert either measured marginal for \(s\) when the fixed aggregate is correct. [Two-marginal decision ambiguity](../../round_19/theory/DECISIONS.md) · [Support and one-meter identification](SUPPORT.md)

## A six-shift adverse case with ignorable outages

A panel contains 32 hours of each observable group. Both have forecast and true \(d=.4\) and forecast \(c=.05\). In group A, true \(c=.59\) and the supplied directional share .8 is correct. In group B, true \(c=.05\) and the supplied share .75 is correct. Every latent cell is positive. Under independent \(1/4,3/8,3/8\) availability the complete-only population fit chooses zero in both children. The observed-reading population fit chooses \(-.5\) in A and zero in B. Its best common root uses \(-.5\).

| Fitted function | Exclusive priorities A / B | Six chosen hours | True expected hits |
|---|---:|---|---:|
| Complete-only fit | .32000 / .30000 | A north | 1.92 |
| Observed-reading root | .28325 / .25814 | A north | 1.92 |
| Observed-reading split | .28325 / .30000 | B north | 1.80 |

Relative to complete-only fitting, the split saves **0.67925 observed nats per 64 hours** and costs **0.28149 full-data nats**. Relative to its own best observed-reading parent, it saves **0.20124 observed** and **0.32381 full-data nats** and still loses 0.12 expected hits. The parent comparison holds the group and assessment distribution fixed. The fixture computes exact expected risks over masks and outcomes. It illustrates a possible choice of the population optimizer and does not assume that a particular finite H4 review passes.

## Population fits on the three registered laws

Each row fits a legal four-leaf table on \(H,A\) using all 11 available offsets per leaf. \(V\) is averaged as an equally likely exogenous sign. The other ten learner predicates are independent nuisances, so no split on them can improve the minimizer with both relevant signs already distinguished. Each child gets its minimum independently. Identical fitted cells can collapse to a stump or a root. These calculations concern attainable population fits under the mask distribution. They omit finite-history nomination, support, confirmation, warm state and timing.

| Heterogeneous post-change law | Complete-only offsets on \(A=-,+\) | Observed-reading offsets on \(A=-,+\) | Observed-reading true full gain vs base, nats/64 |
|---|---|---|---:|
| Complete reference | −1, +1 | −1, +1 | +3.35604 |
| Independent outage | −1, +1 | −1, +1 | +3.35604 |
| Selection by observed north | +1, +1.5 | −1, +1 | +3.35604 |
| Selection by hidden south | −1.5, −1 | −1.5, +.125 | +1.72783 |

For hidden-south selection the correct, known-kernel fit again recovers \((-1,+1)\). For selection by observed north, the conditional direction odds among complete discordances are multiplied by seven, since 10 is revealed with probability \(7/8\) and 01 with probability \(1/8\). The native coarsened fit can recover the correct latent direction using the singly observed north plus the complete cases even when complete-only estimation is badly biased. Hidden-south reverses this complete-direction selection.

On the stationary law, independent outage leaves both population fits at zero. With hidden-south selection the native observed-reading fit instead takes \(-1\), gains 1.99289 nats on its own objective, and loses **3.58815** on full data per panel. On the shared-volume shift both primary-outage population fits stay at zero on this grid. With selection by observed north, even the proper observed-reading fit takes \(+.125\), saves .01923 observed nats and costs .04436 full nats per panel. The true directional correction is zero and the change in both-busy probability is outside the tree family. A correct likelihood for the observation mechanism can still reward the wrong directional correction when the latent model class omits part of the change.
