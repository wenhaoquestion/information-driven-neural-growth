# What the two thresholds require on a sign reversal

Let \(s,t\) be opposite signed coefficients on the same physical pair, \(w_i\in\{-1,1\}\) its column and \(h_i\) the common logit on each valid row. The cut model uses coefficient zero. Write \(\ell(b)=\sum_i[y_i(h_i+bw_i)-\log(1+\exp(h_i+bw_i))]\). Define \(g=\ell(t)-\ell(s)\), \(a=\ell(t)-\ell(0)\) and \(d=\ell(0)-\ell(s)\).

Put \(c=1+|s/t|\). Since \(0=(s+(c-1)t)/c\), concavity gives

\[
\Delta=c\ell(0)-\ell(s)-(c-1)\ell(t)\ge0,\qquad
g=ca+\Delta,\qquad d=(c-1)a+\Delta.
\]

The label terms cancel from \(\Delta\). For every nonempty panel, strict logistic concavity gives \(\Delta>0\). Hence for a fixed input panel one scalar \(a\) determines both branch tests. For the eight opposite-sign ordered moves in the dictionary, \(c\) is \(1.5,2,\) or \(3\). Even its smallest value satisfies \(c\log 10>\log 20\). Consequently an opposite-sign replacement qualifies for \(T\) **exactly when** \(a\ge\log 10\). In the remaining cases fallback is eligible when \(a\ge(\log 20-\Delta)/(c-1)\). The effective lower bound on the required joint gain is \(c\log 10+\Delta\), which depends on the issued inputs. The same argument applies to two differently named pairs when their columns coincide up to sign on every valid row, after adjusting the sign of the second coefficient. Equality of columns on a validation panel can disappear on later inputs. [Native signed-entry definition](../prototype/API.md) · [Same-sign changes](STAGED.md)

## A true sign correction vetoed by the incremental test

Use 64 rows with \(h_i=.25\) and \(w_i=+1\), attainable in the registered cube. Take \(s=-1,t=+1\) and independent labels from the exact replacement with probability \(\sigma(1.25)\). Conditional on these inputs, the positive count \(M\) is binomial. At **45 positives**, the observed gains are \(g=18.6363,\ d=16.8996,\ a=1.7367\) nats. Both joint rules select the correct sign. The separate gate deletes to zero, since the proposed positive coefficient falls short of the incremental threshold.

Counting all 65 possible values of \(M\), separate retains \(S\) for 0–31 positives, chooses \(K\) for 32–45, and chooses \(T\) for 46–64. Their probabilities are respectively 0.000000289, 0.103445 and 0.896555. The stricter joint gate selects the true \(T\) while separate vetoes it with probability **0.103152**. These are conditional probabilities under the specified true model and fixed design, given that the review was opened. The IID feature experiment integrates across designs. [Exact binomial sum and exhaustive opposite-sign identity check](check_sign_flip.py) · [Independent random-panel examples](EXAMPLES.md)
