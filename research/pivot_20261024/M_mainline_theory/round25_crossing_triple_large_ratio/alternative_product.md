# M25: an entropy product for completed TOTAL partitions

Pure analysis; numerical evaluations and runtime are zero. QUESTION.md
and protocol.md were read first. Only this round is written. This note
proves a stronger, completed-partition form of the ordered entropy
product. It then gives the exact chain consequence and identifies what
it does not yet prove for the large-lambda crossing-triple problem.

## 1. Statement

Let A,B,C be three positive-mass binary aggregates with ordered means
xA<=xB<=xC, allowing ties and endpoints. Define their TOTAL risks by
R, and put

    H=R(A)+R(B)+R(C),
    L=R(AB)+R(C),
    N=R(A)+R(BC),
    W=R(ABC).

Then

    L N<=H W.                                         (1)

More generally, for every c>=0,

    (c+L)(c+N)<=(c+H)(c+W).                           (2)

Thus the untouched entropy of the third aggregate, and any common
outside entropy, remain in the product. This is stronger than a
product that contains only R(AB) and R(BC).

## 2. Ordered additive Monge inequality

The following fact will be used twice:

    R(AB)+R(BC)<=R(B)+R(ABC).                         (3)

For interior means, add t copies of C to A union B and to B,
with t from0 to1. The derivative of aggregate risk with respect
to added mass of mean x is its binary cross-entropy

    CE(q;x)=-x log q-(1-x)log(1-q)

at the current mean q. At every t,

    mean(A+B+tC)<=mean(B+tC)<=xC.

The derivative of CE(q;xC) in q is
(q-xC)/(q(1-q))<=0 in that range. Consequently

    d/dt [R(A+B+tC)-R(B+tC)]>=0.

Comparing t=1 and t=0 proves (3). Ordered endpoint and tied-mean
cases follow by continuity, for example by replacing each mean x
with epsilon+(1-2epsilon)x and taking epsilon down to0.

Equivalently, adding mass with mean no greater than xB to the
left recipient B cannot decrease its Jensen merge gap with C.
The reflected statement applies when adding mass on the right.

## 3. The canonical rectangle product

Write binary mass entropy as

    F(a,b)=(a+b)log(a+b)-a log a-b log b.

For a,b>0, set p=a/(a+b), alpha=-log p and beta=-log(1-p).
Then

    Fa=alpha, Fb=beta, Fab=1/(a+b),
    derivative_ab log F=[h(p)-alpha beta]/F^2>=0.      (4)

The sign follows from

    h(p)/(alpha beta)=p/beta+(1-p)/alpha>=1,

using beta<=p/(1-p) and alpha<=(1-p)/p. Integrating (4) over a
rectangle gives, for u,v>0 and l,k>=0,

    F(u,v+l) F(u+k,v)<=F(u,v) F(u+k,v+l).            (5)

Zero side lengths are allowed directly. F is continuous at zero
label masses, with the usual 0 log0 convention.

## 4. Canonical decomposition and both entropy defects

First let the middle mean p=xB lie strictly between0 and1.
Split A virtually into pure-zero mass l and mean-p mass u, where

    u=mA xA/p,       l=mA-u.

Split C virtually into mean-p mass w and pure-one mass k, where

    w=mC(1-xC)/(1-p),       k=mC-w.

All these numbers are nonnegative because the aggregate means are
ordered. This is only an entropy proof device: no output partition
splits an original state. Define the nonnegative entropy defects

    deltaA=R(A)-u h(p)=J(l at0,u atp),
    deltaC=R(C)-w h(p)=J(w atp,k at1).

Let a=u+mB+w. The canonical input is the pure-zero mass l,
one mean-p aggregate of mass a, and the pure-one mass k. Put

    H'=a h(p),
    P=R(l at0 plus a atp),
    Q=R(a atp plus k at1).

The full merged risk W is unchanged, and

    H=H'+deltaA+deltaC.                              (6)

With u0=a p and v0=a(1-p), the rectangle inequality (5) says

    P Q<=H' W.                                      (7)

The original completed left partition has risk
L=R(AB)+R(C). Adding the omitted w-at-p component to AB increases
its risk by at least w h(p), by entropy concavity. Therefore

    L<=P+deltaC.

Similarly adding the omitted u-at-p component to BC gives

    N<=Q+deltaA.                                    (8)

It is necessary to control both defects, not merely discard them.
The missing pure-one component in P has merge gap

    W-P=J(l at0 plus a atp,k at1).

By (3), adding the l-at-zero and (u+mB)-at-p components to the
recipient w-at-p cannot decrease its gap with k-at-one. Hence

    W-P>=J(w atp,k at1)=deltaC.                     (9)

Likewise, adding the (mB+w)-at-p and k-at-one components to the
recipient u-at-p cannot decrease its gap with l-at-zero, giving

    W-Q>=deltaA.                                   (10)

If one of the virtual components has zero mass, its associated
defect is zero or the same inequalities follow by omitting that
component. Thus neither (9) nor (10) divides by a virtual mass.

Combine (7)-(10):

    L N
      <=(P+deltaC)(Q+deltaA)
      <=H'W+deltaA P+deltaC Q+deltaA deltaC
      <=H'W+deltaA(W-deltaC)+deltaC(W-deltaA)
               +deltaA deltaC
      =H W-deltaA deltaC
      <=H W.

This proves (1) for interior p. If p=0, then R(A)=R(B)=0,
so L=R(C)=H and N=R(BC)<=W. If p=1, the reflected statement
gives N=R(A)=H and L<=W. Thus (1) also holds directly at both
middle-mean endpoints, including H=0.

## 5. The common outside entropy

Equation (3) gives

    L+N=R(AB)+R(BC)+R(A)+R(C)<=H+W.

For c>=0, expand the left side of (2) and use (1):

    (c+L)(c+N)
       =c^2+c(L+N)+LN
       <=c^2+c(H+W)+HW
       =(c+H)(c+W).

This proves the common-baseline statement without dropping any
outside intrinsic entropy.

## 6. Exact application to the current crossing triple

Use aggregates A=1, B=23, C=4, with c=H5+H6. Their means are
ordered. Formula (2) becomes exactly

    rho123 rho234<=rho23 rho1234.                   (11)

Here rho234 is the actual S4 risk. Thus (11) respects its U4
payment and the cheap23 U5 payment simultaneously. For example,
the known failure B=R123>q s U4 implies rho123>q s U4,
while rho234>=U4 and rho23<=s v. Hence

    rho1234>q U4^2/v=q lambda^2 v.                  (12)

This is a genuine lower bound for the completed three-cell risk
rho1234=R1234+H5+H6. The alternate right two-cell parent has
risk rho1234+d56, so it is at least this large. This is not an
upper bound or an actual certificate for that parent. The supplied
left parent does not contain
1234, so (11) or (12) alone does not prove the required cubic
obstruction. No such inference is made here.

## 7. Sharper internal-pair complete chain

There is another useful consequence that retains every baseline.
Suppose an internal original pair e in3456 is retained, with
rho_e>0. Compress e and order the resulting three aggregates by
mean. Their input entropy H* is the entropy on3456 with only e
merged. The common outside entropy is c=H1+H2. In (2), c+H*
is exactly rho_e and c+W=c+G, where G=R3456. Therefore the
two completed four-cell candidates obey

    R(Q4L) R(Q4R)<=rho_e(c+G)
                         <=rho_e R(P2)<=rho_e s U2. (13)

Choose the smaller candidate Q4=1|2|D1|D2. It retains e, and

    R(Q4)<=sqrt(rho_e s U2).                        (14)

No additive rho_e term is needed. The exact chain is

    P2 -> 12|D1|D2 -> Q4 -> S_e,

whose third risk equals R(Q4)+d12. With
alpha=rho_e/(s v), its four ratios, divided by s, are at most

    1,       1+sqrt(alpha p)/u,
    sqrt(alpha p)/lambda,       alpha.

Consequently

    tau/s<=max{alpha,1+sqrt(alpha p)/lambda}.         (15)

If rho_e<=s U4, this yields the improved internal-pair bound

    tau/s<=max{lambda,1+sqrt(p/lambda)}.              (16)

In particular lambda<=r and tau>r s imply
p>(r-1)^2 lambda. The improvement is a rigorous actual-chain
constant and baseline improvement, not a new large-lambda factor.
For lambda>r, the displayed fine budget lambda can still exceed
the test threshold. The source-dependent alpha in (15) must not
be suppressed or declared affordable without an additional bound.

## 8. Scope and unfinished application

The new proved result is the completed-TOTAL product (1)-(2) and
its exact chain consequences. It is valid for arbitrary ordered
binary aggregates, including ties and endpoints, with no mass
floor needed for the inequality itself.

For the current M25 problem, this product route alone leaves the question
of how to pay a fine pair, or how to compare the large right-parent
risk with the actual left-parent denominator, when lambda>r.
Equation (12) cannot be substituted for such a comparison. No
whole crossing-triple upper theorem, faster legal family, or global
left-class closure is claimed in this note.

The root and tail branch subsequently closed M25 by a separate
W=R56 dichotomy. This branch performed a bounded independent check
of that route's two new fourth-layer budgets, true-flat4 comparison,
and finite M23 tail estimate and found no blocker. The completed
product proved here is an auxiliary result and is not needed by
that main theorem. No further exploration of its application is
being undertaken; the designated main-draft review remains separate.

The virtual canonical splits occur only in the proof of an entropy
inequality. Every output encoder in Section7 is a partition of the
original six atoms, with no mass changes or splitting of states.
Only this round was written. Numerical evaluations and runtime:0.
