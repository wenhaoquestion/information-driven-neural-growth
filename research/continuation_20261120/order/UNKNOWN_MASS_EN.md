# Hidden row masses change the fixed-scale rate of order testing

At the original fixed scale \(j=36\) and error probability \(1/4\), the minimax expected number of passive observations is **of order \(N/\log N\)**. The upper bound applies to every allowed source. The lower bound below already holds when the posterior takes just three publicly specified rational values, the unconditional success probability is the same known value \(p\) for every source, and every row has mass at least \(1/(2N)\). It allows arbitrary computation and adaptive stopping. If the exact table of masses is supplied, a sublinear power of \(N\) suffices for the entire source class at the same fixed tolerance.

We use the original defect \(\eta=\inf_{z_1\le\cdots\le z_N}\sum_i m_i\,\mathrm{kl}(x_i\|z_i)\). The observation is one independent \((I,Y)\) from the fixed source per draw, \(a=2^{-36}\), \(a\le H=\sum_i m_i h(x_i)\le16a\), and \(\tau=2^{-106}a/(1+36\ln2)\). YES has \(\eta\le\tau/16\) and NO has \(\eta\ge\tau\). The all-source upper bound counts labels and permits unrestricted computation. The full sequential bit-time and space contract remains a separate question. [Original definitions](../../../research/pivot_20261024/R_paid_structural_recourse/round63_sqrt_n_order_promise_testing/QUESTION.md) · [Companion upper bound](../UPPER_ZH.md)

## The lower bound

**Theorem.** There is an absolute \(c>0\) such that, for all sufficiently large integers \(N\), every almost surely terminating tester that answers correctly with probability at least \(3/4\) on each side has a deterministic legal YES source with \(\mathbb E T\ge cN/\log N\). The largest to smallest row-mass ratio of the witnesses is \(O(\log^2 N)\).

### Adjacent row pairs carry the defect

Set \(p=2^{-40},\ d=2^{-90}\) and \(v=d^2\). An inactive pair has posteriors \((p,p)\). An active pair is equally likely to take \((p+d,p-d)\) or the reverse. Its orientation is drawn **once**, when the entire hidden table is drawn. Its two rows have equal mass. Each block has average posterior \(p\). The optional last singleton for odd \(N\) has posterior \(p\). All row entropies are between \(a\) and \(16a\), since \(h(p-d)\ge(7p/8)\ln(1/p)>a\) and \(h(p+d)\le h(2p)\le5a\).

Write
\[
\Delta=h(p)-[h(p+d)+h(p-d)]/2,\qquad
\frac{v}{4p}\le\Delta\le\frac{2v}{p}.
\]
The lower bound follows from \(-h''\ge1/(2p)\) on this interval. The upper bound follows from \(\Delta\) being the mean of the two KL divergences to \(p\) and \(\mathrm{kl}(u\|p)\le(u-p)^2/[p(1-p)]\). For any realized source, let \(M_A\) and \(M_D\) denote the fractions of total mass in active pairs and in descending active pairs, respectively. Then
\[
 M_D\Delta\ \le\ \eta\ \le\ M_A\Delta. \tag{1}
\]
The constant report \(p\) proves the upper bound. On each disjoint descending pair the constrained two-row KL optimum puts both reports at \(p\), giving its mass times \(\Delta\) as a lower bound for any globally nondecreasing report. This follows also from the convex cross-entropy supporting plane at \((p,p)\), whose linear term is nonnegative for ordered reports.

### A common distribution of hidden rates

Let \(K=\lfloor N/2\rfloor,\ e=N-2K,\ s=\lceil\ln K\rceil\), and \(C=2^{24}\). For \(i=0,\ldots,s\) put \(b_i=1+C i^2\). Let \(\alpha_i\) be the Lagrange interpolation coefficient at zero for node \(b_i\), that is,
\[
\alpha_i=\prod_{j\ne i}\frac{-b_j}{b_i-b_j}.
\]
Thus \(\sum_i\alpha_i=1\) and \(\sum_i\alpha_i b_i^q=0\) for integers \(1\le q\le s\). We have \(\alpha_0>0\), and for \(i\ge1\)
\[
 \frac{|\alpha_i|}{\alpha_0}
 =\frac1{b_i}\prod_{\substack{1\le j\le s\\j\ne i}}\frac{j^2}{|j^2-i^2|}
 =\frac{2(s!)^2}{b_i(s-i)!(s+i)!}\le \frac2{b_i}.
\]
In particular \(\sum_{i\ge1}|\alpha_i|<4\alpha_0/C\). Both priors independently draw one rate \(B\) per block from the **same** rational law
\[
 \pi_i=\frac{|\alpha_i|}{b_i Z},\qquad Z=\sum_{j=0}^s|\alpha_j|/b_j.
\]
Under the NO prior, a block is active precisely for \(\alpha_i>0\); under the YES prior, it is active precisely for \(\alpha_i<0\). For \(2\le q\le s+1\),
\[
 \sum_i\pi_i\operatorname{sgn}(\alpha_i)b_i^q=0. \tag{2}
\]
The missing first moment is deliberate. At a single visit the two orientations already average to the inactive mark law at each of the two named rows. Repeated visits supply the higher moments in (2).

For sampled rates \(B_1,\ldots,B_K\), put \(S=\sum_{k=1}^K B_k+e\). Each row of block \(k\) has mass \(B_k/(2S)\). If \(e=1\), give the last singleton mass \(1/S\). This defines a normalized table of positive rationals for every realization.

### Every retained table is a legal source

Since \(Z\ge\alpha_0\), the estimates above imply \(\mathbb E B\le1+4/C\), \(\Pr(B=1)\ge1/(1+4/C)\), and \(\mathbb E[B\,\mathbf 1_{\rm active,YES}]\le4/C\). For \(K\ge2\), Markov's inequality applied to \(\sum(B_k-1)\) shows \(\Pr(S>2K)\le8/C\). We keep \(S\le2K\) in both priors. Then \(m_i\ge1/(4K)\ge1/(2N)\) and the ratio of maximum to minimum row mass is at most \(1+Cs^2\).

On the YES side \(S\ge K\) gives \(\mathbb E M_A\le4/C\). Discard \(M_A>2^{-12}\) at probability at most \(2^{14}/C\). All remaining tables satisfy
\[
\eta\le2^{-12}(2v/p)=2^{-151}<\tau/16,
\]
where \(2^{-147}<\tau<2^{-146}\). On the NO side each block has probability at least \(3/8\) to have \(B=1\) and a descending orientation. The indicators are independent before conditioning. Chebyshev's inequality bounds the probability that fewer than \(K/4\) blocks qualify by \(16/K\). When \(S\le2K\), the qualifying descending blocks have total mass at least \(1/8\). Then \(\eta\ge v/(32p)=2^{-145}>\tau\). The removed prior probabilities satisfy
\[
 \beta_Y\le(2^{14}+8)/C,\qquad \beta_N\le16/K+8/C. \tag{3}
\]
The source is fixed before sampling, and the retained supports are finite. The tester receives neither flags nor rates. The pair boundaries and candidate posterior values could be given to the tester without affecting the argument.

### Poisson block data have vanishing total variation before conditioning

Let \(\lambda=1/(1000 Cs)\). In an auxiliary experiment each block generates an independent \(\mathrm{Pois}(\lambda B)\) count, followed by its ordered marks, where a mark records left/right and the binary label. The optional singleton independently generates \(\mathrm{Pois}(\lambda)\) marks. For \(k\) marks in one block, write \(G_{A,k}\) and \(G_{I,k}\) for the probability laws of the ordered marks given active/inactive status, averaging a single common orientation in the active case. These laws do not depend on \(B\), because the two rows of a block have equal mass. For \(k=0,1\) the two mark laws coincide.

For \(k\ge2\), the signed difference of the two priors' one-block laws at count \(k\) is
\[
(G_{A,k}-G_{I,k})\,\frac{\lambda^k}{k!}
 \sum_i\pi_i\,\operatorname{sgn}(\alpha_i)b_i^k e^{-\lambda b_i}.
\]
Let \(r=s+2,\ h_*=\lambda b_s\le s/500\). For \(2\le k<r\), expand the exponential through degree \(r-1-k\). Every polynomial term vanishes by (2). Taylor's remainder on the positive real axis bounds the contribution to total variation at this count by \(h_*^r/[k!(r-k)!]\), using \(\|G_{A,k}-G_{I,k}\|_1\le2\). At \(k\ge r\), both priors have the same count distribution. Its tail probability is at most \(h_*^r/r!\) by the \(r\)-th factorial moment. Hence the TV distance per block is at most
\[
 \frac{(2h_*)^r+h_*^r}{r!}
 \le 2(2\mathrm e h_*/r)^r\le 2(1/80)^r .
\]
Before legal conditioning the blocks are independent, so TV for the entire auxiliary experiment is bounded by \(2K(1/80)^r=o(1)\). The singleton has identical law. No independence of the blocks is assumed after conditioning on (3).

### Returning to the original normalized observations and stopping rule

Interleave all events uniformly given their block counts, preserving the order within each block. Given the realized table of rates and orientations the superposed total has law \(\mathrm{Pois}(\lambda S)\). Conditional on the total, the interleaved observations are independent draws from the normalized named-row source. For \(t=\lfloor\lambda K/2\rfloor\), take its first \(t\) observations, returning a fixed dummy vector on shortage. This is a common randomized kernel on auxiliary data, independent of the hidden table. Its output has TV distance at most \(\Pr[\mathrm{Pois}(\lambda K)<t]\le\exp(-\lambda K/8)=o(1)\) from the genuine fixed-\(t\) prefix, uniformly on all tables since \(S\ge K\). This comparison pays for normalization without using \(S\) as input to the tester.

TV contraction, the two shortage probabilities, (3), and the auxiliary product bound show that the two **legally conditioned** prefix laws have TV at most \(\beta_Y+\beta_N+o(1)<1/16\) for all large \(K\). Let \(\mu\) be the mean stopping time under the legitimate YES mixture. The prefix event “accepts YES by \(t\)” has probability at least \(3/4-\mu/t\) there and at most \(1/4\) under the NO mixture. Thus \(\mu\ge t(1/2-1/16)\). If \(\mu=\infty\), the lower bound already holds. In both cases a deterministic YES source in the finite support attains at least this lower bound. Since \(t\asymp K/\log K\) and \(K=\lfloor N/2\rfloor\), this proves the theorem including odd \(N\).

The identity of the marginal rate laws, the exact treatment of single visits, and the transfer to normalized sampling are important. A generic lower bound for estimating an unconstrained discrete entropy does not on its own produce sources on the two sides of the ordered defect. The polynomial and Poisson comparison belongs to the classical moment-matching approach to estimating an unseen population. The active-pair construction embeds that obstruction into this specific ordered functional. [Wu and Yang, *Chebyshev polynomials, moment matching, and optimal estimation of the unseen*](https://arxiv.org/abs/1504.01227) · [Raskhodnikova, Ron, Shpilka and Smith, *Strong lower bounds for approximating distribution support size and the distinct elements problem*](https://cs-people.bu.edu/sofya/pubs/dss-sicomp.pdf)

**Every fixed original scale.** For any integer \(j\ge36\) set \(a=2^{-j}\), \(\tau_j=2^{-106}a/(1+j\ln2)\), \(p=2a/j\), and \(d=2^{-50}p\). These are rational posteriors with the same three-value construction. The constants \(C,s,\lambda\) and the entire indistinguishability argument stay the same. The entropy floor holds because \(h(p-d)\ge(1-2^{-50})p\ln(1/p)\ge2(1-2^{-50})a\ln2>a\). Also \(h(2p)\le(4a/j)[1+j\ln2+\ln(j/4)]<5a\), using \(\ln(j/4)\le j/4\). The YES cutoff yields \(\eta\le2^{-12}\,2d^2/p=2^{-110}a/j<\tau_j/16\) because \(1+j\ln2<j\). The NO cutoff gives \(\eta\ge d^2/(32p)=2^{-104}a/j>\tau_j\). Consequently the minimax passive label order is \(\Theta_{j,\delta}(N/\log N)\) for **every** fixed \(j\ge36\) and every fixed \(0<\delta\le1/4\). The lower proof uses only accuracy \(3/4\); the companion upper bound supplies the specified fixed confidence. The constants in this rate statement do not characterize the joint limit where \(j\) or \(1/\delta\) grows with \(N\). [Finite exact checks for the rate prior](check_rate_priors.py) · [Recorded checks](rate_check.json)

## Revealing arbitrary masses strictly lowers the sufficient sample order

**Proposition.** Supply the tester with all exact \(m_i\), of arbitrary positive magnitudes. Fix \(0<\tau<1/8\) and error \(1/4\). Put \(D=\lceil128/\tau\rceil\). There is a statistical tester using \(O_\tau(N^{1-1/D})\) samples on the same full class. At the original fixed \(j=36\), this is \(o(N/\log N)\). The constants and degree can be very large. This compares sample counts with and without the mass table; reading or representing the supplied table has separate costs.

Let \(\rho=\tau/128\) and retain \(J=\{i:m_i\ge\rho/N\}\), losing at most \(\rho\ln2\) in conditional entropy. For \(V\sim\mathrm{Bin}(D,x)\) take the polynomial \(P_D(x)=\mathbb E h(V/D)\) of degree at most \(D\). For \(0<x<1\),
\[
 0\le h(x)-P_D(x)=\mathbb E\,\mathrm{kl}(V/D\|x)
 \le\mathbb E[(V/D-x)^2]/[x(1-x)]=1/D.
\]
The endpoints follow by continuity. Thus estimating \(\sum_{i\in J}m_i P_D(x_i)\) suffices for the free entropy \(H\). Its constant moment is known. For each monomial of degree \(k\in\{1,\ldots,D\}\), average the following symmetric kernel over the \(k\)-subsets of an independent sample of size \(n\): if all indices coincide at a retained \(i\) and all labels are 1, return \(m_i^{1-k}\); return zero otherwise. Its expectation is \(\sum_{i\in J}m_i x_i^k\).

Disjoint subsets have independent kernels. If the two subsets share \(\ell\ge1\) observations, their product expectation is \(\sum_{i\in J}m_i^{2-\ell}x_i^{2k-\ell}\le(N/\rho)^{\ell-1}\). The fraction of ordered pairs of \(k\)-subsets having intersection size \(\ell\) is at most \(c_k n^{-\ell}\) for \(n\ge2k\), by the hypergeometric count. Each moment estimate therefore has variance at most
\[
 c_k\sum_{\ell=1}^k n^{-\ell}(N/\rho)^{\ell-1}.
\]
Take \(n=\lceil L_\tau N^{1-1/D}\rceil\) with \(L_\tau\ge2D\). Each term contains \(N^{\ell/D-1}\le1\). The variance tends to zero uniformly in \(N\) as \(L_\tau\to\infty\) at fixed \(\tau,D\). Writing \(P_D\) in the monomial basis and applying the triangle inequality for standard deviations bounds the error of the full polynomial estimate, including correlations between estimated monomials. Choosing a sufficiently large fixed \(L_\tau\) gives statistical error at most \(\tau/16\) with probability at least \(15/16\) by Chebyshev. Approximation and truncation add at most \(1/D+\rho\ln2\).

The clipped monotone empirical log-loss optimum estimates the order-constrained risk \(F\) within \(\tau/8\) with probability at least \(15/16\), using only a fixed number of additional samples depending on \(\tau\). Its uniform prefix/suffix bound is independent of both \(N\) and the masses. Combining the bounds gives \(|(\widehat F-\widehat H)-\eta|<\tau/4\) with probability at least \(7/8\). Thresholding at \(\tau/2\) separates the two required sides. If \(H\) itself is supplied to that accuracy, the monotone risk step alone suffices with a dimension-independent sample count. [Dimension-independent risk estimate](../UPPER_ZH.md)

## Hidden masses under a public upper bound

**Proposition.** Suppose the individual masses remain hidden but a fixed \(A\ge1\) is known such that \(\max_i m_i\le A/N\). No positive lower bound beyond the original model is needed. At fixed \(\tau\) and error \(1/4\), \(O_{A,\tau}(N^{1-1/D})\) samples suffice with \(D=\lceil\sqrt{96A/\tau}\rceil\). Thus one fixed cap, even without the individual masses, changes the order relative to unrestricted hidden masses.

Write \(u_i=Nm_i x_i,\ v_i=Nm_i(1-x_i)\). For \(g(x)=-x\ln x,\ g(0)=0\), the chain identity on each row gives
\[
 H=\frac1N\sum_i[g(u_i)+g(v_i)-g(u_i+v_i)],\qquad 0\le u_i+v_i\le A.
\]
A polynomial \(Q_D\) of degree at most \(D\) approximates \(g\) on \([0,A]\) with uniform error at most \(A/[2D(D+1)]\). To see this on \([0,1]\), substitute \(x=(1+\cos\theta)/2\) and use
\[
 g(x)=-(1+\cos\theta)\ln\cos(\theta/2),\qquad
 \ln\cos(\theta/2)=-\ln2+\sum_{k\ge1}(-1)^{k-1}\cos(k\theta)/k
\]
for \(0\le\theta<\pi\), obtained from the logarithm power series by Abel limits. Multiplication by \(1+\cos\theta\) gives cosine coefficients of magnitude \(1/[k(k^2-1)]\) for \(k\ge2\). Their tail sums to \(1/[2D(D+1)]\), hence the approximation holds uniformly including the endpoint by continuity. The cosine truncation is a polynomial in \(x\). Rescale using \(g(Ax)=A g(x)-Ax\ln A\). The three-term approximation in \(H\) then has error at most \(3A/[2D(D+1)]\le\tau/64\).

For a monomial \(u^a v^b\), let \(k=a+b\ge1\). On each ordered tuple of \(k\) distinct sample positions, return \(N^{k-1}\) if all indices are the same, the first \(a\) labels are 1, and the remaining \(b\) labels are 0. Otherwise return zero. The mean is \(N^{-1}\sum_i u_i^a v_i^b\). Symmetrize over permutations, then average over all \(k\)-subsets. For two tuples sharing \(\ell\ge1\) observations, inconsistent required labels give product zero. In all other cases its expectation is bounded by
\[
 N^{2k-2}\sum_i m_i^{2k-\ell}
 \le A^{2k-\ell-1} N^{\ell-1}.
\]
The same bound holds after symmetrization. Disjoint tuples are independent. The overlap count in the preceding proposition gives variance \(O_{k,A}(\sum_{\ell=1}^k n^{-\ell}N^{\ell-1})\). Taking \(n=L_{A,\tau}N^{1-1/D}\) with a sufficiently large fixed prefactor controls all finitely many polynomial coefficients, including covariance, to the same confidence and tolerance as above. The constant monomial is exactly known. Combining the entropy estimate with the dimension-independent monotone risk estimate proves the proposition.

**A converse for large fixed caps.** For any *fixed* integer \(s\ge2\), the same two priors, now keeping \(s\) independent of \(N\), satisfy the cap \(A=2(1+Cs^2)\). Indeed \(S\ge K\) and even the optional singleton has mass at most \(1/K\). All legality estimates (1)–(3) still apply. Put \(r=s+2,\ \lambda=K^{-1/r}/(100 b_s)\) instead. Then \(h_*=\lambda b_s=K^{-1/r}/100\). The product TV bound is at most \(2K(2\mathrm e h_*/r)^r=2(2\mathrm e/(100r))^r<1/64\). The normalized-prefix shortage still vanishes and the two conditioning costs still leave total TV below \(1/8\). The stopped-time argument gives \(\Omega_s(N^{1-1/(s+2)})\) samples for that fixed cap. Larger allowed caps include this family. In particular, as the *fixed parameter* \(A\) ranges over sufficiently large values, these lower and upper exponents have gaps from 1 of order \(1/\sqrt A\), up to fixed tolerance-dependent factors. The constants in these fixed-cap comparisons may depend on \(A\); choosing \(A\) after \(N\) would require a new uniform upper-bound analysis.
