# Independent mathematical review: immediate CE certification

R04-T-CU-CERTIFIED-DIAGNOSTIC01. Reviewer reader_audit. **PASS for the exact-real proof and proposed mathematical algorithm contract.** This decision does not certify a floating implementation, empirical efficiency, recovered utility, controller adoption or formal completion. Actual reviewed files and hashes are in MATH_AUDIT.json.

Read source/TASK_REQUEST.txt; the entire new PROOF_NOTE.md and ALGORITHM_CONTRACT.md; the accepted CU1/CU4 note; Round3 C4/C5 statements and qualifications; and the new COST_CONTRACT.md to assess the scope of mathematical claims. CONTROL was active with this exact task and live STOP absent at checkpoints. The audit is based on actual proof and algorithm text, not status. The parent-owned scalar check was not executed by this reviewer.

## IC1: complete constant and domain check

Finite C>=2, finite z,u and a valid class index suffice. Softmax gives strictly positive normalized p; the stated extension to nonnegative normalized p also works because its exponential sum remains positive. The finite tilted sum is smooth on [0,1]. Its first derivative is minus the tilted mean of u and its second derivative is exactly the tilted variance.

For each coordinate, (u_c−m)(M−u_c)>=0 implies u_c^2<=(m+M)u_c−mM. Taking the tilted expectation and subtracting the squared mean produces Var_t(u)<=(M−mu_t)(mu_t−m)<=R^2/4. Nonnegativity of variance supplies the lower bound. Integrating twice with weight (1−t) yields a remainder between zero and R^2/8, because integral_0^1(1−t)dt=1/2. With g(0)=0 and g'(0)=−E_p u, Delta−L=g(1)−g'(0). The sign, factor and constant in `L <= Delta <= L+R^2/8` are correct.

The six-class sharpness example is valid: three coordinates r/2 and three −r/2 under uniform p give range r for positive r and remainder log cosh(r/2). Its zero value/first derivative and second derivative 1/4 at zero give remainder/r^2 tending to 1/8. Any smaller uniform constant therefore fails for sufficiently small positive r. This is an exact local limit argument, not a numerical inference or novelty claim.

If R=0, u is class-common and both Delta and L equal zero. If R>0 and p is softmax-positive, every tilted distribution assigns positive weight to at least two different u values, so its variance is positive and Delta>L. The report's convenient nonstrict interval remains sound.

## IC2: row average, activation sign and intersection

All unit effects use the same unchanged full-model probabilities and fixed nonempty row sequence. Summing valid per-row bounds and dividing by N>=1 is deterministic; no independence, concentration or population assumption is needed. The interval width is range(V_j)^2 mean_i(a_ij^2)/8. Replacing the second moment by the squared signed mean is invalid; the supplied two-row cancellation example correctly demonstrates that distinction.

The centered-row linear term simplifies to `a_ij(V_j,y_i−p_i dot V_j)` because sum p_i=1. This cancellation is exact-real and is not claimed as bitwise equivalence. For either sign of a, range(a V)=abs(a)range(V), so the squared-width simplification is valid.

CU4 supplies another upper endpoint `u_y−min u`; taking the minimum of the two valid rowwise upper bounds and then averaging is sound and cannot worsen the basic upper bound. The lower CU4 endpoint is redundant because E_p u<=max u implies L>=u_y−max u. The intersection is nonempty in exact arithmetic because both upper bounds contain the same true effect. Practical empty/reversed intervals are correctly treated as invalid rather than repaired by an unjustified certificate.

## IC3 and algorithm: strict certificates, ties and refinement

Simultaneous intervals imply `I_j<=U_j<ell_k<=I_k`; therefore strict endpoint separation certifies the strict harm order. Closed intervals that touch or overlap do not certify strict order **using interval containment alone**. Additional exact structure can resolve such cases; neither the proof nor algorithm rules that out. Equal proven singleton intervals determine a true tie. A stable-ID display order is not a mathematical strict-order assertion.

ALGORITHM_CONTRACT binds the checkpoint, class/row ordering, stable-ID map, eligibility and all inputs. All units' contributions are computed from the unchanged full state. Every eligible ID and every requested unordered pair remains represented, including invalid or missing cases. N=0 is invalid; k=0 and k=1 are correctly distinguished from invalid input. Event eligibility does not replace or shrink the existing all-unit recovery cohort.

BASIC/TIGHTENED mode is frozen before outcomes. The interval stage exports either strict certificates, proven singleton equality, or UNRESOLVED. Its practical floating outputs are explicitly nominal unless an independently validated outward-enclosure policy applies. An arbitrary gap tolerance is not assumed to prove enclosure.

HYBRID forms Q as the union of endpoints of originally unresolved pairs, rather than confusing the number of pairs with the number of unit evaluations. Every such pair has both endpoints in Q, so exact-real singleton refinement resolves it to strict order or equality. Existing sound certificates remain valid. With certified non-singleton refined intervals, intersecting with the earlier intervals preserves truth and residual overlap remains unresolved. A nominal float point is not treated as a certified singleton. Refinement failures retain the earlier valid interval and make the requested refinement incomplete.

The log-space refinement formula uses log p from stable logits rather than logarithms of possibly underflowed stored p. This is the correct real CU1 identity; stable evaluation alone still does not prove outward rounding. No completed total ranking is asserted from a merely partial interval relation.

**Scope clarification for exact-score costs:** the all-k evaluation rule in EXACT_SCORE_EXPORT is a chosen protocol definition, not an information-theoretic lower bound for every possible exact-value exporter. A proven singleton interval (notably R=0) already fixes an exact value without a transcendental refinement. Under the explicitly chosen all-formulas-evaluated contract, the claimed q=k accounting is valid. A different exporter exploiting symbolic singleton cases would need its own fair cost contract. The owner incorporated this requested clarification in both algorithm and cost documents; I read the final versions and bound their updated hashes. The algorithm also explicitly treats an empty intersection of alleged certified enclosures as inconsistent evidence, preserving inputs and withholding affected certificates.

## IC4: finite examples checked analytically

For uniform six-class p, label zero and u=t(1,−1,0,0,0,0), L=t and R=2|t| give `[t,t+t^2/2]`. At t=−1/2 and +1/2 the intervals are [−1/2,−3/8] and [1/2,5/8], strictly separated in the asserted direction. At t=1/2 and 3/5 they are [1/2,5/8] and [3/5,39/50], which overlap. The additional exact derivative `1+sinh(t)/(cosh(t)+2)>0` for positive t establishes the true order there, without licensing an interval-only guess. Two zero contributions give exact zero ties. The mean of t=±1/2 has zero linear term, interval [0,1/8], and positive exact remainder. No decimal approximation or executed scalar/network is needed for these checks.

## Local overlap and claims not certified

CU1 already gives the immediate exact formula and CU4 its coordinate-range bound. Round3 C4 already supplies sound interval eligibility/abstention, and C5 conditional elimination/refit with explicit tie limitations. The new note correctly treats its generic strict-comparison rule as inherited and confines the additional content to the direct immediate range-squared supplier and its information/cost interface. The recovered-endpoint assumptions and thresholds in Round3 are not transferred to instantaneous deletion. No external novelty/priority claim is made or assessed.

COST_CONTRACT states no demonstrated practical saving, acknowledges O(NkC) for both interval and cached exact methods, and makes any partial-order benefit conditional on extra extraction, q, memory, I/O and output requirements. This audit checks that those claims do not expand the mathematics; the detailed source-operation audit belongs to the separately assigned cost reviewer. Exact real intervals do not certify float64 implementations, empirical frequency, model quality, recovered utility or runtime/RSS.

## Reviewer accounting and closure

Only source/document reads, manual proof review, hashes and publication of these two owned files were performed. All shell commands completed synchronously. No independent scalar script, target import, NumPy, model, data, training or Lean execution, no background process, and no external chat action occurred. Charge the full assigned **150 aggregate local-command seconds including final follow-up** as a conservative task allocation; it is not a measurement of model/transport wall time. Reasoning and tool-transport wall time is unmeasured and not zero. Originals and other packages are unchanged. Any final content clarification is recorded by hash below/in the JSON rather than assumed from a status update.

Final follow-up complete: re-read the updated algorithm/cost documents, including the symmetric singleton-shortcut caveat and explicit inconsistent-intersection behavior. PASS remains unchanged; no unresolved mathematical blocker. The proof hash remains unchanged.

## Final supporting-document and nominal-output addendum

At the owner's explicit final follow-up, read the complete updated COST_CONTRACT.md, SOURCE_INTERFACE.md, DEDUP.md, MEASUREMENT_PROTOCOL.md and RESULT.md, plus the complete scalar script, recorded stdout and receipt. The final hashes are bound in the JSON. PROOF_NOTE.md and ALGORITHM_CONTRACT.md remain at their previously reviewed hashes. Live STOP remained absent and CONTROL still named this task under RESUME07.

The added cost accounting is internally consistent: four same-shape source array groups contribute 32Pstate raw bytes and two int64 hidden-ID arrays contribute 16h, with int64 labels adding 8N. These are raw content components; headers, copies, library temporaries, Journal materialization, encoding and RSS remain separate. Naming state/row/cache/Journal/export byte counters strengthens the complete-cost boundary without claiming measured runtime or a complete storage/RSS guarantee. This mathematical audit does not replace the separately assigned detailed source-operation review.

SOURCE_INTERFACE keeps training-side and development row counts distinct and requires identical rows/state/eligibility across comparisons. DEDUP attributes CU1/CU4 and Round3 C4/C5 overlap and expressly declines external novelty or separate formal credit. MEASUREMENT_PROTOCOL is a prospective, unexecuted exact-diagnostic comparison with frozen inputs and output/error/accounting policy; it does not authorize execution or adoption. RESULT accurately preserves the exact-real mathematical PASS, unresolved practical-cost question, contract-specific all-ID export limitation and lack of recovery/selector guarantees. No unsupported scientific or external-priority claim was found in these documents. The parent's aggregate resource ledger is outside this mathematical audit; this review's complete conservative charge remains 150 seconds.

The inspected scalar script imports only math, json, time and fractions. Its grid is the stated three logit vectors, three outgoing vectors, three signed activations and six labels, giving 162 formula/bound cases. Fraction-based assertions check the example interval separation, overlap and zero tie; math-based calculations check nominal formula agreement, bounds and raw-versus-centered linear terms. The recorded stdout reports PASS, zero reported bound excess, maximum identity residual 4.440892098500626e−16 and maximum raw/centered residual 1.1102230246251565e−16. Its example ordering and positive two-row cancellation remainder are consistent with the prior analytic review. The receipt has exit code zero, binds the actual reviewed script SHA256, and records 0.0297199169981468 subprocess seconds; the smaller timer in stdout measures the script body. These are read recorded observations, not independent execution, exhaustive proof or outward-rounded certificates. No target/model/data/NumPy/Lean execution was performed by this reviewer.

Final decision remains **PASS**, with no unresolved mathematical blocker and no added budget allocation. Only these two owned review files were changed. No further edits are pending unless explicitly requested.
