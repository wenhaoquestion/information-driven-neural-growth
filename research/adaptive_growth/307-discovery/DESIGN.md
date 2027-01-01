# Two ways to save a lag

Use A, all six registers and no lease. Repeat the two-site
pattern three times. Use bits for signs with 0 negative.
Let X,Y be current at even i and i+1, U,W one request earlier
at i−2 and i−1. Z,V are the signs one step before X,U.
Use subscripts for absolute times at these sites.
With a = 1/8 and b = 9/32, the full reference at i+2 is
a(X+Y)+b(U+W), at i+1 it is X/2+aZ+bV. Omit lags
at zero. The [reference decomposition](../200-discovery/CHAINS.md)
gives 6453/1024 before memory, extra lengths and discrepancies.
Use these discrepancies for design only. See the
[control](../212-discovery/DESIGN.md) for the older approach.

## Candidate family

At zero send local signs then forward the first reception.
Store own and the two predecessors in order, padded by zeros.
At one every even origin sends its current sign and the
two-back initial lag on repeats. Use 0 and 10 for lag bits
0 and 1, 11 on a fresh change with no lag. An odd origin
may use the same priority report or always send both bits
raw. Even relays forward odd reports.

When the odd report delivered W, also forward the even report.
When it omitted W the odd relay can price the *sum* of U and W.
Try an exact three-way sum on fresh repeats and one word
on flips. Compare to separate reports, also allowing just
one value of U to get the additional W distinction. Require
every recipient to recover each fresh bit through two.
Use the true lag where available. Substitute a proxy for the
next report reference where it was omitted or merged. In
particular the even origin and adjacent relay may know a sign
which the final recipient can only guess. Keep that asymmetry
in the second request design.

At two send fresh changes and lag changes relative to the
stored bits, omitting lag on a fresh change. Use the same
three words. Even relays forward odd reports. Fit the second
word of each odd relay to convey X and estimate U+W given
the odd first word. Try separate books with a shared reference
where legal and a single book across differing references with
side information at the decoder. Optimize readouts within the
actual final view. A central decoder seeing the reports on
both sides of a link would undercharge this test.

At three start with the control interface. Odd origins send
their lag raw and then relay the recovered even lag. Even
origins must convey their lag in their first send. Fit their
two sends into the next odd receiver, optimizing jointly over
the fresh bit and the incoming older bit. Try alternatives
only after specifying their register layout. Keep estimates
and book choices within the two actual registers.

## Tests

Use exact model weights. Compare complete paths, allowing the
cheaper immediate word to lose because it worsens the next
register. Include the published benchmark unchanged. Retain
all upper bounds even if the best new bill misses the cutoff.
Bound the possible gain from altering receiver rules by
conditional projection or by disclosing additional information
at the receiver. Specify the communication and storage decisions
fixed in any such bound. Seal the selected full rule and any
controls to be scored before comparison on actual target orders.
