# Sole independent formal review — P09-R16-QUARTER-POWER-ACCURACY-MASS

**Verdict: PASS, strictly for the partial scope stated below.**

This is the immutable original report of the one authorized non-author formal reviewer, agent `/root/r16_unique_formal_review`. I did not participate in the derivation, author discussions, candidate selection, or manuscript preparation. I did not edit any scientific input, frozen input, prior delivery, or global control file; I did not delegate another review. My only written deliverable is this report. This is one formal review, not a continuation or replacement of an earlier review.

Review completed at UTC: 2026-10-28T13:24:28.691061+00:00.

## 1. Decision and exact certified scope

The submitted claim set is sound within its expressly restricted scope. No scientific, formula-scope, editorial, or metadata correction is required. No issue IDs are opened.

The following are admitted:

1. **Theorem A:** for the stated equal-mass finite Fisher-flat sources, for every `0 < epsilon <= 1/2`, every `0 < a <= 1/10`, the specified least dyadic `L >= epsilon^(-1/4)`, and every positive integer multiple `N` of `L^2(2L)!`, there exists one attained finite complete history in the original `F_(1+epsilon)` with `M < 4 epsilon^(-1/4)`, exactly `N-3` S actions, and `W <= K`. Its one chosen free initial P2 and every output through N-1 qualify.
2. **Corollary B:** on the same actual enlarged sources `N_T = T^2 T! L_T^2(2L_T)!`, with integer `T >= 4`, `a=10^-3` and `epsilon_T=10^-12 T^-4`, the allowed class is nonempty and its full-history infimum obeys `epsilon_T^(-1/4)/16000 <= inf M < 4 epsilon_T^(-1/4)`. The lower half is a valid consequence of accepted R14, not a new stronger lower theorem. Consequently the normalized infimum lies between `1/16000` and `4` on this family.
3. **Proposition C:** the explicit finite family indexed by integer `s >= 2` has a qualifying consecutive-output stage whose actual cost is below `1/(4s)`, at capacities asymptotically above the quarter-power and below the third-power scales. The specified stage embeds in a complete qualifying history. This certifies no small bound for the mass of the rest of that history.
4. **Auxiliary author results:** the exact finite local transport minimum, the cubic surrogate identities and inequalities, the conditional positive-block error-budget minimization, and the continuous probability-density inequality in AUTHOR_MULTISCALE_DYNAMICS.md are valid with their stated diagnostic/conditional interpretation. They are not arbitrary-source finite-history modules.

The frozen arbitrary-source positive endpoint is **not proved**. The frozen negative endpoint requiring divergent normalized infimum over every qualified initial state and complete history is **not proved**. General square-root complete-path and general static-potential questions remain open. No external originality, efficient algorithm, finite-precision cost guarantee, neural-training result, or full-project certification follows from this review.

## 2. Review ordering, provenance, and immutable input binding

I first checked that the live `research/continuous_20261012/STOP.json` was absent. I then read the five frozen files in the dispatch, before reading scientific content. I next verified the actual Base64 payloads of REVIEW_INPUT_BASELINES.json against all current inputs: decoding succeeded, every saved length and SHA-256 matched, and every decoded payload was byte-identical to the corresponding current file. All 15 checks succeeded before scientific-package reading.

The archive SHA-256 is:

`84ea7ba4215149c4f41b6106b1c86a82ce1ed0ec292283c333e4b19f0baec9a8`

It records capture at `2026-10-28T13:15:56.840524+00:00` and zero formal reviews before capture. AUTHOR_FIRST_WRITE_BASELINES.json contains three actual Base64 author preimages. All three decoded lengths and hashes match their records, and all three remain byte-identical to the reviewed author files. Thus this review does not rely on reconstructed preimages or hashes alone.

I read THEORY.md, all three author files, FAILED.md, RESULT_ZH.md, RESOURCE_LEDGER.json, STATUS.json, and SOURCE_BINDINGS.json in full. The 15 exact reviewed inputs are:

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| AUTHOR_FIRST_WRITE_BASELINES.json | 62572 | `e63b3d78be59c979834c48a20e0eaadf8f2b122658ba0f2b836dbb4abed7c8ce` |
| AUTHOR_JOINT_PATH_UPPER.md | 19209 | `4222c4a5d07e0134a29c0182b6d3d8cb7408681d1fa564a7603bb1cdce6969ed` |
| AUTHOR_MULTISCALE_DYNAMICS.md | 12363 | `25490fbfc1d3c1c705facf8381488af636dffa3258bedd0f84db2056e9401b2b` |
| AUTHOR_STRONGER_LOWER.md | 14596 | `1e2b9fe600957e8dda4933d0f7fc852c0d34be0fa1bf470df674e79366bd087e` |
| DISPATCH.json | 1945 | `47fc9f0102abb7671df83efed25a8c4b3a615158a6c9dddeafccb5ae31b1b18e` |
| DISPATCH_MESSAGE.md | 2174 | `6acca03137aa6ffa68810f76127fabbe9731a1ff2b960d4a78944b73a6d42bcb` |
| FAILED.md | 4379 | `a95e7358eeaceb2ef9913c317b2553e1f7b66a922cc69536e7397a3f06f58bf2` |
| OPERATION_PROTOCOL.md | 2388 | `beb4fc8233e62ff341223c3db778985039abbd30c21c4b4bc3080c1324f9a6b7` |
| QUALITY_ADDENDUM.md | 1006 | `3c21d2a20c4ec9dfd02b56950cfa48c55ccdb2334a5ab45a469833870f2f1f2b` |
| QUESTION.md | 4589 | `ad8d0d73f5956eb95535a7f358701b9ee6357255e57cd89090d05515d08b450b` |
| RESOURCE_LEDGER.json | 2766 | `19cb9101a64b084742b986ed9585c5d2a2111c74cfb412d4d6b0ff95bcc3e912` |
| RESULT_ZH.md | 2484 | `8cf879286bae0890d20cf8b815f2bc0cf78499cb94ce5dcef16818d9284f7f3c` |
| SOURCE_BINDINGS.json | 3508 | `3920b07413a736f8573c0546c9b34743ae75800b5f960220b7518b775c963f1c` |
| STATUS.json | 2484 | `bff1c2a6d90475bf062c92bf8923d6055dd0a5934c7d0a2bba5bc4d28b8cf812` |
| THEORY.md | 15732 | `73be384dfcc4feddde894d6632ba79d6c6492fae6c0a1aed58b8e9fec75d5103` |

All ten SOURCE_BINDINGS.json file lengths and hashes also match their actual current bytes. Substantive dependency reading was bounded to the accepted R6 fixed-current exact-target interface (THEORY.md Sections 1–5), the R14 finite Fisher-flat estimate and all-qualified-output lower mechanism (AUTHOR_LOWER_GEOMETRY.md Sections 2–5), and the R14/R15 coordinator acceptance records for the accepted scope. The remaining source entries were verified as bindings; their background or failed-candidate roles were not promoted to new theorem dependencies.

This is not a second formal review of R6, R14, R15, or another old delivery. Their accepted interfaces are dependencies. This review checks that the R16 invocation has the correct parameters, quantifiers, finite-source interpretation, and scope. No unreviewed prior claim is adopted as a theorem.

The STOP absence and all 15 current/saved equalities, all three first-write equalities, and all ten source bindings were checked again immediately before this report's exclusive first write. The report did not previously exist. The original review inputs must continue to be identified by the archive above; later administrative completion records are different versions, not the reviewed preimages.

## 3. Original benchmark, finite risks, and source validity

The source construction has positive masses summing to one and strictly increasing interior posteriors: `a > 0`, the t coordinates are strictly increasing in `(-1/2,1/2)`, and the sine is strictly increasing on the relevant argument range. The dyadic rule gives `L >= 2`, so the divisibility assumption supplies more than the required five atoms.

The use of an interval representative for the **original unrestricted at-most-k** optimum is legitimate. Fixed-report Bernoulli cross-entropy is affine in the posterior, with slopes ordered by report; minimizing assignments can therefore be made contiguous and then refitted. The finite at-most problem has an optimizer. Strict entropy concavity and distinct posteriors allow a strictly improving split whenever fewer than k cells are used and k is at most N. Thus the original optimum has an exact-k interval representative. The proof does not replace it with a constrained block optimum, an optimum of a compressed source, or the optimum of a selected strategy.

The accepted finite estimate is used on precisely the family and parameter range for which it was established:

`|R_N(P) - H_c - (a^2/6) sum p_j^3| <= a^4 sum p_j^5 + a^4/(4N^2)`.

The amplitude range includes all `a <= 1/10`; the bound is uniform in cell position, length, and finite N. The t-intervals associated with atom cells have exactly the finite cell masses. The midpoint remainder is retained, including after N is enlarged. This is not a limiting-source assertion.

I checked the new comparison algebra. With `b=1/k`, the exact identity

`Delta = sum (p_j-b)^2(p_j+2b) = sum p_j^3 - b^2`

and `sum p_j^5 <= 4 Delta + 2b^4` give the claimed original lower bound after using `a^2/6 - 4a^4 >= 0`. H_c cancels only in comparisons; no risk definition or denominator is changed. Actual internal entropy H0 is retained, and all actual posteriors lie in `[2/5,3/5]`, so the stated coarse `U_k >= H0 >= 2/5` is valid.

For the balanced B-block partitions, the cancellation of the linear Taylor term for `z^(-2)`, variance at most `1/4`, and `k/B < 2q` give `Delta <= 12B^2/k^4`. The maximum mass bound `p <= 2/k` gives `sum p^5 <= 16/k^4`. Combining these with the original optimum lower bound gives exactly the stated `2a^2B^2/k^4 + 18a^4/k^4 + 2 eta`. These estimates do not assume the equal grids are Shannon optima.

## 4. One actual path: integer arithmetic, every capacity, and charges

For epoch j, `k_j=L2^j`, `B_j=4^j`, and each block initially has `L/2^j` cells. Incrementing one block of minimum count preserves balanced counts at every integer capacity. At the endpoint every old block has `2L/2^j` cells. For `0 <= j <= d-1` this count is divisible by four. The quarter-block interfaces are consequently already present physical tokens; reinterpreting them as block interfaces changes only grouping. No physical S, E, merge, reset, deletion, candidate-cell allocation, or token relabeling occurs there.

Every required grid cut is available on the actual atom lattice: `B_j` divides `L^2`, each local cell count is a positive integer at most `2L`, and hence divides `(2L)!`. It follows that `B_j n_b` divides N. The argument does not split atoms or round a continuous partition.

Within each epoch, `B_j^2/k^4 <= L^-4`, `k^-4 <= L^-4`, and `N^-2 <= L^-4`. The stated bound is

`437/(20000L^4) < epsilon/40 <= epsilon U_k`.

This covers every intermediate output, including the shared epoch endpoints; no unverified interpolation between anchors is needed.

The local old-to-new matching is an ordered injection with exactly one unmatched target. Its displacement sum is `w floor(q^2/4)/(q(q+1)) <= w/4`, including the empty sum when q=1. The direction-ordered schedule is physically legal: a same-direction obstructing neighbor has already reached its ordered target, while an opposite-direction neighbor is beyond the current target. Thus each moved token stays strictly between its current neighbors and can be moved by one real adjacent E. The target is an atom gap. The unmatched cut is inserted only after these movements, by the sole S.

Each E's charge is its full crossed original atomic mass, equal here to the mass-coordinate displacement. If a permanent token moves again at a later stage, the summation charges it again. Since epoch j contains `L2^j` stages, the actual joined body has mass below `L/2`. This is the cost of the single constructed sequence of outputs and permanent identities, not a sum of independently chosen incompatible witnesses.

The small-capacity and terminal cases are also covered:

- If L=2, the once-free equal P2 qualifies by the same output comparison. The sole epoch reaches capacity 4, and the tail argument applies.
- If L>=4, accepted R6 is invoked only between successive exact outputs in the prefix through L-1. Its fixed-current quantifier permits recursive target selection without changing the actual previous output. The prefix cost bound is `(L-3)/2`.
- The stage from L-1 to L is a separately charged generic ordered injection into the chosen equal L-grid. It costs less than `L-2`; it is not represented as an R6 exact-target application or a free reset.
- At L^2, the actual finite-cell posterior range is at most `a/L^2`. The finite variance bound gives the stated excess over **atomic H0**, `5a^2/(8L^4) <= epsilon/160 <= epsilon H0`.
- `N >= 24L^2` makes the terminal grid a required pre-N output. Each remaining stage through N-1 uses one S at an unused original gap and refines this same state; risk can only decrease, so every output remains qualified. No E cost is hidden in the suffix.

For L>=4 the single-history sum is below `(L-3)/2 + (L-2) + L/2 < 2L < 4epsilon^(-1/4)`; the L=2 case satisfies the bound separately. This verifies attainment and all-capacity coverage.

## 5. Shared-family lower bound and its full quantifiers

The R14 lower interface requires the equal k-grid comparators to be feasible for each `2 <= k <= T` and a sufficiently small finite remainder. The enlarged N_T satisfies each divisibility condition and is at least `T^2T!`. Increasing N reduces the only N-dependent stability term and the finite Taylor remainder; the accepted mechanism does not use equality with the old N.

The resulting bound on every qualified output is `D_k(P) < 1/120 < 1/100`. The ideal consecutive-grid injection lower bound is at least `1/6`; subtracting each old error and each selected target error once gives cost greater than `1/6 - 1/50 > 1/8` at every stage `2 <= k < T`. Injectivity is essential here and is supplied by permanent token identities. Arbitrary backtracking, repeated E visits, and E after S only increase the charged mass over the old tokens' net displacements. Movements of newborn tokens may be omitted from a lower certificate, but are never omitted from the physical charge.

Summing disjoint stage intervals gives `M > (T-2)/8` for every complete allowed history, including every qualified free P2 and every qualified approximate output sequence. Taking the infimum yields the stated non-strict lower bound `T/16` for T>=4. The same N_T also meets Theorem A's divisibility, which supplies nonemptiness and the upper bound on identical atoms. The normalized lower constant is `1/16000`, not a divergent quantity.

## 6. Cheap-stage proposition and complete-history embedding

For `k=s^2`, `q=s`, `N=s^4(s+1)`, the old equal cells contain `s^2(s+1)` atoms each and the new cells in the selected window contain `s^3` atoms each. Thus both endpoints are genuine finite partitions. The cubic expression and the bound below `3/(qk^3)` are valid; the latter compares to the equal-mass cubic benchmark and does not require an attainable equal `(k+1)`-grid on this atom lattice.

The original-risk estimates retain both finite remainder contributions. Substitution gives

`a^2/(2s^7) + 3a^4/s^8 + a^4/[2s^8(s+1)^2] < epsilon_s/2`.

The displayed `55a^2/36 < 1/2` bound proves the strict inequality for every integer s>=2. The entropy chord bound supplies actual `H0 > 1/2`. Hence both selected outputs qualify relative to their original unrestricted TOTAL minima, not merely to the cubic benchmark.

The local route has actual charge `floor(q^2/4)/(k(q+1)) < 1/(4s)`. Its listed E moves are all nontrivial, preserve old identities, and are followed by exactly one S. Choosing exact interval optimizers at every other capacity, then using the generic ordered-injection E-before-S routing, supplies a complete qualifying embedding. Finiteness of the atom set and the capacities suffices for finiteness of that embedding's movement; the proof does not bound the remaining movement by the cheap-stage expression.

The two claimed asymptotic expressions are correct: `k epsilon_s^(1/4) = (2a^2)^(1/4)s^(1/4)` diverges, whereas `k epsilon_s^(1/3) = (2a^2)^(1/3)s^(-1/3)` tends to zero. The exact excluded claim is uniform positive cost for every qualifying adjacent stage in that intermediate capacity range. A cumulative lower obstruction on some other source family is not excluded.

## 7. Auxiliary mathematical claims and their boundaries

For the local finite transport minimum, fixing the exterior tokens and selecting the final rank of the sole newborn token determines the ordered assignment of all old interior tokens. The displayed quadratic in that rank has minimum `floor(q^2/4)`, yielding the exact minimum, not only an upper bound. Net displacement bounds arbitrary finite histories from below; the given adjacent-E construction attains equality. The inequalities `(q-1)/(4k) <= T_(k,q) <= q/(4k)` include q=1.

The cubic excess factorization in AUTHOR_MULTISCALE_DYNAMICS.md is correct. The stated squared-deviation sum V is correct; bounding the factors `l_i+2/(k+1)` above and below gives both upper and lower bounds in that note. The equal-grid value `(k+1)^(-2)` is the unrestricted positive-cell-mass cubic benchmark. It need not be achieved by a finite lattice partition unless the extra divisibility holds. No finite Shannon conclusion in the package relies on such attainment. The subsequent cost-profile discussion is explicitly a scaling diagnostic and does not certify repeated compatible application of local stages.

For the conditional positive-block budget calculation, Hölder gives the minimum sum `C delta^(-1/4)(sum w_j a_j^(1/5))^(5/4)`, with the stated proportional allocation attaining equality. The concavity bound under `sum w_j a_j <= A` is correct. This is a minimization of hypothesized local upper certificates, not proof that the hypothesized simultaneous construction exists, nor a lower bound on actual optimal costs.

For the continuous density claim, the entropy chord and sine chord give `integral d^2 rho <= pi^2 H/4`. The stated choice of A makes `integral rho v <= 2`; Hölder and `integral v^(-3/2) <= 2A` give `I <= 2(pi/2)^(2/5)H^(1/5)`. Raising to the stated power gives exactly `2^(3/4)sqrt(pi)epsilon^(-1/4)`. H is positive for an absolutely continuous probability density. The change-of-variables statement is correctly conditional on the smooth quantile having the indicated inverse mass density. No atom-lattice, unrestricted-risk, or physical-route conclusion is inferred from it.

## 8. Physical protocol, accounting, and disposition

All constructed witnesses and embeddings use E before S. With new stage capacity K, E operates on K-1 complete cells. The resident sequence `q, q+1, q+1, q, q-1, q, q` is consistent with one real merged buffer, release of the two old cells, preparation of the two children, and resplit commit. S then reaches K. Thus `W <= K` is a property of these witnesses; the admitted class remains the original `W <= K+1` class. No new J restriction is imposed.

The manuscript provides the exact original TOTAL formulas for every old, truly merged, and resplit risk, and assigns buffer creation, routing, release, report preparation, and commit to their actual service states. Ordinary S reports its old and refined state. Initial P2 uses U2; every later entry, transient, and output uses the original new-stage U_K even while fewer cells serve. This preserves the reporting requirement without silently adding a transient quality ceiling.

Source access, prefix statistics, original optimum selection, candidate comparison/rejection, precision, matching, routing, refitting, reports, permanent-token records, logs, and storage remain separate from M/J/W. Scalar bookkeeping blocks are not alternative resident cells. No efficient evaluation or representation cost is inferred from analytic existence.

FAILED.md preserves the abandoned routes and does not convert their limitations to impossibility theorems. RESULT_ZH.md, STATUS.json, and RESOURCE_LEDGER.json consistently describe the strict partial scope. Their zero-review and pre-review status fields are correct historical metadata at the preserved draft boundary, not claims about the completed report now being written; any later completion update is administrative and must preserve the archived originals.

This review performed source reading and administrative file/Base64/hash/JSON checks only. Scientific numerical/source/candidate evaluations, scientific enumeration or scans, sampling, simulations, training, external searches, installations, payments, and uploads were all **0**. No scientific instance or factorial-sized family member was evaluated. The proof audit used analytic identities and inequalities.

**Final disposition:** PASS for the strict partial package bound above; required scientific corrections 0, formula-scope corrections 0, editorial corrections 0, metadata corrections 0. Formal independent reviews consumed by this report: 1. No second formal review is authorized or supplied. Both frozen all-source endpoints remain unresolved.
