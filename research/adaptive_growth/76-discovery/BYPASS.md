# Additional sealed counterchecks for necessity

These are new witnesses after the first price bounds. Preserve the
[original schedules](DESIGN.md). Test on 111 with initial cycle 0,
all six sites equipped. Count t from zero. Write X_i(t), Y_i(t) for
signs at A_i=2i, B_i=2i+1 with i modulo three. Full means the sealed
two-bit schedule after plain at t=0. Use the wide posterior mean with
the substitutions below. A missing fresh sign whose last exact value
was one step ago is estimated by 3/4 times that value. Keep only the
specified bits across requests.

1. **Delete a pair.** For each possible sender at t=1, drop the old
   component from its first send and the second send forwarding it.
   Keep full elsewhere. Use zero for the unavailable time-zero component
   wherever needed. All fresh signals still arrive. There are 34 extras.
2. **No extra on t=3.** Run full through t=2. At t=3 send fresh at
   even sites and the previous sign from two sites upstream at odd sites,
   then forward the received bit. Store the two fresh and two old
   receptions from t=2. For the output at A_(i+1) substitute r X_(i-1)(1)
   for the unavailable X_(i-1)(2), and r Y_i(2) for Y_i(3).
   At B_(i+1) use r Y_i(2) for Y_i(3). All other components are exact.
   There are 24 extras.
3. **No extra on t=2.** Use full through t=1. For t=2, define H_i
   as the OR of the flips of Y_i from 1 to 2 and of Y_(i-1) from 0 to 1.
   A_i sends X_i(2), then forwards the first reception. B_i sends H_i,
   then sends X_i(2) if H_i=0 and Y_i(2) otherwise. Thus A_(i+1) has
   H_i and the selected sign. B_(i+1) has X_(i+1)(2) and H_i.

   At t=1 retain at A_(i+1) both X_i(1), Y_i(1) and the newly delivered
   X_(i-1)(0), Y_(i-1)(0). At B_i retain own signs at 0 and 1, the two
   most recent Y_(i-1) signs and Y_(i+1)(0), using its fresh and old
   receptions and the sign stored from t=0. At t=2 the latter is the
   reference for interpreting H_(i-1).

   At t=2, A_(i+1) knows Y_i(2) exactly. If it changed, substitute
   r Y_(i-1)(0) for Y_(i-1)(1). Otherwise H_i gives that flip exactly.
   Substitute r X_(i-1)(0) for X_(i-1)(1). If H_i=1 use r X_i(1)
   for X_i(2). At B_(i+1), estimate the two signs in H_i by their
   respective predecessors times 1 when H_i=0 or times -1/15 when H_i=1.
   Indeed each flip has conditional probability 8/15 given the OR.

   For t=3, A_(i+1) retains H_i, Y_i(2) and X_i(2) if H_i=0 or X_i(1)
   if H_i=1. B_(i+1) retains H_i and Y_i(1) plus own signs at 0 and 1.
   In round one each site sends its fresh sign plus those three stored
   bits at even sites or the first two stored bits at odd sites.
   Forward the entire round-one reception in round two. This costs 30
   extras on t=3, hence 42 overall. A_(i+2) uses the same X_i(2)
   estimate as A_(i+1) used at t=2. At B_(i-1) the receiver knows its
   own flip from 0 to 1. If it flipped, use r Y_i(1) for Y_i(2).
   Otherwise H_i gives the flip of Y_i exactly. All other components
   are exact.

The OR code tests whether a single binary message can serve two different
deadlines with different decoder side information. Scores and capacity
counts are to be checked separately. No claim that these bypasses work
simultaneously or are optimal.
