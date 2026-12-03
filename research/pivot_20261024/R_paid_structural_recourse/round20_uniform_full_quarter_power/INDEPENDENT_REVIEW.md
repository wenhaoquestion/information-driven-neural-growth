# R20 sole independent formal review — PASS_STRICT_PARTIAL

Task: P09-R20-UNIFORM-FULL-QUARTER-POWER.
Reviewer: /root/r20_unique_formal_review, a nonauthor appointed only after the stable input capture. This is the sole original formal report; no delegation, coauthorship, second review, or old-review reopening occurred.
Report written at UTC: 2026-10-28T16:43:33.841129+00:00.

## 1. Decision and exact scope

**PASS_STRICT_PARTIAL.** The submitted three partial results are valid on their stated original domains. Required formal-review corrections: **0**. Both frozen endpoint achievement flags remain **false**:

- `positive_endpoint_achieved = false`: no absolute source-independent coefficient in a complete bound C epsilon^(-1/4) has been proved.
- `negative_endpoint_achieved = false`: no true-source family with divergent epsilon^(1/4) times the infimum over all qualified complete histories has been proved.

These are unresolved endpoints, not findings that either mathematical possibility has been disproved. The valid H0-dependent complete upper bound and the plateau family's cheap complete witness are strict partial progress. No entropy floor is silently added to the unrestricted source domain.

Defect counts in the stable reviewed package: scientific 0; formula/scope 0; physical-protocol/quantifier 0; integrity/provenance 0; editorial/metadata requiring correction 0. The separately preserved **one author-stage correction A0** predates this review and is not a formal-review correction. The pre-review zero formal-review counts in STATUS/RESOURCE_LEDGER/archive correctly describe the captured input state.

## 2. Read scope and administrative integrity

I checked the live STOP path absent at intake. The supplied direct human authorization is RESUME13_AFTER_PAUSE/continue; no later human pause reached this review. I read all five frozen inputs, THEORY.md, all three complete final author appendices, all three complete DEVELOPMENT_*.md records, FAILED.md, RESULT_ZH.md, STATUS.json, RESOURCE_LEDGER.json, SOURCE_BINDINGS.json and AUTHOR_STAGE_CORRECTIONS.json. I parsed both actual-first-write archives and the entire stable review archive, strictly decoded every payload, and compared the decoded bytes rather than reconstructing historical documents from the stable versions.

The stable REVIEW_INPUT_BASELINES.json is **287429 bytes**, SHA256 **0abb154439a75d9d643aa4613d6f02a701d576de33b52e231a91756aa32ff060**. It records capture at **2026-10-28T16:34:39.291200+00:00**, before this formal review, with formal_reviews_before_capture=0. Its 20 distinct inputs total **212078 payload bytes**. All 20 passed canonical strict Base64 decoding, stated byte length, SHA256, strict UTF-8 roundtrip, control-byte checks, JSON parsing where applicable, and byte-for-byte equality to their current files. All 20 were rechecked immediately before this report's exclusive first write.

Exact reviewed input bindings (paths are relative to this R20 directory):

| File | Bytes | SHA256 |
|---|---:|---|
| AUTHOR_FIRST_WRITE_BASELINES.json | 69701 | 3bf8318fc81e4a4af78bf2f05099b249ab81d4cbb0cf91d7b23d9f6cd7199614 |
| AUTHOR_FULL_AMORTIZATION.md | 16904 | 1843fb72f3194ab4d741fb54ccffa42a07ee8a7522e4c369c59c726fc8bd8f89 |
| AUTHOR_REAL_SOURCE_LOWER.md | 14482 | 4c519cecb52077eac0413293e172709d3061b4f99972c4eef530ea6deae01b70 |
| AUTHOR_STAGE_CORRECTIONS.json | 1776 | 303aca6611f042f4e48ebde1f9d748af1e6829168b15b2dde40cd5925b93f514 |
| AUTHOR_UNCAPPED_EXCHANGE.md | 20131 | 482b623d5e1bbbb2709fd9b3a0f6cfe4791d8d728fd7f19bec463fdfff319b5e |
| DEVELOPMENT_AMORTIZATION_01.md | 5022 | eaeb8bac4c35718039730c959115101c8c5f461a66731b0e58eab461fe87c723 |
| DEVELOPMENT_BASELINES.json | 22727 | a278caab2a587c176e63646edf0c226f781a1efd126303f08c91c6b7ec7ca370 |
| DEVELOPMENT_SOURCE_01.md | 6918 | bc459c67af399a6bec1082452cdbc105dbe762614a62a08dfcd32750cc5d5fd0 |
| DEVELOPMENT_UNCAPPED_EXCHANGE_01.md | 4347 | ee30753ef2fab39b8079cc7c9ab1cede6b63c6509c4055e37e34699294d54bd6 |
| DISPATCH.json | 1906 | d513dc5839491cecd1bd0c62444a0649cff679d52b10a06324fc057c6e777e57 |
| DISPATCH_MESSAGE.md | 2315 | 02158c1056069e8fca6b10ab6722f56baa673eff058fb921f6d1f7b58987efe9 |
| FAILED.md | 4235 | 4065e910749c5d3862fbfb0be56eaaf943620c74dcc4d60c5c6902b804e0a48f |
| OPERATION_PROTOCOL.md | 2388 | beb4fc8233e62ff341223c3db778985039abbd30c21c4b4bc3080c1324f9a6b7 |
| QUALITY_ADDENDUM.md | 1006 | 3c21d2a20c4ec9dfd02b56950cfa48c55ccdb2334a5ab45a469833870f2f1f2b |
| QUESTION.md | 6796 | 163257995f41424316e0b510dd44e8974f8a7a0484d60f5246bf6d510ae93a60 |
| RESOURCE_LEDGER.json | 3080 | 574d629494d2622d1e2565762aef3c6c2bdcaf18a30e4956f0280e64daea5ec6 |
| RESULT_ZH.md | 2232 | 33c4e183aca91f2dd8c9fd780bfd3b5c5ceb8e6530a4509d6a77ece7ef6db5b8 |
| SOURCE_BINDINGS.json | 1958 | e7822a393d66e7601b8b195c1fc084a9be775480e21a2e9f3a881a9b830e824d |
| STATUS.json | 4660 | 9046f21e02b63a8c6c1edd86cd833ae8a5f63b875c9251eefd5ff3285326caf1 |
| THEORY.md | 19494 | 524faaa183b32c27ba774cac865e674e2a6c60152a6bcdb69c8422fc72240561 |

AUTHOR_FIRST_WRITE_BASELINES.json contains three actual appendix first-write payloads; DEVELOPMENT_BASELINES.json contains three actual early-development first-write payloads. All six independently passed the same strict payload checks. Their recorded captures are:

| Actual first write | Bytes | SHA256 | Captured UTC |
|---|---:|---|---|
| AUTHOR_UNCAPPED_EXCHANGE.md | 20131 | 482b623d5e1bbbb2709fd9b3a0f6cfe4791d8d728fd7f19bec463fdfff319b5e | 2026-10-28T16:23:36.965778+00:00 |
| AUTHOR_REAL_SOURCE_LOWER.md | 14482 | 4c519cecb52077eac0413293e172709d3061b4f99972c4eef530ea6deae01b70 | 2026-10-28T16:25:08.794610+00:00 |
| AUTHOR_FULL_AMORTIZATION.md | 16902 | d97e0ad3080bc3ca394f0771530dc6266699f8da8126c9111bb44fb832d3523e | 2026-10-28T16:28:19.135462+00:00 |
| DEVELOPMENT_UNCAPPED_EXCHANGE_01.md | 4347 | ee30753ef2fab39b8079cc7c9ab1cede6b63c6509c4055e37e34699294d54bd6 | 2026-10-28T16:19:00.912688+00:00 |
| DEVELOPMENT_SOURCE_01.md | 6918 | bc459c67af399a6bec1082452cdbc105dbe762614a62a08dfcd32750cc5d5fd0 | 2026-10-28T16:20:46.154554+00:00 |
| DEVELOPMENT_AMORTIZATION_01.md | 5022 | eaeb8bac4c35718039730c959115101c8c5f461a66731b0e58eab461fe87c723 | 2026-10-28T16:23:36.965014+00:00 |

All three development files and the uncapped-exchange and real-source appendices remain exactly equal to their stored first writes. Only the amortization appendix differs, by the following single recorded A0 edit.

A0's actual first write is 16902 bytes / d97e0ad3080bc3ca394f0771530dc6266699f8da8126c9111bb44fb832d3523e; its current reviewed version is 16904 bytes / 1843fb72f3194ab4d741fb54ccffa42a07ee8a7522e4c369c59c726fc8bd8f89. At zero-based byte offset **14146**, the exact old substring is

`M_B\le C_1w_B(w_B\ell_B^2/\delta_B)^{1/4}`

and the exact new substring is

`M_B\le C_1w_B(\ell_B^2/(w_B\delta_B))^{1/4}`.

Strictly decoding the recorded old/new Base64, substituting once into the actual archived first write, and retaining every other byte produces the current file exactly. The generated unified diff equals the recorded diff, and STATUS's correction record equals AUTHOR_STAGE_CORRECTIONS.json. The first-write capture at 16:28:19.135462 UTC precedes the correction record at 16:28:55.952169 UTC and the stable capture. The new full-history theorem A1 is unaffected. This correction restores the conditional R17 substitution a_B=(ell_B/w_B)^2 and its allowance weights w_B^(3/5) ell_B^(2/5); it proves no missing physical premise.

The wider-cluster development source and the narrowed final source are expressly distinguished. The weaker geometric-level calculation in DEVELOPMENT_AMORTIZATION_01.md is retained as historical development, explicitly unpromoted; this review does not certify it as a separate final original-source theorem. No historical calculation is substituted for the final strict-source plateau/complete-route proof. The final appendices' original first-write statements are historical provenance statements, with A0 separately disclosed.

All four predecessor source bindings passed current byte-length and SHA256 checks:

| Predecessor source (relative to R_paid_structural_recourse) | Bytes | SHA256 |
|---|---:|---|
| round19_triple_cell_phase/COORDINATOR_ACCEPTANCE.json | 7415 | 627764dfa469748eba0a836bd0d5ef6d2267714ffc15f843c1637d5813d9d26c |
| round19_triple_cell_phase/AUTHOR_TRIPLE_EXCHANGE.md | 20314 | a280571ff7fbe1db0f65cd8a112d3c22139273ccb8468212daad80c4d6a4e828 |
| round6_single_halving_jump/COORDINATOR_ACCEPTANCE.json | 2738 | d923a3c1e6cbc9e0a913ffbdc43be546d9c4ff97056e858a7c4dca31dfed6fb1 |
| round17_uniform_arbitrary_geometry/THEORY.md | 20488 | b08ac1d98cd789750579ef0209eb4aaba3d8d42049d07e911a4ce73ff06a39e5 |

I read the R19 acceptance JSON for its accepted small-cell tail scope and the R6 acceptance JSON for its accepted unrestricted fixed-current endpoint geometry. R19 does not supply an uncapped batch automatically. I also read the bounded R17 THEORY excerpt, lines 18–110, to check A0's conditional formula and unresolved interface premise. The other predecessor proof is context only; current required scientific lemmas are proved within this package. No predecessor formal report was reopened or re-reviewed. I separately verified **12 inherited-protocol byte comparisons**: both current OPERATION_PROTOCOL.md and QUALITY_ADDENDUM.md are identical to their corresponding R14, R15, R16, R17, R18 and R19 files.

## 3. Uncapped fixed-current physical chord batch

**Accepted.** The original unrestricted at-most-k optimum is correctly identified with an exact continuous representative by affine Bernoulli report losses, interval assignment and refitting. Strictly ordered original posteriors give strict improvement when an additional original split is possible. Thus original U_k and H0 are preserved, including intrinsic entropy.

The strict interval Monge inequality has the correct orientation: the entropy-perspective mixed derivative is positive because h''<0 and the two outer means straddle the pooled mean. Local discrete convexity follows from the count-balancing uncrossing argument; the direct adjacent-index proof in AUTHOR_FULL_AMORTIZATION §3 also applies on each local block. These are mathematical comparisons, not physical atom splitting or free model changes.

With actual P fixed, maximum-overlap exact Q exists in a finite class. In a deficit/surplus pair, the displayed chain of local marginal inequalities is correctly forced to equality by both endpoint optima and local convexity. Zero-cost comparison transfers can fill the deficit without losing old common endpoints, and replacing the equal-count restriction by actual P gains a missing common cut. This establishes nonnegative local count changes and one-cell unchanged blocks. The equal-height double uncrossing preserves separate p,q counts, including shared endpoints/zero-edge middle portions; the height-walk argument excludes PP and starting/ending P. This agrees with the specifically accepted unrestricted R6 geometry and is proved again in the current appendix.

Splitting **every** QQ creates exactly b-a alternating tasks. Arbitrarily long Q runs correctly create r=0, one-S tasks; they are retained as stages. No three-atom or other cell-length cap is used.

The key new identity is exact. H(S) retains all original P cuts plus the processed Q sets. Inserting other cuts decreases each split gain by the interval Monge inequality, so H is supermodular, including after grouping disjoint Q sets into tasks. For each processed chain, every p_i is the only old cut between its consecutive installed comparison endpoints q_(i-1),q_i. No other task has a cut in that interval. Removing those old cuts in the **scalar comparison** adds the constant unary tau_e, independent of all other task states. Hence

R(P(S)) = H(S) + sum_(e in S) tau_e

holds for arbitrary interaction order, and actual mixed risk is supermodular. This is not an unjustified pairwise extension of R19. H(S) is never physically resident or freely installed.

G(S)=R(P)-R(P(S)) is consequently submodular. The sum of remaining current marginals dominates G(all)-G(S); the maximum-current-gain recurrence has nonnegative coefficient (d-j-1)/(d-j). Thus G(S_j)>=j G(all)/d and **every** completed intermediate output lies below the exact endpoint chord. Candidate marginal positivity is unnecessary.

For any chosen task order, moving p_i to q_(i-1) in increasing i, or to q_i in decreasing i, keeps each destination strictly between current neighbors. Each move is a real adjacent E restoring the same token; the final missing target is inserted by exactly one S. Other task cuts remain outside the chain span, including zero-P tasks. The two real route charges sum to (q_r-q_0)/N, so selecting the cheaper route proves

M_batch <= sum_e (q_(e,r)-q_(e,0))/(2N)
        <= (1/2) sum_changed B (|B|-2)/N <= 1/2.

The intervals counted in this bound are disjoint; a two-atom changed block correctly has a zero span. Token identity choices made by the chosen direction persist at the exact endpoint and into later batches. Repeated later movements are charged again. The proof certifies risk and actual mass for the **same** route, from every fixed actual exact P, not an unexecuted injection or a reset endpoint.

## 4. Complete H0-dependent quarter-power bound

**Accepted on the full frozen source domain, with H0 dependence retained.** The actual-cell estimate G(C)<=w(theta_max-theta_min)^2 follows correctly from mean-report optimality, KL<=chi-square at (a+b)/2, the two square-root denominators, and the angular chord bound. It includes singletons. Mathematical angular-bin competitors give f_k=U_k-H0<=A/k^2 with A=pi^2/4 for the original exact values; the bins are not installed in the history.

Discrete convexity gives decreasing nonnegative slopes d_k, and for even a, d_a<=8A/a^3. The finite chord proof uses actual integer endpoint errors. For a nonfinal chosen chord of length ell, its one-step extension is inadmissible, giving delta<ell(d_u-d_v)/2. The nonfinal lengths and telescoping slope drops permit Cauchy–Schwarz and yield

m_[a,b] <= 1 + sqrt((b-a)(d_a-d_(b-1))/(2 delta)).

This reasoning does not assume monotonicity of all candidate chord errors. With b=min(2a,N-1), it yields 1+2 sqrt(A)/(a sqrt(delta)); unit, flat, final and truncated intervals are covered.

For delta=epsilon H0 and alpha=delta^(-1/4), the construction selects one free exact P2 and pays **every** exact stage through min(T,N-1), where T=2 ceil(c alpha) and c=sqrt(5) A^(1/4)/2. It then executes the selected dyadic chord bands from the actual inherited exact anchors until N-1 or an anchor a>=B=sqrt(A) alpha^2. The latter condition makes f_a<=delta, after which the same state has a qualifying S-only suffix. Exact anchors prevent accumulated chord error; U_k+delta<=(1+epsilon)U_k uses the original H0<=U_k.

There are at most B/T bands and their reciprocal start indices sum to at most 2/T. Charging each actual batch by 1/2 gives

M_full <= (T-2)/2 + (5 sqrt(A)/(2T)) alpha^2
       < 2c alpha = sqrt(5pi/2)(epsilon H0)^(-1/4)
       < 3(epsilon H0)^(-1/4).

The initial early exit, T>=B branch, truncated final band and N=5,6 are included. The proof does not pass an N-dependent prefix to a different argument or leave an entry uncharged. All prefix, scale transitions, ending and repeated motion belong to one complete history. The entropy-floor corollary is explicitly conditional. Since H0 may vanish, this theorem does **not** imply the frozen epsilon-only upper endpoint.

## 5. Same strict uniform family: plateau and cheap complete history

**Both simultaneous claims accepted.** For m>=8, J=m+2, n_j=2^(2^j-j), x_j=2^(-2^j), eta=epsilon/2^J and z_(j,l)=x_j(1+eta l/(n_j+1)), the directly specified finite original source has N=sum n_j equal-mass, distinct interior posteriors. Decreasing j followed by increasing l is the strict atom order. This is not a weighted-to-uniform equivalence or an executed source instance.

The entropy bounds m log(2)/N<=H0<=2m/N follow termwise. For a whole adjacent-cluster union, the between-means Jensen contribution is minimized by a=x_j and b=(17/16)x_(j+1). Dropping only the nonnegative failure-coordinate contribution is valid. With S=(1+beta/2)2^(-j)<1/4, the success-coordinate algebra gives at least log(2)-S log(2+beta)+beta 2^(-j-1) log(beta)>1/4. The signs, counts and normalization are correct.

A continuous k-cell partition's k-1 cuts spoil at most 2(k-1) cluster edges. At least m-2k+1 remain, and an alternating edge-color matching supplies disjoint whole adjacent pairs. A cell's Bregman sum dominates the sum of the within-subset minima, so these pair costs can be added without an independent-edge assumption. Applying the resulting (m-2k+1)/(8N) lower excess to an exact continuous representative of the **original unrestricted** U_k proves (U_k-H0)/H0>=1/32 through floor(m/4). Taking k growing with m disproves every source-uniform vanishing relative curve envelope, not only a quadratic one.

For the SAME narrowed family, the same-index comparison list y replaces z_(j,l) by x_j only in scalar analysis. Because all means stay in [x_J,beta x_3] and 0<h'(u)<=2^J log(2), **every** deterministic partition, including noncontinuous ones, satisfies

0 <= R(P)-R^0(P) <= delta_* < epsilon log(2)/(4N) <= epsilon H0.

Consequently U_k>=U_k^0. Whole-level affine report assignments provide comparison optima Q_k with exactly k whole-cluster groups for 2<=k<=m. Their actual-source evaluations obey R(Q_k)<=U_k^0+delta_*<=(1+epsilon)U_k. Comparison risk is never substituted as a physical service denominator.

Choose actual Q2 once as the qualified free initial state. At each stage to m, left-going old tokens moved in increasing rank and right-going tokens in decreasing rank reach the first k-1 target seams without crossing neighbors; S installs the last seam. All old and target seams have index at least n_J, so no E crosses any atom of the first dominant cluster. Each moved token costs at most beta_rest=(N-n_J)/N, and the stage sum explicitly charges all repeats. At Q_m all clusters are separate and R(Q_m)<=H0^0+delta_*<=(1+epsilon)H0, so ordinary S refinement continues to N-1.

The estimate beta_rest<=(m-1)n_(J-1)/n_J=(m-1)2^(1-2^(m+1)) gives the complete cost

M_full <= ((m-2)(m-1)/2) beta_rest
       <= (m-2)(m-1)^2 2^(-2^(m+1))
       < m^3 2^(-2^(m+1)) -> 0.

This includes the initial routing, all intermediate outputs, repeats and ending. For any epsilon_m down to zero, nonnegativity and this upper witness force epsilon_m^(1/4) mu(D_(m,epsilon_m),epsilon_m)->0. The family therefore cannot be the frozen divergent lower endpoint. The proof makes the curve/mass separation explicit without restricting the original all-history infimum.

## 6. Physical protocol and quantifier audit

Both complete witnesses output every k=2,...,N-1 and use exactly N-3 S actions. Every E precedes that stage's one S, truly merges adjacent cells, restores the same permanent token in the resplit, and charges all original crossed mass and every repeat. No permanent boundary deletion, token replacement, crossing, atom division, free reset or copied comparison model is used.

At new stage capacity K, q=K-1 complete cells follow the permitted resident lifecycle q,q+1,q+1,q,q-1,q,q, then S reaches K. Thus the witnesses have W<=K within the original allowance W<=K+1; no stricter requirement is imposed on other histories. The comparison cut sets, candidate scalar risks and token/source records are not treated as resident cell objects, and their computation/storage is separately charged conceptually.

The exact service formulas are correct:

R(old)=R;
R(merged)=R-r(A)-r(B)+r(A union B);
R(resplit)=R-r(A)-r(B)+r(A')+r(B').

Buffer creation serves the old state; merge routing, releases and new-report preparation serve the actual merged state; resplit commitment serves the new state. S serves its old state until refinement commitment. Each output releases the temporary buffer. Initial P2 is normalized by original U2, and every later entry, old/merged/resplit/buffer service state is normalized by the original **new-stage U_K**, regardless of transient cell count. No transient quality ceiling or J bound is added. All histories are finite; the values f_1, U_N and comparison U_k^0 are mathematical tools, not extra physical outputs or alternative denominators.

Selecting particular qualified initial states and exact anchors for upper witnesses does not narrow the original set of all qualified P2, all approximate outputs, larger cells or all finite legal complete histories. The original universal negative quantifiers remain intact and unsatisfied. The generic batch also establishes nonemptiness via exact unit stages, without promoting its elementary N-dependent fee to the desired bound.

## 7. Remaining gap, resource boundary and disposition

The uncapped interaction problem is solved by the new batch identity. What remains unproved is a same-history summability bound for actual local chain spans and repeated movement under jointly valid original-risk allowances, independent of H0. The R17 forest coefficient and optimized allowance expression remain conditional on an actual compatible construction at that selected vector. Fixed interfaces may create later original-U_k constraint regret; independent frontier certificates do not pay a chronological history. No C1 quantifier gap is silently closed, no arbitrary central/median/angular barrier is freely installed, and no previously closed method is revived.

This review performed **zero** source-instance/candidate numerical evaluations, scientific enumerations, parameter scans, simulations, training runs, external searches, installations, payments or uploads. The only computation was administrative file reading, hash/Base64/UTF-8/JSON verification, exact textual replay/diff, protocol-byte comparison and construction of this report. Finite optimum/gain/chord selections in the proofs are mathematical existence definitions, not executed experiments. Source access, selection/rejection, precision, refitting, risk reports, route choice/writes, permanent-token records, logs and storage remain separate resources. No efficiency, external originality or neural-training conclusion is certified.

The live STOP path was checked absent again immediately before the exclusive first write. Only this new INDEPENDENT_REVIEW.md was written by the reviewer. Frozen inputs, all 20 reviewed inputs, old deliveries, global controls and M70 were not modified. No user chat was contacted and no successor was opened. This original report must remain immutable; any subsequent administrative closure belongs in separate files and is not a second formal review.

**Final disposition: PASS_STRICT_PARTIAL; required formal corrections 0; pre-review author corrections 1 (A0); positive endpoint unresolved; negative endpoint unresolved.**
