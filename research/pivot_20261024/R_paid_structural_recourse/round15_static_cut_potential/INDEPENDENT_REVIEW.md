# R15 sole independent formal review

Task: P09-R15-STATIC-CUT-POTENTIAL.
Reviewer: `/root/r15_unique_formal_review`, the sole non-author formal reviewer. I did not participate in author derivation, did not delegate this review, and did not conduct a second formal review.
Review completed on 2026-10-28 UTC; final clock observation before report preparation: 12:35:55 UTC.

**Verdict: PASS for the expressly claimed STRICT PARTIAL scope.**

All three new claims pass analytic review. Required scientific corrections: **0**. Required formula-range/typesetting corrections: **0**. Required metadata corrections: **0**. This verdict does not establish either unrestricted endpoint: a universal absolute static constant remains unproved, and no divergent all-exact-optimum/all-pivot finite family has been established. The general actual-path square-root endpoint also remains unresolved.

This is the first and sole formal report. Preserve its original bytes unchanged. Any later proposed edit requires prior notice to the root coordinator and preservation of this original report; an administrative completion update elsewhere is not another formal review.

## 1. Scope, inputs, and integrity

I checked live `research/continuous_20261012/STOP.json` before work; it was absent. It was checked again immediately before this report write and remained absent.

I independently verified every one of the 15 actual archived payloads in `REVIEW_INPUT_BASELINES.json`: strict Base64 decoding, declared byte length, SHA-256, and byte-for-byte equality with its corresponding live file. The check passed both before analytic review and again immediately before writing this report. The archive itself has SHA-256:

`26d25ef711f77ec9c5a7157dfb287ff1820d910a57153a01de492c3b0bcef4f2`.

The three payloads in `AUTHOR_FIRST_WRITE_BASELINES.json` also have valid archived bytes/lengths/hashes and remain identical to the live author files. The first-write archive is itself among the 15 bound review inputs, with SHA-256 `5e27f8a80c4418ec6bac8578f1d6c346779b5e839a25f8e669f5ab991a7ba7c9`.

I read the five frozen inputs, THEORY, RESULT_ZH, FAILED, all three scientific author appendices, STATUS, RESOURCE_LEDGER, SOURCE_BINDINGS, and the first-write archive metadata/payload bindings. The only prior scientific files consulted were the three declared R14 bindings: COORDINATOR_ACCEPTANCE, bounded THEORY Sections 3–5, and AUTHOR_REVERSE_REDUCTION. Their complete byte lengths and hashes match SOURCE_BINDINGS before review completion. R14 is used as an accepted dependency and is not formally re-reviewed here. The new R15 scientific proofs do not depend on an unreviewed older assertion or an exploratory high-rate claim.

The review-input STATUS and ledger correctly represent the pre-review snapshot, including zero reviews started. Updating those completion fields after this report is routine administration, not a correction to the archived scientific package. The original snapshot must remain preserved.

## 2. Exact all-pivot geometry: PASS

For a fixed continuous partition, the contribution of a nonpivot atom i is counted exactly by the cuts before i when i<p, or at/after i when i>p. This proves

\[
\Phi_p(P)=\sum_{i<p}(r_i-1)m_i+\sum_{i>p}(k-r_i)m_i.
\]

The mass-coordinate interpretation is distance from a cut coordinate to the entire pivot-atom interval `[t_(p−1),t_p]`. It therefore retains the full atomic exclusion in the frozen definition.

For `w_j=min(j−1,k−j)` and `r=floor((k−1)/2)`, summing the ordered-cut distances about a median assigns gap q_j the coefficient w_j. Counting the nested central blocks gives the same coefficient. Consequently both displayed identities for B(P), including the point-median and nested-central-mass representations, are exact for odd and even k.

Subtracting B(P) from the atom formula gives, on the two sides of p, exactly

\[
(r_i-1)-w_{r_i}=\beta_{r_i},\qquad
(k-r_i)-w_{r_i}=\alpha_{r_i}.
\]

The omitted pivot term is `−w_(r_p)m_p`, proving `Phi_p=B−S_p` with precisely the stated E and S. The prefix formula and both adjacent-pivot difference formulas in AUTHOR_GEOMETRY follow directly, including a crossing of a partition cut. Thus every minimizing pivot is exactly a score maximizer; no unsupported restriction to central pivots is used for general masses.

The upper score bound is `max_p S_p≤r m_max`. For odd k, every atom in the central cell has E=0 and w=r. For even k, the two atoms adjacent to the central cut have E=0 and w=r. These supply `max_p S_p≥r m_min`. Nonnegativity of Phi gives the stated fixed-partition bracket. Applying its lower inequality to every exact optimum, and its upper inequality to an optimizer attaining B_k, gives

\[
\max(0,B_k-rm_{\max})\le A_k\le B_k-rm_{\min}.
\]

For equal masses the maximum score is r/N, so `A_k=B_k−r/N`. Equality in the score requires w=r and E=0. This gives all central-cell atoms for odd k and precisely the two central-cut neighbors for even k. At k=2, w=r=B=0 for both cells, but E=0 still forces the pivot to be one of the two neighbors of the only cut; hence the complete minimizer statement and A_2=0 both remain correct. The conditional future counterexample certificate also follows from this bracket; it is not misrepresented as an achieved divergent construction.

## 3. Independent two-band bound: PASS

Assume the stated support `[a,2a] union [1−2b,1−b]`, with independent `0<a,b≤1/4`. The bands are ordered and meet only if both reach 1/2. Strict posterior order permits at most one shared atom; assigning it once preserves an ordered partition. Empty bands cause no difficulty.

For any continuous k-cell partition, the chosen central pivot in the odd case, or the last atom of the left central cell in the even case, makes every nonpivot coefficient at most `r=floor((k−1)/2)`. Thus A_k≤r≤n, where n=floor(k/2)≥1, without using the comparator's cuts as an exact optimum.

On the left band, `−h''≤1/[a(1−a)]≤4/(3a)`; reflection proves the right-band estimate. Taylor's bound around a cell mean and variance at most one quarter of squared interval width give a cell gap at most `mass·L·width²/8`. Dividing each band into n equal posterior bins therefore produces an original feasible at-most-k partition with total gap at most

\[
W/(6n^2),\qquad W=M_La+M_Rb>0.
\]

Every nonempty bin is a continuous cell of original atoms. Unused bins and a capacity smaller than k are valid under the original at-most definition. Only the original unrestricted optimum inequality `U_k≤R(Q)` is used; Q need not be exact optimal.

Monotonicity and reflection of entropy imply `H0≥M_L h(a)+M_R h(b)`. The exact logarithmic bound `log 2≥2/3` gives `h(a)≥a log 4≥4a/3` and likewise for b. Hence `H0≥4W/3`, with every original intrinsic entropy retained. Combining the three inequalities proves

\[
A_k^2(U_k-H_0)\le n^2 W/(6n^2)\le H_0/8.
\]

The constant is independent of all masses, both scales, N and k. The proof covers k=2, arbitrarily small H0, either empty band, and the possible shared atom. It does not extend to arbitrarily many endpoint scales, and the package explicitly preserves that restriction.

## 4. Finite linear calibration and all minima: PASS

For every integer k≥8, the source `N=k²`, `m_i=1/N`, `a=1/1000`, and `x_i=1/2+a(i−(N+1)/2)/N` satisfies every frozen source and capacity requirement. The posterior interval lies strictly inside `((1−a)/2,(1+a)/2)`.

The curvature bounds `4≤−h''≤4/(1−a²)` hold on the whole actual range, including every cell mean. Taylor expansion about each mean cancels its linear term. For n consecutive equally spaced atoms, the exact unnormalized variance is

\[
\sum_{i\in C}m_i(x_i-\bar x_C)^2
= a^2 n(n^2-1)/(12N^3).
\]

Summing the resulting gap bounds yields exactly the stated cubic-mass sandwich with correction `−N^(−2)`. That finite correction is retained; no continuum substitution or removal of intrinsic entropy occurs.

The frozen continuous-exact-representative premise permits the lower sandwich to be applied to the original unrestricted U_k. Jensen's cube inequality gives `sum p_j³≥k^(−2)`. The equal grid is an original feasible comparator because k divides N. Thus

\[
a^2/(8k^2)\le U_k-H_0\le a^2/(3k^2).
\]

The lower simplification uses `1−k^(−2)≥3/4`; the upper uses `1/(1−a²)≤2`. Both hold throughout the claimed range.

For an arbitrary member P of O_k, comparing its lower gap bound with the equal-grid upper bound gives

\[
\Delta\le\frac{a^2}{1-a^2}(k^{-2}-N^{-2})\le2a^2/k^2.
\]

Expansion with `sum(p_j−1/k)=0` verifies exactly

\[
\Delta=\sum_j(p_j-1/k)^2(p_j+2/k).
\]

Therefore `sum(p_j−1/k)²≤a²/k`. Each prefix cut displacement is a prefix sum of these errors; Cauchy–Schwarz yields the stated `D(P)≤ak`. This step uses exact optimality for every P and never assumes that the equal grid is itself optimal or unique.

For every original pivot q, the uniform-mass interval formula implies `phi_q(c_j)≥|c_j/N−q/N|−1/N`. Triangle inequality then subtracts at most D(P) and `(k−1)/N`. The ordered point-median sum is exactly `floor((k−1)²/4)/k`. For even k it equals `(k−2)/4`; for odd k it exceeds that quantity by `1/(4k)`. Consequently

\[
\Phi_q(P)\ge(k-2)/4-ak-1/k\ge k/8.
\]

The final inequality follows analytically from `k(1/8−a)≥1−8/1000>5/8≥1/2+1/k` for k≥8. Because both P and q were arbitrary, this gives A_k≥k/8 after both finite minima.

For the other direction, each cut contributes `(N−2)/N` to `Phi_1+Phi_N`, yielding A_k<k/2. The original entropy obeys `H0≤log 2<1` and, by the entropy chord on `[1/4,3/4]`, `H0≥1/4`. These combine with the risk sandwich to prove exactly

\[
\frac{a^2}{512}\le
\frac{A_k^2(U_k-H_0)}{H_0}\le\frac{a^2}{3}.
\]

The lower bound is uniform over every exact continuous representative and every original pivot. The upper bound is also valid for the same all-minimized quantity. This is a bounded nonzero finite calibration, with no divergence and no actual-movement lower bound.

## 5. Original-risk semantics and physical application

Throughout, U_k remains the optimum over all original, possibly noncontinuous, at-most-k partitions. O_k is the accepted set of exact continuous representatives of that same optimum, not a replacement objective. Strictly distinct posteriors and k<N make the intrinsic gap positive. No approximate partition replaces an exact candidate, and no current-cell entropy is substituted for H0.

The accepted R14 relation is used with its actual subtraction terms:

\[
M_{\rm prefix}=\Phi_p(P_k)-\Phi_p(P_2)
-\sum_{\rm births}\phi_p(b_{\rm birth})\le\Phi_p(P_k).
\]

On the two-band subclass, at a stopping capacity with `U_k−H0>epsilon H0`, the proved C0=1/8 gives `A_k≤1/sqrt(8 epsilon)`. The accepted complete-path construction adds at most 1/2, and therefore satisfies the displayed looser bound `(1+1/sqrt 8)epsilon^(−1/2)`. The already-near-intrinsic initial case and the terminal stopping case are covered by the accepted reduction. No general source class is inferred.

The package retains the original once-free qualified P2, all output TOTAL risks, original new-stage U_K at all subsequent service states, one real S per stage, adjacent real E transactions, permanent token identities, repeated-crossing charges, closed transactions and required buffer residence. It imposes neither a new transient ceiling nor a J bound. R14's reduction is explicitly an accepted dependency, not a new R15 theorem. The static calibration cannot lower-bound actual mass because initial and birth potentials remain subtracted.

## 6. Corrections, resources, and disposition

No required scientific, displayed-domain/typesetting, or metadata correction was found. Failed routes remain identified as exploratory or unsuccessful; they are not promoted into impossibility theorems. The earlier cell-rank description and abandoned Fisher-flat route are preserved as author development, with all first-write files unchanged.

This review used file reads, administrative byte/Base64/hash operations, and analytic proof checking. Scientific source or pivot evaluations, numerical experiments, candidate enumeration, parameter scans, sampling, simulation, training, external search, installation, paid operations, uploads, physical execution, and messages to other user chats: all zero. Source access, optimization, exact comparisons, precision, pivot selection, route selection, refitting, reporting, token records, route writes, logs and storage remain separate costs.

I wrote only this `INDEPENDENT_REVIEW.md` in the current round. No frozen input, author file, prior delivery, global file or other chat was modified. No successor was opened. The result is ready for the coordinator's bounded acceptance and administrative final manifest/validation, retaining the strict partial classification.

## 7. Exact reviewed bindings

All rows below passed actual-payload and live-file equality both before review and immediately before this report write.

| Review input | Bytes | SHA-256 |
|---|---:|---|
| `AUTHOR_COUNTEREXAMPLE.md` | 11395 | `dd680079a8e2fb59cc6b97a2e1cef4b0e93d8361180ba2e3a51b40a367af2a47` |
| `AUTHOR_FIRST_WRITE_BASELINES.json` | 42787 | `5e27f8a80c4418ec6bac8578f1d6c346779b5e839a25f8e669f5ab991a7ba7c9` |
| `AUTHOR_GEOMETRY.md` | 8731 | `d3635c6315002cfa5d5b60f84f8df7da2af9900e979135f0c2d62160e01b1761` |
| `AUTHOR_STATIC_UPPER.md` | 11416 | `a3e67f53b8519c5ce84572b478860ef1676b6dcb0f000c7b98cad08ee383727b` |
| `DISPATCH.json` | 1634 | `031c07e086cd31c7b3ff410a3aa8b145298be8ed5efd9a2ec31761fe8d99d130` |
| `DISPATCH_MESSAGE.md` | 1901 | `47a0f4146f693ea77fcecd7d503ef7e61576e6acf6ff0c389384d9602f20dc59` |
| `FAILED.md` | 3830 | `1278a77798d4438a38e337907bd89f7d9e7006ae4397fed61cc48ffe2b14eede` |
| `OPERATION_PROTOCOL.md` | 2388 | `beb4fc8233e62ff341223c3db778985039abbd30c21c4b4bc3080c1324f9a6b7` |
| `QUALITY_ADDENDUM.md` | 1006 | `3c21d2a20c4ec9dfd02b56950cfa48c55ccdb2334a5ab45a469833870f2f1f2b` |
| `QUESTION.md` | 5960 | `92a58fff808ea8561b0ed16b84f59f49a79068406f5aca4b0b9e80833f5582a0` |
| `RESOURCE_LEDGER.json` | 3789 | `69687e3fbd9f345ef67b6704c2d03e27cae34c8dc3b7ebf0ecf985f1d4fd7408` |
| `RESULT_ZH.md` | 1941 | `9fa9fafcbf3c1fe06db389d2a80713ee1d8456fbdd1790609b608f1fa4b25f63` |
| `SOURCE_BINDINGS.json` | 1394 | `5753c1a177270697858c755a2d9ebd1412ed62bd88bd890c642b3a02a6202d9c` |
| `STATUS.json` | 2396 | `31244421f01f21bfe4c733076064db4e775cd1dd1ec8ac2255df084212a2c831` |
| `THEORY.md` | 14124 | `1dd99795ec6adc1c0036754016cd659943eef10873a6669095e753abb4eb13b3` |

Prior accepted source bindings, each checked against live bytes:

| Source | Bytes | SHA-256 |
|---|---:|---|
| `research/pivot_20261024/R_paid_structural_recourse/round14_inverse_sqrt_accuracy_mass/COORDINATOR_ACCEPTANCE.md` | 2151 | `78bf1a52e9a8e4ab598e373fbdefcf714a17b7d8f397a91711f8e208db8fbb5e` |
| `research/pivot_20261024/R_paid_structural_recourse/round14_inverse_sqrt_accuracy_mass/THEORY.md` | 18733 | `bf76a6dd7fac4613892b59b93f99b80ac16c31f1cabdf0454ce6c8888feff1b0` |
| `research/pivot_20261024/R_paid_structural_recourse/round14_inverse_sqrt_accuracy_mass/AUTHOR_REVERSE_REDUCTION.md` | 7957 | `6e99477c4a6801e7a847e7184e3ec377dfaa4dcf18f6727219ac3b0e6740f1b7` |
