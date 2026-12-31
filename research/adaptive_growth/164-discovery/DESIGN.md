# Synthesis before replay

Compare the [released family](../124-discovery/DESIGN.md) with this
larger search. A sign bit zero denotes minus. The flip law has repeat
and change weights 7,1. All context and mask tuples below use increasing
lexicographic order. Break ties by total bill, extra bits and the first
enumerated choice. Number partition cells in first occurrence order on
sorted input keys. Give a shortest label to a largest cell, taking its
first occurrence on ties. Keep counts of tied mask choices.

## Two

Reuse the four first masks in the release. Each of six sites may choose
its own mask separately for each pair of its stored previous local
sign and stored older reference. Mask bits indicate whether to include
the older sample on a repeat and on a change respectively. The fresh
sign is always known. Both neighbors downstream know the mask index.
Even sites relay their first reception verbatim.

For even i let X,Y,Z be signs at i,i+1,i−1 and U,W,V previous signs
at i−2,i−1,i−3. The first words from i,i+1,i−1 are f,H,h. Denote
the prior local sign and stored reference at i by x,r, at i+1 by y,w
and at i−1 by z,v. At i+1 optimize the relay J of (f,W) preserving
X within each context (x,r,y,w,H). Use separate means for the
receiver's private reference for site i's initial sign. Add 4(X+Y)
to the estimate of 81(U+W) and divide by 224, using signs here.
The odd output uses (112X+4Z+81 times reported V)/224, replacing
an omitted V by 3/4 times its stored reference. These choices use
only fields available in the released registers and exchanges.

## Three

At the boundary both i and i+1 know X,Z and the two reports of U,V
from f,h. Both also know x,r,z,v. Turn each report into a probability
of plus for the corresponding site at two. On omission compare
forgetting, retaining only v for the odd component, retaining only
r for the even component, and using both. Include the actual Early
replacement law. The messages at three from i+1 send Z then the
older even sign decoded from i, both as raw bits. At i preserve that
older sign in the first word. Optimize the partition of this sign
and the current local sign, then the second partition at each first
word using the first reception and the current sign. Fit means on
actual reached cells. As in Joint, the weak terms use the exact
previous signs.

First price each posterior pair as if both endpoints could retain
the entire pair. Seek an implementation with three common bits per
X,Z identifying the actual encoder tables, plus one decoder bit to
distinguish means. At i the remaining bit carries the older even sign
obtained by J. Check the capacity before claiming this relaxed minimum
is feasible. Share equal tables by first occurrence, splitting a label
if needed for more than two decoder tables. The exact selected
program and predictions will be sealed before direct target replay.

## Joint optimization and limits

For each even site the time-two cost pairs its mask rule with the
next odd rule. The time-three cost pairs it with the preceding odd
rule. Sum these two kinds of local expectations on the actual cycle.
Minimize over the odd choices between each pair of even rules, then
over the three even rules. A uniform optimum, if obtained, needs
a check against nonuniform competitors. Compare the four memory
treatments and the two published Joint bills. Preserve the released
lower bounds for unrestricted continuations. The search restriction
includes the fresh and older preservation conditions, verbatim even
relays at two and the specified information for choosing all tables.
