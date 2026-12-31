# A second relaxation for receivers without memory

On count two give X to the odd decoder. Price the two paths separately.
For a fixed value of any disclosed inputs, the first word must refine
the second, so price both using just the latter partition.

* With storage at i, the odd path varies Z,V at fixed U, and prices
  aZ+bV. With i empty it uses the three-sign calculation in DETOUR.md
  instead, varying Z,V,U and disclosing V only in the future loss.
* With storage at i+1, the even path varies X,U at fixed W, and prices
  aX+bU. If i+1 is empty, also vary W and price aX+b(U+W). The empty
  relay has no W before f. Its own simultaneous first word is then
  independent of W, and i+2 was three hops from W. One book on each
  hop therefore applies across all three signs. Disclose Y. The
  current sample after W cannot reach the even receiver. With i
  empty give away X and charge just the innovation as before.

Use a scalar transfer on each path separately. A collision of the
second word across the fresh bit at fixed other inputs forces the
next first word two sites ahead to ignore the corresponding lag.
Charge a price per such collision. At the next account allow that
deduction whenever its second word ignores the lag for both fresh
signs, testing at the actual value of the third input if any.
If the first word ignores the lag, the second cannot recover it
on that slice. That is enough for cancellation.

Start at the last request with no outgoing charge. In each reference
context minimize including the outgoing charge. For a stored origin
set the incoming price to the smallest excess over this minimum per
unit mass of ignored lag, across contexts and all tables ignoring
any positive mass. Thus even after the deduction the same minimum
is a floor. An empty origin earns no incoming price. Average the
minima over preceding signs. Combine only whole mask bounds across
the different relaxations.
