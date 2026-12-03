# Faster rejection increases false fills on a finite deployment

At the registered thresholds, early rejection lowers the chance that **one fresh probe** falsely admits its pair. On the fair-parent reference stream it nevertheless increases the chance of a false fill over **12,288 local visits** from **50.82% to 76.61%**. The chance that all four slots fill rises from **0.56% to 5.07%**. Redirecting the next label exposes more candidates before the same deadline. [Schedule and skip convention](../prototype/API.md)

## Source and finite probabilities

Use one route, \(J=12\), all \(P=66\) pairs, block limit \(B=64\), initially empty roster, capacity four, and issued \(p_t=1/2\) on every visit. Let each label be conditionally fair given the past and current covariates. Each new match of label sign to the proposed pair sign is then a fair coin even if the pair signs and probe starts depend on the past. A new probe has a fresh independent match sequence. It can admit only at 64. An already resident ID consumes 64 calendar visits without a test; filling the last slot stops search. One visit means one observed local label.

| Horizon | Rule | Probability of any fill | Probability of four fills | Expected slots filled |
|---:|---|---:|---:|---:|
| 2,048 | Fixed 64 | 0.1115681 | 0.00000614 | 0.118079 |
| 2,048 | Early | 0.2114014 | 0.00008159 | 0.236079 |
| 12,288 | Fixed 64 | 0.5082493 | 0.00556744 | 0.705130 |
| 12,288 | Early | 0.7660781 | 0.05074937 | 1.400131 |

The exact fair-parent source isolates the schedule. Ordinary fair outcomes are insufficient to hold an updating AdaGrad forecast at \(1/2\). The first-fill probabilities also apply to a common, predictable input generator for both implementations: offset the correction of a continuing linear-only twin in the incoming logit, then draw each label fairly. Both searches agree with the twin until their own first admission. For later fills the table requires that each *served* parent continues to be fair. Its occupancy probabilities are reference calculations, not estimates for the registered stationary simulation or a city.

## Chronological enumeration

Let \(q\) be the success probability of one fresh probe and \(a_d\) the joint probability it fails and closes on visit \(d\). For fixed 64, \(q=0.0036899643\) and \(a_{64}=1-q\). Enumerating surviving match counts at each age gives early \(q=0.0032951024\), first possible rejection at 18, mean duration **27.92084** and abandonment probability **0.95433796**. The distribution \(a\) preserves dependence between duration and outcome. At a finite deadline, late starts can be paid without producing a review. [First-passage calculation](check_paths.py)

Here is how to count the \(h\)-th fill without tracking all resident masks. At the next nominal slot let \(\ell\) slots have elapsed and let its pair be \(j\). Write \(n_i\) for the number of previous nominal opportunities for ID \(i\). Pair \(j\) must still be fresh to the roster, so all \(n_j\) of its previous probes failed. Each other ID either had no success, or first succeeded at one of its \(n_i\) opportunities. In the latter case, from its success to the present each of its remaining prior slots took exactly 64 visits, including the successful one. Therefore

\[
 H_{\ell,k,r}=[u^k z^r]\prod_{i\ne j}\bigl(1+u(z+\cdots+z^{n_i})\bigr)
\]

counts histories with \(k\) previous admissions and \(r\) previous success-or-skip slots. Empty sums vanish. The other \(f=\ell-r\) slots were failed probes. If \(F_f(t)\) is the cumulative mass through \(t\) of the \(f\)-fold convolution of \(a\), \(F_0(t)=\mathbf1\{t\ge0\}\), then the probability the \(h\)-th fill occurs by \(T\) is

\[
 \sum_{\ell,r} H_{\ell,h-1,r}\ q^h\,F_{\ell-r}\!\left(T-64(r+1)\right),
 \qquad 1\le h\le\min(4,P).
\]

Every trajectory reaching this fill has exactly one closing slot in the sum. The convolution already contains the masses of the failed trials. Summing these tails gives expected occupancy. The same enumeration counts actual probe rows by weighting age \(a\) by \(\Pr(D\ge a)\), where \(D\) is the fresh probe duration, and counting arrivals early enough to reach that age. An admission at visit \(s\) contributes \(T-s\) subsequent served coefficient updates, including the first visit after admission. With \(P<4\) search stops on filling \(P\) slots; an empty dictionary does no search. The check independently verifies the first-fill probability by scalar renewal and the small-dictionary result by direct recursion on resident masks.

## Work and state

| Expected work through visit 12,288 | Fixed 64 | Early |
|---|---:|---:|
| Cold probes started | 191.094 | 426.971 |
| Completed tests (abandoned or reviewed at 64) | 191.094 | 426.092 |
| Reviews at age 64 | 191.094 | 19.402 |
| Early stopping checks | 0 | 8,899.019 |
| Shadow pair products | 12,230.023 | 11,906.535 |
| Five-offset component updates | 61,150.113 | 59,532.673 |
| Served pair products and, separately, coefficient updates | 4,320.042 | 8,695.889 |

Both policies still train the main effects and common intercept each row. Early rejection saves about **323 shadow pair products**, incurs about **4,376 additional served pair products**, and leaves fewer than one extra started-but-unfinished probe in expectation. These counts do not price wall time.

On a 64-bit build, the raw route retains \(8(J+2)+24k+40A\) numerical array bytes when \(k\) pairs are resident and \(A\) indicates a prepared live shadow. These terms count the intercept, main coefficients and scalar accumulator, then a coefficient and two integer IDs per served pair, then the five log likelihood ratios. An explicit allowed dictionary adds 16 bytes per retained pair on that route; the raw implicit ordering requires no such table. The code's counters, Python objects, transient tickets and allocator overhead are outside this array measure. At 12,288 visits \(\Pr(A=1)\) is 0.987310 for fixed and 0.912077 for early; the corresponding expected raw payloads are **168.42 and 182.09 bytes**. [Numerical state](../../round_08/prototype/pair_head.py) · [Calendar implementation](../prototype/stop_head.py)

The check below uses finite path enumeration rather than Monte Carlo to produce the tables. Its optional implementation fixture uses fair labels and sets each incoming logit predictably to cancel that arm's current correction, keeping both served forecasts fair. On seed 609143, the production arms filled one and two slots respectively and retained 176 and 200 raw array bytes. The fixture verifies byte accounting at every visit and reconciles shadow and served operations with the production counters. [Executable check](check_calendar.py)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_09/theory/check_calendar.py --prototype
~~~
