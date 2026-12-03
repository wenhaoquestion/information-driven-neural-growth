Review written at UTC: 2026-10-28T15:09:59.863403+00:00

# R18 sole independent formal review — PASS

Task: P09-R18-ARBITRARY-PAIRING-PHASE.

**Verdict: PASS for the complete frozen positive tail endpoint, with absolute C=7, and for the separately stated auxiliary source lemma. Required corrections: none.**

This is the single original formal review by the non-author reviewer `/root/r18_unique_formal_review`. I did not participate in the derivation, edit the author package, delegate any review, restart a prior review, contact other chats, or consult M68. The only file I write is this report. This verdict concerns the precise frozen R18 domain and endpoint; it does not establish a general complete-history quarter-power or square-root theorem.

## 1. Frozen scope and provenance checked before scientific review

I first checked the live path `research/continuous_20261012/STOP.json`. It was absent; I confirmed the workspace explicitly and checked the same path again immediately before writing this report. The five frozen inputs were read in full before the scientific review: QUESTION.md, OPERATION_PROTOCOL.md, QUALITY_ADDENDUM.md, DISPATCH.json and DISPATCH_MESSAGE.md.

The immutable stable-input archive supplied before dispatch is:

- REVIEW_INPUT_BASELINES.json: **221505 bytes**, SHA-256 **027643e3efe2728bf2992beca8219371f846fceffff7e5873fc5e4f546a7d28e**.
- Its recorded capture time is 2026-10-28T15:01:37.413065+00:00; it records zero prior formal reviews and 15 files.

Before assessing the mathematics, I independently decoded all 15 Base64 payloads with strict validation, checked each recorded length and SHA-256 against those decoded bytes, and compared each payload with the current file bytes. All 15 passed. I repeated the archive-hash and all-15-current-byte checks immediately before writing. These are actual archived preimages, not files reconstructed from alleged patches.

| Stable input | Bytes | SHA-256 |
|---|---:|---|
| AUTHOR_ENTROPY_AMORTIZATION.md | 18573 | b2016673cbcc0d6002ab3ef8831e871ba00fbb2412e364cae7faa05382589427 |
| AUTHOR_FIRST_WRITE_BASELINES.json | 68094 | 0fe9df92533b557456ee3c9e6f0eaa70eb64bb4f5243d9a79d77e55ba6a76c2b |
| AUTHOR_MATCHING_UPPER.md | 20253 | aa6a265145cd8f10ad3e55d02c079bf5d6c464f00d4e526a544e99895886bfc3 |
| AUTHOR_SOURCE_LOWER.md | 11491 | 29f4789a1a5b37bf7004293bc4145cbb4fea43feb3c2a491484a7f2fa36d99cc |
| DISPATCH.json | 2020 | ae6ae1b3768a563d9f30a4d89144acda6ba24f1eb1376712d70f01a687d31f10 |
| DISPATCH_MESSAGE.md | 1936 | 2e5d135a7e8a86465388b58ca624ddd6c5e81980ec6df9db28d36b736172cc1e |
| FAILED.md | 3758 | d852bfa448da722cad86f4671ccde81bc5807298e214905e050e0383c358247e |
| OPERATION_PROTOCOL.md | 2388 | beb4fc8233e62ff341223c3db778985039abbd30c21c4b4bc3080c1324f9a6b7 |
| QUALITY_ADDENDUM.md | 1006 | 3c21d2a20c4ec9dfd02b56950cfa48c55ccdb2334a5ab45a469833870f2f1f2b |
| QUESTION.md | 5901 | d4ab73b343196f1bfd1f55fa510af28edbfe51bbb860c73a38ca80634b866034 |
| RESOURCE_LEDGER.json | 3046 | 614cdb99dfe1bb26da786b5bb046824618c524c03d09254191b850e5a645d0d3 |
| RESULT_ZH.md | 2409 | d750c8d4865bdd1b37cfc43f4cc9b9f60d9cb46af8f29969585cbd104d9e390c |
| SOURCE_BINDINGS.json | 1741 | ba6202a5ce969bb4f10c5beec453c7323f3419d4360150e0fa4a8686418aa158 |
| STATUS.json | 3759 | 999b31dc1d969c6acc15352418daf9fb10f33251bd18d1b5ee28fcc3ce9fa0a1 |
| THEORY.md | 17112 | 23e40d63e6d498a2a521efd1a347eead39e39797162d49158b81552ad437b33f |

I also decoded and verified all three actual author-first-write payloads. The matching and source-lower files are unchanged from those payloads. The entropy first write has 18572 bytes and SHA-256 `7b99d11bba2969098020c60e5a299dceb5c4209a7c7140606d34230af73e6e55`. The other two first-write hashes are their stable hashes in the table.

A0 is exactly the recorded pre-review typesetting repair: at zero-based byte offset 4930, old Base64 `DHJhYw==` decodes to the four bytes form-feed + `rac`, and new Base64 `XGZyYWM=` decodes to the five literal bytes `\frac`. I applied that one replacement to the independently decoded entropy first-write payload in memory. The result exactly equals the 18573-byte stable file and its recorded SHA-256. There are no other first-write-to-stable author changes. A0 corrects equation 9's LaTeX control sequence and changes no mathematical argument. It is not a review-requested correction.

I read THEORY.md, all three author appendices, FAILED.md, RESULT_ZH.md, STATUS.json, RESOURCE_LEDGER.json and SOURCE_BINDINGS.json. A truncated combined display of the matching author's final provenance paragraph was followed by an explicit read of that tail; no unread excerpt is represented as read.

All four prior-source bindings were independently checked against actual file lengths and hashes:

| R17 bound source | Bytes | SHA-256 |
|---|---:|---|
| COORDINATOR_ACCEPTANCE.md | 2087 | 4d4452d0e3cfed0c0b2acab809362436d939e39bd78cebdd051b6a98da823d85 |
| COORDINATOR_ACCEPTANCE.json | 8169 | 1de084b85466ae4f471c135c7ac0401a783865f4894f77779eea7b0aec4a1e08 |
| THEORY.md | 20488 | b08ac1d98cd789750579ef0209eb4aaba3d8d42049d07e911a4ce73ff06a39e5 |
| AUTHOR_GENERAL_PATH_UPPER.md | 23580 | b9b26b94b4bc32ff1d55246976b850b9e052e0e89e2aaa04d9cfae5c4aa86dcc |

The two R17 coordinator acceptance files were read in full to verify the accepted interface and its conditions. The substantive imported inequality is only the accepted original-source rank bound `w_(t) <= 8 pi^2 H0/t^3` for `t >= 2`. The other two prior bindings document author context; no unproved statement from them is required because the current matching, chord, prefix and physical arguments are provided in the R18 package. I did not reopen or issue a review of R17.

## 2. Scope and original benchmark

The reviewed theorem covers every finite N >= 5 with uniform original masses, strictly increasing interior binary posteriors, and 0 < epsilon <= 1/2, under exactly the frozen premise that each original unrestricted noncontinuous at-most-k TOTAL optimum for ceil(N/2) <= k <= N-1 has an exact-k continuous singleton/adjacent-pair representative.

With Q=floor(N/2), k0=N-Q and D=Q-1, the physical tail is s=0,...,D. There are exactly Q-1 tail stages after the completed k0 output. The auxiliary value f_Q=0 is not a physical output at N.

A q-matching is an admissible original partition with TOTAL risk H0+F(q). Conversely, the frozen exact representative realizes the original optimum by a q-matching. These two comparisons establish U_(N-q)=H0+F(q) for all 1 <= q <= Q. This equality does not redefine U_k and does not remove general larger-cell approximate outputs from the original allowed class.

The positive witness may choose one exact k0 state. The infimum defining nu still ranges over all eligible inherited starts and all original qualifying complete histories. Supplying one member of that unchanged class gives its upper bound without requiring every possible start to admit the same construction. Actual pair weights are determined by the original posterior list; no symmetry or spatial convexity is assumed.

## 3. Arbitrary-weight matching curve and actual endpoint batches

The cardinality convexity proof is valid for arbitrary path edge weights. For optimal matchings of sizes q-1 and q+1, their total cardinality surplus forces an alternating component with one extra edge from the latter. Swapping it gives two q-matchings with the same combined cost, proving 2F(q) <= F(q-1)+F(q+1). Positivity of actual pair weights separately makes F strictly increasing. Thus f_s=F(Q-s) is decreasing and discretely convex, with nonincreasing positive decrements d_s.

The fixed-current endpoint lemma is also valid. For an actual optimal q-matching A and an optimal p-matching B, exchanging a zero-imbalance component in either direction preserves the relevant endpoint cardinality. Both optimalities force zero cost difference. The same reasoning applies to the union of one positive-imbalance and one negative-imbalance component. Replacing B by A on those components preserves B's optimality and leaves the actual A unchanged. Finite cancellation leaves exactly q-p vertex-disjoint deletion paths.

Each remaining path has r old edges, r-1 new edges and 2r consecutive vertices. No common matching edge can meet a symmetric-difference component, so its exterior cuts are actual fixed boundaries. Sorting its gains in nonincreasing order gives every intermediate cardinality cost below the endpoint chord: the first l gains have sum at least l/(q-p) times the total. This argument does not require each individual gain to have a particular sign.

I checked both author execution conventions. In the main manuscript's left-moving convention, the old internal cuts 2,4,...,2r-2 move to 1,3,...,2r-3 in increasing order. Each target remains strictly between its current neighbors, each E crosses exactly one atom, and the final S at 2r-1 completes singleton endpoints and shifted pairs. For r=1, S alone is valid. The matching author's right-moving convention is a different legal route: moving internal cuts right in increasing order leaves the first triple and then splitting that triple gives the same target partition. The manuscript explicitly fixes the left convention, so these do not purport to be identical token trajectories.

There is one actual capacity stage per deletion path, with r-1 E actions followed by exactly one S. Its exact mass is (r-1)/N. Vertex-disjointness gives 2 sum r_j <= N, hence the complete batch costs at most 1/2. Every batch ends at an exact actual B, inherited by the next batch. There is no replacement of a fixed current state by an independently chosen witness. Repeated crossings in later batches are charged again.

## 4. Entropy envelope, finite chords and the absolute constant

Removing the s globally largest edges from a comparison maximum matching removes at most s of its Q edges. A surviving Q-s submatching therefore gives f_s <= sum_(t>s) w_(t). For s >= 1, all indices in that tail satisfy t >= 2, where the accepted R17 inequality applies. The integral comparison yields f_s <= 4 pi^2 H0/s^2. This comparison construction is not claimed as a free physical action.

For an even a >= 2, the finite sum of decrements from a/2 to a-1 is at least (a/2)d_a. The envelope consequently gives d_a <= 32 pi^2 H0/a^3. No regularity of the spatial edge sequence or of a continuous interpolant is used.

The greedy chord lemma is correct as stated. A one-step chord always qualifies. For every nonfinal accepted interval [u,v], its one-step extension is rejected by the choice of the farthest accepted endpoint. With ell=v-u, the chord-gap identity and ell+1 <= 2ell imply delta < ell(d_u-d_v)/2. The slope drops telescope across consecutive nonfinal intervals; their sum is at most d_a-d_(b-1), and their total length is at most b-a. Cauchy-Schwarz therefore gives

    m <= 1 + sqrt((b-a)(d_a-d_(b-1))/(2 delta)).

This proof handles m=1, flat slopes, intervals of length one and truncated final intervals. In particular it does not need an unproved monotonicity claim about all chord errors. For b=min(2a,D)>a and delta=epsilon H0, the slope bound gives m_a <= 1+4pi/(a sqrt(epsilon)).

The schedule uses T=2 ceil(sqrt(2pi) epsilon^(-1/4)) exact initial stages, truncated at D. All nonempty subsequent dyadic bands start at even integers; all decrement and envelope indices used are in their declared ranges. If a band reaches D the construction stops. If an exact anchor reaches B=2pi epsilon^(-1/2), its residual cost is at most epsilon H0, so S-only refinement qualifies through N-1 and stops with one pair. The T>=B case is explicitly included.

With alpha=epsilon^(-1/4), the band count and reciprocal-start sum give

    M_tail <= T/2 + L/2 + 4pi/(T sqrt(epsilon)),
    L <= max(0,ceil(log_2(B/T))) <= B/T,
    sum_(used a) 1/a <= 2/T.

The claimed coefficient follows: the three terms are at most `(sqrt(2pi)+1)alpha`, `sqrt(2pi)alpha/4`, and `sqrt(2pi)alpha`. Thus

    M_tail <= [1+(9/4)sqrt(2pi)] epsilon^(-1/4)
           < 7 epsilon^(-1/4).

The strict final comparison follows analytically from pi<32/9. When D<=T, the already smaller initial-stage bound suffices. The case N=5 has D=1 and is covered by this early-stop branch. The identity D=N-1-k0 covers odd N and includes, for N=2L+2, the newly required first tail transition from k0=L+1.

Each accepted chord is implemented by the very batch certified above. Its output satisfies R <= H0+f_s+epsilon H0 <= (1+epsilon)U_k. Exact anchors reset no physical state and accumulate no approximation error. The S-only ending satisfies R <= (1+epsilon)H0 <= (1+epsilon)U_k. All intermediate completed outputs are therefore checked, not just selected endpoints. The schedule uses its stated tolerances in one actual construction; it does not minimize an unrelated fixed-path certificate and so avoids the earlier C1 quantifier problem.

## 5. Complete paid prefix and protocol compliance

The prefix existence proof is sufficient and self-contained. With optimal Bernoulli reports fixed, cross-entropy losses are affine in the original posterior with ordered single-crossing slopes. A minimum-loss assignment can be chosen interval-valued. Refitting cannot increase risk. Any original at-most-k optimum represented with fewer than k nonempty cells could be strictly improved by splitting a cell with distinct posteriors, so exact continuous representatives exist at all prefix capacities.

Choose one exact P2 for the permitted free initial state, exact continuous targets thereafter, and the desired exact Q-matching at k0. In the manuscript's ordered token route, assigning old tokens to the first k-1 target cuts preserves order. Moving left-going tokens in increasing rank and right-going tokens in decreasing rank keeps each destination strictly between the current neighboring tokens; the last target cut is then inserted by the stage's single S. Every nontrivial move is an actual adjacent merge/resplit E, not relabeling or deleting a token.

Each old token moves fewer than N atoms, so each stage fee is less than k-1. The sum from k=2 through k0-1 is strictly less than (k0-2)(k0-1)/2. This includes entry into the selected k0 state. Thus the same exact state and its real ordered token identities are inherited by the tail. Full-history class nonemptiness and the prefix/tail compatibility are established, without asserting a quarter-power prefix bound.

All E actions precede S. At stage capacity K there are K-1 complete cells before E. The true merge-buffer lifecycle has the stated resident counts K-1,K,K,K-1,K-2,K-1,K-1, and S then reaches K complete cells. This realizes W<=K within the unchanged allowed W<=K+1. Intermediate merged service states and larger temporary cells are permitted. Each output completes its transaction and releases its buffer.

The risk reports preserve R(P), the true merged risk R(P)-r(A)-r(B)+r(A union B), and the true resplit risk. Buffer creation serves the old state; merge commitment and releases/report preparation serve the merged state; resplit and S commitments have their declared service states. Initial P2 uses U2; all later stage entries, E/buffer/S states and completed outputs use the original new-stage U_K regardless of temporary cell count. There is no added transient quality ceiling or J constraint. Total S is (k0-2)+(Q-1)=N-3. All actual E mass, including repeats and separately accounted prefix moves, is charged.

## 6. Auxiliary true-source lemma

The separately included necessary condition for two adjacent optimal pairs is correct and is not needed for the positive theorem.

For kappa=log(3)/log(2), the scalar function A(t)=kappa P(t)-Q(t) has A(1)=A'(1)=0 and the stated second derivative. Its numerator changes sign once at t_*>1; A' is negative before 1, nonnegative after 1, and decreases to zero after t_*. This proves the repeated-endpoint entropy contraction. Applying it to both Bernoulli coordinates is valid.

The Hessian argument proves joint convexity of the three-coordinate Jensen excess. Interpolating the middle posterior between the two repeated-endpoint triples therefore gives T(a,b,c)<=kappa g(a,c). The integral identity for phi has the stated second derivative 1/u-1/(u+v), zero value and first derivative at u=v, and convergent endpoint behavior. Subtracting a fixed interior reference makes the two coordinate maps square integrable. Consequently sqrt(g) has the asserted Hilbert-space triangle inequality without an additional imported metric theorem.

The two genuine triple-plus-singleton competitors preserve the original number of cells, so original exact optimality gives V=A+C <= T(a,b,c) and V <= T(b,c,d). Summing the derived estimates gives 2V <= kappa V[1+sqrt(2B/V)]^2. Since V>0 and kappa<2, rearrangement yields

    w_i+w_(i+2) <= 2/(sqrt(2/kappa)-1)^2 * w_(i+1)
                < 200 w_(i+1).

The strict coarse constant follows from kappa<8/5 and sqrt(5/4)>11/10. The argument uses original unrestricted competitors, not a matching-only benchmark. At even N the perfect adjacent matching is unique. At odd N the one singleton must have odd index; the restriction applies within its two pair runs and is not claimed across that singleton. Necessity is not promoted to sufficiency or a source realization theorem.

## 7. Findings, resource boundary and final disposition

- Scientific proof defects: **0**.
- Required formula/scope corrections: **0**.
- Required editorial corrections: **0**.
- Required metadata/provenance corrections: **0**.
- Pre-review author repair A0: verified exact typesetting repair, already applied, with actual first-write bytes preserved.

The pre-review status and ledger correctly describe their capture stage as pending this review. They are frozen review inputs, not purported post-review completion records. Their zero formal-review count is therefore not an inconsistency. Subsequent administrative disposition may record this one report while preserving the reviewed preimages and original report.

This review used file reading and administrative path, hash, Base64 and JSON checks only, together with analytic mathematical reasoning. Scientific source/candidate numerical evaluation, enumeration, scans, simulation, training, external search, installation, payment and upload were all **0**. No experiment or numerical search supports the verdict. Source access, actual optimum and candidate selection/rejection, exact comparisons, route choice, refits, risk reporting, token records, routing writes, logs and storage remain separate implementation obligations; the E-mass theorem does not make those resources free or efficient.

The complete frozen R18 positive endpoint is accepted: on its all-capacity original pairing-representative domain there is one original complete qualifying history whose tail after completed k0 obeys the displayed absolute quarter-power bound, with the actual prefix separately paid. This also bounds the unchanged all-start/all-output infimum nu and excludes the frozen normalized-tail-divergence endpoint on this domain. General arbitrary-source complete quarter-power, general square-root, general static potential, external originality, total computational cost and neural-training performance remain outside this result. No successor is opened by this review.

This is the original immutable report. No second review or author amendment is contained in it.
