# Full control at each placement

At calibration count two or three on 012345 retain all six registers.
Use [Full](../88-discovery/DESIGN.md) exactly as released, including
its posterior predictions, padding, register order and local XOR
references. The only change is transmission of a pair to a receiver
without the upgrade. On those wires replace 0,10,110,111 by
00,01,10,11 respectively, at both rounds of every request. Decode
before forwarding, using the cap of the actual next receiver.
Use the released plain program at zero and one calibration successes.
Check the two target orders and every placement. Use the lower
cost witness among the sealed programs at each placement for bounds.

The code is also the reference for a restricted price calculation.
Require exactly the all-register unlimited prediction accuracy
conditional on 111. Bound lengths under this equality using the
same positive-support test as in the released Full proof.
