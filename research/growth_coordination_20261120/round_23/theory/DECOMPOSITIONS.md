# Two exact ways to assign the same deployed forecast gain

Let U be the unguarded split rule and G the parent-tested one. Both can serve the historically refitted parent. The target issue t is the first issue an authoritative closure can affect. Controls through issue t include any ordinary release just before issuing t. A pending review keeps its accumulated evidence, frozen shadows and expiry when the rule changes. A terminal decision cannot affect any target. All worlds start with the same commissioned state and see the same exogenous issue/release tape, including validation, timestamps, masks and tie inputs. [Registered clock and switch rules](../BRIEF.md)

## The pathwise identity, including sign

For any issue subset S, run G at service-capable decisions at indices in S and U elsewhere. Let ℓₛ(S) be its loss on original target issue s. All worlds are evaluated on the same A bits at the same hours. Write vₛ(S)=ℓₛ(∅)−ℓₛ(S) and V(S)=Σₛvₛ(S). Thus V(∅)=0 and V(all)=L(U)−L(G). Causality gives vₛ(S)=vₛ(S∩{1,…,s}). This assumes the selector at a future decision is hidden from parts of the engine that issue earlier forecasts. It does not require an independent draw of outcomes at each hour.

Set Pₜ={1,…,t} and Rₜ={t+1,…,T}. H(t) and J(t) are the worlds using G on Pₜ and Rₜ respectively. For each switch time t and each target s define

$$
A^G_{t,s}=v_s(P_t)-v_s(P_{t-1}),\qquad
A^U_{t,s}=v_s(R_{t-1})-v_s(R_t).
$$

In loss units both terms give the path using U **at t** minus the path using G **at t**. For G prefixes, the paths share history through t−1 under G and use U after t. On U prefixes, they share history under U and use G after t. Using the same suffix rule means issuing subsequent decisions on each path's own state. Replaying the original prerecorded nominees after a fork would discard the causal mechanism being tested.

**Proof.** Subtract the two v terms. The no-guard reference ℓₛ(∅) cancels within each difference. For s<t the two forecasts have a common prefix through s, giving zero. Summing over t in either order telescopes to vₛ(all). Summing over s gives the endpoint difference L(U)−L(G). The same cancellation holds at each measured hour, for either observed class, for any prespecified fixed subset, or for the population loss at that original issue. Thus each triangular matrix has the same target-column sums and grand total. Row sums can differ dramatically.

Class subtotals use the realized busy and quiet bits. For known-law expected gain, weight the log ratio for each possible bit at each issued hour by its original generating probability. This is the prequential expected score of the actually issued forecasts. Conditioning on the eventual future training history can reveal that bit and would define a different conditional law. Variation across the 24 paired seed-level summaries supplies the registered uncertainty intervals. Repeated visits to a target in different suffixes supply no additional independent observations.

## Why the two orders assign different contributions

At target s write the finite expansion vₛ(S)=Σ_{B⊆S} dₛ(B), with dₛ(∅)=0 and

$$
d_s(B)=\sum_{C\subseteq B}(-1)^{|B|-|C|}v_s(C).
$$

To verify, substitute and sum over C⊆B⊆S. A proper C⊂S gets coefficient (1−1) to the power |S−C|, leaving only C=S. Causality makes dₛ(B)=0 if B contains an index after s. In the growing-prefix difference, all terms lacking the newest index cancel. Consequently **G prefixes assign each joint effect dₛ(B) to max B; U prefixes assign it to min B.** A single-decision effect is identical in both. An interaction between earlier and later choices can be credited to a different decision, changing both the sign and time of attribution. These two orders have no general interpretation as lower and upper bounds over all possible orders. Averaging them weights just two orders when there are three or more effective decisions. The Shapley value instead averages marginal contributions over all orders. [Shapley’s original all-order allocation](https://doi.org/10.1515/9781400881970-018)

For fixed t, the two attributions agree exactly when the sums of joint effects assigned to t agree. Additive issue effects are sufficient. Agreement in both orders does not establish additivity. For example, at a final target the value function with interactions d({1,2})=d({2,3})=+c and d({1,3})=−c gives both orders the row totals (0,c,0). A binary realized success can implement these scores by issuing p(S)=p₀ exp(v(S)), for sufficiently small p₀>0. Existence of this example does not require the registered learner to implement that construction.

Both orders can miss a necessary decision. If three switches are required for one gain c at issue 3, the chronological shares are (0,0,c) and the reverse shares are (c,0,0). The middle decision is essential even though both orders assign it zero. Over all six permutations each receives c/3. More generally, among m selectable issue times the two prefix chains visit exactly 2m subsets for m≥1, including both endpoints. There are 2ᵐ−2m unvisited combinations. For m≥3 the subset containing only the second time is absent. Altering just its value leaves both registered decompositions unchanged. Scores on the two chains alone leave these histories unidentified for unrestricted causal dynamics. The known native transition map and complete exogenous tape can identify them by additional simulation. Operationally identical transitions may yield further equalities.

## First three and later at fixed target time

Choose any horizon h≥1. At target s let E={1,…,max(0,s−h)} and C={max(1,s−h+1),…,s}. An empty E is permitted. Earlier and recent switch pairs telescope separately, giving

| Gain at target s | G prefixes | U prefixes |
|---|---|---|
| Earlier switch, lag ≥h | vₛ(E) | vₛ(E∪C)−vₛ(C) |
| Recent switch, lag <h | vₛ(E∪C)−vₛ(E) | vₛ(C) |

Taking h=3 gives exactly the registered near and later totals. Their **near difference** is vₛ(E∪C)−vₛ(E)−vₛ(C), the summed joint effect involving indices in both sets. The later difference is its negative. Its sign is unrestricted. This calculation also yields an independent shortcut for aggregate checking. For the two intermediate forecasts, copy the fully guarded or fully unguarded prefix immediately before the release capable of serving the first recent issue, switch its continuation, and advance only the h recent issues through s. The other two forecasts are the original endpoints. This costs at most O(Th) issue/release updates per order once the operational prefixes are available. It recovers target-level near/later totals; the individual origins and sign reversals still require finer information. A short tail does not extend the horizon beyond the end of the issued tape.

For a further distinction, hold the two fork dispositions fixed after t but allow them to read the original later exogenous calendar and features. On any target s≥t, add and subtract the losses of those two frozen functions. The suffix gain then equals their frozen contrast plus each world's later-change adjustment relative to its own fork choice. This identity needs common exogenous issue inputs. Large late credit can arise purely from a persistent initial forecast difference, even with no later choices. Conversely, later changes may exactly cancel the persistent effect. Counts of subsequent edits alone cannot identify either term. [Round 22 frozen-function identity](../../round_22/theory/PATHS.md)

## Sparse changes and exact computation

If, on the relevant native prefix, the two policies induce identical operational states at t and issue equal probabilities there, their suffixes under the common rule coincide by induction. For that order all entries in row t are zero. Let D be the number of remaining potentially different transitions. A checkpoint at each native prefix permits an exact algorithm requiring O(T) native updates plus at most Σ_{t active}(T−t+1) suffix updates per explored path, before any suffix-state resynchronization or checkpoint-copy overhead. This can be quadratic when D grows linearly with T. Actual time depends on candidates scored and copied state sizes as well as visits. In a streaming implementation the adjacent world with the earlier switch can supply the common-rule reference path; it need not be refitted from the warm start. If the two states later synchronize, the contribution ends there, irrespective of the accumulated past loss. [State equivalence and finite counterexamples](STATE.md)

One nonzero row can account for every effective hour. Many nonzero rows can cancel at a target. Even identical full U and full G forecast tapes allow unequal hybrid predictions when the endpoints reach those forecasts via different hidden states. Thus a zero endpoint gain or identical served coefficients alone gives no reliable estimate of D. Measured-zero gain also occurs when differences affect only unscored hours. For strictly interior predictions, the largest possible absolute realized gain for one binary hour at two issued probabilities p,q is max(|ln(p/q)|, |ln((1−p)/(1−q))|). Summing these maxima over differing rows bounds any signed near or later sum, with no dependence assumption. A bound for a sum over origins can be sharpened for frozen forecasts and a fixed learner-release mask by first adding log-ratio coefficients at each *physical* hour and then maximizing over its one common bit. Distinct origins do not receive different completions of that same missing reading.

## Literal finite checks

A seven-issue state machine uses a carried choice at issue 1 and a second choice at issue 4. Forecasts are 1/2 or 3/4. The checker evaluates every one of the 128 policy subsets and 128 binary target sequences in each of three machines. It verifies identities with rational likelihood factors before taking logarithms. It also derives all interaction coefficients and checks their first/last allocation for both possible target bits. A separate check uses the actual frozen R22 engine on a short constructed gate tape. [Exact subset checker](check_orders.py) · [Native and independent release-clock fixture](FIXTURE.md)

| Constructed tape | Near / later, G prefixes | Near / later, U prefixes | Interpretation |
|---|---:|---:|---|
| At issues 4–7 issue 3/4 only if both choices were G. All seven targets busy. | +1.216395 / +.405465 | 0 / +1.621860 | The same positive interaction is mostly near in one order and entirely late in the other. |
| At issues 4–7 issue 3/4 only if the choices differed. All targets busy. | −1.216395 / +1.216395 | +1.216395 / −1.216395 | U and G have identical forecast tapes. Hybrids still redistribute nonzero contributions. |
| G at 1 gives 3/4 forever. First three targets busy and remaining four quiet. | +1.216395 / −2.772589 | +1.216395 / −2.772589 | The sign reverses at longer service with no later edit. |

If all targets instead have the independent true rate 3/4, the last row has the same positive known-law near/later attribution in either order, +.392436 and +.523248. When sampled outcomes happen to be three busy then four quiet, measured and known-law signs differ. This constructed state machine isolates the attribution identities. Its switches do not purport to be the native split test.
