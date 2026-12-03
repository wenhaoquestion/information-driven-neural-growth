# A parent can win every frozen comparison and lose the deployment

The two-block fixture below gives the refitted parent a 0.813108-nat advantage over the split on confirmation. The parent also wins by 0.156554 nats on **each** of the 19 remaining withheld panels when both original choices stay frozen. The unguarded policy nevertheless saves **33.101091 nats** over the 24 scored panels. It retains the first split long enough to learn an interaction from two later edits. Every forecast, nomination, closure and effective installation in this finite example was checked against the round-22 engine. The tape is constructed specifically for the argument and gives no estimate for either registered stream. [Executable check](check_paths.py) · [Native gate](../prototype/gate_head.py)

## What the two comparisons measure

Let $L_t(F)$ denote withheld A loss on the original issue $t$, using its common issued base, features and assessment mask with a specified tree $F$. Couple the two policies to the same release tape. At their first effective fork $e$, suppose the unguarded arm adopts $T$ and the guarded arm adopts $P$. Write $U_t,G_t$ for the actual issue-time trees thereafter. The whole-deployment gain in the registered sign convention is exactly

$$
\sum_{t\ge e} [L_t(U_t)-L_t(G_t)]
=\sum_{t\ge e}[L_t(T)-L_t(P)]
+\sum_{t\ge e}\big[(L_t(U_t)-L_t(T))-(L_t(G_t)-L_t(P))\big].
$$

The first sum holds both fork choices fixed on the same future panels. The second prices each policy's later changes relative to its own starting choice. This identity uses a common source and base process unaffected by which tree serves. The confirmation gain uses different original issues and known A rows. Even a first-service comparison only measures the first summand at one time.

More generally, if one arm's installed states are $F_0,F_1,\ldots,F_m$ and $e_j$ is the first issue actually served by $F_j$, then

$$
\sum_t [L_t(F_t)-L_t(F_0)]
=\sum_{j=1}^m\sum_{t\ge e_j}[L_t(F_j)-L_t(F_{j-1})].
$$

At each issue the sum on the right telescopes over edits effective by that issue. Subtracting the two arms' sums gives their deployed contrast when the initial tree is shared. A late terminal release has no effective issue and contributes no edit. Summing confirmation gains would price earlier shadow exposures and omit future service. Even when two issue-time trees coincide, a pending review can still change their later paths.

## Tape and release chronology

There are two binary routing features $X,Z$, a uniform four-state joint base and an A-marginal base of one half. Every 64-hour panel contains two disjoint cohorts with eight hours each in each cell $00,01,10,11$. The following entries are the number of A positives per eight hours **in each cohort**. Warm panels release both cohorts and both meters. B alternates between 0 and 1 within each warm cell. Scored panels release one cohort's A and keep the other cohort's A solely for assessment. B is hidden in scoring. Using matching counts on the two cohorts makes a confirmation-versus-service reversal due solely to different A counts on the same issue impossible here.

| Original issue IDs, inclusive | A-positive counts in cell order |
|---|---|
| 0–23, warm | 4, 4, 4, 4 |
| 24–26 | 6, 8, 6, 8 |
| 27–28 | 6, 6, 6, 6 |
| 29 | 5, 5, 5, 5 |
| 30–47 | 3, 7, 7, 3 |

A cell with $k$ positives contributes $8\log(1+\exp(a))-ka$ at leaf offset $a$ in one cohort. This supplies the full ten-decimal candidate ranking and all review and withheld losses. Each partition has sufficient hours for the native support rule. The learner has the registered eleven offsets, single-edit search, two-level tree and four-leaf limit. Features $X,Z$ are its available predicates. With delay $d$, issue $t-d$ releases immediately before issue $t$. The four newest released panels enter the fit.

- With $d=2$ both arms commission a zero root. Issue 26 sees blocks 21–24 and nominates a split on $Z$ with offsets $(0.125,0.25)$. Its historical unsplit parent has offset $0.25$. The release of issue 26 before issue 28 leaves the ticket open. The release of issue 27 before issue 29 closes it at the shared upper boundary. The known-A gains are $g(T,I)=3.688189$, $g(P,I)=4.501297$ and $g(T,P)=-0.813108$ nats. Unguarded serves $T$ at issue 29, guarded serves $P$. Both served $I$ on issue 28 and discard the outstanding shadow from that issue.
- Unguarded nominates merges at 29 and 31. The first closes at its lower boundary before issue 31. The second reaches the four-release horizon before 36. Both retain the split. At issue 36 the next review proposes splitting the $Z=0$ child on $X$. It consumes issues 36 and 37, with issue 37 releasing before issue 39. The other child split opens at 39, consumes issues 39 and 40, and becomes effective at 42. The two whole-split confirmation gains are 4.935 and 4.622 nats, respectively.
- Guarded retains its root at every later issue. A split opened at 29 closes at the lower boundary before 32. A refit opened at 32 also closes at the lower boundary before 37. The next two refits each finish four releases below the ordinary threshold. The last review opens at 47 and is censored during terminal drain. Its shadow never produces an installed edit.

On each panel from issue 30 the mean A rate conditional on either value of either single feature is $5/8$. The best one-leaf offset is $0.5$. Both fitted children of either root split would choose the same value, so the ordinary refit wins the fewer-leaves tie. Its gain over the incumbent root $0.25$ is only 0.259598 nats per released panel. Four panels give 1.038392 nats, below $\log 10$. Repeated reviews therefore keep the root. Within the surviving unguarded split, conditional rates are $3/8$ and $7/8$, so grid-optimal offsets in cell order are $(-0.5,1.5,1.5,-0.5)$. At issue 42 this tree attains the cellwise minimum on the repeat panel and retains its state thereafter. Both arms have the same maximum representational capacity. Their single-edit proposals have different reachable refinements.

| Scored issues | Unguarded loss minus guarded loss, nats |
|---|---:|
| 24–28, common incumbent | 0.000000 |
| 29–38, original fork choices | +1.565538 |
| 39–41, one new child split | −6.933326 |
| 42–47, both new child splits | −27.733303 |
| All 768 withheld A readings | **−33.101091** |

The frozen-fork sum is **+2.974523** nats. Subsequent changes contribute **−36.075614**. Extending the final panel type by any number of issues adds −4.622217 nats per issue to the deployed difference. Continuing past issue 47 lets its pending root review consume later releases, but its four-panel gain still falls short.

## Clocks, fallback and work

These are independent native runs on the same fixture. Each loss covers the same 768 withheld readings. The one-block clock eliminates the persistent difference on the final panel. Disabling fallback also changes the path taken after the first structural rejection.

| Release delay | Parent fallback | Unguarded loss | Guarded loss | Difference | Last-panel difference |
|---:|---|---:|---:|---:|---:|
| 2 | Enabled | 484.973625 | 518.074716 | −33.101091 | −4.622217 |
| 2 | Disabled | 484.973625 | 521.224326 | −36.250700 | −4.362619 |
| 1 | Enabled | 512.765388 | 514.764522 | −1.999134 | 0.000000 |
| 1 | Disabled | 512.765388 | 519.203833 | −6.438445 | 0.000000 |

For the two-block fallback pair, unguarded/guarded ran 13/8 rankings with 2,122/2,024 candidate scores. They issued 15/19 shadow panels, consumed 11/17 and discarded 4/2. Operational parent forecasting covered 576/384 new rows and scoring covered 192/128 new released readings. The assessor separately computed 384/256 extra first-service forecast rows for matched comparisons. Both primary arms already require the parent for fallback, so the extra gate comparison operates on available scores at the shared fork. Later work depends on what the decision installed and when another review can start. With fallback disabled, unguarded used zero operational parent forecasts and retained 576 parent rows for assessment. Guarded needed 448 new operational parent rows.

Run `.venv/bin/python -B research/growth_coordination_20261120/round_22/theory/check_paths.py` from the project root. The independent count replay enumerates all legal candidate trees on the two-feature fixture, mirrors the release and terminal clock, verifies both loss decompositions and the repeating-tail conditions, and compares all eight paths with the native engine.
