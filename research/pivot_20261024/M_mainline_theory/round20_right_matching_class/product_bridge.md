# An ordered binary-entropy product inequality

Pure analysis, 2026-10-25. This proof was completed during the M20
investigation and then saved at the root agent's request. No further
research direction is started here. Numerical usage is zero.

The derivation below was produced by the author of this note; the root
agent separately checked the mixed derivative, the virtual splitting
construction, and the rectangle inequality before this write-up. That
independent check is distinguished from this author's own verification.

## 1. Statement

Let A,B,C be three disjoint cells of positive masses, with ordered
binary posterior means

    0<=x_A<=x_B<=x_C<=1.

For any union D write R(D)=m_D h(x_D), where h is binary Shannon
entropy with natural logarithms. Put

    H=R(A)+R(B)+R(C),       R=R(A union B union C).

Then the following universal product bound holds:

    R(A union B) R(B union C) <= H R.              (1.1)

The masses need not sum to one and no mass floor is required. The
quantities in (1.1) are TOTAL entropies, not Jensen gaps. Tied and
endpoint means are included.

## 2. Log-supermodularity of homogeneous binary entropy

Define, for a,b>0,

    F(a,b)=(a+b)log(a+b)-a log a-b log b.

Its first derivatives and mixed derivative are

    F_a=log((a+b)/a), F_b=log((a+b)/b),
    F_ab=1/(a+b).

Put p=a/(a+b), q=1-p, alpha=-log p, beta=-log q. Then

    partial_ab log F
       =[h(p)-alpha beta]/F(a,b)^2.               (2.1)

The numerator is nonnegative. Indeed log u<=u-1 gives

    beta<=p/q,       alpha<=q/p,

and hence

    h(p)/(alpha beta)
      =p/beta+q/alpha >=q+p=1.                    (2.2)

Therefore log F is supermodular on the positive quadrant. Integrating
(2.1) over any rectangle a_0<=a_1, b_0<=b_1 yields

    F(a_0,b_1) F(a_1,b_0)
       <=F(a_0,b_0) F(a_1,b_1).                  (2.3)

All quantities in this calculation are positive, so the logarithms
and divisions are legitimate.

## 3. Reduction of an arbitrary ordered triple

If x_B=0, ordering forces x_A=0 and R(A union B)=0. If x_B=1,
ordering forces x_C=1 and R(B union C)=0. Thus (1.1) holds directly
in either endpoint case.

Now assume p=x_B is strictly between zero and one. Use the following
virtual decomposition only to prove the entropy inequality:

* Cell A splits into a pure-zero component of mass l and a component
  of posterior p and mass u, where
  u=m_A x_A/p and l=m_A-u>=0.
* Cell C splits into a component of posterior p and mass w and a
  pure-one component of mass k, where
  w=m_C(1-x_C)/(1-p) and k=m_C-w>=0.

The nonnegativity follows precisely from the ordering hypotheses.
Both decompositions preserve the mass and the total one-label mass
of their original cells. Combine all posterior-p components, including
the original B, into one middle component of mass

    a=u+m_B+w>0.

Concavity of binary entropy gives

    H'=a h(p)<=R(A)+R(B)+R(C)=H.                 (3.1)

The new three components have masses l,a,k and means 0,p,1. Their
combined entropy is exactly the original R, because their total mass
and label masses are unchanged.

The entropy of their left pair is at least R(A union B): relative to
the original A+B distribution, that pair adds the posterior-p component
of mass w. The entropy of their right pair is at least R(B union C),
because it adds the posterior-p component of mass u. Adding a
nonnegative-mass cell cannot decrease TOTAL entropy; equivalently,
F is increasing in each label-mass argument.

It remains to prove the product bound for this canonical triple.
Write

    u_0=ap>0, v_0=a(1-p)>0,
    x=v_0+l>=v_0, y=u_0+k>=u_0.

Its left and right pair entropies, combined entropy, and input
entropy are respectively

    F(u_0,x), F(v_0,y), F(x,y), F(u_0,v_0)=H'.

Apply the rectangle inequality (2.3) with
a_0=u_0, a_1=y, b_0=v_0, b_1=x. By symmetry of F,

    F(u_0,x)F(v_0,y)<=F(u_0,v_0)F(x,y)=H'R.       (3.2)

Combining the two pair comparisons, (3.2), and (3.1) proves (1.1).
The virtual splitting is purely an analytic device; it neither
modifies the six-state source nor proposes an inadmissible hierarchy.

## 4. Direct M20 use and precise scope

For the ordered aggregate triple 1,23,4,

    H=H_1+R_23+H_4<=rho_23<=sU_5,

so the new inequality gives the directly usable estimate

    R_123 R_234 <=sU_5 R_1234.                   (4.1)

For example, if a valid complete-chain failure argument has already
established rho_123,rho_234>rsU_4, then the outside H_0 correction
must still be kept when lower-bounding the two TOTAL risks in (4.1).
With v=U_5, lambda=U_4/v and q=r-1, the safe bounds
R_123,R_234>q s lambda v imply

    R_1234>q^2 s lambda^2 v.

The original actual right-parent budget R_1234<=sU_2 then yields
U_2/U_4>q^2 lambda. A proof may retain a smaller conservative
constant, such as 1/25, to match earlier branch bookkeeping.

Equation (4.1) concerns only its specified ordered aggregate triple.
No stronger claim for unordered triples, a general multivariate
entropy, a hierarchy composition theorem, or an unrelated source
class is made here. No old proof or source family was rerun.
