# R21 sole independent formal review

Verdict: **PASS_STRICT_PARTIAL**.

Task: P09-R21-SPAN-WEIGHTED-CHORD-CERTIFICATE. Reviewer: `/root/r21_unique_formal_review`, a fresh nonauthor who did not participate in these derivations. This is the one formal independent review, not an author contribution, a second R20 review, or a full-endpoint acceptance.

Required corrections: **0**. Scientific/proof defects: **0**. Formula defects: **0**. Protocol or quantifier defects: **0**. Provenance defects: **0**. Editorial corrections required for acceptance: **0**. There are no unresolved required corrections and no request for another formal pass.

The positive endpoint remains **false as an achievement flag**: no universal absolute C for Lambda <= C epsilon^(-1/4) has been proved. The negative endpoint likewise remains **false as an achievement flag**: no genuine family with epsilon_n^(1/4) inf_C Lambda diverging has been proved. Neither assertion is declared mathematically false. The original complete quarter-power and square-root questions remain unresolved. The delivered theorems justify strict partial acceptance in precisely their stated scopes.

## 1. Review boundary and materials

I fully read the five frozen inputs, THEORY.md, all three AUTHOR_*.md manuscripts, the three DEVELOPMENT_*.md manuscripts, RESULT_ZH.md, FAILED.md, STATUS.json, RESOURCE_LEDGER.json, and SOURCE_BINDINGS.json. The two baseline JSON archives were decoded and checked as actual payloads, not accepted merely by reading their asserted digests. Every one of the 19 stable review payloads was also decoded and checked against both its recorded size/hash and its current file bytes. The final binding table below identifies every such input.

The accepted R20 physical batch, maximum-common target compatibility, current-marginal ordering, and exact-continuous representation are premises in the frozen task. I did not reopen their scientific proofs or subject R20 to another formal review. The two declared prior source files and fourteen inherited protocol files were accessed only as bytes for administrative size/hash/equality verification. This verifies their bindings, not the authors' historical reading events. The source-read declarations distinguish root's R20 acceptance read, the span author's R20 lower-source read, and the other authors' absence of prior scientific-file reads.

The live `research/continuous_20261012/STOP.json` marker was checked absent before review work, during administrative verification, and immediately before this report's first write. No later human pause was received in this review. Only this report is written by the reviewer. No M71 material, unrelated chat, old scientific delivery text, or global research control was inspected or modified. No successor or additional reviewer was spawned.

## 2. Quantitative seam stability and the same-source plateau

Accepted as proved in AUTHOR_SPAN_AMORTIZATION.md, §§2–6, including equations (7)–(21), and accurately synthesized in THEORY.md, §3.

The non-seam gap applies to every continuous exact-k partition in the stated 2 <= k <= m range. For a repeated level shared by adjacent cells, at least one nonpure side supplies a second derivative at most -4 Delta^2/N^3 to the unnormalized two-cell risk. The actual integer allocation is interior and has t(n-t) >= 1. Strong concavity therefore supplies an endpoint improvement of at least 2 Delta^2/N^3, and normalization gives 2 Delta^2/N^4. An empty endpoint cell is a valid at-most-k competitor. If both adjacent cells are pure, their merge leaves fewer than m cells, forcing a mixed cell elsewhere; a seam split of that cell improves the unnormalized risk by at least Delta^2. This resolves the pure-cell and multiply-split-cluster cases rather than assuming them away.

The perturbation bound is uniform over all fixed deterministic partitions, including noncontinuous competitors. It therefore legitimately implies U_k^0 <= U_k <= U_k^0 + delta for the original unrestricted benchmark. The comparison seam representative and strict refinement argument supply exact counts. The displayed explicit eta makes delta smaller than the non-seam gap, so every actual exact continuous optimum through capacity m is on cluster seams; existence of only one convenient seam optimum would not have sufficed here.

The source is directly a finite list of N original equal-mass distinct atoms. The repeated comparison list is used solely in scalar inequalities. All actual seam cut indices are at least n_J. Each batch has disjoint chain-span interiors inside the remaining index interval, so its actual proxy is at most (N-n_J)/(2N). Summing all m-2 unit batches counts every repetition and gives

    Lambda_full <= (m-2)(m-1) 2^(-2^(m+1)).

Unit chords are admissible at their only integer endpoints for every allowed epsilon; no additive epsilon H0 chord restriction has been introduced. The endpoint at m satisfies the actual H0 threshold, after which the same actual state is split to N-1 at zero proxy cost. Every permitted initial exact P2 and every permitted maximum-common exact target along these anchors are covered by the seam statement. Ordering and directional ties remain within the accepted batch and cannot enlarge the span bound.

The plateau uses the same strict source and the same original H0. The adjacent-pair inequality in (15) follows with S=(1+beta/2)2^(-j)<1/4, the positive failure-coordinate Jensen term, and the stated logarithm bounds. Each cut spoils at most two cluster edges; a matching of the surviving edges provides disjoint within-cell pairs. Together with H0 <= 2m/N this gives the claimed 1/32 plateau. The family thus has vanishing certificate cost even for arbitrary epsilon_m down to zero. This does not establish a universal positive endpoint or a negative endpoint.

## 3. Actual proxy identities and the fixed mass-potential obstruction

Accepted in AUTHOR_ANCHOR_GEOMETRY.md, §§1–5, and THEORY.md, §§2 and 4, at their stated scopes.

The occupancy identity uses full target cells whose cut-coordinate interiors contain an exclusive old cut. A common cut is an endpoint and is not charged; no PP prevents double counting within one target cell. The identities retain repetitions across batches. The equality Lambda_batch - M_batch = (1/2) sum_e |L_e-R_e| is valid because the executed route is the cheaper prescribed direction for each actual chain. The estimate Lambda_batch <= min(1/2,(N-b)/N) is only a per-batch estimate. These bookkeeping identities are not an additional full scientific endpoint.

For the N=2L+1 source, the bridge-selection argument has the necessary strict signs. D_3 is strictly increasing with an interior zero. The derivative of the bridge insertion cost as the high c is added is positive, so D_2 is negative at that zero and remains negative for a sufficiently close choice above it where D_3 is positive. The other three-cell seam competitor loses by symmetry and strict monotonicity. The remaining two-cell competitor has excess greater than (L-1)/16 >= 4, while the desired excess is below 3. The repeated-level allocation lemma excludes hidden internal-run optima, and the finite positive gap plus uniform 3 delta perturbation bound preserves both unique exact masks in the strict source.

The single actual chain L < L+1 < 2L has span L and uniquely cheaper fee 1/N for L >= 65. The perturbation restriction delta < 1/(12N) gives U3-H0 < 3/(2N). With H0 > 3/16 and epsilon_L=8/N, the actual anchor 3 qualifies for the complete S-only finish. Thus the family really provides a full certificate, not merely a local cut picture.

For each fixed continuous phi with phi(0)=0, the potential difference is exactly

    phi((L+1)/N) - phi(L/N) - phi(1/N),

which tends to zero. Both the executed movement and the TOTAL risk decrease tend to zero, while the actual batch Lambda tends to 1/4. Therefore no fixed finite nonnegative coefficients can make the stated batchwise inequality universally true. The conclusion is correctly limited to this fixed continuous additive cell-mass potential form. It does not exclude geometric, history-dependent, singular capacity-dependent, or joint multi-batch methods, and this family is not presented as a certificate-infimum lower bound.

## 4. All-certificate constant floor and its exact infimum

Accepted in AUTHOR_CERTIFICATE_LOWER.md, §§2–7, equations (3)–(17), and THEORY.md, §5.

The threshold tau(a,w) increases with w. The displayed cross-entropy comparison at b establishes tau(a,d)<b, so v lies strictly between the two thresholds and below b. This gives both positive fixed bridge gaps gamma_2 and gamma_3. The entropy insertion estimate has error at most L(v-u)^2/[2(t+1)], while the curvature bounds give J(a,b)>=9/64 and 1/64<=J(b,c)<=1/60. The explicit n0 inequalities are sufficient for every strict seam-candidate comparison, including the remaining three-cell candidate. The allocation argument excludes all internal repeated-level cuts at capacities two and three; at four, strict Jensen equality forces the unique four pure level cells.

The positive finite gap g_n is a mathematical minimum over a finite collection, not an executed enumeration. The specified eta_n preserves the three unique exact continuous masks because every risk changes by at most B eta_n and every competing gap by at most 2B eta_n <= g_n/4. The accepted continuous-representation premise then identifies those strict-source minima with the original unrestricted U_k. The perturbation also preserves strict ordering and the curvature interval needed later.

The comparison lower bound [n/64-2B]/N >= 1/512 and the four perturbation error contributions yield the actual G_n=U2+H0-2U3 >= 1/1024. For every prospective first anchor b >= 4, the original monotonicity U2>=U_b>=H0 directly gives

    L_(2,b)(3) >= (U2+H0)/2 >= U3+1/2048 > (1+epsilon_n)U3.

This is the required original multiplicative integer chord test, with no assumption about convexity of the value curve. It excludes all such first anchors, including long chords. The L=0 option fails separately because U2-H0>=G_n>epsilon_n H0. Hence every certificate begins with anchor 3.

The initial exact P2 and its exact P3 target are unique, so there are no unexamined free-start, maximum-common-target, or target-tie choices. There is one chain n < n+1 < 2n+1, whose obligatory proxy is (n+1)/(2N). Current-gain ordering has no choice, and the cheaper direction costs 1/N rather than n/N. Later nonnegative charges cannot reduce the first charge, regardless of all later anchor, target, tie, or finish choices.

The matching certificate is valid: [2,3] is the single chain, [3,4] retains both old cuts and adds only a singleton-Q cut, and the resulting exact P4 satisfies

    U4-H0 <= (64/7) eta_n^2/8 <= 8/(7n^6)
           <= 7/(32n^2) <= epsilon_n H0.

The curvature bound remains valid on the full perturbed source interval; the entropy lower bound H0>=7/32 and the stated n range justify the last inequalities. A real S-only tail then completes all outputs. Consequently the infimum is exactly (n+1)/(2(3n+1)), and an attaining full certificate has M_full=1/(3n+1).

This supports the stated failure of a universal comparison inf_C Lambda <= C inf_F M. It does not give a lower bound on inf_F M: the exhibited qualified full history supplies an upper bound on that infimum. The normalized certificate infimum is explicitly n^(-1/2)(n+1)/(2(3n+1)) and tends to zero, not infinity. No step reverses M<=Lambda.

## 5. Protocol, domain, and costs

The theorems are family-specific results with explicit ranges, not a silent reduction of the frozen all-N, all-epsilon question. In particular, the large m, L, or n hypotheses do not claim to discharge the universal endpoint or remove small N=5,6 from it. The frozen certificate class remains nonempty by its accepted exact unit-batch witness.

Every exhibited path starts at one free exact P2, inherits actual geometry and permanent ordered tokens, uses a real adjacent merge/resplit for E, and performs exactly one S in every stage. The counts give S=N-3. The buffer lifecycle and subsequent S stay within W<=K, hence the original K+1 allowance. Old, merged, resplit, and buffer service states are explicitly accounted for in the synthesis and relevant appendices; every later stage uses its original new-stage U_K even when a transient has fewer cells. No transient ceiling or J restriction is added.

Comparison lists, fractional weights used only in a derivative argument, finite-gap minima, and candidate reports are not installed as free physical states. There is no original-atom replication, free interface token, token replacement, endpoint reset, unpaid prefix, or unpaid tail. Repeated actual crossings and repeated proxy spans are retained. Completion thresholds are established before S-only tails are used.

Existence of exact choices and positive perturbation scales is not treated as computational efficiency. Source access, candidates and rejections, precision, selection, fitting, risk reports, token records, routing, logs, and storage remain separate costs. All scientific numerical/source-instance/candidate evaluations, executed enumerations, parameter scans, simulations, training, external searches, installations, payments, and uploads in this review are zero. The administrative Python operations only read files, parse JSON, decode Base64, compare bytes, hash, and write this report; they evaluate no scientific source or candidate.

## 6. Development provenance and administrative completion

All three actual author first-write Base64 payloads verify, and each equals its current author manuscript byte for byte. All three development payloads verify and equal their current files. DEVELOPMENT_SPAN_01.md uses `content_base64`; the remaining development entries use `base64`, and both encodings were actually decoded. The archived first-development argument's provisional convexity sentence is transparently superseded by the final elementary all-anchor inequality (15). The historical development file is correctly preserved rather than rewritten. It is not being accepted as the final proof of that step and creates no required scientific correction to the stable delivery.

The two declared prior-source size/hash bindings, all five frozen-input bindings, and all fourteen protocol-inheritance byte equalities pass. The R20 scientific source files were not reread scientifically. The five frozen inputs match the stable archive and SOURCE_BINDINGS.json.

The four administrative/result files intentionally record the pre-review pending state. Their zero completed-review counts and pending/null review outcomes are historically accurate at this snapshot, not defects in the proof. The coordinator may perform its authorized administrative completion separately, preserving actual old/new bytes and exact differences. Such completion is not permission to edit this original report, change a scientific manuscript silently, or conduct another formal review.

The open positive obligation is a bound on repeated actual span coverage along one complete admissible certificate, independent of H0 and all geometry. The open negative obligation is a genuine strict uniform source with enough unavoidable repeated spans after the infimum over every frozen choice. The single-batch bound, relative-risk plateau, constant proxy floor, and unproved sliding-window/fat-core heuristics do not supply those missing proofs. The stable delivery states these limitations accurately.

## 7. Exact immutable input bindings

REVIEW_INPUT_BASELINES.json is 293886 bytes, SHA256 `806cf3f64b354d3db763e41a6c430bf2f027740694e389748c83cc537fc2526e`, with recorded capture time `2026-10-28T17:24:38.219984+00:00`. Its 19 complete payloads were supplied as captured before this review dispatch. Every payload's decoded length and SHA256 match its record and the actual current bytes at the report write. The table binds the original review snapshot even if the authorized administrative files are subsequently updated.

| Input | Bytes | SHA256 |
|---|---:|---|
| AUTHOR_ANCHOR_GEOMETRY.md | 17640 | `3cd60bf45b4f895707b3c4877051dd4fde97e7d25435d61354f9cb8674011b77` |
| AUTHOR_CERTIFICATE_LOWER.md | 15506 | `23087e3300e8692f1b81d007e8e068a0219a89d48996d3780d755b03aef4e9f4` |
| AUTHOR_FIRST_WRITE_BASELINES.json | 68625 | `f247fbb76ec9c2998ecf5be92ffdafb2cdde0b11cf7f33a509d03b514ea7bc46` |
| AUTHOR_SPAN_AMORTIZATION.md | 17651 | `de8ae90e96e89421628f06aa60ea4f66120536a7addf2bff7f3c415df32a2d7a` |
| DEVELOPMENT_ANCHOR_01.md | 7677 | `b9977bfa72af382cc8b245688b6d151a10e336fe04fc6485a184c61cd67779de` |
| DEVELOPMENT_BASELINES.json | 28363 | `e9b244338c8c8dfc95604f81507a3867571308339c00cde8a757cdea47a6d3da` |
| DEVELOPMENT_CERTIFICATE_01.md | 4749 | `c05ff9d147f9bca152226868e382934ab80838063f8e55121aa66bd7dc89f18a` |
| DEVELOPMENT_SPAN_01.md | 8149 | `564658b8efcb9c2734f34074c090c3b75b9f9341e84da728397f8873910b04b4` |
| DISPATCH.json | 2056 | `0ecd5cd9e4fb8ca7124d314c08a6ddbce0e0769833f541ef3b56843028b54aa3` |
| DISPATCH_MESSAGE.md | 2674 | `923c1b0282ec664a646b4f4b30e5cc242d5fa1093f918cfefa7aecb7759b90fc` |
| FAILED.md | 2062 | `903b4139c23f52e596f6f88aa38f83effa67f47761efa996bf4185bd1b4206b8` |
| OPERATION_PROTOCOL.md | 2388 | `beb4fc8233e62ff341223c3db778985039abbd30c21c4b4bc3080c1324f9a6b7` |
| QUALITY_ADDENDUM.md | 1006 | `3c21d2a20c4ec9dfd02b56950cfa48c55ccdb2334a5ab45a469833870f2f1f2b` |
| QUESTION.md | 8587 | `e438ef12c78dd3fcc42c4fdd5eca65ce7f57ff324dd72dcca2ef491f652a89f2` |
| RESOURCE_LEDGER.json | 1658 | `5fdfd06cc79c54f3ee0f98a044a0ae8a7a3e6606690e85c1bc2af85282257395` |
| RESULT_ZH.md | 2868 | `7ccbccd3b2e88c613c3da672ba53c43f79d2b673d2154efac51f16604476d6f1` |
| SOURCE_BINDINGS.json | 8633 | `3d5f11bfa78cad5e76475932e852ba95251f021401ed2dd6bf3f537427b45698` |
| STATUS.json | 1148 | `1fd6825b7876870d3288bd9f33019c2571cfb457b998cc3f6248523a46605b86` |
| THEORY.md | 16246 | `c48845a59cb9e805a3b8625ecf5f4ccb5914253263e335067cfdd322b75bcc84` |

The three author payloads in AUTHOR_FIRST_WRITE_BASELINES.json and three development payloads in DEVELOPMENT_BASELINES.json have the same respective sizes/hashes listed above. The actual JSON archive bytes themselves are independently bound in this table. All 19 stable inputs, 3 author first-write payloads, and 3 development payloads pass; discrepancies: 0.

This original report is written once with exclusive creation and remains immutable after the first write. Its external byte count and SHA256 are returned to the coordinator after creation; no self-referential digest is embedded here. Required correction total: 0. Final verdict: PASS_STRICT_PARTIAL.

Report first-write UTC: 2026-10-28T17:30:38.222773+00:00.
