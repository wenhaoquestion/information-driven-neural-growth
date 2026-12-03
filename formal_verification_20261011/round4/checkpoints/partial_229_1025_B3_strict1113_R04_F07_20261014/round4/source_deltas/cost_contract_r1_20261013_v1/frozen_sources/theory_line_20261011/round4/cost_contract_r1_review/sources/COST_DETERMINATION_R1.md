# R04-E02-R1 independent cost determination

**Determination: preserve both v1 allowances without a numerical change (delta = 0).** This conclusion is limited to the one-challenger scalar caller specified below. It does not certify the operation count of an arbitrary numerical adapter, change a common-control implementation, or credit any reduction in the recorded cost. The full selection charge remains `2*(6G+14)+3 = 7975` at G=662, and deletion remains `2hC+6h+8+A(h)` with C=6. All v1 fitting, cap, reservation and simulation formulas remain unchanged.

CONTROL was active, round04, and STOP absent before this read/write. This determination used source text and hand-derived scalar algebra only. No diagnostic batch, simulator, learner, optimizer, forward, model array, raw data or prediction was executed or loaded. The separately assigned regression is not this review's work and is not re-executed here.

## Bound sources and exact locations

Paths are relative to the project root; hashes bind the bytes read for this determination.

| Source | SHA256 | Relevant lines |
|---|---|---|
| `experiment_line_20261011/round2/code/controller.py` | `d84189630bfe0f88a9a330262f14d4ecb9bc04f3a54c91d06fb53dad14fe29fe` | 125–135: paired differences, separate mean and ddof=1 std reductions, eligibility and independent CE score |
| `experiment_line_20261011/round4/code/kernel.py` | `221ae546ba0f37c8de8aaf722ddf56479712d348d7cbd4c86f7a7c983969806b` | 117–120: inherited `m*(6*n+14)+3*max(0,m-1)` selection proxy |
| `experiment_line_20261011/round4/cost_contract/contract.py` | `d178f0c6130414cc4de4f6b9688db17d0b9130e26f13b4780d0d072e62079144` | 59–60: gate mean allowance; 89–91: metadata decision allowance; 103–115: deletion/selection allowances; 159–176: old norm/selector interfaces |
| `experiment_line_20261011/round4/cost_contract/CONTRACT_v1.md` | `cfcf794ec6532241622e1be418bcfd96b1d4bb96aa4481496953ea0e9dac13b6` | 25–26: invalid norms and paired selection; 46: common validity policy; 50–69: declared proxy convention; 77–83: deletion and contest costs |
| `experiment_line_20261011/round4/cost_contract/revisions/r1/contract.py` | `f7c2687f3e654da590f0eece6ce66de07773280b586ca66005aae6f48954954f` | 59–60,89–115: unchanged allowances; 149–165: all-row norm domain; 169–184: four finite statistics and paired eligibility |
| `experiment_line_20261011/round4/cost_contract/revisions/r1/CALLER_CONTRACT_R1.md` | `e41062336bb2539846a58bdcb0e74bd2db74d1d616510aef661aeea4961c5bf1` | 9–29: paired caller/ordering/dtype semantics; 35–39: norm computation and validation domain |
| `theory_line_20261011/round4/cost_contract_review/DESIGN_DISPOSITION_v1.md` | `fbd3c9789f4d43a220db0926029f044010378240ff680e9788da6ee893066d4b` | 24: paired interface and charged validation; 36: all-computed-norm clarification; 42–45: later adapter obligations |
| `research/continuous_20261012/reviews/HB05_PAIRED_SELECTION_AUDIT.md` | `e2d392fd39e5f983c3fa7a6ce93daf9d68d0c812ef4c2356dc5d9ba87a071e67` | 30–34: four finite inputs, inherited paired reductions, and conditional need for another cost simulation |

## 1. Scope of the unchanged selection allowance

The scalar caller needs the challenger paired mean and paired SE, plus the two independent CE means. Continuation always qualifies. No continuation self-difference mean/SE is needed for this interface. The two independent CE means are each charged by their existing final gate's `G+1` reduction allowance at `contract.py:59–60`; they are not new free computations. The caller specification's separate means describe those same outputs, not permission to repeat reductions without accounting. A later adapter that repeats them must map the repetitions too.

Keep `gain = continuation_losses - challenger_losses`, `float(gain.mean())`, and `float(gain.std(ddof=1) / np.sqrt(len(gain)))` in the inherited dtype and reduction semantics. The following is an accounting decomposition, **not** a replacement numerical algorithm and not permission to reuse the first paired mean inside NumPy std or change summation order.

Under the existing scalar arithmetic/reduction proxy, a length-G sum uses G−1 additions. With G>=2, the challenger paired arithmetic is:

| Operation | Charge |
|---|---:|
| Elementwise paired subtraction | G |
| Paired mean: sum then division by G | (G−1)+1 = G |
| Std's own mean reduction, still separately performed | (G−1)+1 = G |
| Std centering | G |
| Squaring centered differences | G |
| Sum of squared centered differences | G−1 |
| ddof denominator, G−1 | 1 |
| Divide by the ddof denominator | 1 |
| Square root of variance | 1 |
| Square root of G for the standard-error denominator | 1 |
| Divide std by sqrt(G) | 1 |
| **Total** | **6G+4** |

In particular, neither the second mean pass, the ddof subtraction, nor either square root is free. This is the declared operation proxy, not a count of NumPy interpreter/internal shape-validation instructions or a hardware timing guarantee. The fixed shape/dtype and valid gate length remain under the common input/caller validation contract.

The old per-candidate `+14` was a coarse scalar allowance, not a documented set of fourteen individually named unused slots. Therefore the added finite scalar is **not** justified by simply saying it fits in `14`. Instead, retain the entire two-candidate envelope and map the complete single-challenger caller to it:

| Operation | Conservative charge |
|---|---:|
| Paired arithmetic, as derived above | 6G+4 |
| Additional derived-gain finite scan, Boolean reduction and failure branch, if performed | 2G+1 |
| Four finite scalar tests, Boolean reduction and failure decision | 9 |
| Paired SE nonnegative comparison and failure decision | 2 |
| Fixed-kind dispatch, eligibility arithmetic/comparison and rejection branch | 5 |
| Both width-penalized scores: two multiplies and two additions | 4 |
| Both score finite tests, reduction and failure decision | 5 |
| Lexicographic three-component comparison, conservative primitive comparison bound | 5 |
| **Total envelope** | **8G+35** |

For the four scalar finite checks, 4 tests + 3 Boolean reductions + negation + failure decision gives 9. For two score checks, 2 tests + one reduction + negation + failure decision gives 5. The eligibility bound covers growth's multiply/add/strict comparison and deletion's unary negation/non-strict comparison. A three-component lexicographic comparison needs at most five primitive less-than/equality comparisons. Short-circuit failure paths cannot exceed the successful bound.

The derived-gain scan is included conservatively to demonstrate headroom; this note does not add a new required scan to R1. Score validity is already a v1 requirement and must be mapped by the future adapter rather than claimed to exist in the present scalar helper. These checks are explicitly priced here; no units are borrowed from the gate finite allowance for them.

At G=662, this envelope is 5331, below the retained 7975. Algebraically the slack is `4G−4`, nonnegative for the caller's G>=2. **Charge 7975 anyway.** There is no automatic refund, cost credit, reduced reservation or revised cap from this headroom.

This determination does not say that the complete original two-row `select_candidate` routine, including continuation self-statistics and repeated independent CE means, has this 5331 bound. Calling that routine requires separate adapter accounting for its actually executed reductions/checks. Nor does this revision authorize removing anything from the existing screened controller or claim a newly shared optimization for controls. Original controller semantics define the required paired decision; the reviewed single-challenger scalar interface defines this cost mapping.

## 2. All computed norm rows fit the all-h deletion allowance

R1 computes all h outgoing squared norms after metadata legality and budget admission, then checks all h before eligibility filtering (`r1/contract.py:149–162`). This matches the width-h, rather than eligible-count-e, allocation already present in `proposal_cost` at lines103–106. Let 1<=e<=h be the eligible count for an admitted legal deletion. The numerical/comparison work is bounded as follows:

| Operation | Charge |
|---|---:|
| Elementwise outgoing squares and C-axis sum for all h rows | hC+h(C−1) = 2hC−h |
| Per-row finite test | h |
| Per-row nonnegative test | h |
| Per-row Boolean conjunction | h |
| All-row Boolean reduction and failure branch | (h−1)+1 = h |
| Minimum over e `(norm2,stable_ID)` keys | at most 3(e−1) comparisons |
| **Total above, before the separate state check** | **2hC+3h+3e−3 <= 2hC+6h−3** |

The lexicographic pair comparison bound allows testing equality of the first component and, on a tie, comparing IDs; three primitive comparisons per competing key are sufficient. No square root is performed. Invalid or short-circuited scans use no more than the all-valid envelope. The old `+8` remains in full as its constant bookkeeping allowance, and `A(h)` remains in full for the separate state checks. There is no reuse or discount of `A(h)` to cover norm overflow, which can occur despite finite input weights.

Eligibility/metadata scanning is charged by the unchanged `512+6h` decision allowance (`r1/contract.py:89–91,135–143,162–164`), not by moving it into an uncharged norm path. The later adapter must map any repeated scans to that allowance and must not add an unpriced extra sorting pass. This candidate performs a linear minimum, not cached ranking or fallback. Python object allocation, I/O and interpreter overhead are not literal hardware operations covered by this declared arithmetic proxy and remain separately disclosed, as in v1.

Thus the existing `2hC+6h+8+A(h)` covers validation of every actually computed norm row. Changing eligible-only checks to all-computed-row checks does not require a coefficient or constant increase. No norm computation is allowed before admission or on a legal-budget skip.

## 3. Consequence for versioning and resources

R1 corrects the statistics consumed by eligibility and clarifies the domain of norm validation. It retains independent CE scoring, strict growth `>`, deletion `<=`, margins, width penalty, tie order, cadence, state/budget policy and the complete old charges. The scalar simulator consumes hypothetical acceptance flags independently of `accept_challenger`; no cost expression or simulator interface is changed by this determination. Therefore this correction alone does not require rerunning the 64-history cost enumeration. The separately assigned narrow regression remains necessary evidence for the corrected interface and is not replaced by this paper derivation.

Every byte covered by the v1 manifest remains immutable. This note is the only file written by this scoped cost-review action. Source-read, hash, write, reasoning and orchestration overhead is **unknown, not zero**; it is not learner work and has not been added to the frozen fitting proxy. No numerical runtime batch was launched or concurrently repeated. Any future adapter operation absent from the mappings above must be explicitly mapped and bounded or charged by a versioned delta before execution.
