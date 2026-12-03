# How much of a growth advantage comes from serving both interactions?

Register this independent diagnostic before the new study produces scores. For each issue, use the actual common anchor A, the residual B currently served by protected growth, the entry R served by matched single-slot repair, and their common pre-issued base logit h. A, B and R below denote signed logit offsets at the given hour, with zero for an empty slot. Define a one-slot shadow C from these issued identities. While B is empty, serve A. When B is occupied, serve B alone. The shadow has no independent search and receives the identities chosen by protected growth. It is a diagnostic.

The exact paired contrast for outcome y is

    loss(h+A+B,y) − loss(h+R,y)
      = [loss(h+A+B,y) − loss(h+C,y)] + [loss(h+C,y) − loss(h+R,y)].

The first bracket measures the value of serving two active terms on each actual growth issue. It is identically zero before the first birth, after deletion and when the anchor is empty. The second measures the value of the different one-slot choices. Report both terms over the full scored window, broken down by seed, law, clock, public month and whether both slots were occupied. Keep the sign and hours of negative examples. Independently reconstruct probabilities and compare the two bracket totals with the original paired loss. Fixed warm two-term and ungated residual comparators remain necessary to measure the value of waiting before commissioning a residual.

For two nonempty offsets a and b, let L(h,y)=log(1+exp(h))−yh. The extra loss of their joint effect relative to the sum of their separate improvements is

    L(h+a+b,y) − L(h+a,y) − L(h+b,y) + L(h,y)
      = a b ∫₀¹∫₀¹ σ′(h+s a+t b) ds dt.

The outcome term cancels. Since 0 < σ′ ≤ 1/4, this curvature term has the sign of ab and absolute value at most |ab|/4. A gain from two coexisting terms therefore need not equal the sum of two separately measured gains. This identity applies row by row, including on aliased calendar features. [Boundary and numerical check](coexistence.py)
