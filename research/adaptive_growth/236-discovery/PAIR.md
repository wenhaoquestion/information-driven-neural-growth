# A relay serving two times

The grouped accounting of [#229](../224-discovery/lease.tex) at
odds 9 to 1 uses 40, 4 and 27 in units of 1/80. Scaling the old
transfer amounts by 87% while leaving the variance fractions alone
gives a decline bound of 6.950213688 on mask 27. It falls short of
the price of continuing. Even a numerical search over prices left
an overlap. The following test joins requests one and two. It also
applies to mask 47. Positions rotate by two.

Let j = i+2 be empty, i even. Write r for the initial sign at i,
Y for the first transition's sign at i+1, W for the initial sign at
i−1, and X for the first transition's sign at i. The second word
g from j into j+1 on request one is the only way to bring r or Y
to the prediction at j+2 on request two.

* To bring r there, at request zero store within two hops of i.
  Site j is empty. From i itself a further two hops still cannot
  get past j in request one. From i+1 only a write at j+1 can
  complete the trip, requiring the two-hop relay through j.
* The same last two hops are required to bring Y to the register
  at j+1. Later signs at i and i+1 cannot finish in time. In
  particular X could only wait at the empty j.

Fix strict prefixes and unrelated signs, leaving descendants of r,
Y and W unconditioned. For this calculation also fix W. The delayed
part in the later even mean is 27(X+Y)/80. Project it onto g
and these disclosures. The residual variance is the innovation of
X plus the within-g variance of 27(Y+3r/4)/80 given W.
The ordinary even table at request two already charges the first
term. Disclose Y throughout that table, removing any advance or
later charge for its missing innovation. To see why the **second**
term can be added, translate the actual later predictor by the
difference between 27(Y+3r/4)/80 and its g projection. The translated
error has exactly the original expected square less the second
term. The translation is constant across the later table's varied
inputs after Y is disclosed. Only this even discrepancy uses the
translated predictor. No new information enters any real write.

Now vary W too, and give the current sign at j to the odd decoder.
Use a single g book over (r,Y,W). The receiver at j+1 was too far
to know r or W before this send, and Y needs both hops. The first
word H from i+1 to j must refine g at each r. Minimize the earlier
even costs and H fee conditional on r with that restriction. Price
the current odd variance of (4Y+27W)/80 within g without disclosing
r, the later within-g variance with W disclosed, the g fee and the
usual lost-Y transfer for the next **odd** output. This keeps the
old transfer for one output and charges a distinct residual for
another. Set the fresh transfer at j to zero at both times.
