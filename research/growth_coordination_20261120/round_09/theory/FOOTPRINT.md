# From a stopped probe to model work and dimension

For this offset grid, **no observation sequence can trigger abandonment before visit 18**, even when the parent is misspecified or changes after every label. When all parent probabilities in a trial are at most 0.05 or at least 0.95 in either direction, abandonment cannot occur at any eligible age. Advancing another candidate generally redirects the next paid evaluation. It saves a deployment evaluation only if the changed path spends that visit in a resident skip or with its search stopped. [Causal search and counter contract](../prototype/API.md)

## A pathwise limit on the stopping clock

Write \(p_t\) for the issued probability, \(v_t\in\{-1,1\}\) for the tested product, and \(R_d(n)\) for the cumulative likelihood ratio of the fixed signed offset \(dv_t\) against that parent. A row adds \(dv_tY_t-\log(1-p_t+p_t e^{dv_t})\) to its log likelihood ratio. Pair the offsets \(+m,-m\), \(m=1,2\). Their geometric mean after \(n\) visits is exactly

\[
 G_m(n)=\sqrt{R_m(n)R_{-m}(n)}
 =\prod_{t=1}^n[1+2p_t(1-p_t)(\cosh m-1)]^{-1/2}.
\]

The signed labels cancel in this product. Applying arithmetic mean ≥ geometric mean separately to both offset pairs, then using \(p_t(1-p_t)\le1/4\), gives

\[
 E_4(n)\ge\tfrac12[G_1(n)+G_2(n)]
 \ge\tfrac12[\cosh(1/2)^{-n}+\cosh(1)^{-n}].
\]

At 17 the last bound is **0.0652015113**, above \(1/16\); at 18 it is **0.0577470571**. A constant fair parent and nine signed matches out of 18 attain the latter value. Thus 18 is the exact earliest possible rejection. The implementation checks at ages 8 through 17, and those ten checks can never end a trial. Earlier abandonment at this threshold cannot be obtained by making the parent extreme. At \(p_t(1-p_t)\le0.05(0.95)\) on every row, the bound at age 63 is **0.1028358994**. More generally the same impossibility holds for \(p_t(1-p_t)\le p_0(1-p_0)\) throughout, for any \(p_0<0.0673907565\). At a constant \(p=0.1\), the bound rules out ages through 44. These statements concern the lower threshold; an extreme parent can still be contradicted strongly enough for a terminal admission. [Scalar bound and attaining witness](check_footprint.py)

For \(T=12{,}288\) on one route, at most \(\lfloor T/18\rfloor=682\) tests can **close**, even with a compressed calendar. Each terminal test consumes 64 visits. If \(C\) tests close and \(F\) of them reach 64, they cost at least \(18C+46F\) shadow products. A final started but unfinished probe consumes its actual observed visits. In a fresh dictionary with no previously served pairs, an initially dormant pair at zero-based position \(j\) cannot close successfully before visit \(18j+64\) under early stopping or \(64j+64\) under fixed duration. The earliest trained influence is two visits later. For the last of 66 pairs these earliest closure bounds are **1,234** and **4,224**. They give optimistic limits; earlier fills can permanently close the search, and a true pair that abandons must wait for another sweep.

## Exact work on any one-issue/one-label replay

On each route, count actual lengths \(u_b\) of eligible probes through the reporting cutoff, including the observed part of any open probe. Set \(Q=\sum_b u_b\). Let \(S\) be local visits spent in resident skips, including a truncated skip, and \(I\) visits after capacity fills or with an empty dictionary. For \(T\) local visits,

\[
 T=Q+S+I,\qquad
 Q=\sum_{\rm abandoned}u_b+64\big(\#\mathrm{terminal\ rejects}+\#\mathrm{admissions}\big)+u_{\rm partial}.
\]

The early checks number \(\sum_b[\min(63,u_b)-7]_+\); fixed duration takes zero such checks. Every eligible visit costs one shadow pair product, five component forecasts, five mixture terms and five evidence updates in the registered API. Terminal reviews and four-way negative checks use separate reductions. Starts and closures charge their own resets, membership lookups and cursor changes. An implementation can prepare the next buffer at a final boundary before any observation reaches it, so count allocated resets and observed probe starts separately. Tickets may reread all supplied bits for validation. Repeated forecast calls require their own forecast ledger.

More explicitly, with \(H\) negative checks, \(F\) terminal reviews and \(A\) early abandonments, the API counts \(4H\) log-sum-exp terms for negative decisions and \(5F\) for terminal decisions. Its closure record computes a further \(4F\) four-offset terms at terminal reviews and \(5A\) five-offset terms at abandoned reviews. Buffer initialization writes five log ratios per reset. The registered reconciliation checks each of these counters against the observed test lengths and outcomes. Optional diagnostic snapshots and elapsed time are separate. [Implementation](../prototype/stop_head.py)

The universal 18-visit floor gives a decision-preserving implementation shortcut: continue writing all five evidence coordinates on every active row, but first evaluate the four-way stopping reduction at age 18. This removes exactly \(\sum_b[\min(17,u_b)-7]_+\) checks with impossible outcomes. Across the 24 strong-parity runs those ages account for **68,566 of 218,890 checks (31.32%)**. On the stationary runs they account for **87,984 of 214,716 (40.98%)**. These are counterfactual arithmetic savings. The frozen implementation and its elapsed-time measurements include the checks.

Across two arms on the same visits, the **exact** saving in shadow rows is \(Q_f-Q_e=(S_e-S_f)+(I_e-I_f)\). Summing \(64-u_b\) over abandonment events computes candidate time released at those boundaries. It does not count how many of those visits the next candidate used. Holding closure counts fixed while subtracting released visits gives a different calendar.

There is one identifiable counterfactual even after a redirect. Take an actual abandoned probe and keep its candidate in shadow through its originally scheduled 64th label, keeping that probe's starting state and the same exogenous input/label stream. The early arm cannot admit a successor in the remaining fewer than 64 visits, since every successor needs its own 64 labels. Both arms therefore train the same served coordinates and issue the same parent logits throughout that remainder. Reusing the recorded parent logits with the old candidate computes **that probe's** counterfactual terminal evidence exactly, provided the remaining local visits are observed. The independently running fixed-duration policy may have reached that candidate at another time with other coefficients. Local recovery counts and paired policy losses answer different questions.

Write \(a_1,\dots,a_k\) for the closing labels at successful admissions on a route starting with no pairs. The number of served products, and separately their coefficient updates, is

\[
 U=\sum_{s=1}^k(T-a_s).
\]

This includes each newly served coefficient's first zero-weight forecast and first gradient update. At most \(\sum_s(T-a_s-1)_+\) coefficient contributions can already reflect training on later issued logits. One earlier admission can increase \(U\) while leaving both final occupancy and the number of learned coefficients unchanged. Each filled slot adds a coefficient and two retained pair indices in the common implementation. An active shadow keeps a buffer even if it is later abandoned. Final and peak numeric state, explicit dictionary IDs, transient filter workspace, warm fitting and wall time must be measured separately from \(Q\) and \(U\). [Model counters](../prototype/API.md)

## Filtered dictionaries and the number of independent directions

On the independent full signed cube, the intercept, every main effect and every distinct pair product are mutually orthogonal under the uniform measure. Each unique admission there adds one independent direction to the feasible logits. On a constrained route, let \(X\) be the feasible-grid intercept and main-effect matrix and \(P_S\) its admitted pair columns. The number of new logit directions is \(\operatorname{rank}[X,P_S]-\operatorname{rank}X\). The paid slots, fitted coefficients and retained indices still reflect \(|S|\). A redundant direction can change the future optimizer: two equal columns both receive the same scalar gradient update, doubling their joint logit movement along that direction.

For an exact eight-point counterexample let \(z_1,z_2,z_3\) range over independent signs and \(z_4=z_1z_2z_3\). The starting main-effect rank is five. All six distinct pair columns individually increase it by one, so all pass a static filter relative to the original mains. Yet \(z_1z_2=z_3z_4\) throughout the feasible grid. Admitting both uses two coefficients and gains one direction. Even adding all six gains only three directions. Exact rational elimination verifies all ranks. This construction also explains why the source-specific feasible grid and incremental rank at each admission matter. [Grid check](check_footprint.py) · [Independent public-grid certificate](../checks/cartesian_filter.md)

## A replay with the same final fitted model size

Start both production policies on an empty warm route, \(J=4\), constant base \(1/2\). On zero-based row \(i\), bit \(j\) is bit \(j\) of \(i\bmod16\); the label is one when bits 2 and 3 agree. Both arms ultimately admit just \((2,3)\), the last candidate in the order. The early rule admits it **225 visits sooner**. An independent row-level counter reconstructed shadow work from tickets and served work from the closing labels. [Executable replay](check_footprint.py)

| Work or outcome over 768 visits | Fixed duration | Early abandonment |
|---|---:|---:|
| Admission after local label | 384 | 159 |
| Terminal reviews / early abandonments | 11 / 0 | 1 / 19 |
| Shadow rows / resident-skip rows | 704 / 64 | 640 / 128 |
| Component forecasts and evidence updates, each | 3,520 | 3,200 |
| Additional four-way stopping checks | 0 | 498 |
| Served pair products and coefficient updates, each | 384 | 609 |
| Last unfinished probe's labeled visits | 0 | 1 |
| Final fitted parameters / peak numerical bytes | 6 / 112 | 6 / 112 |
| Issued cumulative loss, nats | 394.309020 | 231.825165 |

Here 64 shadow products are saved and 225 additional served products are performed. The aggregate count of served plus shadow products **increases by 161**. Earlier training saves 162.48 nats on this deliberately persistent signal. On a separate 66-visit trace early rejection instead prevents a fixed-duration admission while both schedules perform exactly 330 component updates. [Contrasting production trace](PATHS.md)

## Registered synthetic footprints

The following are **early minus fixed-duration**, averaged over 24 paired seeds per condition. I reconstructed shadow products and checks from actual test lengths, including the censored last probe, and reconstructed served products from the admission dates. Each total matched its model counters across 240 search trajectories, including the separate 0.35 diagnostic. The table counts products; multiplying shadow products alone by five gives the component forecast difference and, separately, the evidence-update difference. Run time has its own units. [Reconciliation option](check_footprint.py) · [Run-level receipts](../prototype/results.json)

| Change | Shadow products | Served products | Total products | Peak numeric bytes | False fills across 24 runs, fixed / early | Issued loss, nats |
|---|---:|---:|---:|---:|---:|---:|
| Strong parity, 1.8 | −1,007.0 | +5,640.3 | +4,633.3 | +13 | 14 / 32 | −286.07 |
| Weak parity, 0.75 | −1,329.5 | +6,178.1 | +4,848.6 | +12 | 20 / 29 | −37.96 |
| Linear change | −376.6 | +7,798.4 | +7,421.8 | +21 | 15 / 39 | +1.79 |
| Stationary | −491.0 | +7,163.5 | +6,672.5 | +18 | 19 / 38 | +2.07 |
| Separate parity diagnostic, 0.35 | −312.8 | +6,446.5 | +6,133.8 | +14 | 23 / 38 | +4.70 |

Strong parity reached trained influence on all 24 seeds in both arms, with median delay falling from 2,433 to 869 visits. Under weak parity, trained influence occurred in 15 fixed-duration runs and 21 early runs. Early search abandoned 20 post-onset probes of the true weak pair; one would have passed that same probe's 64-visit test. The paired interval for the weak condition's mean loss difference was approximately −145 to +69 nats. Under the 0.35 diagnostic, only three runs in each arm achieved trained influence. The fair-parent calendar probabilities quantify a reference distribution; the observed counts in this table use the actual varying, continually trained parent. [Registered design](../prototype/PROTOCOL.md)
