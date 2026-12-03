# HB05 source clarification overlay

All 27 original records, statements, source bytes and pending statuses remain unchanged. This versioned overlay supplies complete domain and conjunction obligations; it grants zero kernel credit. It is not a replacement statement or an assertion that the entire corpus is inventoried.

## SRC-F09-recourse-population-realization

**Original SHA-256:** `fcd795d2ff0d7954f75966541a1f0cccf18560b7c9e1f8c3b903457d71bbe875`

**Original statement**

This Hilbert model is also literal population regression. Let $X$ be isotropic in the dictionary span, define $\phi_u(X)=\ip uX$ and $Y=\ip yX$. Then $\E[(Y-\sum c_u\phi_u(X))^2]$ equals \eqref{eq:model}. One bounded realization uses $X$ uniformly on the signed coordinate vectors multiplied by $\sqrt{m+n-1}$. Thus the obstruction is neither a finite-sample artifact nor dependent on a special constructed prediction loss. It uses ordinary squared loss and a restricted feature library.


**Inherited domain:** Finite-dimensional actual dictionary span, isotropic second moment, y and features in that span; m>n>=2 for this construction; signed-basis witness normalized by sqrt(m+n-1).

**All conjuncts and limits:** Two conjuncts: expectation identity and bounded isotropic realization. Preserve both; do not inherit either from the risk algebra.

**Clarification:** For every finite-dimensional actual dictionary span V, y and resident features in V, random X with finite second moments and E[X X^T]=I_V, and arbitrary fixed real coefficients c, E[(<y,X>-sum c_u<u,X>)^2]=||y-sum c_u u||^2. Taking the infimum (or attained minimum) over c on both sides gives R_y(S). Equality to R_y(S) at a fixed c requires c to be a minimizing coefficient vector. In the source construction m>n>=2 and dim V=m+n-1; uniform X on the 2 dim(V) signed orthonormal basis vectors scaled by sqrt(dim V) is a bounded isotropic witness.

**Impact:** Repairs the fixed-coefficient versus optimized-risk quantifier mismatch. Both the population expectation bridge and bounded actual-span witness remain pending. This does not refute or alter the already proved optimized Hilbert risk formula.

**Status:** pending; zero kernel credit.

## SRC-F09-recourse-inexact-risk

**Original SHA-256:** `c77e71057ca6dc9d5d9f92e3c79fc14e18deca276e00c957e3399d2a8e18eb31`

**Original statement**

The perturbation result is deterministic, not a finite-sample coverage theorem. Similarly, if every queried support risk has absolute error at most $\epsilon$, the rejection pattern survives whenever $2\epsilon<\delta$. A sampling model is needed to establish such a uniform event. Starting at the exact old fit, finite coefficient fitting cannot rescue an unfavorable move: its risk is bounded below by the already-unfavorable exact-refit risk. This statement would be invalid if an unoptimized current model were used as the baseline.


**Inherited domain:** Uniform common event for all queried risks, epsilon>=0, positive exact gap delta with 2epsilon<delta, known structural penalty, exact old-fit baseline.

**All conjuncts and limits:** Two separate conjuncts: noisy-risk rejection robustness and inability of incomplete candidate refit to beat an unfavorable exact optimum.

**Clarification:** The original statement is unchanged; interpret it with the complete inherited domain and every conjunction recorded here.

**Impact:** No proof credit and no parent closure transfer. All conjunctions must be discharged before this unchanged grouped record can close.

**Status:** pending; zero kernel credit.

## SRC-F09-recourse-barrier-evaluation

**Original SHA-256:** `bd206bd7a0e746e7f1084401fca03b68f28f69cbad5d9c2d772ce0e9253a8518`

**Original statement**

The finite minimum in \eqref{eq:closed} has an $O(1)$ evaluation: the continuous function is strictly convex on $(0,d+1)$, and its minimizer is
\[
 q_*=(d+1)\frac{\sqrt m}{\sqrt m+\sqrt n}.
\]
Clamp $q_*$ to $[1,d]$ and check its floor and ceiling. This is a way to evaluate this explicit example, not an efficient algorithm for arbitrary dictionary compression.


**Inherited domain:** Integer d=m+n-w>=1, m,n>0; domain (0,d+1), clamped optimizer in [1,d]; O(1) is real-arithmetic operation count, not bit complexity.

**All conjuncts and limits:** Convexity, continuous optimizer, discrete minimizer and declared cost are one dependent package; all must close.

**Clarification:** The original statement is unchanged; interpret it with the complete inherited domain and every conjunction recorded here.

**Impact:** No proof credit and no parent closure transfer. All conjunctions must be discharged before this unchanged grouped record can close.

**Status:** pending; zero kernel credit.

## SRC-F09-recourse-ce-bounded

**Original SHA-256:** `da51684eedcf80156b64f52903ef9e549549607732b5caa9dc6aac59a46215ec`

**Original statement**

Three boundaries matter. First, these inequalities concern the frozen \emph{realized} predictors after the specified fitting budget, not oracle refits or an optimal growth direction. Second, a reused structure split is not a fresh audit batch; a paired empirical standard error is not this bound. Third, raw cross-entropy is unbounded. With $K$ classes and all logits in $[-A,A]$, it is at most $\log K+2A$; clipping the loss instead would certify a different, clipped-risk objective and must be reported as such.


**Inherited domain:** Finite nonempty class set K>=1, valid true class, A>=0 and every logit in [-A,A]; log loss uses natural logs.

**All conjuncts and limits:** Core bound CE<=log K+2A; surrounding reused-holdout/clipped-objective boundaries do not create a new statistical guarantee.

**Clarification:** The original statement is unchanged; interpret it with the complete inherited domain and every conjunction recorded here.

**Impact:** No proof credit and no parent closure transfer. All conjunctions must be discharged before this unchanged grouped record can close.

**Status:** pending; zero kernel credit.

## SRC-F09-recourse-telescope-scope

**Original SHA-256:** `e2467985764fdec8d0c1c2b44bfabc39c248c1ba165b2df29adb55643dd1e67d`

**Original statement**

A finite accepted-move bound $F(f_0)/\tau$ requires each certificate to compare against the actual previous retained state, or requires the continuation step itself not to increase $F$. Comparing every candidate only with a potentially worsening continuation does \emph{not} give that telescope. This distinction is relevant when ordinary stochastic fitting runs between decisions. Confidence-sequence, reusable-holdout, or stability-based alternatives require their own assumptions; none is implied by this elementary fresh-batch argument.


**Inherited domain:** Nonnegative F, tau>0; accepted drops at least tau; every uncounted retained-state transition nonincreasing OR its positive variation explicitly charged.

**All conjuncts and limits:** Separate a valid count telescope from a failure example. The word requires in the source is not a sufficiency theorem; formal scope must choose a precise transition model.

**Clarification:** Let F_0,...,F_T be a finite retained-state potential sequence with F_t>=0 and tau>0. Let A be the accepted transition indices and assume F_t-F_(t+1)>=tau for each t in A. Set U=sum over t not in A of max(F_(t+1)-F_t,0). Then |A| tau <= F_0-F_T+U <= F_0+U. In particular, if all uncounted retained-state transitions are nonincreasing, U=0 and |A|<=F_0/tau. Comparisons only against a potentially worsening continuation do not supply accepted drops relative to the actual preceding retained state.

**Impact:** Makes the entire transition model explicit and retains the final potential. The original word requires is a scope caveat, not a sufficiency theorem or a newly refuted theorem. A failure example is a separate obligation, not a substitute for the valid telescope.

**Status:** pending; zero kernel credit.

## SRC-F01-general-delta-tradeoff

**Original SHA-256:** `ac65fc181d5fb5ee06f1ae5a2a692107a0ce3bc1a1bb7fee0d339afc4c902588`

**Original statement**

More generally, if $\delta\to0$ and
$\log(1/\delta)=o(L)$, the same estimates give
\[
 \rho_{{\rm det},L}=(1+o(1))
 \min\left\{\frac{\delta L}{2\log2},\frac1{2\delta}\right\}
\]
whenever $\delta L\to\infty$. Balancing these two terms explains the
selected family. The leading constants are sharp \emph{within that family};
Section~\ref{sec:sharp-source-mass} proves a matching worst-case order
over all four-state laws without identifying its sharp coefficient.


**Inherited domain:** L tends to infinity, delta>0 eventually, delta->0, log(1/delta)=o(L), delta L->infinity; same w/c/label-noise definitions and positive total-risk benchmarks.

**All conjuncts and limits:** Keep uniform/sequence-valid estimates, Pareto identification and baseline negligibility; old fixed-sequence closure cannot transfer automatically.

**Clarification:** The original statement is unchanged; interpret it with the complete inherited domain and every conjunction recorded here.

**Impact:** No proof credit and no parent closure transfer. All conjunctions must be discharged before this unchanged grouped record can close.

**Status:** pending; zero kernel credit.

## SRC-F01-expected-maximum-randomization

**Original SHA-256:** `5d8aac8462f427e3fa601119160461f8f790640fb679008c3b35dfe0b3200414`

**Original statement**

If instead the criterion is $\E\max_k R(\cH_k)/R_k^*$, randomizing
cannot improve the best deterministic value. Equation~\eqref{eq:mix}
uses the maximum of expected risks, which is the stronger lower-bound
setting needed next.



**Inherited domain:** Finite nonempty hierarchy set, probability distribution, well-defined finite scores and positive benchmark denominators.

**All conjuncts and limits:** Finite expectation/minimum inequality plus point-mass attainment; do not conflate random hierarchy choice with a stochastic per-input encoder.

**Clarification:** The original statement is unchanged; interpret it with the complete inherited domain and every conjunction recorded here.

**Impact:** No proof credit and no parent closure transfer. All conjunctions must be discharged before this unchanged grouped record can close.

**Status:** pending; zero kernel credit.

## SRC-F01-mixture-polygon-rule

**Original SHA-256:** `7376e7ab78e73fdce4619f0c308669be5ab7fe7aaac1d22a606e10fe8ce825aa`

**Original statement**

For random hierarchies, the program constructs the risk vectors of all
eighteen chains and checks the diagonal intersections of every pair of
vectors, as well as all vertices. The minimum of the maximum coordinate
on a convex polygon occurs at a vertex or a boundary intersection with
the diagonal, so this finite calculation recovers the mixture value. It
agrees with \eqref{eq:mix}. The explicitly specified stochastic encoder
with $\theta=1/2$ supplies an upper bound on $\rho_{\rm stoch}$; the
mixture value supplies a lower bound. We do not label the feasible
stochastic value as a finite-$L$ global optimum.



**Inherited domain:** Nonempty finite set of finite risk vectors, compact convex hull including lower-dimensional cases, positive benchmark denominators; all pair segments include hull edges.

**All conjuncts and limits:** Mathematical hull minimization, enumeration/code equivalence and observed agreement are distinct obligations. Retain empirical clauses as evidence, not proofs.

**Clarification:** The original statement is unchanged; interpret it with the complete inherited domain and every conjunction recorded here.

**Impact:** No proof credit and no parent closure transfer. All conjunctions must be discharged before this unchanged grouped record can close.

**Status:** pending; zero kernel credit.

## SRC-F03-input-screening-label-cost

**Original SHA-256:** `74d9a744d191ca0a2f44a3f55c7dde585413f0d0d7a4f3c9c1b5748e731d8cef`

**Original statement**

The reuse theorem is valid because the local candidates and tests were
fixed independently of the labels. It does not validate arbitrary
holdout reuse after neural fitting or feedback-dependent proposal changes;
adaptive evaluation is a separate problem with established solutions and
limitations \cite{blum2015}. Alternatively, screening inputs without
requesting labels and labelling only $X=t$ reduces the separate tests to
$Km$ total labels. It still takes $K^2m$ expected input inspections unless
direct conditional input sampling is available. These resources should
not be conflated.


**Inherited domain:** Fixed K coordinate tests, uniform iid X on K coordinates, m usable labels per coordinate, label-free inspection and separate fresh waiting streams; conditional sampling changes the cost.

**All conjuncts and limits:** Km purchased labels and K^2m expected inspected inputs require the waiting construction. No universal lower bound or adaptive holdout validity follows.

**Clarification:** The original statement is unchanged; interpret it with the complete inherited domain and every conjunction recorded here.

**Impact:** No proof credit and no parent closure transfer. All conjunctions must be discharged before this unchanged grouped record can close.

**Status:** pending; zero kernel credit.

## SRC-F03-neutral-action-adequacy

**Original SHA-256:** `c1e796975a32ceff10b1906163dd21410646097450204fab71ddd6f1a5d77598`

**Original statement**


The exact sequence also explains why a rejected operation is not an
adequacy certificate. At $\theta_t=\varepsilon/2$, adding amplitude
$\varepsilon$ is risk-neutral, while adding amplitude $\varepsilon/2$
would improve risk. Our no-growth statement concerns a specified action
family; it certifies complete adequacy only on the subfamily
$\theta_t\in\{0,\varepsilon\}$ stated in
Theorem~\ref{thm:shared-evidence}.



**Inherited domain:** Original local Brier module law, epsilon>0 and valid posterior range, fixed other modules; compare full epsilon with theta-matching half epsilon.

**All conjuncts and limits:** Zero full-amplitude gain and positive half-amplitude gain; action-family adequacy must remain restricted.

**Clarification:** The original statement is unchanged; interpret it with the complete inherited domain and every conjunction recorded here.

**Impact:** No proof credit and no parent closure transfer. All conjunctions must be discharged before this unchanged grouped record can close.

**Status:** pending; zero kernel credit.

## SRC-F03-initial-history-information

**Original SHA-256:** `26344dd0f6f3c04fdcc7a559e49c42891ae3ebd7d28f76dd6527bd7616c9fd22`

**Original statement**

There is an additional information-accounting caveat. If initial history
$H$ has different laws under the competing environments, the correct
testing constraint is
\begin{equation}
 \operatorname{KL}(P_H,Q_H)+
 \mathbb E_PN\operatorname{KL}(P,Q)
 \ge\operatorname{kl}(P(A),Q(A)),
 \label{eq:history-kl}
\end{equation}
when the new iid stream is independent of $H$ under each environment.
This follows from the KL chain rule and the proof of
Lemma~\ref{lem:stopped-kl}; history-dependent sampling replaces the second
term by a sum of conditional divergences. Initial training or retained
audit data can pay for the decision. Dropping the first term while allowing
arbitrary historical information would make a fresh-audit lower bound
false. The same labels cannot then be counted repeatedly as new purchases.



**Inherited domain:** Measurable stopped transcript/common randomized rule; initial laws P_H,Q_H; fresh iid laws P,Q independent of H under each environment; stopping/integrability or extended-KL conventions.

**All conjuncts and limits:** Initial KL term plus expected stopped new-information term; adaptive observations need conditional divergences, not the same unconditional product.

**Clarification:** The original statement is unchanged; interpret it with the complete inherited domain and every conjunction recorded here.

**Impact:** No proof credit and no parent closure transfer. All conjunctions must be discharged before this unchanged grouped record can close.

**Status:** pending; zero kernel credit.

## SRC-F06-info-no-linear-lower

**Original SHA-256:** `890aa660270986acb97b9d290ba643afcac1800e034bf379522bdb0ea6190db6`

**Original statement**

Even for binary labels there is no distribution-free positive constant
$c$ with $\Delta_{\mathrm{sq}}\ge cJ$ for all refinements.
Indeed let $X=Y\sim\mathrm{Ber}(p)$, $Z=1$, $Z'=X$. Then
$\Delta_{\mathrm{sq}}=p(1-p)$ and $J=h(p)$, whose ratio tends to
zero as $p\downarrow0$. This is only a failure of a uniform linear
comparison; it is not a claim that no nonlinear comparison exists.



**Inherited domain:** 0<p<1, X=Y~Bernoulli(p), constant coarse representation, fine X, Brier=(Y-a)^2, natural entropy.

**All conjuncts and limits:** Explicit ratio p(1-p)/h(p)->0 refutes only a positive uniform linear coefficient, not every nonlinear comparison.

**Clarification:** The original statement is unchanged; interpret it with the complete inherited domain and every conjunction recorded here.

**Impact:** No proof credit and no parent closure transfer. All conjunctions must be discharged before this unchanged grouped record can close.

**Status:** pending; zero kernel credit.

## SRC-F06-info-markov-chain-extension

**Original SHA-256:** `bc6da8f68ce60de4d17c43ba698c2751924866e58ed0cff886925eec15a8506f`

**Original statement**

The same chain-rule conclusions hold for an explicitly specified joint
Markov degradation chain $Y-X-Z_T-\cdots-Z_0$. They need not hold for
arbitrary successive fitted representations.

**Inherited domain:** Standard Borel common joint law Y-X-Z_T-...-Z_0; finite target for log-risk equality, finite information where subtraction/telescoping requires it, bounded real target for squared endpoint bound.

**All conjuncts and limits:** The short hypothesis field is incomplete alone. Full referenced context is retained and must be normalized; marginal pairwise graphs do not imply the needed joint chain.

**Clarification:** The original statement is unchanged; interpret it with the complete inherited domain and every conjunction recorded here.

**Impact:** No proof credit and no parent closure transfer. All conjunctions must be discharged before this unchanged grouped record can close.

**Status:** pending; zero kernel credit.

## SRC-F06-info-reveal-forget-cycle

**Original SHA-256:** `f142d567a94ad47e65a601e6ee2e6b4dacc47e654d8045631bad0696da1e620a`

**Original statement**

arbitrary successive fitted representations. For example, take a balanced
binary $Y=X$ and alternate $Z_t=X$ at odd $t$ and a constant at even $t$,
starting with constant $Z_0$. Every odd transition contributes $\log2$
to $I(Y;Z_t\mid Z_{t-1})$; every even transition contributes zero.
Their sum grows without bound as the number of cycles grows, although
the final representation after any full cycle has no label information.
The omitted reverse conditional information accounts exactly for each
forgetting step. A cumulative transcript restores nesting, but describes
the information of that retained transcript, not automatically that of
the deployed network. None of these chain-rule facts controls optimizer
descent or charges finite-precision storage, feature-search computation,
or parameter updates.


**Inherited domain:** Balanced binary X=Y, Z_0 constant, odd Z_t=X and even Z_t constant on one probability space.

**All conjuncts and limits:** Odd forward gain log2, even zero, reverse forgetting cancellation, and zero final information after full cycles. Remove the leading sentence fragment only in a versioned presentation, not original evidence.

**Clarification:** The original statement is unchanged; interpret it with the complete inherited domain and every conjunction recorded here.

**Impact:** No proof credit and no parent closure transfer. All conjunctions must be discharged before this unchanged grouped record can close.

**Status:** pending; zero kernel credit.

## SRC-F06-info-common-history

**Original SHA-256:** `c7eeae855b2dfa46ed97b7efb88acd0f6c984492c52cd2086c8b53922a902295`

**Original statement**


For a learned sequence, a valid conditional version fixes one common
training history $H$ containing the randomness that specifies every
encoder, and uses a fresh evaluation sample independent of $H$.
Apply the preceding propositions under each conditional law given $H$,
then average. Conditioning separately on a growing $H_t$ at each stage
without accounting for the newly learned information is not the same
argument. In particular the randomness specifying the next encoder
must be conditioned on, or represented explicitly as part of the
observation, before applying a fixed-encoder Bayes comparison.


**Inherited domain:** One common H determines all encoders, standard conditional laws, fresh evaluation independent of H in the stated source version; each conditional law satisfies the relevant base theorem domain.

**All conjuncts and limits:** Conditional application and averaging require the appropriate measurable/integrable quantities; finite/bounded-target and Jensen qualifications cannot be dropped.

**Clarification:** The original statement is unchanged; interpret it with the complete inherited domain and every conjunction recorded here.

**Impact:** No proof credit and no parent closure transfer. All conjunctions must be discharged before this unchanged grouped record can close.

**Status:** pending; zero kernel credit.

## SRC-F06-memory-small-n-rank

**Original SHA-256:** `e2c6d0f18ae8a9633420630bef96bff41b74e054f502bab9aa15affd14ab1f27`

**Original statement**

\paragraph{Finite sample qualification.}
The sufficient threshold $n\ge D_0$ is not claimed to be the smallest
threshold. For general $n$, let
\[
 r_n=\max_z\rank DF_n(z).
\]
The same independent-minor argument and a local parameter slice imply
that every continuous universal summary has dimension at least $r_n$.
Moreover $r_n\le\min\{D,n(d+1)\}$ and storing the ordered raw data
uses $n(d+1)$ continuous coordinates. Thus a $D$ lower bound cannot
hold when $n(d+1)<D$. At $n=1$, for example, storing $(x,y)$ uses
only $d+1$ coordinates. These bounds do not determine the exact
minimum for every small $n$; a sharper small-$n$ classification can
involve the geometry of finite-atomic polynomial moment varieties.



**Inherited domain:** d,n>=1 fixed, actual polynomial F_n on unrestricted ordered real datasets, continuous universally sufficient summary, no uncharged side information.

**All conjuncts and limits:** Maximum rank, local minor/slice injection, r_n<=min(D,n(d+1)), and raw-data storage are retained; no exact small-n classification claimed.

**Clarification:** The original statement is unchanged; interpret it with the complete inherited domain and every conjunction recorded here.

**Impact:** No proof credit and no parent closure transfer. All conjunctions must be discharged before this unchanged grouped record can close.

**Status:** pending; zero kernel credit.

## SRC-F06-memory-as-to-pointwise

**Original SHA-256:** `5a2bcbe342f374ee0b220a07cbaa306eb06516babcf45f222decffa046b211c3`

**Original statement**

\paragraph{Quantifiers and model restrictions.}
The theorem assumes correctness at every dataset in the stated
unrestricted domain. It is not automatically a lower bound for data
on a fixed noiseless teacher manifold, for a discrete alphabet, or
for almost-sure correctness with an arbitrary discontinuous decoder.
Even topological full support of a sampling distribution does not turn
an almost-sure factorization through a discontinuous decoder into a
pointwise factorization. If both encoder and the finitely many
decoders in (M4) are continuous, equality almost surely under a
full-support law extends by continuity to every dataset, so the
theorem then applies. A fixed shared random seed also reduces to this
deterministic theorem only if that seed's map has universal correctness.



**Inherited domain:** Continuous encoder and finite fixed-query decoders, continuous polynomial true queries, almost-sure equality under a full-support dataset law; retain n threshold when invoking full D.

**All conjuncts and limits:** Full support alone and arbitrary fixed random seed do not suffice. For a seed reduction, its map must already be universally correct.

**Clarification:** The original statement is unchanged; interpret it with the complete inherited domain and every conjunction recorded here.

**Impact:** No proof credit and no parent closure transfer. All conjunctions must be discharged before this unchanged grouped record can close.

**Status:** pending; zero kernel credit.

## SRC-F06-memory-hamel-borel-encoding

**Original SHA-256:** `bfc69b90d77342036a073badf8d7275476dde6ef986735406c31fd01e536f276`

**Original statement**

\paragraph{Two models that must not be conflated.}
For equal-weight samples of a fixed size, arbitrary discontinuous
additive features do not satisfy the lower bound in the proposition.
Choose a Hamel basis of $\R$ over $\mathbb Q$ and assign each possible
record $z\in\R^{d+1}$ to a distinct basis element $b_z$; both sets
have cardinality continuum. The scalar sum $\sum_i b_{z_i}$ uniquely
specifies every multiplicity in the finite multiset, by rational
linear independence. Thus one additive exact real, together with the
known count, stores all empirical query information. This encoding is
not a continuous finite-precision algorithm. Its existence shows why
one cannot infer a lower bound from ``additive'' plus a nonlinear
decoder alone. Arbitrary-real-weight mixtures defeat this example
because real, rather than rational, linear relations are then allowed.
Likewise, without any encoder regularity, the cardinality equality
$|\R^D|=|\R|$ permits storing the whole moment vector in one ideal
real. Even measurability alone is not a replacement for continuity:
standard digit encodings can be made Borel measurable.
This discontinuous-sum loophole is established prior theory: see
Wagstaff et al., Theorem 3.2 and Supplement B.2\cite{wagstaff}.



**Inherited domain:** Fixed known finite count, real records, Hamel basis over Q with choice; integer multiplicities/equal weights. Borel coordinate encoding is general and need not be additive.

**All conjuncts and limits:** At least two constructions: nonmeasurable additive Hamel encoding and general one-real Borel encoding. Do not combine into a claimed measurable additive Hamel encoding.

**Clarification:** The original statement is unchanged; interpret it with the complete inherited domain and every conjunction recorded here.

**Impact:** No proof credit and no parent closure transfer. All conjunctions must be discharged before this unchanged grouped record can close.

**Status:** pending; zero kernel credit.

## SRC-F06-memory-affine-decoder

**Original SHA-256:** `067fc6e98d1aa92b62a8bb3ae849bdaf6f1affe77eed882fd5826e56a0658b86`

**Original statement**

If a decoder is required to be affine in the stored feature averages,
the span criterion and $D$ lower bound follow already from testing
single records (or a dataset consisting of $n$ copies of one record).
This is a different, stronger restriction on decoding.



**Inherited domain:** Decoder affine in stored feature averages, universal repeated-record datasets, constants included in span and actual canonical feature independence.

**All conjuncts and limits:** The span criterion and D bound are linked consequences, not a new unrestricted additive-summary lower bound.

**Clarification:** The original statement is unchanged; interpret it with the complete inherited domain and every conjunction recorded here.

**Impact:** No proof credit and no parent closure transfer. All conjunctions must be discharged before this unchanged grouped record can close.

**Status:** pending; zero kernel credit.

## SRC-F06-memory-unbounded-code

**Original SHA-256:** `59dc33dfce5cac3263d801945f778485fc8d67d03fd370f431b2ebd2e6ed3e50`

**Original statement**

The compact-family restriction makes a fixed positive absolute error
meaningful. If one instead required the same guarantee over all
unbounded real-valued datasets, already $G_z(0,0)=S_y$ has unbounded
range, so no finite-state code could have a finite uniform absolute
error. Such a global impossibility would not be a useful quantitative
precision bound.



**Inherited domain:** Fixed finite state set, fixed decoder at query (0,0), finite uniform absolute error, unrestricted real dataset domain, no free data-dependent side channel.

**All conjuncts and limits:** Finite decoded outputs cannot cover unbounded S_y. This deterministic uniform statement is not automatically a randomized expected-error theorem.

**Clarification:** The original statement is unchanged; interpret it with the complete inherited domain and every conjunction recorded here.

**Impact:** No proof credit and no parent closure transfer. All conjunctions must be discharged before this unchanged grouped record can close.

**Status:** pending; zero kernel credit.

## SRC-F06-memory-randomized-bits

**Original SHA-256:** `d995f079e35d6e2f7b372feb742a6d313fb66bebac39b22a3cb8482d85a7a372`

**Original statement**

This is a packing/pigeonhole theorem, not an invocation of Fano's
inequality without a probability model. It has an optional precise
randomized version. Draw the dataset uniformly from the constructed
$N$-point packing. A randomized $b$-bit encoding/decoding scheme with
shared randomness independent of the dataset and simultaneous
success probability at least $1-\delta$ on each dataset satisfies
\[
 b\ge\log_2N+\log_2(1-\delta).\tag{M8}
\]
Condition on all random coins: each state can be successful for at
most one packed dataset, so at most $2^b$ of the $N$ datasets
succeed; average this inequality over the coins. This also covers
private coins by revealing all of them as free shared randomness.
A per-query success guarantee is different from simultaneous
success for (M4), and requires its own union-bound adjustment.



**Inherited domain:** Uniform index on finite N-point packing; all coins independent of index; at most 2^b states; simultaneous finite-query success>=1-delta on every dataset, 0<=delta<1.

**All conjuncts and limits:** Condition on all coins, at most one success per state by 25epsilon/12epsilon separation, average and take logs. Per-query success must not substitute; free side information requires a common fixed slice.

**Clarification:** The original statement is unchanged; interpret it with the complete inherited domain and every conjunction recorded here.

**Impact:** No proof credit and no parent closure transfer. All conjunctions must be discharged before this unchanged grouped record can close.

**Status:** pending; zero kernel credit.

## SRC-F06-memory-quantized-upper

**Original SHA-256:** `fdcc7272d421345ed28855a0ef14ab5aec3d76eab814ab6d23be25d1330e91f7`

**Original statement**

For fixed $d,n$ and the resulting local scale $r$, (M7) gives
$D\log_2(1/\varepsilon)-O_{d,n,r}(1)$ as $\varepsilon\downarrow0$.
The proof does not give a dimension-uniform lower bound on $r$, a
Gaussian-prior rate-distortion function, or a practical fixed-precision
word count. The same compact family has a matching-order elementary
upper bound. For $\eta=\varepsilon/3$, use a grid on each canonical
coordinate interval of length $2r$ with
$J=1+\lceil2r/\eta\rceil$ values and spacing at most $\eta$.
Encoding the nearest grid vector has coordinate error at most $\eta$
and uses no more than
\[
 b_{\rm upper}=\left\lceil D\log_2\left(
                   1+\left\lceil\frac{6r}{\varepsilon}\right\rceil
                              \right)\right\rceil
 \tag{M9}
\]
bits. In (M1)--(M3), the errors in $S_y$, $\overline H$, and $K$ are
at most $\eta$, $\eta$, and $3\eta$; hence every query in (M4) has
error at most $3\eta\le\varepsilon$. The grid vector need not
itself be a realizable empirical moment vector for this decoder to
work. If $S_y$ is supplied exactly, quantize only the $D_0$ input
moment coordinates and replace $D$ by $D_0$ in (M9). Thus on the
specified compact family, the lower and upper bounds have matching
$D\log_2(1/\varepsilon)$ leading order for fixed $d,n,r$.



**Inherited domain:** d>=1,n>=D0 and the particular realizable compact cube/section, fixed r>0, epsilon>0, simultaneous p+2 query metric; known count and declared side-information model.

**All conjuncts and limits:** Grid cardinality, coordinate error, tensor/query error, optional exact S_y and epsilon->0 leading order all remain; no dimension-uniform r or all-query accuracy claim.

**Clarification:** The original statement is unchanged; interpret it with the complete inherited domain and every conjunction recorded here.

**Impact:** No proof credit and no parent closure transfer. All conjunctions must be discharged before this unchanged grouped record can close.

**Status:** pending; zero kernel credit.

## SRC-F06-memory-fourth-collision

**Original SHA-256:** `3d03be3d7bf53b4ca628bd85e2ad535528baccce22c6fdf4179fa3014a5221a3`

**Original statement**

\paragraph{The missing fourth moment is operational.}
For $d=1,n=2$ and both labels zero, take dataset A with $x=(-1,1)$
and dataset B with $x=(0,\sqrt2)$. Both have $S_y=0$ and
$M_2=1$ (equivalently $\overline H=0$). Dataset A has
$\langle H^2\rangle=0$, whereas dataset B has
$\langle H^2\rangle=1$. At $B=1,c=0$, their exact query values
are $0$ and $-1/2$. Thus even $S_y$ together with the empirical
second moment cannot answer all residual queries. Replicating each
record equally gives the same collision at any even sample size.



**Inherited domain:** d=1,n=2, labels0, inputs(-1,1) versus(0,sqrt2); H=x^2-1 and source half-factor in G.

**All conjuncts and limits:** S_y=0,M2=1; mean H^2=0 versus1; G(1,0)=0 versus-1/2; equal replication only establishes even sample sizes.

**Clarification:** The original statement is unchanged; interpret it with the complete inherited domain and every conjunction recorded here.

**Impact:** No proof credit and no parent closure transfer. All conjunctions must be discharged before this unchanged grouped record can close.

**Status:** pending; zero kernel credit.

## SRC-F06-memory-expanded-output

**Original SHA-256:** `da02d0571187139caa00547e45f75d681c1c1b418ce4bfd164d316a3932dbe3e`

**Original statement**

\paragraph{Changing the requested output changes the target dimension.}
The matrix query $G(B,c)$ does not contain $\langle y\rangle$ or
$\langle y^2\rangle$. To reproduce the intercept gradient as well,
store $\langle y\rangle$, one more independent coordinate:
\[
 \langle y-q_B-c\rangle
 =\langle y\rangle-\langle B,\overline H\rangle-c.
\]
To reproduce the entire squared empirical loss, add
$\langle y^2\rangle$ too. The corresponding unrestricted moment
dimensions are $D+1$ and $D+2$. Exact matrix gradient queries
therefore do not alone reproduce factor Adam with its chosen
minibatches, replay selection, coordinatewise states, and clipping.



**Inherited domain:** Unrestricted real x,y, source canonical moments, affine feature-space dimension; gradient/loss for all B,c; fixed-n topological bounds need their own rank threshold.

**All conjuncts and limits:** Adding E[y] and E[y^2] gives D+1 and D+2 affine moments. It does not by itself reconstruct minibatches/Adam/replay or claim all small-n continuous lower bounds.

**Clarification:** The original statement is unchanged; interpret it with the complete inherited domain and every conjunction recorded here.

**Impact:** No proof credit and no parent closure transfer. All conjunctions must be discharged before this unchanged grouped record can close.

**Status:** pending; zero kernel credit.

## SRC-F06-memory-no-intercept

**Original SHA-256:** `06d2064f69a107677b9c9c81524bbbcaaf98966f938c5e223f872688b1710894`

**Original statement**

\paragraph{Removing the intercept is dimension dependent.}
One must not simply subtract $p$ coordinates when restricting queries
to $c=0$. For $d\ge3$, the centered Gram moments already determine
$\overline H$. The pointwise rank-one identities of $H+I$ imply
\begin{align*}
 \langle H_{ii}+H_{jj}\rangle
    &=\langle H_{ij}^2-H_{ii}H_{jj}\rangle-1
            &&(i\ne j),\\
 \langle H_{jk}\rangle
    &=\langle H_{ij}H_{ik}-H_{ii}H_{jk}\rangle
            &&(i,j,k\text{ distinct}).
\end{align*}
Three pairwise diagonal sums recover each diagonal entry, and the
second identity recovers each off-diagonal entry. Thus for $d\ge3$
the dimension remains $D$ even without $c$. For $d=1$, the only
input query coefficient is $\langle H^2\rangle$, so the total affine
moment dimension is two including $S_y$. For $d=2$, the six distinct
Gram polynomials are independent modulo constants: their degree-four
leading terms force all coefficients to vanish except possibly a
multiple of $H_{11}H_{22}-H_{12}^2$, and its degree-two part is
nonzero. Hence the total is $6+p=9$, compared with $D=11$ when all
intercepts are queried. These are affine moment-space counts; the
finite-$n$ qualifications still apply.



**Inherited domain:** d>=1 integer; H=xx^T-I, all symmetric B, unrestricted real domain; positive finite n; distinguish affine feature dimension from attainable fixed-n image dimension.

**All conjuncts and limits:** Retain d>=3 rank-one identities and D count, d=1 count2, d=2 count9. All dimension branches and polynomial independence must close before the grouped record closes.

**Clarification:** The original statement is unchanged; interpret it with the complete inherited domain and every conjunction recorded here.

**Impact:** No proof credit and no parent closure transfer. All conjunctions must be discharged before this unchanged grouped record can close.

**Status:** pending; zero kernel credit.

## SRC-HIST-main-kl-hellinger

**Original SHA-256:** `b834b6c4f43b736a87c2f1f351b344c04b7b34450b15843996664586b524e9a6`

**Original statement**

For probability vectors $P,Q$ with $P_j\le M Q_j$ for every coordinate,
where $M\ge1$, define
$\He^2(P,Q)=\sum_j(\sqrt{P_j}-\sqrt{Q_j})^2$. Then
\begin{equation}
 \He^2(P,Q)\le\KL(P\Vert Q)
       \le(2+\log M)\He^2(P,Q).
 \label{eq:kl-he}
\end{equation}


**Inherited domain:** Finite normalized P,Q, M>=1, coordinate P<=M Q; common zeros contribute0 with continuous xlogx/support conventions.

**All conjuncts and limits:** Both lower and upper comparisons comprise the record. Existing lower comparison cannot close the upper logarithmic factor or the historical proof route.

**Clarification:** The original statement is unchanged; interpret it with the complete inherited domain and every conjunction recorded here.

**Impact:** No proof credit and no parent closure transfer. All conjunctions must be discharged before this unchanged grouped record can close.

**Status:** pending; zero kernel credit.

## SRC-HIST-main-five-hierarchy

**Original SHA-256:** `d31d2b8f4da6a21174578097ec771166354a7b0533b5496a2376bffedc99eaa4`

**Original statement**

It remains to construct a five-approximate Euclidean hierarchy on four
weighted points; their dimension is immaterial. Choose a pair $(i,j)$ of
minimum pair cost
\[
 s_* = \min_{i<j}\frac{p_i p_j}{p_i+p_j}\|v_i-v_j\|^2,
\]
and merge it at level three, which is optimal for $V_3^*$.
For a cluster $C$ of $m$ points and total mass $W$, its squared error is
\[
 V(C)=\frac1W\sum_{i<j\in C}p_i p_j\|v_i-v_j\|^2
 \ge\frac{s_*}{W}\sum_{i<j\in C}(p_i+p_j)=(m-1)s_*.
\]
Consequently $V_2^*\ge2s_*$. If an optimal two-cell partition contains
the chosen pair in one cell, it already coarsens the three-cell partition.
Otherwise move the lighter point of the pair, say $p_i\le p_j$, into
$j$'s optimal cell. Using that cell's old centroid $b$ as a candidate
centroid bounds the new cost by
\begin{align*}
 V_2^*+p_i\|v_i-b\|^2
 &\le V_2^*+2p_i\|v_i-v_j\|^2+2p_i\|v_j-b\|^2\\
 &\le3V_2^*+4s_*\le5V_2^*.
\end{align*}
The term removed from $i$'s old cell was nonnegative and was dropped.
We used $p_i\le2p_ip_j/(p_i+p_j)$ and
$p_i\|v_j-b\|^2\le p_j\|v_j-b\|^2\le V_2^*$.
Reoptimizing centroids can only decrease the cost. The resulting cells are
unions of the three chosen cells. If moving $i$ emptied its old cell,
there is one cell; split it into two unions of the three cells, which
again cannot increase squared error. This proves the simultaneous factors
five and one for $V$.


**Inherited domain:** Exactly four weighted Euclidean points, positive weights, actual squared-centroid distortion, exact2/3 budgets and refinement; zero optimum included; no unit-vector restriction needed for this subargument.

**All conjuncts and limits:** Minimum-pair optimality, cluster lower bound, lighter-point move and empty-cell repair are retained. Conclude simultaneous V3=V3* and V2<=5V2*, not arbitrary dictionary compression.

**Clarification:** The original statement is unchanged; interpret it with the complete inherited domain and every conjunction recorded here.

**Impact:** No proof credit and no parent closure transfer. All conjunctions must be discharged before this unchanged grouped record can close.

**Status:** pending; zero kernel credit.
