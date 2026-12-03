# M15: rejected implications and the analytic change of route

No numerical experiment, parameter scan, or failed numerical run was
performed. This record preserves the initial upper-bound exploration,
its valid partial results, and the reason the round ends with a
counterexample instead of an upper theorem.

## 1. Seven interval shapes are an entry point, not a composition result

The supplied seven nonrefining S4 shapes were used to divide the
analysis. The already supplied 123|4|5|6 constant bridge was not
counted as a new contribution. Independent work produced actual
complete-chain risk inequalities for several other shapes. Their
derivations are preserved in [opposite_bridge.md](opposite_bridge.md),
[entropy_middle.md](entropy_middle.md), and
[fine_pair_bridge.md](fine_pair_bridge.md).

These notes are auxiliary partial work. The main counterexample does
not depend on accepting every proposed auxiliary upper bound. No list
of cases, control-file update, or unclosed residual was reported as a
uniform scientific upper bound. Once the new family was identified,
further expansion of the positive routes stopped and the independent
effort moved to checking the candidate.

## 2. The old three-cell parent is not automatically available

A cheap S3/S4 adjacent witness does not imply S3 refines the old P2.
The new family makes this precise. The unique low-scale flat P2 is
12|3456; the low-scale S3=1|23|456 has a crossing 23 cell. Its own
two-cell ancestors are expensive. Preserving separate adjacent risk
bounds while concatenating incompatible layers would miss exactly
this obstruction.

The positive notes use either explicit replacement ancestors or
proved original-label mass factors. They do not assume the missing
ancestry for free.

## 3. A four-layer budget is not a five-layer budget

An S4 cell has only a tU4 budget. Its pairs cannot automatically be
treated as having a tU5 budget. The auxiliary central analysis had
conditional fine-pair bridges depending on U4/U5 or actual pair
prices; those conditions cannot be removed by notation.

For the counterexample, the prescribed pair 23 is checked separately:
rho23/U5 tends to 1+2 log 2, whereas the actual t tends to 3. The
fine pair 56 used in the explicit upper chain is also evaluated
directly. Neither conclusion is inferred from an S4-only budget.

## 4. M14's matching-pair forcing requires its affordable middle

M14 can insert a matching fine pair into a controlled three-level
certificate because C4(P3)<=2tU4. With this condition removed, a
cheap matching fine pair does not give a cheap complete chain. In
the new source, 56 is inexpensive, but every four-cell refinement
of the matching P3 costs at least C4(P3)~wb/2, while U4~c0w.
Multiplying t by this diverging factor would lose the requested rate.

Thus one cannot simply reuse M14's conclusion that all matching
fine pairs must be expensive under failure of a tested full-chain
threshold. The associated three-step entropy argument is unavailable
without another verified middle construction. The new family proves
that a universal repair retaining the old logarithmic rate is false.

## 5. Noncontiguous cheap pairs and the baseline must both be kept

The source has cheap edges 25 and 35 as well as 23,45,56. Ignoring
them would omit the legal four-cell partition 1|235|4|6. The full
proof includes this third partition and all its two-cell ancestors.
No uniqueness of the four- or three-cell optimum is asserted merely
from leading asymptotics.

Also d45=o(w) does not mean R45=o(w): atom 4 supplies H4~w.
The actual U4 coefficient is 1+2 log 2, and U5~w. Replacing these
TOTAL denominators by Jensen excesses would change the problem and
the required threshold comparison rho23<=2T U5.

## 6. Fixed-matching failure was insufficient; the final lower bound is global

C4(P3)/U4 tending to infinity only proves that the original matching
is costly to refine. It is not by itself a full-chain lower bound.
The completed proof instead classifies every low-risk fourth layer
using all fifteen pair scales, then bounds every possible second
ancestor. It allows the chain to change all four levels, permits
noncontiguous cells, and directly handles at-most capacities.

## 7. A family rate is not a worst-case upper bound

The explicit source has tau/T=Theta(L^(1/3)). This refutes the M15
cube-log target and raises the general lower bound to cL^(1/3).
It does not close the expanded subclass or the general six-state
worst-case rate. The old general O(sqrt L) upper bound remains the
only upper bound invoked for that larger range. M14's smaller
affordable-middle subclass is unaffected.

The only proposed next question is an O(L^(1/3)) upper bound for the
expanded matching/cross-half subclass. No such proof or new batch was
started in this round.

## Resource and scope record

Numerical/training runs: 0; numerical runtime: 0 seconds. File reads,
Markdown creation and local document validation are not numerical
research runs. No TRAINING.lock acquisition was necessary. There was
no installation, payment, upload, new/contacted user chat, old-round
write, coordinator-control change, or old-proof rerun. Historical
failures and costs remain unchanged. Original mass, binary Shannon,
actual TOTAL-risk, true benchmark and total-cost obligations remain
in force; no external originality or neural-network benefit is certified.
