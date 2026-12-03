# R7 唯一独立正式复核：PASS

Task: `P09-R7-JUMP-ACTION-COUNT`  
Reviewer: `/root/r7_unique_formal_review`  
Review date: 2026-10-27 UTC  
Stable-input intake: the 12 input hashes recorded below in the R7 `STATUS.json` supplied at review start.

**Verdict: PASS — complete negative answer to the frozen fixed-current single-jump action-count question.** The recursively specified legal sources have \(N=2a\), \(a\ge3\), unique interval endpoints \(P\in O_a\), \(Q\in O_{a+1}\), and

\[
U_{a+1}<U_a/2,\qquad D(P,Q)\le\beta/2,\qquad
J_{\rm jump}(P;a,a+1)=a-1\longrightarrow\infty.
\]

The uniqueness and injection arguments cover the entire qualified-target set and every true minimum ordered injection. The result does not establish that the displayed \(a\) is an actual anchor of a path initialized at capacity 2, a superlinear lower bound for arbitrary complete factor-2 paths, or a general cumulative-mass result. R6 remains valid.

## 1. Independence, permitted scope, and correction accounting

This is the one formal independent review of the stable R7 submission. I did not participate in its construction, author checks, or preformal consolidation. I read all 12 bound inputs and all six bound source files. I independently checked the new analytic argument and the uses of accepted results; I did not reopen the older research batches or perform external originality review. No other reviewer or agent was spawned. The only file written by this reviewer is this `INDEPENDENT_REVIEW.md`.

The live `research/continuous_20261012/STOP.json` was read at intake and checked again before writing. It remains active with `requested_at_utc = 2026-10-27T21:25:26.099267+00:00`, mode `finish_current_batches_then_pause`, and explicitly includes `P09-R7-JUMP-ACTION-COUNT`. Its allowed actions include necessary existing-batch author consolidation and unique formal review, result preservation, and coordinator intake. This review is that bounded completion. No newer immediate-stop instruction was observed. After the parent's final binding/intake, the task must remain fully paused until a new direct human resume instruction.

| Formal-review issue category | Discovered | Resolved through changes | Outstanding |
|---|---:|---:|---:|
| Blocking issues | 0 | 0 | 0 |
| Scientific corrections | 0 | 0 | 0 |
| Wording corrections | 0 | 0 | 0 |

No change to a bound input was requested or made during this review. Formal reviews: **1**. Formal-review correction groups: **0**.

The two separately recorded preformal author groups are preserved as author history, not reclassified as formal corrections:

1. **One proof-detail consolidation group:** `AUTHOR_GROWING_SOURCE.md` supplied the explicit lambda barrier and explicitly retained the both-new-singletons competitor class. These two details constitute the one already recorded author group.
2. **One drafting-typo group:** `AUTHOR_ACTION_UPPER.md` changed “continuity” to “contiguity” in the interval classification. This did not change the proof.

The abandoned matching, equal-scale, independent-cluster, and undeveloped threshold-block ideas remain recorded in `FAILED.md` and the author notes. None is used as a proved ingredient of the endpoint.

## 2. Original objective and auxiliary seed

The accepted flat-report intervalization in R4 `THEORY.md` §2 identifies the exact interval optimum value with the original unrestricted deterministic at-most-\(k\) value \(U_k\). This is the appropriate dependency: R7's endpoint sets \(O_k\) are precisely exact-\(k\) interval optimizers attaining that original value. The argument does not substitute an interval-restricted denominator or assert uniqueness of all unrestricted noninterval representations.

Strict posterior order and strict entropy concavity imply a strictly improving split whenever an interval cell has at least two atoms. Together with interval attainment, this gives \(U_{s-1}>U_s\) for every required \(2\le s\le N\), including the \(U_1>U_2\) comparison in the first extension. Interior positive atoms ensure \(U_k\ge H_0>0\). All displayed risks retain the singleton entropy baseline.

For the four-atom seed, write \(w\downarrow0\), \(L=\log(1/w)\). The masses \((1/2-w,w,w,1/2-w)\) normalize exactly and are positive for sufficiently small \(w\). The posteriors \((w^2,1/4,3/4,1-w^2)\) are strictly ordered and interior. I checked the complete three-element lists at both capacities:

| Capacity | Partition | Leading TOTAL risk |
|---|---|---|
| 2 | \(12\mid34\) | \((w/2)L+O(w)\) |
| 2 | \(1\mid234\) | \(wL+O(w)\) |
| 2 | \(123\mid4\) | \(wL+O(w)\) |
| 3 | \(1\mid23\mid4\) | \(2w\log2+O(w^2L)\) |
| 3 | \(12\mid3\mid4\) | \((w/4)L+O(w)\) |
| 3 | \(1\mid2\mid34\) | \((w/4)L+O(w)\) |

These coefficients follow from \(Mh(z/M)=z[\log(M/z)+1]+O(z^2/M)\). The minority mass in 12 is \(w/4+O(w^2)\), and that in 234 is \(w+O(w^2)\). The middle pair has mass \(2w\) and mean \(1/2\), so its risk is exactly \(2w\log2\). Thus the claimed two optima are uniquely optimal for sufficiently small positive \(w\), their ratio tends to zero, and the strict half condition holds. The first fine report is \(w^2\), strictly smaller than the first coarse pair report. No numerical risk evaluation was needed.

The seed is auxiliary. One extension gives \(N=6,a=3,b=4\), and all delivered sources thereafter satisfy the frozen \(N\ge5\), \(2\le a\le N-2\), and \(a<b\le N-1\) requirements.

## 3. Extension lemma: legality and exclusion of all other partitions

Fix an old finite source and its unique \(P\in O_a\), \(Q\in O_{a+1}\), with \(q_Q<q_P\). The function \(\kappa(q)=-\log(1-q)\) is strictly increasing on \((0,1)\), so a positive \(c\) strictly between the two coefficients exists. Scaling old masses by a fixed \(\lambda>0\) and prepending masses \(1-\lambda-v,v\) gives total mass exactly one. After fixing \(\lambda<1/4\), sufficiently small positive \(v\) gives

\[
1-\lambda-v>0,\qquad 0<v^2<c/\log(1/v)<x_1.
\]

The old order and interior condition survive unchanged. Each selected successor is a legal finite source; no zero-mass or endpoint-posterior limit is itself used as a family member.

**First-cell barrier.** An interval first cell touching an old atom contains old atom 1. Put \(A=m_1x_1>0\). The main proof's version is valid: its positive-label mass is at least \(\lambda A\), and its report is at most \(3\lambda\) for sufficiently small \(v\) at fixed \(\lambda\). The latter follows from the limit upper bound \(\lambda/(1-\lambda)<3\lambda\) and the finite prefix family. Therefore its risk is at least

\[
\lambda A\log(1/(3\lambda)).
\]

Choosing \(\lambda\) with \(A\log(1/(3\lambda))>2\log2\) creates a strict barrier against pair-prepending competitors, whose costs tend to \(\lambda U_a\) and \(\lambda U_{a+1}\le\lambda\log2\).

I also checked the author's explicit alternative \(\lambda=\exp\{-4-4\log2/A\}\). At \(v=0\), the subset consisting of new atom 1 and old atom 1 has mass greater than \(1/2\), label mass \(\lambda A\), and risk bounded below by

\[
\lambda A[\log(1/\lambda)-\log2-\log A]>4\lambda\log2.
\]

Adding atoms cannot decrease this unnormalized cell entropy: concavity gives \(r(C\cup D)\ge r(C)+r(D)\ge r(C)\). Continuity preserves a bound above \(2\lambda\log2\) for small positive \(v\). This is a rigorous sufficient first-cell exclusion. The main and author choices are compatible sufficient versions, not a conflicting parameter prescription.

**Exhaustive remaining classes.** At new capacity \(k\in\{a+1,a+2\}\), after that barrier, exactly three possibilities remain:

1. New atoms 1 and 2 form a pair; the old source has \(k-1\) cells.
2. New atom 1 is singleton and new atom 2 joins a nonempty initial old cell; the induced old partition has \(k-1\) cells.
3. Both new atoms are singleton; the old source has \(k-2\) cells.

Interval order makes the list exhaustive. In particular, class 3 cannot be omitted. It is excluded because its risk is at least \(\lambda U_{k-2}>\lambda U_{k-1}\), whereas a class-1 candidate tends to \(\lambda U_{k-1}\).

At the two old counts \(a,a+1\), there are finitely many interval cut masks. Uniqueness gives a strictly positive gap to every other mask. Scaling by the already fixed positive \(\lambda\) leaves positive gaps. Continuity then preserves the unique old optimum in the attachment class for sufficiently small \(v\); in the pair class, the added risk is common to every old mask. This justifies reducing to two final branches without assuming that only those two candidates existed. No uniform gap in the recursion depth is needed or claimed.

## 4. Coefficients, branch switch, and recursive selection

The new pair has mass \(1-\lambda\) and label mass

\[
z_v=(1-\lambda-v)v^2+cv/\log(1/v).
\]

The same entropy expansion gives \(r(12)/v\to c\); the fixed factor \(1-\lambda\) does not alter this coefficient. Both new singleton risks are \(o(v)\): the first is \(O(v^2\log(1/v))\), and the second is \(v h(c/\log(1/v))=o(v)\).

For an old cell of fixed scaled mass \(M=\lambda m_C>0\) and mean \(q\in(0,1)\), use the entropy perspective \(f(M,z)=M h(z/M)\). Its first derivatives at \(z=Mq\) give

\[
f(M+v,Mq+vt(v))-f(M,Mq)
=v[h(q)+(t(v)-q)h'(q)]+o(v).
\]

Since \(t(v)\to0\), the coefficient is \(h(q)-qh'(q)=-\log(1-q)=\kappa(q)\), with the asserted sign. Fixed positive \(M\) and interior \(q\) justify Taylor expansion. Uniformity over the finite old partition collection follows by taking the minimum of finitely many admissible neighborhoods.

At the new coarse capacity the coefficients are \(c<\kappa(q_P)\), selecting the new pair followed by \(P\). At the new fine capacity the inequality is reversed, \(\kappa(q_Q)<c\), selecting singleton new atom 1 and attachment to the first cell of \(Q\). All other competitors have already been excluded, so these are unique global interval optima.

The old strict margin survives:

\[
U^+_{a+1}/2-U^+_{a+2}
=\lambda(U_a/2-U_{a+1})+O(v)>0
\]

for sufficiently small \(v\). The new fine first mean is exactly \(v^2\), while the coarse first mean is a positive mixture of \(v^2\) and the strictly larger \(t(v)\), so the needed first-mean inequality is renewed exactly.

The order of choices is essential and correctly maintained: fix the old finite source, choose \(c\), fix sufficiently small \(\lambda\), then choose \(v\). Each finite list of strict requirements holds throughout a sufficiently small positive-\(v\) interval. The next induction step is undertaken only after that successor is fixed. The construction therefore yields a finite legal source for every \(a\ge3\), rather than a fixed-\(N\) limiting diagram.

The optional least-integer prescription in `AUTHOR_GROWING_SOURCE.md` is legitimate as an exact-real definition. The seed and extension proofs establish that the respective sets of integers \(B,T\ge2\) are nonempty before their least elements are invoked. The finite strict-risk predicates and legality predicates consequently select actual parameters. This is not a claim of an efficient comparison procedure, a uniform elementary threshold, bounded encoding precision, or an executed numerical search.

The new cuts are \(\{2\}\cup(P_{\rm cut}+2)\) and \(\{1\}\cup(Q_{\rm cut}+2)\). Starting from the seed, these are exactly all even and all odd interior sites at the claimed capacities. Since the strict half occurs at \(b=a+1\), it is automatically the first strict half after \(a\); there is no intermediate integer capacity to check.

## 5. Full target and minimum-injection quantifiers

At each delivered source, \(O_a=\{P\}\) and \(O_{a+1}=\{Q\}\). For the unique fine target, the two admissible ordered injections \(2i\mapsto2i-1\) and \(2i\mapsto2i+1\), \(1\le i\le a-1\), cost

\[
L=\sum_{i=1}^{a-1}m_{2i},\qquad
R=\sum_{i=1}^{a-1}m_{2i+1},\qquad
L+R=\sum_{j=2}^{2a-1}m_j=\beta.
\]

Therefore the true minimum cost satisfies \(D(P,Q)\le\min(L,R)\le\beta/2\). The unique target passes the exact frozen outer filter. These cost witnesses are not asserted to be true minimum injections and are not silently substituted for them.

Every target site is odd and every old site is even. Thus **every ordered injection** has \(j(\pi)=a-1\). This includes every true minimum and every minimum tie; existence follows from finiteness. The outer set has exactly one qualified target. Both minimizations in the definition are therefore fully accounted for, and

\[
\frac{J_{\rm jump}(P;a,a+1)}{(a+1)-a}=a-1=N/2-1\to\infty.
\]

There is no favorable fixed-old tie hidden in this conclusion: the old interval optimum is unique as well. There is also no need to assume a maximum-common-cut selection or to optimize \(D\) across a restricted target subclass.

## 6. Real execution, denominators, and full-path limitations

The accepted R4 `AUTHOR_EPOCH.md` minimum-injection lemma and R6 execution apply with \(b=a+1\). There are no early-birth stages. Choose a true minimum injection, move right-moving old tokens in decreasing order and left-moving tokens in increasing order, and finish with the one \(S\) at the unmatched target. Each move uses the same permanent old token and a legal adjacent-cell merge/resplit. No target equality can produce a zero move in this family. Hence the realization has exactly \(a-1\) nontrivial \(E\)'s, one \(S\), and \(M=D(P,Q)\le\beta/2\).

The alternating geometry also confirms the schedule directly: an ordered injection from \(a-1\) cuts into the \(a\) odd targets omits exactly one target, so each old cut is assigned its left or right neighboring odd site. The stated ordered schedule cannot cross another permanent token. This is a check of the supplied realization, not an additional research claim.

At stage allowance \(K=a+1\), each \(E\) begins with \(q=a\) complete cells and the documented resident sequence is

\[
q,\ q+1,\ q+1,\ q,\ q-1,\ q,\ q.
\]

The last \(S\) gives \(K\) cells; therefore \(W\le K\), within the unchanged \(K+1\) allowance. Transactions and buffers are closed at output. Source tables, reports, token records and proof comparisons are accounted separately, not treated as resident free physical model copies.

For each actual adjacent pair \(A,B\) and resplit children \(A',B'\), the submitted formulas give every pre/merge/post TOTAL risk:

\[
R(P),\quad R(P^-)=R(P)-r(A)-r(B)+r(A\cup B),\quad
R(P')=R(P)-r(A)-r(B)+r(A')+r(B').
\]

Buffer creation serves \(P\); merged-route commit, releases, and report preparation serve the true \(P^-\); resplit serves \(P'\). \(S\) serves the old partition until refinement commits. Stage entry and **all** these states use original \(U_{a+1}>0\), even when the merge reduces the number of serving cells. No transient quality ceiling is introduced, and no smaller-capacity denominator is substituted. The final output is the exact \(Q\).

The lower bound is for the fixed-current endpoint interface. Even though the local cut-disjointness statement covers nonminimum injections into this same exact target as well, it does not establish an impossibility for other complete path mechanisms, other allowed outputs, or globally chosen anchor trajectories. In particular, the supplied proof does not force this \(a\) to occur in the strict-half anchor list initialized at 2.

R6's accepted full-path bounds \(M\le\beta L/2\), \(J\le\sum_{s<L}(a_s-1)\), \(S=N-3\), \(W\le K_{\rm stage}\) are preserved. R7 refutes a universal per-jump \(C(b-a)\) replacement, not a general linear-action full-path theorem or the R5 cumulative constant question. The R5 mass-localization dependency is used only as preserved context for why a mass estimate alone did not prove a token-count estimate; no unsupported implication from it enters the new proof.

Exact source construction/access, prefix storage, optima and finite-gap certification, all-target and true-minimum-injection selection, rejected comparisons, source/report bit precision, routing, token metadata and logs remain separate offline costs. The proof makes no training, computation, encoding-efficiency, external-originality, or practical network-benefit claim.

## 7. Exact input bindings: 12/12 match

The following SHA-256 values were independently computed from file bytes and exactly matched the corresponding frozen/scientific entries in the intake `STATUS.json`. All 12 files were read in full.

| R7 input | SHA-256 |
|---|---|
| `QUESTION.md` | `69e684e526c33b048d54b4bae6ded210404a75311d3ab5b8e9f4babdac51c4d9` |
| `OPERATION_PROTOCOL.md` | `beb4fc8233e62ff341223c3db778985039abbd30c21c4b4bc3080c1324f9a6b7` |
| `DISPATCH.json` | `3016508678401d1372c56ee59e1da1d88e38e40169845242951d21ec01719d0d` |
| `DISPATCH_MESSAGE.md` | `42a7417ae8487d4302dad61939082726d1207019668f48aa6576ef9c713c12e9` |
| `THEORY.md` | `3f68304f57fd6e90d4945a48e15fe66a743aafe5c67ceece85080ec384cf4e0e` |
| `RESULT_ZH.md` | `bb4a6ec3b57ef4ab0855cf6a90bcb049a71b1d65db018a2858d14592c7be3339` |
| `AUTHOR_GROWING_SOURCE.md` | `18ed9b55dfb0bc54758075a07fccb6d746f9096bce43bb138ab360dd10cd6959` |
| `AUTHOR_ACTION_UPPER.md` | `6ae74fb17acb73f55397eca2f9e0a07fea14b7cb306230514cad491e817a8f92` |
| `AUTHOR_HIERARCHICAL.md` | `0591e59381bcc307a1e544bd0eaaa7919055fc74ce899ef1f8b33412a19eda32` |
| `FAILED.md` | `6271bd2f47dc048d50c24bae1708245ecdc6d517b93fbca750dde6399f133e5f` |
| `SOURCE_BINDINGS.json` | `8ee0e3d890201da70989e92aa162e820e131fb6ba8ffadf968dc6873729ed5e9` |
| `RESOURCE_LEDGER.json` | `4b85ea697286855172ae64899b493612d060ac087845709d19fd6a8395c02e1b` |

## 8. Exact dependency bindings: 6/6 match

Paths below are relative to `research/pivot_20261024/R_paid_structural_recourse/`. Each source was read; its byte hash exactly matches the corresponding entry in `SOURCE_BINDINGS.json`.

| Bound source | SHA-256 |
|---|---|
| `round6_single_halving_jump/THEORY.md` | `b33d081d1ce00a8c9c413e0f14c91bb3365f1a92cd9d417fe9a77ddd5335a32c` |
| `round6_single_halving_jump/FAILED.md` | `60a08bfd6c4f90de213751e8d9a868febd2dd6ca199121802a80c958a0c4c5be` |
| `round6_single_halving_jump/COORDINATOR_ACCEPTANCE.md` | `be1f5a37923c148150889c26f6c6cbca9af2f5d950733cc16a5bb7840ffa5c0c` |
| `round4_absolute_resources/THEORY.md` | `7850b1da806d55666c3fd3dc4c64f17e831ea479f610372a3f1856fd023a548b` |
| `round4_absolute_resources/AUTHOR_EPOCH.md` | `a085c8b7e2cebc1b1b71f1ab416407d4d329e210534125be65b50903516db7c9` |
| `round5_anchor_mass/AUTHOR_STRUCTURE.md` | `6a3affb84494b82f51f6edb4e3a7a0d401f30afede65abf2f12f77ae3a66d097` |

Protocol identity was checked by direct byte comparison, not only by matching names: `OPERATION_PROTOCOL.md` in R3 `round3_general_composition`, R4 `round4_absolute_resources`, R5 `round5_anchor_mass`, R6 `round6_single_halving_jump`, and R7 `round7_jump_action_count` is **byte-identical**, each **2,388 bytes**, SHA-256 `beb4fc8233e62ff341223c3db778985039abbd30c21c4b4bc3080c1324f9a6b7`. The inherited R3 heading is retained provenance.

## 9. Resource ledger and final disposition

This review performed analytic reasoning, bounded file reads, administrative byte/hash checks, and the write of this review only. Its ledger is:

| Review activity | Count |
|---|---:|
| Scientific numerical risk evaluations or runs | 0 |
| Parameter scans or least-integer searches | 0 |
| Simulations | 0 |
| Training fits/runs | 0 |
| External searches | 0 |
| Installations, paid actions, uploads | 0 |
| New or messaged user chats | 0 |
| New agents or additional formal reviewers | 0 |
| Frozen, old-batch, or global-control edits | 0 |
| Formal independent reviews | 1 |

The bound author resource ledger separately records zero scientific numerical work, scans, simulations, training and external search for the batch; this review found no conflicting claim or executed calculation in the inspected submission. Symbolic asymptotics and the optional exact-real selection definition are not reported as executed numerical experiments.

**Final disposition: PASS; no required correction and no unresolved blocking issue.** The complete negative endpoint and its precise limitations are supported by the inspected proof. The two preformal author correction groups remain distinct from the zero formal corrections. The review is ready for the parent's final manifest and bounded coordinator intake, followed by full pause. The SHA-256 of this completed review is reported externally to the parent after the file is finalized; no self-referential hash is embedded here.
