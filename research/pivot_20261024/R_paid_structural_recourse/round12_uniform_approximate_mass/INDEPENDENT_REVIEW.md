# R12 unique independent formal review

Task: P09-R12-UNIFORM-APPROXIMATE-MASS. Review date: 2026-10-28.

**Verdict: PASS — complete positive endpoint on the frozen uniform domain.** For every N≥5, m_i=1/N and arbitrary strictly ordered interior binary posteriors, the submitted proof establishes one attained finite legal original factor-two path with M<16, exactly S=N−3 and W≤K. On this same uniform-source path, J≤NM<16N. No posterior separation from 0 or 1 is required.

This certification is limited to the stated uniform endpoint. It does not certify a separate nonuniform endpoint, a general-source linear-J bound, a transient-risk ceiling, efficient search or precision complexity, external originality, historical full review, or neural-training benefits.

## 1. Independence, authority, and immutable baseline

I am the separately delegated non-author reviewer `/root/r12_unique_formal_review`. I did not derive, propose, edit, or participate in any of the three author contributions or the integrated proof before their freeze. I received the stable question and review assignment, independently checked the submitted reasoning, and wrote only this report. The participating authors' mutual checks were not counted as formal reviews. I spawned no reviewers or other agents, edited no scientific inputs or old/global files, created no user chats, and sent no messages to other user chats. Communication with the parent used only the internal collaboration channel.

The exact live path `research/continuous_20261012/STOP.json` was absent at intake, at hash validation, and immediately before this report was written. No alternate historical STOP was treated as the live sentinel. The parent confirmed the current RESUME13_AFTER_PAUSE authority and that any new human pause would take priority. No new pause was received during review.

I read all four frozen controls, STATUS.json's review-input map, and all eight scientific inputs below. All twelve current SHA-256 values match that map, including the four frozen-input hashes. STATUS.json is an administrative index, not silently added as a thirteenth scientific review input. Its frozen status was `stable_complete_positive_draft_ready_for_unique_review`.

### Full 12-input review hash table

| Input | SHA-256 | Check |
|---|---|---|
| `QUESTION.md` | `08d219927abe44c0f5b0caae004dc4ff906f02703d1344f502c2caaa340b7f44` | MATCH |
| `OPERATION_PROTOCOL.md` | `beb4fc8233e62ff341223c3db778985039abbd30c21c4b4bc3080c1324f9a6b7` | MATCH |
| `DISPATCH.json` | `74f3bfffd308eb9a8c584b525cf28425382d13d05c8dda00eb13bb5ee06999ae` | MATCH |
| `DISPATCH_MESSAGE.md` | `3db2e333a5979ef8964b10a8f6b6cb344b9993a84df18a9d535d9e23473088ab` | MATCH |
| `AUTHOR_UNIFORM_UPPER.md` | `b9c58370ecb635e98916fcad0da115c6bed9f04713602a480962c338fd1807dc` | MATCH |
| `AUTHOR_ENTROPY_AMORTIZATION.md` | `c95a024ab00926ee699ca946da1df6c0be91923644b0a074a2b0600c41913e3b` | MATCH |
| `AUTHOR_UNIFORM_OBSTRUCTION.md` | `f5833ce15f54018752127cac211c75acba97678922fd377e1eaab5f715b2dd04` | MATCH |
| `THEORY.md` | `030b69e0f4ce51efd8eba6baa4c852a1712d5aa9882542dd11804a8c6f800d4f` | MATCH |
| `RESULT_ZH.md` | `c2068b3337c227d1bd07f38d1d6e7634af85d3ed65ed959fe6c6e123437bc7cb` | MATCH |
| `FAILED.md` | `4b128c0ec49401e5f2c97694fb9fda6bf4bc1ef87905d4e5b68d0205a0157460` | MATCH |
| `RESOURCE_LEDGER.json` | `6892ebee70e1600ae0930a87815b87fbd34b56edc0361f96a280cd8e078cec75` | MATCH |
| `SOURCE_BINDINGS.json` | `1ec23c33895f1b8cc6d649b43b9fea52fdb391c51bdb2bc2715b493b114689ba` | MATCH |

### Eight bound prior sources

All eight source files were independently rehashed and matched SOURCE_BINDINGS.json. Prior content reads stayed within these eight named files. No old formal review was reopened or rerun. R6/R4 are accepted dependencies; the present formal review verifies their actual stated hypotheses and the new R12 use of them rather than purporting to redo their historical acceptance. R10/R11 readings supply bounded scope controls and the interval-optimum bridge.

| Source path from workspace root | SHA-256 | Check |
|---|---|---|
| `research/pivot_20261024/R_paid_structural_recourse/round11_exact_approx_mass_separation/COORDINATOR_ACCEPTANCE.md` | `5354d579681beed8963aa79a84ba32ca23336a94cbf67483c44811e7e8aba93c` | MATCH |
| `research/pivot_20261024/R_paid_structural_recourse/round11_exact_approx_mass_separation/RESULT_ZH.md` | `b476da5c278fd255f4fef81489ed1c80cf653db40428b68b9bf1e7a7b924b53b` | MATCH |
| `research/pivot_20261024/R_paid_structural_recourse/round11_exact_approx_mass_separation/FAILED.md` | `b521f66fc48db8ef84d84b8c9126cf8aec948e2b2f2346c242ba942fd5de847c` | MATCH |
| `research/pivot_20261024/R_paid_structural_recourse/round10_full_path_mass/COORDINATOR_ACCEPTANCE.md` | `246163be8df60674b7ca74288991930ef732ac397f38cdce6ec57d59cdcfe89a` | MATCH |
| `research/pivot_20261024/R_paid_structural_recourse/round10_full_path_mass/THEORY.md` | `b487d004a8c265c00d2105bf7cfa5715b6f77c507b36a5e42fddf181c4aea54e` | MATCH |
| `research/pivot_20261024/R_paid_structural_recourse/round6_single_halving_jump/COORDINATOR_ACCEPTANCE.md` | `be1f5a37923c148150889c26f6c6cbca9af2f5d950733cc16a5bb7840ffa5c0c` | MATCH |
| `research/pivot_20261024/R_paid_structural_recourse/round6_single_halving_jump/THEORY.md` | `b33d081d1ce00a8c9c413e0f14c91bb3365f1a92cd9d417fe9a77ddd5335a32c` | MATCH |
| `research/pivot_20261024/R_paid_structural_recourse/round4_absolute_resources/AUTHOR_EPOCH.md` | `a085c8b7e2cebc1b1b71f1ab416407d4d329e210534125be65b50903516db7c9` | MATCH |

## 2. Detailed independent scientific checks

### 2.1 Endpoint gap and maximal-tail certificate — PASS

For 0<x_i≤z≤1/2 in a block of mean u, concavity gives H(A)≥m(A)u h(z)/z. The two elementary bounds used in the submission give

\[
G(A)/m(A)\le u[1+\log(z/u)]\le z.
\]

The last inequality holds on the entire range 0<u≤z, not merely asymptotically near zero. Reflection supplies the right-tail case. Positive source mass and strictly interior posteriors ensure all quantities used in these comparisons are defined. Gap monotonicity follows from the Jensen gap of appending one atom.

Each nonempty posterior half admits its endpoint singleton, so the longest safe prefix/suffix exists. The two tails are disjoint and their total gap is at most H0/2. If a half has remaining core mass, its first excluded atom extends the tail within that same half; maximality therefore makes precisely that extension unsafe. This yields H0<4z. The remaining half-core atoms have entropy at least h(z), yielding both H0≥β_side z log(1/z) and H0≥β_side z log 2. Combining them gives

\[
\beta_{\rm side}\log((\log2)/H0)
<4+\beta_{\rm side}\log(1/\beta_{\rm side}).
\]

A zero remaining-side mass contributes zero without inventing an excluded atom. Summing the two valid side inequalities and using t log(1/t)≤1/e proves the stated β log((log2)/H0)≤8+2/e. This argument survives arbitrarily small H0 and arbitrarily endpoint-near posteriors. I found no hidden uniform interior-distance assumption.

### 2.2 Original unrestricted optimum and capacity-preserving comparison — PASS

The denominator remains the original unrestricted deterministic at-most-k TOTAL optimum. Fixed-report binary log loss is affine in the ordered posterior; its lower-envelope assignment can be made consecutive, and refitting cannot increase risk. Thus an interval representative exists. For strictly ordered source points, refinement of a nonsingleton interval strictly decreases entropy risk, so an exact-k representative is available within the relevant source-size range. This also applies to the compressed source's strictly ordered interior means.

The comparison U_k≤V_k is valid because any compressed partition expands to a partition of the original atoms with exactly the same TOTAL risk. For the reverse bound, processing a prefix with an internal cut adds at most its single right interface and removes at least one internal cut. Refinement before merging does not increase risk; merging only the fragments inside the tail increases risk by at most its Jensen gap. The reflected suffix operation cannot restore an internal prefix cut. The final candidate therefore respects both tails, uses at most k cells and costs at most U_k+G. An exact-k compressed representative can be obtained by further refinement when k≤q.

This checks U_k≤V_k≤U_k+G≤3U_k/2 on the explicitly stated range 2≤k≤min(q,N−1). It does not validate arbitrary interior-block compression, and the proof does not rely on such a claim. Overlaying and removing cuts here is solely an offline comparison; no physical token is deleted or freely moved by it. Hc=V_q=H0+G is the compressed intrinsic entropy, while all physical denominators remain original U_K.

### 2.3 Fixed compressed source and inherited theorem hypotheses — PASS

The compressed atom masses are positive and sum to one; ordered disjoint blocks have strictly increasing interior means. The two tails are chosen once, so every paid transition is on one fixed compressed source. R6 THEORY §1 and its coordinator acceptance explicitly state the arbitrary-capacity theorem for every fixed actual old exact optimum, without requiring a halving condition. R12 uses it only for q≥5 and 2≤a<b≤q−1. No minimum-mass hypothesis from R6's later O(log log N) corollary is imported into the endpoint theorem.

The endpoint-interior compressed mass is β_c=1−w_1−w_q≤β. Both nonempty tails give equality; if only one half exists, the other compressed endpoint is a core atom and the inequality is stronger. At least one chosen tail is nonempty. Consequently the inherited transport bound is at most β/2 per actual reconstruction, including one-sided sources. No theorem is applied between changing compressed domains or from a substituted old endpoint.

### 2.4 Original-risk event rule and compatible anchor sequence — PASS

The first event is the least b>a with original U_b<V_a/2. Therefore all intervening capacities t satisfy V_a≤2U_t. Early S actions produce genuine refinements of the retained anchor, hence legal original factor-two outputs at every such t. At the new anchor,

\[
V_b\le U_b+G\le(3/2)U_b<(3/4)V_a.
\]

The middle comparison uses H0≤U_b and G≤H0/2; it never assumes that V_a equals original U_a. The physical chosen endpoint itself becomes the next old anchor. This inductive statement is sufficient to concatenate all costs on one history, including arbitrary ties of exact compressed optima. Equality U_t=V_a/2 correctly stays in the no-event interval. If no event remains, ordinary S refinement supplies all remaining compressed capacities.

### 2.5 True minimum injection and actual early-S/E/final-S execution — PASS

The R6 witness injection is used only to certify an upper cost. The executed injection is a true minimum over all ordered injections into the selected target. If an unmatched target lay on any old token's closed movement span, rematching that token to it would strictly shorten distance, and sorting the resulting injection would not increase total absolute mass-coordinate cost. This contradicts minimality. It also rules out unmatched targets coinciding with old cuts.

There are b−a unmatched target cuts. Exactly b−a−1 are born, one per intermediate stage; one is reserved for the final stage. With those early tokens fixed, moving right-going old tokens from right to left and left-going old tokens from left to right respects ordered vacant targets and neighboring tokens. Each nontrivial displacement is a legal real merge/resplit E of the same token. The final S supplies the last unmatched cut. Every token identity survives into the next stage. The paid cost equals the chosen injection cost, and crossing a compressed block charges all its original atoms. No free macroobjects, original-atom divisibility, renaming, restart, or incompatible endpoint minimum is used.

### 2.6 Clock, absolute constant, and small-source cases — PASS

If L_* reconstruction events occur, repeated strict 3/4 contractions and the lower bound Hc imply the submitted logarithmic bound on L_*. The weak displayed inequality also covers L_*=0. Summing each actual epoch's cost, including repeat crossings, gives

\[
M\le\frac{\beta\log(V_2/Hc)}{2\log(4/3)}
\le\frac{8+2/e}{2\log(4/3)}<16.
\]

The comparison V_2≤log2, Hc≥H0 and the nonnegative logarithmic risk range is valid. The final strict numerical constant is established analytically by e>2 and log(4/3)≥2/7, giving C_*<63/4<16. No numerical risk calculation is needed.

The direct q≤4 treatments close the compressed-source domain gap: q=1 uses an original two-cell refinement and never V_2; q=2 uses the two macro cells; q=3 reaches all macro cells with one S; q=4 has at most one paid E moving the sole old cut to a nearest one of two target cuts, followed by S. In the three-site cut universe this move crosses one macro atom, and its unmatched target is outside the closed span. These paths have M≤1<16 and do not invoke R6. The stronger displayed C_* is also larger than 1, so there is no mismatch with the upper author's all-source C_* statement.

### 2.7 Every original capacity and physical resource — PASS

At compressed capacity q−1 there is exactly one missing macro cut. If q≤N−1, the next ordinary S reaches risk Hc≤3H0/2, and subsequent splits inside the original tails retain risk at most Hc≤2U_k. There are enough original unused gaps through N−1. If q=N, the construction correctly terminates at q−1=N−1; no unrequested capacity-N action is charged or invented. All q≤4 stages lie in the original required range because N≥5. The history has exactly one S per stage and S=N−3.

At a rebuild stage K=b, the serving partition has b−1 cells before its final S. The one-buffer E sequence has peak b=K resident objects; the final S reaches K. Pure-S and direct small-q stages have the same W≤K bound. This counts actual cells and the merge buffer, without treating the offline compressed atom table as extra free serving cells.

The actual old/merge/resplit risks are the explicit TOTAL formulas in the submissions. Buffer creation serves the old state, merged routing/releases/preparation serve the real merged state, and resplit submission serves the new state. S also reports its pre- and post-commit service states. Every inherited new-stage entry and every transient uses original U_K>0, including merges with fewer cells. No reduced-capacity denominator or V_K substitution occurs. The model requires reporting, not a factor-two transient ceiling, so potentially large transient ratios do not invalidate the path.

For uniform mass only, each nontrivial E costs at least 1/N, and hence J≤NM<16N on precisely this witness. This deduction has not been generalized to nonuniform sources.

### 2.8 Auxiliary simultaneous outward-shift result — PASS within its local scope

The third author freezes the edge where ordered cell means cross 1/2, including the s=0 and s=k endpoint cases. Shifting both endpoints left lowers a low-half cell mean; shifting both right raises a high-half cell mean. Entropy therefore decreases on each respective side. Multiplying by the changed lengths and telescoping gives the stated nonnegative entropy-gradient budget for every feasible simultaneous displacement vector.

The independent box retains an original donor atom at each movable boundary and bounds recipient inflow by η times that recipient's original length. This ensures simultaneous nonempty geometry and the (1+η) risk bound. Donors are pairwise distinct, and recipients are pairwise distinct, giving M<1 and M≤η without summing incompatible bounds. The increasing-index left moves followed by decreasing-index right moves are legal permanent-token E moves; each coordinate moves once, with total fee Σt_j/N. Partial completed geometries remain feasible vectors with no larger budget. True merge states need not satisfy that approximation bound and use the original reporting protocol.

This is a same-capacity local family and repair, with W≤K+1 as stated for that local use. It neither implies W≤K for every local repair nor supplies cross-capacity compatibility. The global theorem's W≤K and M<16 are established separately by the safe-tail construction, so no local/global conflation occurs.

## 3. Findings, corrections, and final scope

| Finding severity or required action | Count |
|---|---:|
| Critical scientific defects | 0 |
| Major scientific defects | 0 |
| Minor scientific defects | 0 |
| Required wording or typesetting corrections | 0 |
| Unresolved blocking findings | 0 |
| Required scientific corrections | 0 |
| Required corrections in total | 0 |

No defect identifiers or required patches are issued. The full positive uniform result is certified on the original twelve hashes above; no input was modified to obtain this verdict. The author-stage development and clarifications are retained as author history, not retrospectively renamed as formal corrections. The local author contribution's explicit non-global status is consistent with the integrated proof supplied by the other authors. FAILED.md correctly distinguishes unfinished exploratory routes from executed scientific failures. This review contributes no scientific-failure increment.

There is exactly one formal independent review: this report. A second formal review, successor task, or expansion to an unasked endpoint is neither performed nor requested. Final administrative acceptance and manifest construction remain the parent's responsibilities; this report is to be preserved, not replaced by a later acceptance summary.

## 4. Review resource record

Scientific numerical evaluation, risk evaluation, candidate enumeration, parameter scans, sampling, simulation, training, external search, installation, paid actions, and upload: **0 each**. The checks consisted of analytic proof inspection, bounded source-text reading, administrative path checks and SHA-256 calculations. No numerical test was used as mathematical evidence. The submitted existence proof continues to separate source/prefix access, exact entropy predicates, optimum and injection selection, rejected candidates, real precision, refitting, routing writes, reporting, token data, logs and storage from M/J/W.

Administrative verification: **12/12 review inputs match; 8/8 source bindings match.** Only `INDEPENDENT_REVIEW.md` was created by this reviewer. Live STOP was absent immediately before the write. The verdict is complete PASS for the frozen uniform endpoint with **0 scientific corrections and 0 wording corrections**.
