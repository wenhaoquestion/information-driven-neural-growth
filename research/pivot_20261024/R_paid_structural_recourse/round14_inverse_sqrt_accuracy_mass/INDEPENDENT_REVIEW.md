# R14 sole independent formal review

Task: P09-R14-INVERSE-SQRT-ACCURACY-MASS.
Reviewer: /root/r14_unique_formal_review, a non-author who did not derive or write any R14 scientific result. This is the one formal independent review; no additional reviewer or subagent was used.

**Verdict: PASS_WITH_CORRECTIONS for the STRICT PARTIAL package.** Scientific/proof corrections required: **0**. Mathematical-display/typesetting corrections required: **1**. Metadata corrections required: **0**. Input drift detected: **0**.

The universal absolute C/sqrt(epsilon) endpoint remains **UNPROVED**. No family with divergent infimum M sqrt(epsilon) is established. The static condition A_k^2(U_k-H0)<=C0 H0 remains **UNPROVED AND UNREFUTED**, and is only sufficient. Acceptance of the four partial statements below does not answer the frozen question or certify a sharp exponent.

## 1. Original inputs and independence

I checked live research/continuous_20261012/STOP.json at entry and immediately before creating this report; it was absent. I read all five frozen inputs, THEORY.md, RESULT_ZH.md, FAILED.md, all four AUTHOR_*.md scientific notes, STATUS.json, RESOURCE_LEDGER.json, SOURCE_BINDINGS.json, and the author first-write archive metadata/payload bindings.

The actual original stable inputs are archived in REVIEW_INPUT_BASELINES.json, SHA-256:

`a804e0ec3961e1e20ea2c223c39ffcbf78ed9de9ecb5ed99faaaefa253c713a5`

For every one of its 16 entries I decoded the actual base64 bytes, verified the declared size and SHA-256, and compared the payload byte-for-byte with the live file. All checks passed initially and again immediately before report creation. The archive itself has the exact supplied SHA-256. The full binding table is in Section 8.

AUTHOR_FIRST_WRITE_BASELINES.json has SHA-256 `7b567e52e95c5e193e2ca17ea3ebf6f0c41379a0f6e46d2260b6a40d2efffc9b`. All four saved author payloads verify against their recorded sizes/hashes and equal the reviewed live author files. All nine SOURCE_BINDINGS.json paths also verify against their recorded sizes/hashes. I substantively read bounded accepted dependencies R4 THEORY Sections 2–5, R6's theorem and Sections 5–7, R10 THEORY Section 1, and R13 COORDINATOR_ACCEPTANCE.md. This is a bounded dependency check, not a new formal review of prior rounds.

The R13 AUTHOR_PRECISION_GEOMETRY.md source binding does not confer certification. No theorem from that uncertified note is needed for the R14 arguments audited here, and no old upper/scalar candidate is certified by this report. R14's new Jensen lemma and finite Fisher-flat estimates received substantive independent analytic checking rather than acceptance on author agreement.

## 2. Claim A: actual full path M<21/epsilon — PASS

The relative Jensen lemma is valid for arbitrary positive weights. With t=log(1/b), Delta=log(b/a), normalized mean u, and coordinate width delta, H/m>=ut and Delta<=3 delta sqrt(t). For Delta<=1, the exact Bernoulli-divergence identity, D_Ber(x||u)<=(x-u)^2/[u(1-u)], and Var(X)<=(b-a)^2/4 yield G/H<=2 Delta^2/t<=18 delta^2. For Delta>=1, G/H<=2 Delta/t and sqrt(t)>=3/(8 delta) give 16 delta^2. Reflection is legitimate. Neither estimate replaces TOTAL risk with distortion.

The safe-tail construction is sound. Entropy concavity gives G(A)<=m(A)z<=z; gap monotonicity and maximality place every retained core posterior above epsilon H0/4 in its reflected coordinate. Entropy monotonicity on each half gives the beta_L and beta_R estimates and beta L<=8/epsilon+2/e. Empty halves and zero side mass do not require division by zero.

The original at-most-k optimum has an interval representative via ordered fixed-report assignment/refitting, and strict concavity ensures exactly k cells. Overlaying a tail's outer interface and removing its internal cuts does not increase cardinality; its risk increment is at most that tail's Jensen gap. Repeating for the two disjoint endpoint tails proves U_k<=V_k<=U_k+G_* in the used capacity range. These are offline comparisons, not physical free deletions. No interior-bin restriction is assumed.

The entropy-coordinate bins define only a terminal comparator Q_* with k_*<=4+12 sqrt(Lambda/epsilon) and risk <=(1+epsilon)H0. Exact compressed outputs are successively selected from the actual current output on one fixed compressed source. R6 is used only in its source-size/capacity domain, with transition cost <=(1-w_1-w_q)/2<=beta/2. Each compressed displacement equals the crossed original atomic mass, and repeated transitions are charged repeatedly.

The terminal branches cover reaching the comparison threshold before q, reaching all compressed atoms by the missing-cut S, and stopping at required N-1 when q=N. No capacity-N output is introduced. The q=1,2,3,4 constructions are complete, with qualified initial outputs and legal q=4 one-token motion. Subsequent S-only stages preserve terminal risk and use original U_k>=H0. This is one attained finite history for all required capacities, rather than an infimum or unrelated per-stage witnesses.

Finally beta^2 Lambda<21/(2 epsilon), sqrt(21/2)<10/3, and epsilon<=1/2 imply strict M<21/epsilon. This is exponent one and does not imply the frozen exponent one half.

## 3. Claim B: Fisher-flat all-history lower family — PASS

The symbolic family N=T^2 T!, a=10^-3, epsilon=10^-12 T^-4 is legal for every integer T>=3; its posteriors are strictly ordered and interior. Divisibility k|N for 2<=k<=T makes every equal-mass comparator an actual finite-source interval partition. No numerical instantiation is needed.

I checked all derivative constants and remainder signs. On the relevant range the entropy derivative bounds are 3a, 5, 20a, 64 through order four. The chain rule and x-derivative bounds give |(h composed with x)^(4)|<=144a^4+324a^6<150a^4. The identity -h''(x)(x')^2=4a^2 is exact. Symmetric integration cancels odd terms, the cubic Jensen coefficient is a^2/6, and the three displayed remainders sum to at most a^4 p^5. The separate mean-shift bound follows directly from the uniform second derivative bound, so it does not omit a fourth-order mean remainder.

The midpoint quadrature mean error is <=a^3/(12N^2). Multiplying by |h'|<=3a and total mass one proves the uniform finite TOTAL-risk discrepancy <=a^4/(4N^2). H_c is only a common algebraic comparison term; finite H0 and original U_k remain in the actual qualification condition.

From R_N(P)<=(1+epsilon)U_k and feasible B_k, R_N(P)<=R_N(B_k)+epsilon log 2 is valid even though U_k permits noncontinuous partitions. The cube deficit identity and sum p_j^5<=4 Delta+2/k^4 hold for every actual k-cell output. Absorbing 4a^4 Delta using a^2<1/48 gives the claimed Delta bound. The resulting total cut error is <1/120<1/100 throughout 2<=k<=T, including every qualified free P2.

The ideal-grid nearest-distance sum is floor(k^2/4)/[k(k+1)]>=1/6. For every injection, perturbing both grids loses at most D_k+D_(k+1), because target errors are charged at most once. Actual endpoint transport is therefore >1/6-1/50>1/8. Permanent identities in every allowed physical history supply such an injection; chronological E charges for an old token dominate its endpoint displacement. Different old tokens' E events and the T-2 stages are disjoint for this accounting. Preparatory moves, E after S, repeated crossings, reversals and new-token charges cannot invalidate the lower bound.

Nonemptiness is constructive: exact interval optima at all original capacities, ordered injections, legal right-mover/left-mover execution and one S at each stage. This witness does not restrict the histories quantified by the lower bound. Every allowed full history thus has M>(T-2)/8, and the epsilon^-1/4 certificate follows. Only the rescaled certificate tends to zero after multiplying by sqrt(epsilon); no unsupported conclusion about the actual infimum is inferred from that observation.

## 4. Claim C: terminal-capacity obstruction with an easy path — PASS

For the exponential family with L=8, m_i x_i=1/Z exactly. The entropy sandwich bounds H0 as stated. For an arbitrary set of n>=2 atoms, the maximum exponent index and distinct-index sum bound give G(A)>=L n(n-1)/(4Z). Singletons have gap zero. This covers noncontinuous sets, so Cauchy and summation establish the original all-partition at-most-k lower bound.

For k<=T/2, (U_k-H0)/H0>=1/(16k), excluding every integer k<=floor(T/32) at epsilon=1/T. The two-small-exponent-atom comparator gives Q<=T-1 for T>=64. Defining U_T=H0 in this offline comparison creates no physical output at T.

R10's accepted fixed-pivot exact full path applies to this same source. With pivot p=T, its all-token inventory bound is dominated by the finite truncated-geometric mean r/(1-r)-T r^T/(1-r^T)<1/(e^8-1). The allowed class is nonempty and inf M sqrt(epsilon) tends to zero on this family. Large Q is correctly distinguished from a negative answer to the frozen movement question.

The sole required display correction in Section 7 concerns the n=1 scope of a main-text inequality chain; the author appendix already handles it correctly. It changes no theorem or proof mechanism.

## 5. Claim D: reverse-fixed compatibility and potential reduction — PASS

R4 no-nesting explicitly concerns every consecutive exact pair, so it applies after fixing the larger Q. Among exact predecessors, maximal common cuts rules out a nonidentical zero-count-difference block: the feasible reverse exchanges force equal cost and replacing the predecessor adds common cuts. A simultaneous +1/-1 exchange likewise preserves cardinalities and forces zero total cost change; the +1 block adds at least one common cut. Only one +1 block remains, with strictly interlaced cuts. This proves the new reversed quantifier instead of assuming it from fixed-current compatibility.

Selecting a desired terminal exact optimizer and pivot first, then selecting predecessors backwards, yields one finite exact list. Its forward outward moves are legal, injective and noncrossing; tokens stay on their side of the pivot. Every E potential increment equals its actual original mass fee. Every S contributes its nonnegative birth potential. Telescoping includes initial tokens, all births and all repeated cross-atom fees and proves the executed prefix M<=Phi_p(P_k). The finite minimization defining A_k may therefore precede construction of that same prefix.

If U2 is near intrinsic, exact P2 plus S only gives M=0. Otherwise k_* is well-defined. When k_*=N-1 the prefix is complete; otherwise R6 continues from that actual endpoint to the first near-intrinsic exact output for at most 1/2, followed by S only. This proves M<=A_(k_*)+1/2 on one attained full history with no separately optimized incompatible suffix or reset.

The static inequality A_k^2(U_k-H0)<=C0 H0 would imply a square-root upper bound by evaluating it at the last capacity above the threshold. It is expressly conditional and is not used to establish A–D. No certification of it is given here.

## 6. Complete original protocol and resources

Every output k=2,...,N-1, including the one free P2, is covered. Original noncontinuous at-most-k TOTAL U_k and all internal entropy are preserved. Each upper/existence witness has exactly N-3 S actions, one per stage; E acts on actual adjacent cells with one old token. No free deletion, copy, relabeling, replacement or reset occurs. Atoms remain indivisible.

The resident sequence q,q+1,q+1,q,q-1,q,q with q=K-1 followed by S respects W<=K, hence K+1. Output transactions close. Buffer creation serves the old state; merged routing, old-cell release and report preparation serve the real merged state; resplitting serves the new state. The risk identities are actual TOTAL risks. Every later stage entry and every transient/old/merged/resplit/S state uses original new-stage U_K; only initial P2 uses U2. No transient ceiling is added. The lower bound covers the whole allowed class, including E after S. J is not bounded as a requirement or new endpoint claim.

Source access, prefixes, exact optima, comparisons and precision, rejected choices, matching/route selection, refitting, route writes, reports, token records, logs and storage remain separate costs. These are existence results, not an efficient optimizer or neural-training theorem. The reviewed ledgers and analytic manuscripts are consistent with that scope.

This review performed no scientific numerical evaluation, source-instance calculation, enumeration, parameter scan, sampling, simulation, training, external search, installation, paid operation or upload. Automated work consisted only of administrative file reads and byte/hash checks. A first report-writing script failed Python parsing before any file write; the corrected script created this report once. No prior/frozen/global or author file was edited, no other user chat was accessed, and no second reviewer was used.

## 7. The one correction and report preservation

**C1 — mathematical-display/typesetting scope only.** In THEORY.md Section 4, the display beginning “G(A)>=Z^{-1}{L0[nq-sum j]-n(log n+1)}>=...” follows prose about any set of n atoms. Its second inequality is valid for n>=2, but for n=1 the middle expression is -1/Z and cannot be >=0. The following singleton statement and AUTHOR_ENTROPY_ADAPTATION.md Section 3 already supply the correct case G(A)=0.

Required correction: explicitly restrict that displayed chain to **n>=2**, retaining the separate singleton equality. For example, introduce it with “For n>=2, ...”; then state “For n=1, G(A)=0.” No constant, theorem, construction or downstream deduction changes. The final all-set lower bound remains valid.

There are no other required scientific, typesetting or metadata corrections. Pre-review STATUS/RESOURCE_LEDGER values of zero formal reviews are appropriate to their archived stage; normal final lifecycle updates are not input errors. The earlier entropy-author pivot concern is correctly preserved as development and superseded by the reverse-reduction note; it is not a current proof gap.

The parent was informed of C1 before this report's first write and acknowledged that only this qualification would be made after preserving original reviewed bytes. This report binds the original package before that correction. It is written once and must remain immutable; later application records must be separate and retain this report and the original archive. A bounded administrative check that C1 was applied is not a second formal review.

## 8. Exact original input bindings

Every row passed archived-payload size/hash verification and live-byte equality. The original archive contains actual payloads, not hashes alone.

| Original path | Bytes | SHA-256 |
|---|---:|---|
| AUTHOR_ENTROPY_ADAPTATION.md | 13593 | `d4b56268f68c686a9d7edb3b5709c5efc8277ab916a9ef4e79571a35186b777e` |
| AUTHOR_FIRST_WRITE_BASELINES.json | 71989 | `7b567e52e95c5e193e2ca17ea3ebf6f0c41379a0f6e46d2260b6a40d2efffc9b` |
| AUTHOR_GLOBAL_UPPER.md | 18637 | `ec90a6e6e925239ae30d85e0f51d2196ec265a4aa2e97fdcf2c23ce81268dd17` |
| AUTHOR_LOWER_GEOMETRY.md | 13098 | `bfd349a8a639df2b8faf95efd926eb657f7edf392685d6a6f7f825bae599f896` |
| AUTHOR_REVERSE_REDUCTION.md | 7957 | `6e99477c4a6801e7a847e7184e3ec377dfaa4dcf18f6727219ac3b0e6740f1b7` |
| DISPATCH.json | 1502 | `85100f7803eeba957fdd1aa27d8b8ed2d59b45d18afe5b9ce06571396921eeb6` |
| DISPATCH_MESSAGE.md | 1639 | `00c5ef52ae756e7da47a70e6e24d12ddbbad9cb46d720cbc19dfeceef1c57e28` |
| FAILED.md | 4253 | `604ea8d69f54fc5606f45b36641ea60b0e7d5e6f35fcb1278e120d7c737f38ea` |
| OPERATION_PROTOCOL.md | 2388 | `beb4fc8233e62ff341223c3db778985039abbd30c21c4b4bc3080c1324f9a6b7` |
| QUALITY_ADDENDUM.md | 1006 | `3c21d2a20c4ec9dfd02b56950cfa48c55ccdb2334a5ab45a469833870f2f1f2b` |
| QUESTION.md | 5089 | `c03a3000daf5599f3857741de02e3a15298370bc8d170e94581a6ba7f3888c76` |
| RESOURCE_LEDGER.json | 3571 | `8f759fabe9848bdb3518ba51d4b65b1fa72dcc08e04b189e0a7109b1e20bba1e` |
| RESULT_ZH.md | 2249 | `efcfce564a2432026fc640bc3aa10e9c81f3060e5375920273e235bc8328b3db` |
| SOURCE_BINDINGS.json | 3389 | `1e694c3bb6418f30016b6f0d4d453524a8a6da4d6a8bb3de2057c306830d95a5` |
| STATUS.json | 2248 | `b2b8501e356bf595253cfd1ef3fcab90f69d25bc83aab2e7f9486c4e3e6cc072` |
| THEORY.md | 18729 | `75017c8f76d40feb4e3802486acecbb7a5cfff823d0bee730dcddf23c7e34183` |

Review completed at UTC 2026-10-28T11:55:19.306791+00:00.
