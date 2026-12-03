# F13: exact DG3 supplied-state counterexample bridge

Target: unchanged original F09-round4-DG3, statement SHA256 8ab5ba6031e6dafb8cf3c52ae016ff934c43734270b437c9ed6d531c55561ee1. ORIGINAL_RECORD.json preserves the full domain, original definition context, source-code bindings, proof passage, hypotheses and quantifier order. PRE_VERIFICATION_CLAUSE_MAP.json was frozen before implementation. Accepted DG1 and DG2 source and proof files remain immutable.

## Supplied state and representation

GaugeWitnessBasic.initial constructs d=5, h=8, C=6. Its incoming coordinate type distinguishes W from hidden bias using Fin5 + Unit. W=0, hidden bias=1, output bias=0, outgoing row j equals coefficient(j) times q, q=(1,-1,0,0,0,0), coefficient=(1,2,3,3,3,3,3,3). Every coordinate has first moment, second moment and local age zero; clock=0, IDs j=j, births=0, nextId=8. The immutable value model gives separate fields rather than aliasing mutable arrays. Independent source storage is the inherited source-model bridge premise; there is no Python memory refinement theorem. RawNormWitness supplies field-by-field equalities, natural and int64-valid states, and exact binary64-format initial-value certificates. These certificates concern representability of initial values, not floating point training trajectories.

## Opportunity and raw-norm selector

The frozen engine schedule is ENDS=(20,40,60,80,100,120). End epoch40 has list index1 (odd, hence deletion) and event=40//5=8. Every birth is0, so probation event-born>=2 holds for every unit; width8 exceeds4. The selector conclusion is conditional on opportunity admission. The optimizer clock0 is supplied metadata and is never asserted to be an attained epoch40 training state.

RawNormWitness uses the actual sum of six squared outgoing coordinates, restricts to eligible indices, and resolves the lexicographic pair (norm, stable ID). It derives strict minima at original ID0 and translated ID1 from norm vectors (2,8,18,18,18,18,18,18) and (26,8,18,18,18,18,18,18). Translation is shift=(2,0,...,0), preserves the other state fields and stable IDs, and makes row0=(3,1,2,2,2,2). Strictness prevents ties at the selected minimum. All eight class-centered logit contributions are nonzero for every real input.

## Actual cross-entropy and immediate effects

SixClassWitnessCE reduces the existing NeuralGradients.crossEntropy of actual state logits to f(u)=log(1+exp(-2u)+4exp(-u)). It proves strict decrease of f by exponential and logarithm order, an equivalent complete proof that does not assume the claimed derivative. With tau=tanh(1)>0, total coefficient21 yields full CE f(21tau), deletion of physical row0 f(20tau), row1 f(19tau), and each other row f(18tau). Every nonempty repeated evaluation of x=0,label0, including exactly two rows, has these same means. The immediate effects satisfy I1>I0>0; the other six are also positive.

SelectorGaugeCounterexample connects physical deletion to the accepted deleteById operation using valid unique IDs. Thus the strict inequalities apply to source stable-ID immediate effects, not merely an auxiliary scalar function or unrelated row index.

## Fixed-ID endpoints

The accepted DeletionSource.dg2_finite_natural and dg2_finite_source theorems specialize to this explicit state and shift for every prescribed common finite fit stream. They preserve full fixed-ID immediate/recovered row vectors and means. For the int64 source-valid specialization, K is bounded by the admitted clock domain (initial clock0). This includes the stated two-row evaluation. No recovered ordering, sign, magnitude, threshold, gate acceptance, operational cost, seeded initialization, trained-state reachability, executable NumPy validation or whole-controller equivariance is asserted.

## Proof and counting boundary

Only complete unchanged DG3 may add one original completion. Supporting definitions are not theorem credit, supporting theorems are not separate original statements, and DG4 remains pending. The final independent fidelity review must inspect actual exported Lean types, definition bodies and dependency evidence for every original clause before the one scoped fresh replay is admitted. The 167-page manuscript is retained byte-for-byte.
