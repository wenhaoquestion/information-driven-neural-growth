# Theory #12 · frozen computational challenge

Written after algebraic exploration and before running the challenge. The
predictions below come from the proposed proof. There are no fitted parameters,
data downloads, empirical outcomes, clocks or random seeds. This is a finite
mathematical test. Keep both ties and unfavorable results.

## Decision and falsifier

A fixed finite input and binary response have an unknown strictly positive
joint law. Before an irreversible keep/change decision the learner has only
the population law of a specified channel on one example, plus the two
partitions, training rule and price. No input frequencies are given for free.
After choosing, both actions train afresh on the same number k of independent
examples of their own cell and response. Predict the cell sample mean, using
1/2 when unseen. Price on one further independent example from the same law
with squared error. Compare expected keep loss minus expected change loss
to **1/36**, charged only to change. Keep at equality. Also check the limit
of infinite training (conditional means). The assessor may sum over a complete
law. A decision based on the old log may use only its channel probabilities.

For a price allowing both strict choices, predict the following.

* From two examples onward and in the limit, a universally correct decision
  requires the joint cell/label masses of every cell that occurs in just one
  partition. Those masses suffice even if individual input rates remain hidden.
* At k = 1, the required rows are instead the rows of the new minus old
  same-cell matrix, separately for each label. This can be strictly cheaper.

An admissible universal rule without the required rows or identical observed
laws with opposite strict choices despite the required rows refutes the
relevant claim. A mismatch between direct enumeration and the risk formula,
or any observed tie gradient outside the proposed span, fails the calculation.
Failure to span in a finite search is inconclusive about necessity and must
be reported. No tolerance is used.

## Checks

1. Use three inputs, old 12|3, new 1|23. With equal chance log the input
   alone or log the following tagged bit. At input 2 report its label with
   tag 2, otherwise report the label flipped only at input 3 with tag 13.
   Set input masses to 1/3 and centered positive-label masses
   (joint positive mass minus half input mass) to
   (t + 1/24, -1/12, t - 1/24) for t = -1/12 and +1/12.
   Predict identical logs, a k = 1 tie and opposite strict choices at k = 2
   and in the limit. Check both actions by direct summation of every ordered
   training and test sequence for k = 1, 2, 3, 4. Report all losses and gains
   and compare to the formula. Check the signal rank before and after adding
   the single probability of a positive response. For a figure also trace
   the same family at t = j/120 for all integers -14 through 14.
2. For all ordered pairs of partitions on three inputs where some old cell
   is split, and k = 1, 2, 3, 4 and infinity, test necessity by spanning the
   claimed observation rows with gradients at exact price ties. Include the
   normalization row on both sides. At input masses formed by positive integer
   compositions of denominators 3 through 12, use centered masses along
   nonzero directions in {-2,-1,0,1,2}^3 up to sign and scaling. Solve for
   the squared radial scale exactly. Use only simple radial crossings in
   the open domain. Combine gradients at opposite roots by sum and scaled
   difference to stay rational. Report the achieved and required ranks for
   every pair and training size. Stop each search on full span or exhaustion.
3. Check that the rows really can discard input-level detail. Split one of
   two old cells on four inputs, old 123|4, new 12|3|4. Observe only membership
   in 12, 3 or 4 and the label. At uniform masses compare rates
   (1/4,3/4,1/4,3/4) with the first two exchanged. Require equal log laws and
   gains for all five training sizes. An observer of old cell and label alone
   must also be tested against a strict ambiguity. Use an old root, two new
   singletons with equal input masses, rates (1/2,1/2) vs (1/8,7/8), k = 2
   and infinity. Report any failure of these worlds to straddle the price.

Use single-threaded Python 3.12 and exact rational arithmetic. Retain a small
machine-readable result with the check code. Regenerate independently into
a fresh location and compare bytes. Any follow-up searches are exploratory.
