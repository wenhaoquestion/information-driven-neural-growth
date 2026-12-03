# R9 sole independent formal review

Task: **P09-R9-FULL-PATH-ACTIONS**. Reviewer: `/root/r9_unique_formal_review`. Review date: 2026-10-28 UTC. Stable-input review; pure analysis, text inspection and whole-file SHA-256/byte checks only.

**Verdict: PASS.** The frozen question has the claimed complete negative answer. For the specified genuine finite source family with \(N=L!\), \(L\ge3\), and \(t=16N\), every complete admissible history satisfies

\[
J(\sigma)\ge N(H_L+1/L-2),\qquad
\frac{J_{\rm full}(\mu_N)}{N-3}\longrightarrow\infty.
\]

Blocking issues: **0**. Formal scientific corrections: **0**. Formal wording corrections: **0**. Unresolved review findings: **0**. No input correction was requested or made during this review. This is one formal review, not a new author derivation, a second review, or coordinator acceptance.

## 1. Independence, authority and read scope

The reviewer did not participate in R9 author derivation or consolidation, spawned no agents or additional reviewers, and wrote only this report. At entry the designated live `research/continuous_20261012/STOP.json` was absent. `research/pivot_20261024/RESUME13_20261027.json` records activated `RESUME13_AFTER_PAUSE`; the live STOP was also absent at the pre-write check at 2026-10-28T08:15:06Z. Any later live STOP or direct human pause has priority.

The dispatch reports `formal_reviews=0` before this sole review was launched. The reviewer's observed STATUS records `formal_reviews=1`, `unique_formal_review_in_progress`, and this reviewer's identity, consistently accounting for this dispatch. No INDEPENDENT_REVIEW.md existed at entry or the pre-write check. This report does not claim an independent reconstruction of earlier runtime events or of the entire research history.

All **12 stable review inputs** listed below were read in full, including all three participating-author notes and their preserved initial routes. All **6 bound source files** were whole-file hashed and read boundedly for their assigned roles:

- R8 THEORY lines 1–74 and 165–224: source motivation, the local-only scope, token obligations and physical accounting. R8 FAILED and COORDINATOR_ACCEPTANCE: all 43 and 11 lines respectively, preserving prior limitations and acceptance.
- R4 THEORY lines 1–45 and 93–169: the original unrestricted denominator, fixed-current compatibility, induction through every capacity, and actual E/S implementation. R4 AUTHOR_EPOCH lines 1–51 and 99–148: separate alternative path, all intermediate outputs, unchanged physical accounting and prohibition on combining incompatible witnesses.
- R6 THEORY lines 1–27 and 149–218: the different-path mass result, full shared-anchor execution and source-dependent limitations. No R6 mass estimate is needed for the R9 lower bound.

This is bounded verification of those roles, not a re-review of the older rounds' complete proofs or an external originality review. The new R9 source bounds and all-history lower bound were checked independently rather than inferred from R8's accepted local obstruction.

## 2. Finite source and entropy inequalities

The source definitions are coherent:

\[
\Lambda_i=t^{N+1-i},\quad x_i=e^{-\Lambda_i},\quad
z_1=t^{-2N},\quad z_i=t^{-(N+2-i)}\ (i\ge2),\quad
w_i=z_i e^{\Lambda_i},\quad m_i=w_i/T,
\]

where \(T=\sum_i w_i\). For each finite \(N\ge5\), \(t=16N\) is an actual finite integer. Every mass is positive and finite, the masses sum to one, the posteriors are strictly ordered and interior, and \(H_0>0\). The very large and small real quantities create no mathematical source illegality; no bounded-precision implementation claim is made.

The exact identity \(r(A)=F(A)/T\), with \(F(A)=W_Ah(Z_A/W_A)\), holds for every nonempty subset. The same positive normalization applies to every partition and capacity; the singleton entropy baseline is retained.

The elementary bounds

\[
u\log(1/u)\le h(u)\le u[\log(1/u)+1]
\]

hold for all \(0<u<1\). Consecutive \(z\) ratios are at least \(t\), including \(z_2/z_1=t^N\). For any nonsingleton \(A\), with \(a=\min A<b=\max A\), the displayed geometric sum and \(W_A\le e^{\Lambda_a}Z_A\) therefore yield

\[
F(A)\le \frac{t}{t-1}z_b(\Lambda_a+1)
\le2z_b\Lambda_a=2t^{b-a-1}.
\]

The last inequality only needs \(\Lambda_a\ge t\), \(t\ge3\). The separate singleton estimate is also correct: \(z_i\Lambda_i=t^{-1}\) for \(i\ge2\), while \(z_1\Lambda_1=t^{-N}\le t^{-1}\), so \(F(\{i\})\le2/t\). In particular, the last singleton with \(\Lambda_N=t\) is covered without a false squared lower bound.

For every pair \(i<j\), \(z_j/z_i\le t^{2N}\), \(W\ge z_i e^{\Lambda_i}\), and \(Z\le2z_j\). Here \(i\le N-1\), so \(\Lambda_i\ge t^2\). At \(t=16N\),

\[
\log2+2N\log t\le1+2Nt=1+t^2/8\le t^2/2\le\Lambda_i/2.
\]

Consequently \(\log(W/Z)\ge\Lambda_i/2\), and

\[
F(\{i,j\})\ge \tfrac12z_j\Lambda_i
=\tfrac12t^{j-i-1}.
\]

No asymptotic threshold, numerical evaluation or parameter search is needed for these final bounds. Concavity gives \(F(A\cup B)\ge F(A)+F(B)\ge F(A)\) on disjoint nonempty subsets. Thus arbitrary cells inherit the pair barrier, including noncontiguous cells. The preserved initial fixed-\(N\) asymptotic routes are compatible with the final explicit strengthening and are not used as limiting physical sources.

## 3. Original denominators and simultaneous output forcing

For \(l\mid N\), \(l\ge2\), \(k_l=N/l\ge2\), the equal-block partition \(B_l\) has raw risk at most \(2k_l t^{l-2}\). Any cell with endpoint gap at least \(l\) has risk at least \(\tfrac12t^{l-1}=8Nt^{l-2}\), strictly greater than \(4k_l t^{l-2}\ge2\mathcal F(B_l)\).

Hence an arbitrary original at-most-\(k_l\) partition of risk at most \(2R(B_l)\) has every cell's inclusive diameter at most \(l\), and therefore at most \(l\) atoms. Covering all \(N=k_l l\) atoms forces exactly \(k_l\) cells, all of size \(l\). A size-\(l\) subset of inclusive diameter at most \(l\) is a full interval, and the covering intervals are uniquely \(B_l\). This excludes noncontiguous competitors directly, without substituting an interval-restricted benchmark.

There are finitely many deterministic partitions, so an original optimum exists and costs no more than the witness. Applying the same exclusion to that optimum proves the exact identity

\[
U_{N/l}=R(B_l),\qquad
|Q|\le N/l,\ R(Q)\le2U_{N/l}\Longrightarrow Q=B_l
\]

up to irrelevant labels. This establishes both original-denominator certification and uniqueness of every permitted approximate output, not merely uniqueness among exact optima.

The optional all-capacity bounds are correct as written. For \(q=\lceil N/k\rceil\ge2\), a balanced interval partition gives \(TU_k\le2kt^{q-2}\), including singleton cells when \(q=2\). Pigeonhole forces a cell of at least \(q\) atoms in every at-most-\(k\) partition, giving \(TU_k\ge\tfrac12t^{q-2}\). A factor-two competitor cannot contain a cell of inclusive diameter greater than \(q\), by the same strict barrier. No unsupported exact denominator or unique geometry is claimed at nondivisor capacities.

With \(N=L!\), every \(2\le l\le L\) divides the same \(N\), and all \(k_l\) are mandatory capacities between 2 and \(N-1\). All bounds already hold at the single \(t=16N\). No source parameter, mass, posterior or output is reselected according to capacity or history.

## 4. Permanent tokens and the complete-history quantifier

For any one admissible complete history, each anchor output is forced to have cut set \(C_l=\{l,2l,\ldots,N-l\}\). The selected tokens are those actually present at that committed output, including any born previously. No token initialization or identity change is introduced at an anchor.

For \(3\le l\le L\), consider the actual stages \(N/l\le k<N/(l-1)\). A token occupying a site in \(C_l\setminus C_{l-1}\) cannot remain at that site throughout the interval: its site is absent at the final committed output. S only creates a boundary; E on another boundary fixes this one; no deletion, replacement, crossing or renaming is allowed. Thus that particular starting token has a first nontrivial E within this interval. Distinct starting tokens require distinct selected-token E events.

This argument remains valid for preemptive moves, earlier token births, arbitrary S/E order, later-born-token motions, revisits, rollbacks and every permitted token correspondence. A pre-anchor action cannot discharge an obligation defined by the actual position at the anchor. The complete output cannot be inside an unfinished E transaction. The actual stage intervals are disjoint, so one E cannot be charged in two intervals. Reusing a token identity in another interval requires a new E there; it does not reuse an earlier charged event.

Since \(l\) and \(l-1\) are coprime and their product divides \(L!\),

\[
|C_l\setminus C_{l-1}|=(N/l-1)-(N/[l(l-1)]-1)
=\frac{N(l-2)}{l(l-1)}.
\]

Summing distinct physical events gives

\[
J(\sigma)\ge N\sum_{l=3}^{L}\left(\frac2l-\frac1{l-1}\right)
=N(H_L+1/L-2).
\]

The free initial \(P_2\) is covered: counting starts at \(N/L=(L-1)!\ge2\), and the source's quality requirement forces that anchor regardless of the initial choice or prefix. The uncounted prefix and suffix only contribute nonnegative additional actions. Taking the minimum over all complete histories preserves the inequality. Harmonic divergence proves the required ratio divergence along actual finite members \(N=L!\to\infty\). This establishes the frozen endpoint without claiming \(\Omega(N\log N)\).

## 5. Nonvacuity and unchanged physical accounting

The bounded R4 source reads support exactly the imported role: for every legal source, one compatible exact-optimum path starts from one chosen \(P_2\) and proceeds through **every** capacity \(2,\ldots,N-1\), with permanent identities, one S per stage, completed transactions, \(J\le\lfloor(N-2)^2/4\rfloor\), and \(W\le K\). The R9 source satisfies those hypotheses. This certifies a nonempty full admissible path class, including nonanchor capacities. Since attainable finite action counts form a nonempty subset of the nonnegative integers, the stated minimum exists.

The R4 witness is not used to narrow the quantified R9 class: the proof covers the original \(W\le K+1\) allowance, including E after S. For \(q=K-1\) or \(q=K\) complete cells, the one-buffer sequence \(q,q+1,q+1,q,q-1,q,q\) stays within \(K+1\). No transient-risk or moved-mass cap has been imposed.

The general risk formulas in THEORY specify the exact before, true-merge and after states from the actual adjacent cells. Buffer creation serves the old state; merge commit, old-cell release and preparation serve the true merged state; resplit commits the new state. S serves its old state before refinement commits. Initial normalization is by \(U_2\); inherited stage entry and every E/S/buffer state use original new-stage \(U_K\), including a true temporary reduction in cell count. These original denominators are positive. No temporary-cell-count denominator is substituted.

Every actual movement \(b\to d\) retains its charge \(\sum_{\min(b,d)<i\le\max(b,d)}m_i\), including repeated movements, reversals and later-born tokens. S totals \(N-3\). The count proof supplies no source-independent mass per action. Therefore it refutes a universal linear total-J guarantee and any universal joint certificate containing that guarantee, while leaving the cumulative-mass-constant question alone unresolved. No low-mass witness from R6 is combined with a separately chosen action witness. Source access, real precision, normalization, certification, proposal/rejection, routing, reports, token records, logs and storage remain separate costs.

## 6. Corrections, interruptions and resource ledger

The one preformal author strengthening—from a valid common finite-threshold/least-integer existence route to the explicit finite choice \(t=16N\)—is retained in FAILED, STATUS, RESOURCE_LEDGER and the three author notes. It is **one author-stage strengthening**, not a formal correction or scientific failure. The preserved last-singleton and nondivisor qualifications agree with the final proof.

The reported runtime interruption at turn `01a1817d-f5ec-7223-bf4f-8bea87dbd3de`, with the reported model-capacity error, remains **one operational interruption**, scientific-failure increment **0**, and no new scientific round. This review verifies its consistent disclosure, not the external runtime event itself. Prior work was not dispatched anew by this reviewer.

The stable ledger records zero scientific numerical runs/seconds, parameter scans, simulations, training fits/seconds, external searches, installations, paid actions, uploads, new user chats, messages to other user chats and global-control edits. This review also performed none of those actions. Filesystem reads, local text/hash/byte checks and the one report write are administrative verification, not scientific numerical experiments. No research successor is opened. External originality, full-history certification, practical network benefits and efficient finite-precision computation remain outside this PASS.

Formal corrections remain **science 0 / wording 0**, including resolved corrections: none occurred. The author strengthening and operational interruption counts are preserved separately and are not reset by this verdict.

## 7. Whole-file stable input hashes

All 12 SHA-256 values below were recomputed from complete file bytes and match the two stable input maps in STATUS. These hashes bind this review to the submitted versions; STATUS itself is operational metadata and is not one of the 12 science/frozen inputs.

| Input | SHA-256 |
|---|---|
| QUESTION.md | `26a55f48dd4c0354f7315b621b520f66007462c35ab33d47ddc68e2370848c42` |
| OPERATION_PROTOCOL.md | `beb4fc8233e62ff341223c3db778985039abbd30c21c4b4bc3080c1324f9a6b7` |
| DISPATCH.json | `01066ffa23fa464b0f86e9157ad3fbde4d8a99b344c0d2471e8cc2926167e4bb` |
| DISPATCH_MESSAGE.md | `da084792c0e4ba8186e3d45237068638e3e42ece9ef0540635785721db1af07e` |
| THEORY.md | `88a9d5524498baa52fa958e9779f45278ebe2de9a7e1f75557f4c9360c4ca948` |
| RESULT_ZH.md | `c8da384664d06c3b79ccd0ebd8b50d709183de61064a5434a4ceea68126a525e` |
| AUTHOR_FORCED_OUTPUTS.md | `f17753c61dd009a62ccb84022b7c725f8a8ec85ac88154780638d562ca6b5a07` |
| AUTHOR_GLOBAL_TOKENS.md | `fc498ca84307a2d128c5a90d8d458e55c1b94d2412504700092ce08d5377c9af` |
| AUTHOR_CRITICAL_CHECK.md | `a1e6ac55e3d3c67ea92e6983353462bffec0baf2b9f6b34d022ef82fd50c07df` |
| FAILED.md | `91d528a604cbfdc67c5eb872411ea66c0fdf3ba1a1497e29d19378e25342de8d` |
| SOURCE_BINDINGS.json | `56fe6e331f21b1f92a4060101014d65440cc257fb7107215c06c30c1db915bdb` |
| RESOURCE_LEDGER.json | `19929c5e7af826bc5c03cf7625ae6a2cedc0441bb6344c0c45eb9c4ffb32a9f2` |

## 8. Bound-source hashes and protocol identity

Paths below are relative to `research/pivot_20261024/R_paid_structural_recourse/`. All six complete-file hashes match SOURCE_BINDINGS, although content reads were bounded to the stated roles.

| Bound source | SHA-256 |
|---|---|
| round8_approximate_step_repair/THEORY.md | `4f23864d4fab9a838ab58a099aa423a37b7468b4763e28385a4a57716b0e655a` |
| round8_approximate_step_repair/FAILED.md | `c767fe2c67076cbb81648162f0b3155a011ed6d1759ece781849b02f0bd2dc24` |
| round8_approximate_step_repair/COORDINATOR_ACCEPTANCE.md | `45d763d5e8b1e052647f43130ee44041459c35a5f0a505b3a42e9321e603048e` |
| round4_absolute_resources/THEORY.md | `7850b1da806d55666c3fd3dc4c64f17e831ea479f610372a3f1856fd023a548b` |
| round4_absolute_resources/AUTHOR_EPOCH.md | `a085c8b7e2cebc1b1b71f1ab416407d4d329e210534125be65b50903516db7c9` |
| round6_single_halving_jump/THEORY.md | `b33d081d1ce00a8c9c413e0f14c91bb3365f1a92cd9d417fe9a77ddd5335a32c` |

The complete OPERATION_PROTOCOL.md bytes in rounds 3, 4, 5, 6, 7, 8 and 9 were compared directly: **all seven are byte-identical**, each 2388 bytes with SHA-256 `beb4fc8233e62ff341223c3db778985039abbd30c21c4b4bc3080c1324f9a6b7`. This confirms that the R9 lower bound uses the inherited original protocol.

The report's own final SHA-256 is to be reported externally after saving, avoiding a self-referential hash claim. Coordinator acceptance and final-manifest publication remain the parent's separate bounded tasks.
