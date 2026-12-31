# Extra constraint when i has no register

Keep [the paired relaxation](CHAINS.md). Test an additional version
for count two. Give away X at both decoders when i is empty.
Then f can carry X for free, with J relaying it. More importantly,
those words cannot carry U. Charge the irreducible innovation of U
in the even output. That cost is b² in scaled units at request one
and 7b²/16 at two and three.

At requests one and two also consider the **next even output at
the same site** i+2. Its delayed pair is Z and a transition of U.
Without storage at i, the only path for U to that prediction
passes through j then j+2 as storage sites. The only path for Z
passes through j+2. Both depend on g alone. At request t, the
current fresh sign at j−1 cannot reach that next output, since it
would have to wait at i. Thus, given g, V, X, strict prefixes and
other independent sources, still charge the variance of
b(Z + 3U/4). The innovation of the transition is already counted
at the next request. Do not add that innovation twice.

Optimize g on (U,Z,V) at fixed X. Its book is common across U
since i has no register, f cannot convey U and the receiver was
three hops from U. The first h must refine g and has one book
at its empty receiver. Charge the cheapest two lengths on this
partition and the variance of aZ+bV given g, without disclosing U
at the current odd decoder. Enforce incoming h restrictions at
both U values. The conditional next variance gives away V because
it may already be available there.

Relax coupling across X. Index future flags by 4e + d0 + 2d1,
where e is the J collision, and dx the g collision in Z for X=x.
By reflection, the fresh repeat has X bit zero. For continuation
costs D use the scalar price
min(8 D[1]/7, 8 D[2], D[3]) on each realized collision in Z.
The average charge over X does not exceed D for any pattern.
Ignore e because the empty i can send X for free. The costs are
nondecreasing in the flags. At the terminal request omit the next
variance. Retain the stronger entire calculation for each mask.
