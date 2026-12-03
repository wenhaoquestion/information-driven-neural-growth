# R10 unique independent formal review

Task: `P09-R10-FULL-PATH-MASS`  
Reviewer: `/root/r10_unique_formal_review`  
Review date: 2026-10-28 UTC  
Decision: **PASS — substantive partial result; the universal absolute-mass question remains unresolved.**

## 1. Independence, frozen scope, and stopping discipline

I am the one formal reviewer for this stable batch. I did not participate in its author derivations, propose author-stage proof changes, or edit any author/scientific/frozen input. I have not delegated any part of this formal review to a second reviewer. Participating-author cross-checks and the subsequent coordinator acceptance are not additional independent formal reviews.

I read the four frozen instructions, `STATUS.json` and its `review_input_sha256` mapping, and all eight scientific inputs listed below. I independently checked the arguments against the original unrestricted deterministic at-most-capacity TOTAL-risk benchmark and the full physical path class. Prior reads were bounded to the R4/R5/R6 geometry and execution needed here, and the referenced R9 source, rigidity/action theorem, failure boundaries and acceptance. I did not reopen prior formal reviews, read old chats, or conduct an external originality search.

The prescribed live `research/continuous_20261012/STOP.json` was absent at the initial absolute-path check and at subsequent checks, including immediately before writing this review. Archived historical STOP files were not treated as live controls. No new human pause was received during review. A later live STOP or human pause still takes precedence.

This review writes only this `INDEPENDENT_REVIEW.md`. The original input hashes below are retained. No scientific input, frozen instruction, old delivery, global control file, or user chat was modified. No successor question is opened.

## 2. Full frozen review-input SHA-256 table

Every observed digest matched the corresponding frozen value in `STATUS.json`. The 12-file set was checked again before this review was written; mismatches: **0**.

| Input | SHA-256 | Result |
|---|---|---|
| `QUESTION.md` | `aec9ec2c3adef60b795512f4437421d9f6bbd1a18cae9af64b60a5131edd0f6b` | MATCH |
| `OPERATION_PROTOCOL.md` | `beb4fc8233e62ff341223c3db778985039abbd30c21c4b4bc3080c1324f9a6b7` | MATCH |
| `DISPATCH.json` | `ca3e7d037f2532f77bc0f9cac7ecbfb8282cd9219fd819a1ca92ed78b52f0ba1` | MATCH |
| `DISPATCH_MESSAGE.md` | `71a4b72aecfc1af0ce37bca1c03241fcbf4600f65f79e116bb4ec5276ab5ed48` | MATCH |
| `AUTHOR_MASS_UPPER.md` | `1507d51767da23412105cf98debd5e840fb21419a5a79bcf93d26c9e4671ac3f` | MATCH |
| `AUTHOR_ENTROPY_MASS.md` | `2695e3789c403ab502913278574cb45754ace31c38c633cfb52927db32cc5f29` | MATCH |
| `AUTHOR_WEIGHTED_LOWER.md` | `d67dae226d1f1982d3eaa457fa3b420b53c0de40b9fabd3f25e88a364f1e591c` | MATCH |
| `THEORY.md` | `b487d004a8c265c00d2105bf7cfa5715b6f77c507b36a5e42fddf181c4aea54e` | MATCH |
| `RESULT_ZH.md` | `f963fb7db47b97a959af11cf8df3827ceeadea170c129a41c37d3b69f808322b` | MATCH |
| `FAILED.md` | `d3c807a7505dbc9236795c3728bc3975921d8ce46e9b49b52b4053f3a16783a3` | MATCH |
| `RESOURCE_LEDGER.json` | `330ccb82ca1f8db74266eb218a216db22106a7069fe461c2074e077b40eea3cb` | MATCH |
| `SOURCE_BINDINGS.json` | `c0180336909eff76571021d2014657003cecd5066777a537c7a0a4f361d5d3b7` | MATCH |

All **8** referenced prior-source digests in `SOURCE_BINDINGS.json` also matched their files: R4 THEORY; R5 THEORY and COORDINATOR_ACCEPTANCE; R6 THEORY and COORDINATOR_ACCEPTANCE; R9 THEORY, FAILED and COORDINATOR_ACCEPTANCE. Source-binding mismatches: **0**. The substantive portions actually read were R4 Sections 1–6, R5 Sections 1–2, R6 Sections 2–4, R9 Sections 1–6, and the three referenced acceptance records and R9 failure record. These sources support the stated dependencies; historical unresolved-J wording in older acceptances is correctly superseded by R9.

## 3. Finding R10-F1 — fixed-pivot full physical path and exact inventory

**Severity: none; PASS.** `THEORY.md` Section 1 and `AUTHOR_MASS_UPPER.md` Sections 2–5 establish one attained full path, rather than incompatible stagewise witnesses.

R4's fixed-current maximum-overlap theorem supplies, for every actual exact current P_k, one exact next output with a single changed block and strictly interlacing sites

    b_1 < a_1 < b_2 < ... < a_c < b_(c+1).

The R5 local-count and R6 defect statements quoted by the mass author also imply this adjacent-capacity geometry: the changed block gains one cell, so the admissible defect height 0<h<1 cannot occur. This use of prior science is accurately attributed.

For a fixed pivot atom p, divide the actual old cuts at a_j<p versus a_j≥p. Match the first consecutive group left to b_j and the second group right to b_(j+1). This is the claimed L...LR...R injection; it is ordered and leaves exactly b_(h+1) unmatched. Left targets are below p, right starts and targets are at least p, and the unmatched site is outside every movement span. The construction does not need the injection to minimize mass.

Executing left moves in increasing old-site order and right moves in decreasing old-site order keeps every moving target strictly between the token's actual neighbors. Each is therefore one legal adjacent true-merge/re-split E. The subsequent one S occupies the remaining vacant target, including the endpoint cases h=0 and h=c. Common tokens retain identity. No target partition is installed as a free copy. Induction from the committed Q gives every capacity, with one free exact P2 chosen only once.

No E crosses atom p. A token born below p remains below p and only moves left; one born at or above p remains there and only moves right. This applies to every later S birth, not just the initial token. Common tokens can move in later stages, but their direction remains the same. Consequently the whole-history inventory is valid:

    n_i = final-prefix-count − initial-prefix-count − prefix-birth-count,  i<p;
    n_i = final-suffix-count − initial-suffix-count − suffix-birth-count,  i>p;
    n_p = 0.

The prefix has i−1 available cut sites and the suffix N−i, yielding M≤F_p. No reverse charge is canceled, and repeated charges by different tokens remain included.

The exact potential identity is also correct. For b<p, phi_p(b)=sum_(b<i<p)m_i; for b≥p, phi_p(b)=sum_(p<i≤b)m_i. Each actual E increases its token potential by exactly its charged mass. Each S adds its own birth potential while charging zero movement. Since there are N−2 final cuts and exactly one missing site g at capacity N−1,

    M = F_p − phi_p(g) − phi_p(c_initial)
              − sum_(all N−3 actual S births s) phi_p(s).

The final missing-cut deduction and every initial/birth deduction are present and nonnegative. The identity concerns the same executed history; its terms cannot be optimized independently. For a central p, F_p≤sum_i min(i−1,N−i)m_i, so the consolidated endpoint-rank consequence follows. The equal-mass calculation concerns the certificate only and is not misrepresented as a lower bound on M_full.

The stage action bound c≤min{k−1,N−k−1} follows from the union of old and new cut sites. Summing gives J≤floor((N−2)^2/4), and S=N−3. This is finite and does not revive a linear-J guarantee.

## 4. Finding R10-F2 — entropy escape, rigidity, and the 3B−1 moment

**Severity: none; PASS.** `AUTHOR_ENTROPY_MASS.md` Sections 2–5 and `THEORY.md` Section 2 use a valid same-capacity comparison and retain TOTAL entropy.

An exact continuous k-cell optimum exists for the original unrestricted at-most-k U_k by the accepted interval-optimum fact, with exact cardinality supplied by strict posterior order. If the continuous factor-two output set is a singleton, that optimizer must be P and R(P)=U_k. The argument does not silently substitute a continuous-only optimum. Requiring every cut of P to be mandatory is equivalent to this geometric uniqueness within the exact-k continuous class.

For a left-half recipient B with q_B≤1/2, move the last atom of its predecessor A, with mass u and posterior x, into B. The donor stays nonempty because its size is at least two. Concavity yields r(A\{x})≤r(A)−u h(x), and the new recipient mean lies between x and q_B, on the increasing half of h. Hence

    R(P')−U_k ≤ u[h(q_B)−h(x)].

If the old cut is mandatory, the distinct same-capacity P' has risk strictly greater than 2U_k. With alpha_B=r(B)/U_k this implies precisely

    w_B < u alpha_B / [1+u h(x)/U_k] < u alpha_B ≤ w_A alpha_B.

The reflected right-half inequality follows by moving the first atom of the right donor into a recipient whose mean is at least 1/2. Donor nonemptiness and entropy monotonicity are both checked. The equality-1/2 case is assigned only to the left class; the single adjacency across the two classes is not needed.

Chaining within the appropriate mean half gives w_j<w_1 r^(−r), r=j−1, or w_j<w_k r^(−r), r=k−j. AM–GM is applied to positive alphas whose sum is at most one. For s_j=min(j−1,k−j), each half has at most one cell at each corresponding r, and s_j≤r. Therefore

    sum_j s_j w_j ≤ (w_1+w_k) sum_(r≥1) r^(1−r) ≤ 2,

where the r=1 term is one and the tail is bounded by sum_(r≥2)2^(1−r)=1. The factor w_1+w_k≤1 is retained; the two tails are not each charged a full unit of source mass.

For at most B atoms per cell, an atom in cell j has endpoint rank at most B s_j+(B−1). Summation proves E_end≤3B−1. The source-concentration and thick-grid inequalities in the author note follow from the same valid tails. Their assumptions explicitly exclude singleton donors and do not apply automatically to arbitrary sources.

Combining this source moment with Finding R10-F1 supplies one actual full exact-output path with M≤3B−1, before and after the capacity at which rigidity holds. In the forced all-pair case B=2 the claimed **M_full≤5** follows. It is an attained physical upper witness, not a comparison-state path or a separate-path sum.

## 5. Finding R10-F3 — all-target weighted escape and forced corridors

**Severity: none; PASS.** `AUTHOR_WEIGHTED_LOWER.md` Sections 2–4 and `THEORY.md` Section 3 quantify over the full approximate-output and history classes.

Every actual token present at a committed starting output survives to a site in the union of all admissible target cuts. Its total charged movement in cumulative-mass coordinates is at least its endpoint distance, hence at least its distance to that union. Each E moves one token, so summing over distinct starting tokens does not charge one event twice. Tokens born earlier are included whenever present at an interval's start; costs of tokens born inside that interval may safely be omitted. Reversals, repeated crossings, preparatory moves and S/E order do not invalidate the inequality.

Minimizing over all admissible starting outputs weakens a bound that holds for the actual start. Summing over disjoint intervals between successive committed capacities is legitimate even when an identity reappears in a later interval: its later charge belongs to new E events. The stronger common-target-partition minimum in the author note is also valid and dominates the union-target version. Neither is asserted to enforce matching injectivity or equal true optimal movement.

A target-free open corridor forces each starting token to pay at least the smaller of its two cumulative-mass distances to the corridor endpoints. Including virtual endpoints 0,N only weakens a lower bound. Overlap of atom ranges between different tokens is legitimate repeated physical charging.

For N=L! and simultaneous B_l rigidity, the intervals N/l through N/(l−1), l=3,...,L, are disjoint physical stage intervals. With p=l−1 and Q=N/[l(l−1)], every nonzero starting-cut residue modulo p occurs Q times. Thus the mass-floor condition m_i≥rho/N gives the stated sum

    rho sum_(l=3)^L floor((l−1)^2/4)/[l(l−1)] ≥ rho(L−2)/6.

The finite identity sum_(r=1)^(p−1)min(r,p−r)=floor(p²/4) and inequality floor(p²/4)≥p(p+1)/6 hold for all integer p≥2. No scientific numerical calculation is needed.

The same rigidity hypotheses include B2. Finding R10-F2 consequently yields W_L(m)≤M_full≤5 and rho(L−2)≤30. The conditional lower formula remains correct, but the proposed simultaneous-grid family with rho_L L→infinity cannot exist. The batch states that stronger route closure explicitly; it does not present this condition as an unresolved realizable counterexample.

The pointwise prefix-flux comparison is correctly limited to a relaxation: for these grids, 0≤D_i−A_i≤s makes its per-atom lower bounds all zero, while each named noncommon token still owes a positive corridor payment. This does not assert that a physical path can avoid every atom separately.

## 6. Finding R10-F4 — unchanged R9 source and distinct S-only control

**Severity: none; PASS.** `AUTHOR_WEIGHTED_LOWER.md` Sections 5–6 and `THEORY.md` Section 4 preserve source identity and use actual upper witnesses.

The R9 source parameters exactly match the referenced accepted construction: t=16N, Lambda_i=t^(N+1−i), x_i=exp(−Lambda_i), z_1=t^(−2N), z_i=t^(−(N+2−i)) for i≥2, and m_i=z_i exp(Lambda_i)/T. They define strictly positive normalized masses and strictly ordered interior posteriors for every finite N.

For 2≤i≤N−1,

    w_i/w_1 = t^(N−2+i) exp[t^(N+1−i)−t^N]
            ≤ t^(2N−3) exp[−(t−1)t^(N−1)].

Both the polynomial and exponential bounds are in the correct direction; their maxima need not occur at the same i for this upper bound. Summing and using T≥w_1 gives the stated beta bound. Applying R4's already attained same-source full path with M≤beta(N−3)/2 yields the displayed vanishing upper bound. Its prefactor is at most N²t^(2N), with logarithm at most 2N+2Nt≤t²≤t^(N−1), proving M≤exp[−(t−2)t^(N−1)] analytically.

On N=L!, R9's all-history lower bound applies to this very R4 witness: J≥N(H_L+1/L−2). Thus large compulsory J and vanishing actual full-path M coexist on one source and one path. No small lower estimate, separate favorable path, or mass-reweighted source is substituted into this conclusion.

The separate S-only criterion is valid. With tau=log(1/x_N) and xbar=sum_i m_i x_i,

    H0≥tau xbar,
    h(xbar)≤xbar[tau+log(1/m_N)+1].

Under log(1/m_N)+1≤tau, every deterministic partition has risk at most h(xbar)≤2H0≤2U_k. Any one initial interval P2 followed by one arbitrary unused split per stage is therefore an attained M=J=0 path. Retaining the R9 posteriors but setting m_i=1/N satisfies the criterion because tau=16N≥log N+1. This is explicitly a different source and cannot retain R9's forced output geometry.

## 7. Finding R10-F5 — protocol, resources, and classification

**Severity: none; PASS.** All three theorems and their source controls preserve the frozen physical and denominator obligations.

The upper witness executes E before S on q=k=K−1 complete cells, with actual resident sequence q,q+1,q+1,q,q−1,q,q, then the single S reaches K. It has W≤K within the permitted W≤K+1 class. The lower bounds quantify over the entire original class, including S-before-E and E on q=K cells with one buffer, where W may reach K+1. The smaller upper-witness residency is not used to exclude other histories.

The formulas for R(P), the true merged R(P^-), and the actual re-split R(P') preserve all cell-internal and outside-cell TOTAL risks. Buffer creation serves the old state; merged routing, releases and preparation serve the true merged state; resplit commits the new state. S serves the old state until refinement commits. Every inherited stage-entry and E/S/buffer service state uses the new-stage original U_K>0; only initial P2 uses U2. No transient risk ceiling or temporary-cell-count denominator has been added. Generic risk formulas are a complete analytic specification for each selected finite path; the batch does not pretend to have performed a numerical execution.

The finite offline choice of exact optima and maximal overlap supplies existence, not a cheap algorithm or a finite-precision complexity bound. The separate source, normalization, prefix, certification, comparison/rejection, routing, refitting, precision, reporting, token, log and storage costs remain expressly unbounded by M. Zero E in the S-only control does not erase its N−3 S actions or its other costs.

The new full-path directional amortization and same-capacity all-approximate-output rigidity theorem are substantive additions beyond bookkeeping or old reachability. The corridor lower theorem and source controls have the explicitly limited roles described above. Accordingly the permitted partial endpoint is met. The following stronger conclusions are **not established**, and the reviewed text does not claim them:

- a universal source-independent finite C for every source;
- a genuine growing source family with M_full tending to infinity;
- restoration of universal linear J or a joint certificate requiring it;
- low total implementation cost, external originality, historical final audit, or neural-training advantage.

## 8. Required corrections and exact counts

No scientific or scope/wording correction is required for the frozen input set. No repair has been made, and no second review is requested. The four author-stage development groups and the recorded preformal lower-author baseline hash remain history; they are not formal-review corrections and were not overwritten by this review.

| Audit item | Exact count |
|---|---:|
| Formal independent reviewers for this batch | 1 |
| Additional/subdelegated formal reviewers used here | 0 |
| Frozen instruction inputs checked | 4 |
| Scientific inputs checked | 8 |
| Total frozen review inputs checked | 12 |
| Review-input hash mismatches | 0 |
| Prior-source bindings checked | 8 |
| Prior-source hash mismatches | 0 |
| Critical scientific defects | 0 |
| Major scientific defects | 0 |
| Minor scientific defects | 0 |
| Required scientific corrections | 0 |
| Required scope/wording corrections | 0 |
| Optional correction requests | 0 |
| Formal-review source edits | 0 |
| Reviewer-created deliverables | 1 (`INDEPENDENT_REVIEW.md`) |
| Reviewer scientific numerical runs / scans / simulations / training | 0 / 0 / 0 / 0 |
| Reviewer external searches / installations / paid actions / uploads | 0 / 0 / 0 / 0 |
| Reviewer new user chats / messages to user chats / global-control edits | 0 / 0 / 0 |
| Scientific-failure increment warranted by this review | 0 |

Administrative file reads, text inspection and SHA-256 calculations are not scientific numerics. The frozen resource ledger reports zero author scientific numerics/scans/simulation/training/external search/install/payment/upload; no reviewed evidence contradicts that report. This is a bounded proof and delivery review, not an independent forensic reconstruction of every prior process invocation.

**Final classification: PASS_SUBSTANTIVE_PARTIAL_FULL_PATH_WEIGHTED_AMORTIZATION_AND_ALL_APPROXIMATE_MASS_BARRIER. General universal-absolute-C status: UNRESOLVED.** The coordinator may perform bounded acceptance and bind this sole review's final hash without changing the preserved review-input history or presenting acceptance as a second formal review.
