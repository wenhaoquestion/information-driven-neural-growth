# M8 failed restrictions and superseded intermediate bounds

These records concern only this round. They neither reopen M1--M7 nor
claim that a restricted failure lower-bounds the unrestricted full chain.
The final result is the sharp-order theorem in THEORY.md.

## 1. Retain the cheapest first merge of five aggregates through level two

Rejected claim: for every five-aggregate source of total entropy H, after
retaining an arbitrary globally cheapest first merge, a two-cell
continuation always has total risk O(L)H.

The explicit asymmetric family in three_bridge.md Section 5 has H~4w rho,
rho=sqrt(log L/L), a unique cheapest central pair CD, and every two-cell
coarsening retaining CD has risk ~(wL). Thus the proposed ratio to LH is
~1/(4rho), which diverges. All ten original pairs and all seven arbitrary
two-cell coarsenings of the four remaining aggregates are covered.

The independent restriction_check.md verifies this and constructs a full
escape chain beginning with the constant-factor alternative AE. The
unrestricted auxiliary source has price of order sqrt(L/log L), and a
legal split-and-perturbed six-state extension has a full-chain upper bound
of that order. This failure therefore supplies no larger-order M8 lower.

The successful replacement is to choose a pair inside one half of the
posterior interval. Its controlled entropy cost and half membership give
compatibility with the coarse threshold partition. Exact cheapest-first
retention is not imposed.

## 2. Retain an exactly flat-optimal three-cell partition

Rejected claim: some exact flat3 can always be retained while achieving
five-cell refinement risk O(sqrt L)U5.

The symmetric six-state family in three_bridge.md Section 7, with
s=(log L)^2, has unique flat3 AE|CD|FB, U5~5ws/L, U4~8ws/L, and cheapest
pair inside that flat3 of gap ~w. Its fixed-flat3 five-cell refinement
ratio is ~L/[5(log L)^2], greater than sqrt L. The family has compatible
flat4/5 optima. A constant-factor near-flat3 alternative can retain a
cheap pair, so this is again an obstruction to a restriction.

The final proof retains flat3 only in the small-U3/U5 regime. For the
large-U3/U5 regime it constructs a different three-cell layer between the
same half-based two-cell grouping and the controlled four-cell merge.

## 3. Coarsen an inflated intermediate risk and multiply the factors

Applying a D_L two-cell bound to a B_L-inflated four-cell entropy would
yield D_L B_L U5. It is a valid but insufficient estimate, not a false
inequality. The final construction charges the two-cell risk directly to
the original flat5 entropy U5. Choosing a same-half pair guarantees that
the controlled four-cell partition refines that original half grouping.
No product of the two inflation factors is required.

## 4. Intermediate universal and restricted bounds

The common-refinement bridge plus flat4/flat5 half coarsenings first gave
a valid universal D_L^(2/3) upper bound. The accepted M7 local-exchange
interface also yielded a new sqrt(D_L) full-chain bound for the class with
incompatible flat4/5 optima. These are proved results, not failures, but
they initially left a compatible-bottom class unresolved.

The same-half triple lemma and its global use now prove the universal
B_L=(1+sqrt(L+1))/log2 upper bound. The former unresolved regime is closed;
the intermediate bounds are retained only as proof-search history and
additional constructive facts.

No numerical searches, rejected numerical cases, or training runs occurred.
All counterexamples above are analytical and retain total risk, original
mass scales, and the exact scope of the restriction they refute.
