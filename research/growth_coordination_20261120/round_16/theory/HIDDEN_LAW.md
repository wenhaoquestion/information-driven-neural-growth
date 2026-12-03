# What the warm history tells us about the next triple

Two registered continuations produce identical warm and stable data, down to the same input and label draws within a paired seed. They can share the exact commissioned unit pair \(U=z_1z_2\) and still need different next triples. Let \(G=-z_1z_2z_3\) be a child and \(D=-z_3z_4z_5\) a disjoint triple. Give the two worlds equal prior probability. Even a forecaster told the candidate worlds, coefficients and change time has a minimum excess loss of **approximately 2.69743 expected nats per 64 rows** before any changed outcome has arrived. A model restricted to a single signed residual has a larger cost. The equal prior is a mathematical experiment for this comparison. [Controlled design](../BRIEF.md) · [Finite-cube computation](check_hidden_law.py)

## Risk before the first changed outcome

The base plus anchor is \(b=0.4E+0.65z_0+U\). Define \(p=\sigma(b+G)\) and \(q=\sigma(b+D)\). Conditional on the correct warm anchor, the old data have the same law under \(G\) and \(D\). The new inputs also have the same law. The posterior therefore remains \(1/2\) until a changed label arrives. On any given new input, the expected binary log loss is minimized at the probability \((p+q)/2\). Relative to a forecaster told the correct world, the excess per block is

\[
 64 E_X\!\left[H\!\left(\frac{p+q}{2}\right)-\frac{H(p)+H(q)}2\right]=2.69743,
 \qquad H(a)=-a\log a-(1-a)\log(1-a).
\]

This is also an unrestricted minimax value. Exchanging \(G,D\) leaves their joint law unchanged, so the mixture incurs identical risks in the two worlds. Any competing predictor’s largest excess is at least its equal-prior average.

The registered models choose one signed residual state from historical feedback before applying the state to the new rows. The following are exact expected excess losses relative to the respective true world, in nats per 64 rows.

| Blind action | Shared truth \(G\) | Disjoint truth \(D\) | Equal-prior average |
|---|---:|---:|---:|
| Keep \(U\) alone | 5.62849 | 5.62849 | 5.62849 |
| Serve \(U+\tfrac12G\) | 1.37569 | 7.10569 | 4.24069 |
| Serve \(U+G\) | 0 | 11.46001 | 5.73000 |

The actions using \(D\) exchange the columns. Enumerating all 881 flat states gives exactly two equal-prior minimizers, half-strength \(G\) and half-strength \(D\). A fair random choice between those two states therefore achieves **4.24069** in either world. No randomized flat single-state rule can have lower worst-case expected loss, since its prior-average risk is a convex combination of the risks of its actions. For served-parent, keeping \(U\) attains **5.62849** in both worlds. The disjoint triple \(D\) is absent from this library. Every available nonempty child then has higher risk than empty. Thus 5.62849 is also a lower bound on worst-case loss under the restriction. These minimax comparisons permit the best blind action in each family. The deployed learner must additionally obey its ranking and release gate. [All-anchor and all-residual risk proof](POPULATION.md)

For a prior probability \(\pi\) of the shared world, the served-parent action minimizing prior-average risk changes from empty to half \(G\) at \(\pi=0.2578014\), and from half to full \(G\) at \(\pi=0.7599154\). These breakpoints come from intersecting the straight lines in \(\pi\) defined by the two risk columns. Every other eligible child has zero outcome moment in both worlds and increases risk over empty. Negative coefficients on the oriented child are dominated for positive shared-world probability. At a breakpoint both adjacent actions minimize risk. The warm parent by itself supplies no information to distinguish these two continuations.

With release lag \(L\), the first \(L\) changed issues have no changed outcomes available. At \(L=2\), the unrestricted, randomized-flat and served-parent minimax excesses over those two issues are respectively **5.39486**, **8.48138** and **11.25697** nats. Randomization here means serving a single historical choice to an entire block. The unrestricted mixture issues an averaged probability on each row.

## What one changed release can reveal

Continue the two-world experiment with known functions and all 64 changed labels valid. If \(n\) changed rows have been released, the posterior log odds \(Z\) in favor of \(G\) are the sum of their log likelihood ratios. The posterior is \(\pi=\sigma(Z)\). Under the equal prior, the Bayes probability of naming the wrong world given those rows is \(\min(\pi,1-\pi)\). Its expectation is a lower bound on the mean error of any classifier of these two worlds. For a newly drawn future block, the best posterior predictive excess is

\[
 64 J(\pi)=64 E_X[H(\pi p+(1-\pi)q)-\pi H(p)-(1-\pi)H(q)].
\]

| Changed rows released | Probability of naming wrong world | Expected excess on next independent 64-row block |
|---:|---:|---:|
| 0 | 0.5 | 2.69743 |
| 64 | 0.00855–0.00872 | 0.07216–0.07318 |
| 128 | 0.000370–0.000385 | 0.00318–0.00328 |

The numerical ranges propagate the deterministic grid-rounding bounds with binary64 probability arithmetic and a numerical allowance. Both functions of \(Z\) are even and nonincreasing in \(|Z|\). For \(J\) this follows from concavity of entropy and symmetry on exchanging the two worlds. Hence their prior-mixture expectations can be calculated under \(G\) alone. The 32 equal-weight configurations of \((E,z_0,U,G,D)\) are verified on the full signed cube. On each configuration the checker forms both label atoms with their Bernoulli masses, rounds each log ratio to a grid of \(1/2048\) nat, and convolves the resulting nonnegative masses \(n\) times. At each bin it evaluates both functions at the smallest and largest possible absolute exact log odds after allowing \(n\) times the largest one-row rounding error and numerical slack. A direct enumeration checks the one-row calculation.

This bound applies to prediction after the time of first changed feedback if the two candidate functions and switch time are supplied. The registered named-term control sees one physical tuple in advance and must choose a coefficient from history and validate it on a fresh issue. The classification calculation certifies neither a retrospective nomination nor deployment of the right feature. [Named-term control and issue chronology](../prototype/STUDY_API.md)
