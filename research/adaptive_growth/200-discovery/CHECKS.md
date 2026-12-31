# Checks during construction

A preliminary charge for h used the slice of the joint mass with X
equal to its more likely value. That slice already carried weight 7.
Multiplying by 8 to sum out X overcharged that word by a factor of 7.
It gave a purported count-three floor above 6.55158 at six upgrades,
contradicted by the released Tail bill 117381/17920. In paths.py,
using mass instead of lag_mass in the price of h reproduces the
failure. The corrected calculation first removes the factor of 7.
Reject any floor above a feasible bill at the same placement.

The first execute.py draft unpacked a pair from the archived scorer
even at requests zero through two. In score, returning the first
component at every request reproduces a TypeError during summation.
Only the final request returns a pair of losses and view metadata.
After the interface fix all five programs agree with bills.py for
each request. No policy changed.
