# R6 unique independent formal review

Task: P09-R6-SINGLE-HALVING-JUMP. Review date: 2026-10-27 UTC.
Reviewer: `/root/r6_unique_formal_review`, separately assigned after the scientific draft was stable and not a participant in its proof development. This is the round's one formal independent review, not an author check or a second review of the accepted earlier rounds.

**Verdict: PASS — complete positive answer to the frozen R6 single-jump question.** The stronger fixed-current endpoint theorem is justified: for every legal source, every fixed actual `P ∈ O_a`, and every `2 ≤ a < b ≤ N−1`, there exists a target in the full `O_b` with `D(P,Q) ≤ β/2`. Thus `K_0=1/2` is sufficient. Sharpness is not certified.

| Formal-review disposition | Count |
|---|---:|
| Formal independent reviews in this round, including this one | 1 |
| Unresolved blocking findings | 0 |
| Required scientific corrections | 0 |
| Required scope/wording corrections | 0 |
| Formal-review corrections performed | 0 |
| Separately recorded preformal author correction items | 3 |

The PASS applies to the twelve input versions bound below, using the explicitly accepted R5 and R4 dependencies. It does not certify a universal cumulative `C_anchor`, linear total E actions, the R4 joint objective, external originality, whole-history correctness, or practical network/training/total-cost claims.

## 1. Intake, independence, and method

The live `research/continuous_20261012/STOP.json` was checked first using the explicit workspace and was absent. Historical STOP files were not treated as a live stop. The live path was checked again immediately before this review was written and remained absent.

I read all four frozen inputs and all eight science/resource inputs listed in Section 9. I independently followed the proposed exchanges and reconstructed their cardinalities, rather than relying on agreement among the participating authors. I checked the cited R5 local-convexity/no-deficit statements and acceptance scope, the R5 mass-envelope consequence, and the R4 strict interval inequality, true-minimum-injection avoidance, token schedule, and resource/risk accounting. The six source files were independently hashed. This is a bounded review of R6 and its stated dependencies, not a renewed formal review of the entire earlier project.

No proof, frozen input, status, source-binding, resource-ledger, or global-control file was edited by this reviewer. The only created file is this review. No additional reviewer or agent was spawned; no user chat was created or messaged. Scientific numerical runs, parameter scans, simulations, training, external searches, installations, paid actions, and uploads by this reviewer are all zero. Scripts were restricted to administrative text, timestamp, existence, byte, and SHA-256 checks.

## 2. Original objective, local tools, and target quantifier

The source assumptions remain positive normalized atom masses and strictly increasing interior binary posteriors. `U_k` remains the original unrestricted deterministic at-most-k TOTAL optimum. Accepted intervalization supplies exact interval optima attaining it; local restrictions of these global optima minimize the original unnormalized local risk at their own exact counts. A cheaper local restriction would contradict the original global optimum at unchanged global count. No merely interval-restricted denominator is substituted.

R5 THEORY Sections 1–2 and AUTHOR_STRUCTURE Sections 2–3 supply precisely the tools used here: discrete convexity of every local value sequence, and, for each fixed old P, a target Q maximizing common cut sites for which every common-boundary block has `q_B ≥ p_B`, with equality blocks identical and hence one-cell blocks. The R5 acceptance expressly accepts those statements while leaving cumulative mass unresolved.

The finite target set makes maximum-overlap selection legitimate. R6 then proves a bound for such a witness. Since that witness belongs to the full `O_b`, it bounds `min_{Q ∈ O_b} D(P,Q)` without restricting that minimum's domain or asserting a property of every mass-minimizing target. The old P remains fixed throughout target selection. Altered P paths used in contradictions are comparison objects only.

The strict inequality is the accepted source inequality

`c(s,t)+c(u,v) > c(s,v)+c(u,t)` for `s<u<v<t`.

Its direction matches both uncrossings used in R6. R4 THEORY Section 2 proves it for positive masses and strict posterior order, including an outer edge ending at a block endpoint. Every application in the new proof has four strictly ordered sites and three nonempty intervening atom blocks.

## 3. Single-defect counts and all marginal indices

On a changed block, write old vertices `v_0,…,v_p`, fine vertices `w_0,…,w_q`, and `d=q−p>0`. There are no common internal vertices. In the merged cut word, Q contributes +1, P contributes −1, and the final height is `(q−1)−(p−1)=d`.

For a QQ defect `v_i<w_j<w_(j+1)<v_(i+1)`, the centered height is `h=j−i`. The suffix exchange has path counts

`i+1+(q−j−1)=q−h` and `j+1+(p−i−1)=p+h`.

The PP nesting `w_j<v_i<v_(i+1)<w_(j+1)` gives the same unordered count pair by the complementary suffix exchange. Both constructions yield increasing paths from the same left endpoint to the same right endpoint. Therefore their counts are within `[1, n_B]`, not merely formal integers.

If `h=−t≤0`, convexity compares the new counts `p−t,q+t` with `p,q`. For `t>0`, the removal gains have indices from `p−t+1` through `p`, and the addition gains from `q+1` through `q+t`. Validity of the constructed paths gives `p−t≥1` and `q+t≤n_B`, so all gains exist. Nonincreasing gains imply

`V(p−t)−V(p) ≥ V(q)−V(q+t)`.

At `t=0` both sums are empty and the inequality is equality. For `h≥d`, setting `t=h−d` produces the same unordered pair `p−t,q+t`, with the same range check. Strict Monge improvement contradicts this lower bound on the sum of the new path costs. Thus all defects indeed have `0<h<d`, including exclusion of both equality heights. The proof does not compare changed-cardinality paths directly with the old optimum sum without this convexity step.

## 4. Equal-height double exchange and endpoint cases

Take an earlier QQ and later PP as in THEORY (6), with `j−i=ℓ−k`. Their spatial order gives `k≥i+1` and `ℓ≥j+1`. Thus the two affected edges on each path are different. Edges on different paths cannot coincide here because the internal vertices are exclusive. Sharing one endpoint between consecutive edges on the same path is allowed.

The first reconstructed path follows the P prefix, enters Q at `w_(j+1)`, follows its middle segment to `w_ℓ`, then returns to P at `v_(k+1)`. Its edge count is

`i+1+(ℓ−j−1)+1+(p−k−1)=p+(ℓ−k)−(j−i)=p`.

The complementary path has

`j+1+(k−i−1)+1+(q−ℓ−1)=q+(j−i)−(ℓ−k)=q`.

All segment lengths are nonnegative: the prefix and suffix indices are those of actual internal defects, while the two middle lengths follow from the spatial inequalities above. Every newly added edge is strictly rightward. When one or both middle segments have zero edges, no zero-length new edge or empty cell appears. In the tight QQPP case both middle segments have zero edges and the four removed edges remain distinct; the construction just changes the middle vertex of each two-edge fragment.

All untouched edges keep their combined multiplicity. The two disjoint nested pairs each give strict improvement by the same Monge inequality, while the separate counts are now exactly restored to p and q. This contradicts local optimality at those precise counts. Neither suffix swapping nor the double exchange is claimed to be a physically free action.

For a hypothetical PP, the single-defect result gives integer `1≤h≤d−1`. The height just before it is `h+1`. Before the first arrival there, the last visit to `h−1` is followed immediately by QQ centered at h: returning downward after the first Q would contradict the last-visit choice. This QQ is strictly earlier than the PP, so the count-preserving double exchange applies. Hence PP cannot occur.

If the word begins P, it reaches −1 and must later reach 1; the last visit to −1 before the first such arrival supplies QQ centered at 0. If the word ends P, it previously reaches `d+1`; the corresponding first arrival supplies QQ centered at d. Both are excluded by the single-defect result. Thus the word begins Q, ends Q, and has a Q between every two P letters. Extra Q letters are allowed. For `p=1`, the old internal-cut list is empty and requires no injection. For `d=1`, no defect height is available and the word strictly alternates from Q to Q. These boundary cases are consistent with the stated theorem.

The reverse-order same-height argument retained in AUTHOR_COUNTEREXAMPLE is also consistent: interchanging the path roles reduces it to the same two-switch construction. The consolidated proof does not need this alternative route and does not count it as another formal review.

## 5. Direct mass certificate and global assembly

For `n=p_B−1≥1`, the proved word property provides distinct fine cuts

`s_0<v_1<s_1<…<v_n<s_n`.

The all-left and all-right maps are individually order-preserving injections of the original internal tokens. Their costs add exactly to

`Σ_i[(z_(v_i)−z_(s_(i−1)))+(z_(s_i)−z_(v_i))] = z_(s_n)−z_(s_0)`.

Here `s_0≥l+1` and `s_n≤r−1`, so the difference is at most

`z_(r−1)−z_(l+1)=Σ_(l+1<i<r)m_i=β_B`.

This explicitly excludes the two extreme atoms of the block; it is not a charge of its whole mass under a different definition. Choosing the cheaper map gives `β_B/2`. A block with p_B=1 has zero internal old-token cost. Fixing all common cuts and joining the disjoint block injections yields a full ordered injection with no repeated target site. All atoms counted by these disjoint block interiors avoid global atoms 1 and N; hence their total is at most β. This establishes `D(P,Q)≤β/2` with no remaining `q_B−p_B` factor.

This argument uses no risk-halving condition. It therefore proves the announced stronger endpoint result and covers every legal pair in the frozen first-strict-halving domain. It excludes the requested normalized growing-source divergent lower endpoint. It does not establish that 1/2 is optimal.

## 6. Actual execution, permanent identities, and every output

The manuscript correctly distinguishes a cost certificate from the executable matching. A directional witness may skip fine cuts in its movement spans, so inserting all of its unmatched targets early would not automatically be legal. Actual execution instead chooses a true minimum global ordered injection into every cut of the selected Q. Its cost cannot exceed the certificate.

I checked the accepted avoidance proof: if an unmatched target is on a closed old-token movement interval, it cannot equal that token's already assigned target. Assigning it to that token strictly decreases distance, including when it equals the old site. Targets remain distinct; sorting their assignment does not increase absolute-distance cost. This contradicts minimum cost. A stationary token cannot have an unmatched target at its site. Thus every unmatched target is disjoint from the old cut set and from every closed movement span.

There are exactly `b−a` unmatched targets. The `b−a−1` early S actions, one at each capacity `a+1,…,b−1`, are legal births at distinct unused cuts and refine the actual P. Their risks satisfy `R≤U_a≤2U_t`, because b is the first **strict** half-drop. Equality `U_t=U_a/2` is correctly admitted. At the rebuild stage there are exactly `b−1` complete cells. Right-moving old tokens processed right-to-left and then left-moving tokens processed left-to-right stay strictly between their current neighbors: already processed neighbors occupy ordered targets, unprocessed opposite-direction neighbors are beyond the required destination, and fixed early births avoid the closed spans. Every nontrivial direct movement is therefore one legal adjacent-cell E with the same permanent token. The final S at the remaining unmatched target produces exactly Q.

The special case `b=a+1` has no early S and obeys the same E-then-S construction. Zero-displacement tokens need no E. The epoch cost is exactly the chosen minimum injection D, with at most `a−1` E actions and exactly `b−a` S actions. No boundary is deleted, renamed, or freely replaced. An arbitrary noninitial a is a continuation from its specified actual endpoint, not a second free initialization.

Recursing from the one chosen exact P_2 retains each actual selected Q as the next old endpoint, including its token identities. This yields one shared anchor list and one actual path, rather than independently minimized incompatible edges. Repeated crossings in different epochs remain charged. Summation gives

`M≤βL/2`, `J≤T=Σ_(s<L)(a_s−1)`, and `S=N−3`.

After the last anchor, S-only refinements remain within twice the original U_t by the absence of a further strict halving. There is an unused cut at every required suffix stage. If L=0, all stages are S-only and `M=J=0`. Thus all committed outputs, including the terminal suffix, meet the required factor 2.

## 7. Residency, true merge risk, and remaining resources

At an early S stage residents rise from `K−1` to K. At rebuild capacity K=b, E acts on `q=b−1` complete cells with a single buffer; the listed counts `q,q+1,q+1,q,q−1,q,q` agree with the frozen transaction. Final S reaches b residents. Hence `W≤K_stage`, with global peak at most `N−1`, is within the unchanged `K+1` allowance. Transactions and buffers are finished at every output.

For each executed E, the manuscript gives the actual pre-state, the true adjacent merge

`R(P⁻)=R(P)−r(A)−r(B)+r(A∪B)`,

and the resplit risk using the real new children. Buffer creation serves the pre-state; merged routing, retirement of old cells, and preparation serve the merged state; resplit commits the new state. S serves its pre-state until its refinement commits. These formulas and the specified move sequence determine the entire risk log, including repeated serving states.

The initial output uses U_2. At every later stage entry and throughout E/S and buffer states, the denominator is the original new-stage `U_K`, even for a true `(q−1)`-cell merge state or the inherited rebuild entry. Positivity follows from `U_K≥H_0>0`. No unjustified transient factor-2 ceiling or smaller-capacity denominator is introduced. Output quality and transient reporting are correctly kept distinct.

Source/prefix access, exact global/local optimal values, target/overlap selection, true injection optimization, comparisons and rejected candidates, reports, route writes, token/source records, logs and storage remain separately identified offline costs. Proof paths and alternative injections are not silently instantiated as free physical model copies. The analytic M/J/W certificate is not a runtime, precision, training, or total-cost guarantee.

## 8. Restricted consequence, scope, and correction provenance

The R5 entropy-weighted bound, with its weight replaced by `log(1/m_min)`, gives the stated loose integer bound on L. Multiplying this accepted count bound by the newly proved per-epoch `β/2` is now justified. On the explicitly restricted domain `m_min≥N^(−p)` with fixed p, cumulative mass is `O(β log log N)`, hence `O(log log N)`. Quality remains the same fixed factor 2. For unrestricted positive masses, L remains source-dependent; the proof supplies no universal cumulative constant, and T remains potentially superlinear. R5 `C_anchor` and the R4 constant-mass/linear-E joint goal remain open as claimed.

FAILED, STATUS, and RESOURCE_LEDGER consistently retain three preformal author correction items: (1) AUTHOR_GEOMETRY cumulative-mass terminology and the cost-witness/true-injection execution distinction; (2) AUTHOR_UPPER's parent-author provenance label; and (3) AUTHOR_COUNTEREXAMPLE's constant-mass/linear-action scope label. These were already present in the bound inputs. They are not counted as formal scientific or wording corrections, and this review required no further change. The two recorded prior author hashes are provenance records; this review certifies the delivered versions below, not reconstruction of unavailable historical bytes.

The lower-route record honestly states that no source family or divergent lower bound was certified. Its closure by the proved positive theorem is valid and is not a numerical failure or a second formal review. No old fixed-N, cloning, affine, or restricted-clock route is relabeled as a new counterexample. External originality and full historical/practical obligations are explicitly left uncertified.

## 9. Twelve reviewed input bindings

The following SHA-256 values were computed from the actual file bytes and all match STATUS. Paths in this table are relative to `research/pivot_20261024/R_paid_structural_recourse/round6_single_halving_jump/`. The four frozen inputs were not changed.

| Input | Bytes | SHA-256 |
|---|---:|---|
| QUESTION.md | 5596 | `704c089bacb30daef68227f0b25656e1be71bff88fabb52a4796985b798d6802` |
| OPERATION_PROTOCOL.md | 2388 | `beb4fc8233e62ff341223c3db778985039abbd30c21c4b4bc3080c1324f9a6b7` |
| DISPATCH.json | 1096 | `569293d842c70d08f224047a9acf6c4f194870604cd9a1c1931f9c33f5a6dfc9` |
| DISPATCH_MESSAGE.md | 1283 | `9cb4132d84294421e4629cee318d362230806b53488bb4d45349420c47d4bc3d` |
| THEORY.md | 13576 | `b33d081d1ce00a8c9c413e0f14c91bb3365f1a92cd9d417fe9a77ddd5335a32c` |
| RESULT_ZH.md | 2513 | `868e35e14f77aced5dc2ffbe7022e79a7e21cffda19556f3d4e218084f0b2060` |
| AUTHOR_GEOMETRY.md | 12900 | `9acb810ac21b2766d7019e2fcf75619b7c90161eae16c058e72d0c740b1e8f5c` |
| AUTHOR_UPPER.md | 13375 | `c9c455406184722c1c2e53071d01009fb2301b154341164f16aa06bba524f279` |
| AUTHOR_COUNTEREXAMPLE.md | 12233 | `953167cf525ac64ddf8697945647113935b73b1f6487389438dd0f50a42d5ce4` |
| FAILED.md | 4559 | `60a08bfd6c4f90de213751e8d9a868febd2dd6ca199121802a80c958a0c4c5be` |
| SOURCE_BINDINGS.json | 1570 | `c058b8e345961e75c0d7681a3fab89dd2b216035d43e161393502eb48f21eab3` |
| RESOURCE_LEDGER.json | 3736 | `2d0120efcbeebe7ff08c020e7fa98ae2d6af793e01b150ebac44ab0177b75af1` |

## 10. Six prior-source bindings and protocol identity

All six source files were independently hashed and match SOURCE_BINDINGS.json. Paths below are relative to `research/pivot_20261024/R_paid_structural_recourse/`.

| Prior source | Bytes | SHA-256 |
|---|---:|---|
| round5_anchor_mass/THEORY.md | 17882 | `2eea11d54f5ed7cf15efff0e87b472eda4bae73498ffe5de54639dc4546ed890` |
| round5_anchor_mass/AUTHOR_STRUCTURE.md | 22008 | `6a3affb84494b82f51f6edb4e3a7a0d401f30afede65abf2f12f77ae3a66d097` |
| round5_anchor_mass/AUTHOR_UPPER.md | 9966 | `bb0543f19f3d8cccb0a29f010bfa706a0aa3fe054f0d51d8da38182d94c3778f` |
| round5_anchor_mass/COORDINATOR_ACCEPTANCE.md | 1579 | `6c36edca0f5211db0ede6b782ba38d84cd7d3b29d7f1bce14a35ef285d6630e9` |
| round4_absolute_resources/THEORY.md | 15457 | `7850b1da806d55666c3fd3dc4c64f17e831ea479f610372a3f1856fd023a548b` |
| round4_absolute_resources/AUTHOR_EPOCH.md | 12174 | `a085c8b7e2cebc1b1b71f1ab416407d4d329e210534125be65b50903516db7c9` |

I also compared the actual protocol byte strings, not only their hashes, in `round3_general_composition`, `round4_absolute_resources`, `round5_anchor_mass`, and `round6_single_halving_jump`. All four are byte-identical, each 2388 bytes, with SHA-256 `beb4fc8233e62ff341223c3db778985039abbd30c21c4b4bc3080c1324f9a6b7`. The retained R3 heading is provenance and does not create a different R6 protocol.

This file is the sole formal review record. Its own stable SHA-256 is to be bound externally in the final delivery manifest, avoiding a self-referential file hash. Acceptance remains limited to the versions and scope stated here.
