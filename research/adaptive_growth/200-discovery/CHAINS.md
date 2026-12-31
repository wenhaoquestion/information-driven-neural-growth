# A lower bound from three pairs of paths

Use the [reference means](../188-discovery/ports.tex) with all six
registers, unlimited messages and start A. Number j odd and i = j+1,
all indices modulo six. Write Z,X,Y for the current signs at j,i,i+1
and V,U,W for the previous signs at j−2,j−1,j. At requests 1 through
3 the relevant two conditional means, times 224, are

* at j+2, 112X + aZ + bV,
* at i+2, a(X+Y) + b(U+W).

Use (a,b) = (28,63) on count two and (4,81) on count three.
The costs before storage and before discrepancies are 6453/1024
and 5589/1024. Give away the reference means at request zero.

## Disclose, then charge

Fix strict source prefixes and unrelated inputs. Leave X,Z,U,V unknown
and do not condition on later samples at the latter two sources.
Those later samples cannot influence the words or outputs below.
The four variables have independent repeat weights 7,1, except that
U,V initially have weights 1,1. Allow these maps.

* First from i is f(X,U). Second from i+1 is J(f). This relay may
  know Y and W but has no other access to X,U. Grant those offsets
  and use the variance of aX+bU within J at i+2.
* First from j is h_U(Z,V). Second from i is g_U(X,h_U).
  Give U to the decoder at j+2. If f separates X at this U, give
  X as well. Otherwise g has one common book over X,Z,V. Use the
  variance of 112X+aZ+bV inside the resulting cells.

Price f and g into j+2, h into i and J into i+2. The first two
share a cap but occur in distinct rounds. For each fixed U grant a
separate h book. One f book and one J book suffice across X,U
because the respective receivers see no difference before reception.
Use minimum expected lengths at those depths. Include all local
partitions, coarsening at the second hop as required. Relax any
other cross-context agreement. These are lower bounds.

## Advance the pair by two

The next j is j+2. Its V and U are the current Z and X. If the
current J merges the two X at fixed U, the next f must ignore
its delayed input. If g at fixed U,V,X merges both Z, the next h
must ignore its delayed input for that value of its other parameter
(next U). Only the marked second word could have delivered that
sample to the boundary. A missing register also forces that erasure.

Carry three flags, one for f and two for h. The incoming f flag is
constant under the four varied signs. The two h flags are the
counterfactual tests at both U. After fixing the flags, optimize
the current loss and fees plus a continuation credit for the new
flags. At the last request the credit is zero. At each step use
the pointwise excess over unrestricted incoming flags, minimized
over the preceding reference signs, as guaranteed continuation
cost. Average the unrestricted part over fair references separately.
The decomposition needs no independence between those references
and the flags. Check the relaxation also without the flag costs.

Sum the three chains starting at j = 1,3,5 and add storage once.
Compare with free unlimited messages under each mask. Keep the
stronger lower bound before minimizing over masks at each log.
