# From a single deadline to a joint bound

The [frozen protocol](PROTOCOL.md) defines the comparison. These
[deterministic witnesses](rules.json) specify the prediction on every
trajectory before the direct scoring check. The hidden cycles are those
whose successors are in the file. Requests start at t = 0. An empty
register has no sample, mask bit i equips site i. The alternate schedule
uses one bit in a paid six-bit register. All unused slots are ignored.
It is a feasible competitor, with no optimality assumption.

## Why two deadlines

Exploratory bounds using the released unlimited model leave the two
target cycles as potentially decisive. A first attempt bounded only
the current predictions sharing a wire. It gave too little penalty on
the full mask. A stronger relaxation can also charge tomorrow's loss
of a sample whose unique four-hop path starts on that same wire today.

Write cycle 0 in three blocks A_i, B_i. For a first-round bit f and
a second-round bit g from A_i to B_i, confront the current odd receiver
with (f,g) and the next even receiver with f. Look also at the two
receivers four hops away from the current signs of A_i and B_(i-1).
Give them all other sources. A new sign can reach those destinations
next request only through f or g respectively and a paid midpoint.
Charge the two current outputs on request 1 together with these two
on request 2. Count request 3 locally. Use the full unlimited posterior
mean as a projection for all outputs including cold start. No prediction
is counted twice. This grouping was chosen after exploring relaxations.
Its check must be a universal lower bound independent of fitted behavior.

The formulas and all-code check are separate from scoring the examples.
No held inputs, random panel or external outcomes enter either calculation.
