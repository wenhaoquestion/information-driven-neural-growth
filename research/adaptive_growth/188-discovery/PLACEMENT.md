# From conditional certificates to a full comparison

Use the public [layout enumeration](../88-discovery/layouts.py)
and check it independently by going backward from outputs as
in [the two-bit calculation](../176-discovery/scope.py).
Write A for 012345 and B for 014523. A rotation by two preserves
both orders. Exchanging blocks (2,3) and (4,5) and complementing
the readings exchanges them. Both operations carry the selected
receivers along by name. There are two one-site cases for A.
Both must be considered, even though only one need attain the minimum.

For any starting layout and placement, all post-calibration
continuations on different logs can be chosen independently.
The best fixed bill is the minimum weighted sum of retention
values plus calibration. The editable expression takes the
minimum of retention and the best actual change **inside** the
sum for that same layout and placement. The outer choice includes
both layout and placement. Independent tapes can be fixed before
this comparison and their bills averaged.

Free unlimited messages give a common floor for all caps.
With k selected receivers, plain forwarding still fits at every
port. From A, on counts zero through two, plain retention costs
495/784, 63/16 and 135/16. The respective edit floors are
943/112, 169/16 and 159/16. On 111 the floor for a change is
5199/784, attained by editing to B with plain forwarding. On
all 718 other starts even the unconstrained editable floor of
607077/114688 is above 2355/448, the cost of plain service from
A with that switch. These statements include mask optimization
in the lower calculation. Conditional comparisons omit calibration.

## Sufficient condition

If **every** size-k placement on A has some legal retention program
costing at most 5199/784 on 111, retention attains the better action
on every log and every competitive placement. The fixed class can
then imitate each optimal editable bill by retaining, including its
choice of placement on the other logs. Its full cost is no higher
than 2355/448, excluding the other starts. This proves equality of
the optima without solving the common service minima.

The sufficient condition persists for supersets. A network can
ignore a privilege at a particular extra receiver. Thus a collection
of successful subsets covering every size-k placement by containment
also covers all larger sizes. The criterion is stronger than equality
of the optima. Its failure alone gives no strict lower bound. We
never infer monotonicity of the saving from separate monotonicity
of the two optimized bills.

## Controls

At zero upgrades the published [parity certificate](../176-discovery/README.md),
including the separate missing-register argument, excludes a tie.
At six, the [Tail program](../88-discovery/DESIGN.md) fits and
satisfies the sufficient condition. A permanent receiver selects
the incoming cap after any edit. The use of plain service on an
edited graph does not presume that an upgraded edge follows its
old sender.
