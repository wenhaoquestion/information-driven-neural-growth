# Reduction before pricing the last three options

Throughout, normalize to A and use the public [full service
bill](../257-discovery/README.md) F and saving G. A log with one or
two ones has mass 3/32. Each unanimous log has mass 7/32. Let
L(n) denote the unconditional excess over full retention of
putting n count-one logs in the same leaf as 000. Define H(n)
analogously for count two and 111. Both start at zero. They are
nondecreasing since a program on additional logs cannot beat their
separate minima. By exact plain service at the low posteriors

    L(n) = 9 (3/14)^2 (7·3n)/(32 (7+3n)).

In particular L(1) = 243/8960 and L(3) = 729/14336.

Group final counts by low (0 or 1) and high (2 or 3).
The [ledger](prefix.json) checks every nonempty ordered subset.
A leaf spanning both groups costs at least 0.11913 more than
its share of F even after granting unlimited free service messages
and an independent edit choice for that subset. Subtract the legal
separate retention witnesses from the cheaper of the two released
floors weighted by the subset mass. Grant all remaining logs their
best full-information bill, at best G cheaper than their share of F.
This still exceeds F + L(3) + c by more than 0.04020 at both
prices. The latter is achieved by isolating prefix 11, buying
everywhere and separating final counts 2 and 3 there while sending
majority on the other branch. The 718 unnamed starts lose by over
0.21827 even on free full disclosure.

Every other leaf except singleton 111 has a weighted change
floor more than 0.20088 above a legal retention witness. Replace
all such changes by retention, including their siblings if the
first bit bound the wires. Even giving up the entire G on 111
still improves the bill. Thus any optimal edit changes only
111. It requires holding a purchased branch containing prefix
11. Including any other prefix there would leave a single
sibling leaf with both low and high counts. So the branch must
be exactly 11, of mass 5/16. Charge the delay even on 110.

After these exclusions, a retained tree has one of seven pairs of
pool sizes. The [direct enumeration](prefix.py) includes constant
answers and empty branches. Splitting 01 from 10 can give (2,2),
strictly worse than (1,1) since L increases strictly. The pair (1,3)
loses to (0,3), even saving 5c/16 on the 00 prefix. Similarly
(3,1) loses to (1,1), since L(3) − L(1) exceeds 5c/16.
A constant first bit gives (3,3) with purchase everywhere and
loses to (0,3). Hence every optimum buys both answers, one on
each branch. The three possible retained excesses above F + c are
H(3), L(1) + H(1) and L(3). An optimal actual edit adds
5d/16 − G to the last of these. Unneeded holds may tie at d = 0.
