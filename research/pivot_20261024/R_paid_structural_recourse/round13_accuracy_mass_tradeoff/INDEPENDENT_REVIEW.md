# Sole formal independent review — P09-R13-ACCURACY-MASS-TRADEOFF

**Result: PASS.** Required formal corrections: **0 scientific; 0 typesetting; 0 metadata; 0 total.**

Reviewer: `/root/r13_unique_formal_review`, the sole designated non-author formal reviewer. I did not participate in the author derivation, edit an input, or ask an author to supply a missing argument. This report certifies the main negative theorem in `THEORY.md` against the five frozen inputs and its stated physical class. It does not certify the supplementary precision upper-bound or scalar-obstruction claims as additional scientific endpoints. No second reviewer was enlisted.

Review report first written at 2026-10-28T11:00:22.107419+00:00. This is the original report and must be preserved unchanged after first write. Any possible revision requires advance notification to the root and preservation of these actual bytes.

## 1. Input integrity, scope, and stop condition

The designated live `research/continuous_20261012/STOP.json` was absent at entry and again immediately before this report was written. All review inputs were stable. I decoded and verified every stored payload in `REVIEW_INPUT_BASELINES.json`, comparing its actual bytes and SHA-256 against its recorded size/hash and against the live file. The same verification was repeated immediately before the report write. **All 16 payloads match; drift: none.**

The exact immutable review archive is:

- File: `REVIEW_INPUT_BASELINES.json`
- Actual size: **184642 bytes**
- SHA-256: **17c79894137fda3e4521ba8766761da544e443897f299d8ed6028ca84bedbd51**
- Payload count: **16**

This report binds to the actual payload bytes in that archive, including the author-stage status values that correctly record review as not yet started. Final coordinator updates to status, ledgers, and manifests are ordinary post-review bookkeeping; they do not retroactively change this reviewed input set or create a correction to it.

I read the frozen QUESTION, OPERATION_PROTOCOL, QUALITY_ADDENDUM, DISPATCH, and DISPATCH_MESSAGE; the main THEORY and RESULT_ZH; FAILED, STATUS, RESOURCE_LEDGER, and SOURCE_BINDINGS; and the author development notes. The factorial and polynomial notes were inspected as derivation evidence. The supplementary precision note was inspected for scope separation, not separately scientifically certified.

The ten prior-file entries in SOURCE_BINDINGS were checked administratively against actual file sizes and hashes and all match. The base OPERATION_PROTOCOL is byte-identical to its R12 counterpart. No prior theorem was reopened: the mathematical facts needed by the main proof are reproduced sufficiently in THEORY and were checked directly here.

The two first-write author archives also contain valid actual payloads. The current lower-author note is exactly its archived preimage with three formfeed-plus-`rac` sequences replaced by literal TeX `\frac`. The current precision note is exactly its archived preimage preceded by the declared supplementary-scope header. These are already disclosed **author-stage** changes, not formal-review corrections.

## 2. Admissible source and the actual question

For each integer T at least 3, the source

\[
N=200T^2,\qquad m_i=1/N,\qquad a=(100T^2)^{-1},\qquad
x_i=\tfrac12+(a/N)(i-(N+1)/2),\qquad \varepsilon=a^4
\]

has positive normalized masses, strictly ordered interior posteriors, N at least 5, T less than N−1, and an admissible positive accuracy at most 1/2. No limit source or divisible atom is used. The original TOTAL entropy remains in the risk. In particular H0 is positive and Jensen's inequality gives U_k at least H0 for every original partition benchmark, so all required normalized reports have positive denominators.

The theorem concerns **every** complete physical history whose once-free initial P2 and every later committed output are (1+epsilon)-qualified. It does not assume a preferred initial state, exact outputs, a special optimizer, or a prescribed S/E order. A counterexample family within the uniform-mass subdomain is sufficient to disprove the universally quantified arbitrary-positive-mass guarantee.

## 3. Finite entropy calculation and balanced comparison

I checked the signs and constants of THEORY equations (4)–(7). With

\[
h(1/2+t)=\ln2-2t^2-\rho(t),
\]

one has rho(0)=rho'(0)=0 and

\[
\rho''(t)=\frac{16t^2}{1-4t^2}.
\]

For absolute t at most 1/20 the denominator is at least 99/100. Integrating twice gives the stated positive remainder bound 400 t^4/297, hence 2 t^4. Every atom and cell mean is inside this finite validity interval. The minus sign before the remainder in the risk formula is correct.

For contiguous cells, the within-cell second-moment identity gives exactly

\[
\sum_j n_j c_j^2=(N^3-\sum_j n_j^3)/12,
\]

and hence

\[
R(P)=\ln2-a^2/6+(a^2/6)\sum_jp_j^3-\mathcal E(P),
\qquad 0\le\mathcal E(P)\le a^4/8.
\]

This is a finite Shannon identity with a uniform bounded remainder; no quadratic surrogate is substituted for actual risk or its denominator.

For each k from 2 through T a balanced interval partition with floor/ceiling N/k cell lengths exists and has positive integer lengths. Writing its masses as 1/k+v_j gives zero sum deviations and absolute deviations at most 1/N. Expansion of the cubes gives

\[
\sum_j(1/k+v_j)^3\le1/k^2+3/N^2+k/N^3\le1/k^2+4/N^2.
\]

The comparator need not be exactly optimal, and k need not divide N. It is feasible for the original unrestricted, noncontinuous, at-most-k benchmark. Consequently U_k is at most R(B_k), and a qualified output obeys R(P) at most R(B_k)+epsilon ln2. This implication uses the original U_k in the correct direction and never replaces it by an interval-only or surrogate benchmark.

After subtracting the finite risk expressions, the remainder contribution is bounded above by E(P), since E(B_k) is nonnegative. Thus

\[
\Delta_k(P)\le4/N^2+6\varepsilon\ln2/a^2+3a^2/4<8a^2,
\]

using 4/N^2=a^2 and epsilon=a^4. The strict constant is valid.

## 4. All approximate outputs and robust endpoint transport

The cubic identity

\[
\Delta_k=\sum_j(p_j-1/k)^2(p_j+2/k)\ge(2/k)\sum_j(p_j-1/k)^2
\]

is exact. The prefix-sum Cauchy–Schwarz bound therefore gives

\[
D_k(P)=\sum_{j<k}|\alpha_j-j/k|
\le k^{3/2}\|p-\mathbf1/k\|_2
\le k^2\sqrt{\Delta_k/2}<2k^2a\le1/50.
\]

This applies uniformly to every qualified output, explicitly including every allowed free P2. No output is required to equal the comparison grid. The ideal grid positions are only coordinates in an inequality; their possible failure to be atom gaps causes no physical operation or uncharged rounding.

For j/k, the two bracketing candidate cuts in the next ideal grid are j/(k+1) and (j+1)/(k+1), both interior. Taking the smaller distance and summing gives

\[
\sum_{j<k}\min_{1\le l\le k}|j/k-l/(k+1)|
=\frac{\lfloor k^2/4\rfloor}{k(k+1)}\ge1/6.
\]

The even/odd identities and the lower bound hold throughout k at least 2. The proof does not use endpoint cuts, deletion, or any assumption that the individual nearest choices form a matching.

For any injection pi of the old cut indices into the target cut indices, endpoint perturbation gives

\[
\sum_{j<k}|\alpha_j-\beta_{\pi(j)}|
\ge1/6-D_k(P)-D_{k+1}(Q)
>1/6-1/25=19/150>1/8.
\]

Injectivity is exactly what permits the selected target errors to be bounded by the full target D, without repeated subtraction. This estimate holds even for arbitrary injections; the physical protocol supplies the more restrictive order-preserving injection. Constants and strict inequalities in equations (9)–(11) are correct.

## 5. Actual permanent-token fees and full-history quantifiers

At a committed output all transactions are complete. Every one of the k−1 old permanent tokens persists through the next stage and occupies one distinct target cut. A nontrivial E moves exactly one such token and is charged the crossed original mass, namely absolute gap displacement divided by N for this source. Summing the actual E fees on one token's trajectory is at least its endpoint displacement by the triangle inequality.

Different old tokens have disjoint E events. Their fees can therefore be added without double-counting. New-token movement, reversals, repeated crossings, preparatory moves, and rollbacks are either included in those trajectory sums or are additional nonnegative actual fees. S creates one new token and cannot move or replace an old token for free. The argument does not require E to precede S, or require monotone token trajectories.

It follows that each actual chronological stage k to k+1, for 2 at most k less than T, pays more than 1/8. These T−2 intervals are disjoint parts of the **same** actual complete history. No E transaction crosses a committed-output boundary, and all later fees are nonnegative. Therefore every qualifying full history satisfies

\[
M(\sigma)>(T-2)/8.
\]

Taking an infimum correctly yields the non-strict lower bound in the theorem. It does not assert attainment. Because the class is nonempty with a finite witness (verified below), this is a substantive all-path lower bound rather than an empty-class convention. Substitution of epsilon gives

\[
\frac{\inf_\sigma M(\sigma)}{\ln(2/\varepsilon)}
\ge\frac{T-2}{8[\ln(2\cdot10^8)+8\ln T]}\longrightarrow\infty.
\]

This proves the requested complete negative endpoint. All later capacities through N−1 remain compulsory; the lower certificate merely discards their nonnegative charges. No J restriction, extra transient quality ceiling, or narrower residency class was imposed on the histories being bounded.

## 6. Nonempty full class, physical legality, and reports

I independently checked the interval-optimum argument in THEORY section 6. An original optimum exists because the source is finite and the set of deterministic partitions with at most k cells is finite. Its cell means are interior. Fixed-report cross-entropy is affine in x with slope decreasing in q. Its lower envelope admits a nondecreasing assignment of report values along increasing atoms; duplicate reports and ties can be resolved in order. Reassignment cannot increase the original cross-entropy, and refitting means cannot increase it either. Thus an interval partition attains the original unrestricted U_k.

If that partition had fewer than k cells, some interval would contain at least two strictly distinct posteriors. Splitting it yields distinct child means and strictly decreases TOTAL risk by strict concavity, contradicting optimality while remaining within at-most-k capacity. Hence an exactly-k interval optimum exists for every required capacity.

Choose one exact P2 once and an exact interval target at each subsequent capacity. Match current tokens in order to any same-size subset of the next target cuts. Move right-going tokens from right to left and then left-going tokens from left to right. At each rightward move, the right neighbor either is already at its larger ordered target, is stationary there, or is left-going from a position still beyond its larger target. The left neighbor remains to the left. In the subsequent leftward pass, previously processed left neighbors are at smaller ordered targets, and right neighbors cannot obstruct the move. Thus every nontrivial target lies strictly between the token's then-current neighbors. Each move is precisely a legal adjacent merge/re-split E with the same permanent identity.

After all old tokens reach their targets, the sole unmatched target cut is a legal unused internal gap of one current cell. Adding it by the stage's one S reaches the exact target. That actual state, rather than a copied or independently reset state, is the next stage's input. Repeating this finite construction reaches every capacity through N−1 and uses exactly N−3 S actions. It needs no mass upper theorem or unreviewed auxiliary precision claim.

Before S, E acts on q=K−1 complete cells with the stated resident counts

\[
q,\ q+1,\ q+1,\ q,\ q-1,\ q,\ q.
\]

The peak is K, and the final S also reaches K. Thus this witness satisfies W at most K, within the allowed W at most K+1. It introduces neither hidden cell copies nor free deletion; reports, source tables, and token records are separately accounted for as the protocol requires.

The proof specifies actual TOTAL old, genuinely merged, and re-split risks with the correct r(A), r(B), r(A union B) and replacement-cell formulas. Buffer creation serves the old state; committed merged routing, old-cell release, and report preparation serve the merged state; re-split commits the refined state. S serves its old state until commit. The initial denominator is U2. Every later stage entry and every old, merged, buffered, refined, and final service state uses the new-stage original U_K, regardless of temporary cell count. No transient risk ceiling is needed or asserted. All outputs close their transactions.

The construction therefore certifies a finite actual full history in the required class, including its physical execution and mandatory reporting.

## 7. New result, excluded claims, and correction disposition

The main result is not inherited exact-output forcing. Its lower-bound proof starts with arbitrary qualified approximate outputs, uses only feasible balanced comparators, and tolerates nonzero total cut displacement. Its accuracy is polynomial in T while the number of forced stages is linear in T, yielding the required ratio divergence. Exact optima enter only to prove nonemptiness. The report does not make an external historical originality claim.

The polynomial source in THEORY agrees with AUTHOR_LOG_UPPER. Replacing that note's conservative 1/10 stage conclusion by 1/8 is valid because the note already obtains the strict 19/150 lower bound. The factorial author route is preserved as development evidence, with a different N; it is not silently identified with the final polynomial source.

The explicit header of AUTHOR_PRECISION_GEOMETRY, THEORY section 7, RESULT_ZH, FAILED, STATUS, RESOURCE_LEDGER, and the review archive consistently exclude supplementary upper/scalar claims from certification. The old note's unresolved-endpoint wording is clearly contextualized by its added header. Those claims are not dependencies of the main proof and are not additional accepted endpoints of this PASS. No R12 arbitrary-mass scope extension or retuned upper bound is needed for the negative theorem.

Required scientific corrections: **none**. Required typesetting corrections: **none**. Required metadata corrections: **none**. There are no conditional scientific repairs or omitted obligations on which this PASS depends. Post-review status updates and the coordinator's final manifest/acceptance remain administrative completion, outside this immutable report's write scope.

This review used analytic reasoning, scoped reads, administrative byte/hash/base64 verification, and this single report write. Scientific numerical risk evaluations, source examples computed, candidate enumeration, scans, sampling, simulations, training, external search, installations, payments, uploads, messages to other user chats, prior/frozen/global-file edits, and additional formal reviewers: **0**.

## 8. Reviewed live input hash list

The following hashes were checked against the exact archived payloads and live bytes at entry and immediately before first report write.

| Input | Bytes | SHA-256 |
|---|---:|---|
| AUTHOR_ACCURACY_LOWER.md | 14822 | 76e06ceb188d8a751f542c8770479b976a15acdec7efe78d7947805d077f620f |
| AUTHOR_FIRST_WRITE_BASELINES.json | 36476 | 0c222e718b92eb34cf6e49b1267469e98ca8b91cc95f5f2cf700866e28ef2fd7 |
| AUTHOR_LOG_UPPER.md | 12138 | fe7ebffca3c238cd2e52e161fbfde08378d8fff98b001797dde34b08f0373856 |
| AUTHOR_PRECISION_FIRST_WRITE_BASELINE.json | 18446 | 4019517cff2f0e8d044af89fbaa10e6f8aff9b32ba436008d8b6add5adcc83ad |
| AUTHOR_PRECISION_GEOMETRY.md | 14105 | 290b8bff2ed9812db34bf7aaa9aeb15848273ea61cd5ebb04a444b4db3de72ec |
| DISPATCH.json | 1542 | 30def1ebfd369b1cd839c6c49e2cf86c10e6451abe70a34bdbd672ca64f053c7 |
| DISPATCH_MESSAGE.md | 1823 | 800ceb7de03642cb49bbbe7f598971e469df7c2a34abf663689ce3b5a1bb4403 |
| FAILED.md | 3203 | 1bda6fd7278c2868709994167ca616f000c17e1168dd3c268294d4871fe9dae3 |
| OPERATION_PROTOCOL.md | 2388 | beb4fc8233e62ff341223c3db778985039abbd30c21c4b4bc3080c1324f9a6b7 |
| QUALITY_ADDENDUM.md | 1006 | 3c21d2a20c4ec9dfd02b56950cfa48c55ccdb2334a5ab45a469833870f2f1f2b |
| QUESTION.md | 5227 | 58a3eebbe6202e2320472d725182210c35a88e388c1f3e92c93cb2806c3f9645 |
| RESOURCE_LEDGER.json | 3230 | 26e5a49bf8edeec7af59a4aac02d2c20746c0f29993bee3ec9253b8410d7fb21 |
| RESULT_ZH.md | 2332 | df82f7bc40f6faa45c5a57d8531c9efa84bee8848dee5969573437bc274cebf0 |
| SOURCE_BINDINGS.json | 3659 | 0d048b132989f1732ac7818fa1e74d584dac49b8f640f7aa76553f30174954c3 |
| STATUS.json | 2580 | cd6e3c2f4859546cc0eb4ef2f0f2d9527a3d2b9f16b2ed9b4049228e942f656a |
| THEORY.md | 13060 | 68c98f11d7c21d81f8cf8774ad8a181001a8231822a3404a3e850ae5767b8bfa |

**Final disposition: PASS; 0 formal corrections; no input drift.**
