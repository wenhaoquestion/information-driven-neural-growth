# A finite guarantee for finding a useful one-meter branch

With **192 known A readings** from the registered persistent subgroup law, a free zero-offset root searching one edit has probability at least **69.75%** of nominating the true predicate \(X\). The probability of choosing it with both correction signs right is at least **55.43%**. Every such signed stump improves population A loss on an independent issue, by at least **1.6417 nats per 64 hours** over the zero root. The same A readings cannot open a legacy split once all four support blocks lack B. These are sufficient lower bounds for a specified opening, evaluated independently of the operational paths. [Executable calculation](check_learning.py) · [Actual delay and support rules](CLOCK.md)

## Assumptions and competing functions

Take four fully post-change historical issues. Hold the incumbent fixed at zero until this prespecified search. Features and labels are independent across hours under the registered generator. The A mask is independent of them. Conditional on a fixed mask with \(n\) known labels, its positions can be arbitrary. In the population calculation \(m\) depends on \(H,V\), \(X\) is a fair sign independent of them, and \(A\sim{\rm Bern}(p_X)\) with \(p_x=\sigma(\operatorname{logit}m+x)\). Do not condition the bounds on a deployed learner happening to reach this root on these histories; reaching it is itself data-dependent.

Let \(T\) be the true signed stump. If \(X\) is marginalized out, the correct A probability becomes \(M=(p_-+p_+)/2\). The joint distribution of the labels and *all non-X inputs*, including the issued base, is exactly this reduced experiment. There are \(J=11+11\cdot11\cdot10=1,221\) distinct non-X candidate functions, comprising 11 constant roots and unequal-offset stumps on the other 11 predicates. This count includes functions that may be ineligible on a particular history. Let \(l(f)\) be summed log likelihood on the known historical A bits.

For each fixed non-X function \(f\), \(E[\exp\{l(f)-l(M)\}]=1\) in the reduced experiment. Thus \(P(\max_f[l(f)-l(M)]\ge c)\le J e^{-c}\), even though ranking chooses the best competitor after seeing the labels. For one full-design hour define \(D=\log[t_T(A)/t_M(A)]\). Independence and Markov's inequality give

\[
 P(l(T)-l(M)\le c+\delta)\le e^{s(c+\delta)}[E(e^{-sD})]^n,\qquad s>0 .
\]

Here \(\delta=1.01\times10^{-10}\) covers ten-decimal loss ties. Failure of support for \(X\) has probability \(2^{1-n}\). Subtract all three failure bounds from one. At \(n=192,\ c=9.84015,\ s=.274\), this gives the first bound. The moment is a sum over the eight \(H,V,X\) cells and two A outcomes, with their exact probabilities. If \(T\) beats all non-X functions, the winning predicate is \(X\), though its fitted coefficients may differ from \((-1,+1)\).

For each \(X=x\) child, compare its true correction \(x\) to zero, holding its sibling fixed. If the empirical true correction beats zero by more than \(\delta\), concavity of log likelihood as a function of that child's offset makes it beat every opposite-sign correction as well. For \(\rho_x=E_{H,V}[\sqrt{p_xm}+\sqrt{(1-p_x)(1-m)}]\), the chance this comparison fails is at most \(e^{\delta/2}[(1+\rho_x)/2]^n\) by the likelihood-ratio square-root moment. The extra one accounts for observations in the other child; the whole factor is averaged over its probability \(1/2\). Subtracting both child bounds proves the signed result. The checker prices all 25 signed grid combinations on the true distribution.

## Information available to a child

Let \(O\) indicate a known, training-eligible A, \(P\) the existing leaf partition and \(K\) a proposed child label, constant outside the edited leaf. Condition on the original direct prediction \(m\). For a partition \(U\), put \(\mu_U=P(A=1\mid m,U,O=1)\). Let \(e_U\) be the minimum expected \({\rm kl}(\mu_U\Vert \sigma(\operatorname{logit}m+b_U))\) on known A rows, with one registered offset per leaf. Minimizing the known-row population score per intended hour gives

\[
 R_P^*-R_{(P,K)}^*
 =P(O=1)\{I(A;K\mid m,P,O=1)+e_P-e_{(P,K)}\}.
\]

Subtract conditional entropy from each cross-entropy to obtain this identity. It compares a split to its **best refitted parent**; either child can always use that parent's offset. The gain is strict when the two separately fitted children achieve a strictly lower loss than their best common offset. Conditioning on a full public calendar cell removes all additional feature information from its deterministic hour/day-type predicates, but finite-grid approximation error and changing calibration can still yield a gain. On the synthetic subgroup law the unrestricted information in \(X\) is 6.71948 nats per 64 fully known hours. The legal split saves 6.80193 over the best grid root, including the residual error in that common root. [Capacity calculation](CAPACITY.md) · [Public calendar cells and time adaptation](CALENDAR.md)

This is a population comparison on the specified measured distribution. The empirical held-out gain needs only the pre-issued scalar predictions and the withheld A bits; no B observations or independent-hour model is required for its arithmetic. Translating that quantity to future dates or naturally absent west readings needs assumptions about their conditional law and coverage. The public mask is shared by all hours of a date, and several dates occur in each forecast issue. The paired simulation interval uses independent seeds as its replication unit.

## A fresh four-release gate can still expire

For a frozen, signed stump \(f\), let \(G_k\) be its total log gain over the zero incumbent by the \(k\)th fresh release, and \(a=\log 10\). Imagine all four future panels drawn even if the real gate stops early. With independent hours, write \(r(s)=E_T[\exp(-sD_f)]\), where \(D_f=\log[t_f(A)/t_0(A)]\). If \(r(s)\le1\), the chance of a lower crossing at any release is at most \(e^{-sa}\). With \(N\) known labels over the four releases, \(P(G_4<a)\le \inf_{t>0}e^{ta}r(t)^N\). Subtracting both bounds gives a sufficient lower bound on upper crossing by four releases. Empty releases contribute no factor and still count against the horizon. At \(N=192\) the worst bound across the 25 signed stumps is **18.82%**. These bounds deliberately allow learned amplitudes to differ from truth.

For the registered 24 hash designs, take absolute origins 56–59 as history. The prospective origin is \(59+d\) at release lag \(d\). Historical known-label counts range from 175 to 208. Across those fixed patterns the lower certificates for nomination of \(X\) range from 59.86% to 76.99%. For a correctly signed \(X\) nomination **and** an upper crossing the lower certificates range from **6.32% to 12.97%** delayed and **7.74% to 13.30%** prompt. These are lower bounds for an isolated zero root with the actual hash patterns and independent new feature/outcome draws. Integration over labels and covariates does not reproduce or estimate what happened on a particular original seed.

## A spurious split can pass on a fresh block

Under stationary truth take \(H=+1,V=-1\), so \(m=.47973763\). In each historical panel let each \(X\) child have 24 known A bits, busy on six in the negative child and seventeen in the positive child. Use four identical count profiles, with no B readings and all other split coordinates constant. The best common correction is zero; the best signed stump uses \((-1,+1)\). Both sides have valid A support. Its historical gain is 20.97169 nats. A *new*, independent block with the same counts gives +5.24292 nats and clears the positive barrier. Every ingredient of this configuration has positive probability for a mask with 48 known rows and the stated feature counts. Yet the split's true expected loss is **7.67610 nats higher per 64 new hours** in this stratum than the root's. This is a sampling error under a conditionally correct null. A per-review false-adoption bound permits such events.

More generally the upper crossing has probability at most .1 per fresh review when each reported block likelihood ratio has conditional mean at most one under the frozen incumbent. A sufficient condition is correct sequential conditional A probabilities on known rows, given intervening evidence, masks and earlier rows, with fixed proposals and predictable bases. The product over correlated hours in a field month need not satisfy this premise under mere one-hour marginal calibration. A four-release cap controls time to decision. Repeated opportunities change the probability of ever passing. Equality of expected losses between misspecified candidates alone supplies no .1 bound. [Round 20 delayed-test derivation and counterexamples](../../round_20/theory/EVIDENCE.md)
