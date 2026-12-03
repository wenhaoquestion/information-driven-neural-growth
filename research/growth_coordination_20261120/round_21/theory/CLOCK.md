# When split support expires and when it can return

On the two-block clock, permanent loss of meter B makes a new legacy split impossible from the **sixth scored issue** onward. A previously nominated split can still qualify on meter A alone and first serve as late as the **tenth scored issue**. A branch already in service can survive the entire deployment. The corresponding limits on the one-block clock are the fifth and eighth scored issues. [Registered clock and gate](../BRIEF.md) · [Executable checks](check_clock.py)

## Four released origins

Number issues from zero. Let \(W\) be the first scored issue, \(d\in\{1,2\}\) the release delay, and \(N\) the number of issues. Before issue \(t\), origin \(t-d\) releases; the four most recent origins are \(t-d-3,\ldots,t-d\), clipped at zero. A row from origin \(v\) can therefore authorize a split at issues \(v+d,\ldots,v+d+3\). For a fixed node and predicate, let \(u,v\) be any original witness blocks with a complete discordance in the respective children. The exact eligibility calendar is the union, over all such pairs, of

\[
[\max(W,d+\max(u,v)),\ \min(N-1,d+3+\min(u,v))].
\]

Empty intervals contribute nothing. Two witnesses in the same block suffice. The same representation works for A-support by substituting known-A witnesses, including recorded zeros. It specifies *data support*. A leaf must also be present, admit the predicate, have depth remaining, and reach a free search issue.

For permanent B loss, the last possible witness is \(W-1\). Every legacy split location is unsupported from \(E=W+d+3\). A location can already lack support on the first scored issue. Pending warm blocks can still create support until the last warm origin arrives at \(W-1+d\); thereafter the warm witnesses only leave the window. If the final warm origin contains witnesses on both sides, that split retains data support through \(E-1\).

A review opened at \(o\) compares frozen A predictions on origins \(o,\ldots,o+3\), subject to early stopping and the issuing horizon. An upper crossing on stage \(j\) first serves at \(o+j-1+d\), provided that issue exists. Nothing in this review retests its historical B support. Thus the latest service authorized by a pre-expiration nomination is \(W+2d+5\), counting stage four of a ticket opened at \(E-1\). This is a gate and timing envelope conditional on a ticket opening. At the first no-support issue an older review might already have closed on that issue’s due release, or it might remain pending afterward. Terminal qualifications have zero service. An empty A release adds zero evidence, uses a stage and can lead to a horizon retention.

| Setting | \(d\) | Last possibly eligible new nomination | First issue with no warm witnesses | Last possible first service of old split |
|---|---:|---:|---:|---:|
| Controlled, \(W=24\) | 2 | 28 | 29 | 33 |
| Controlled, \(W=24\) | 1 | 27 | 28 | 31 |
| Public, \(W=48\), January 2018 first | 2 | May 2018 (52) | June 2018 (53) | October 2018 (57) |
| Public, \(W=48\), January 2018 first | 1 | April 2018 (51) | May 2018 (52) | August 2018 (55) |

Past the last possible first service, a permanent-outage legacy tree can retain its partition, refit its leaves, or merge siblings. Its partition can only stay unchanged or become coarser thereafter. The primary legacy tree starts from the common warm-fitted **root**, so a nontrivial partition in later service must descend from a split nominated early. The fixed warm-tree and topology-refit controls can commission branches from warm data in advance. B loss alone does not remove any of those branches.

## The restored B measurement

Controlled recovery restores B from origin \(R=120\). It first enters a training history at \(R+d\) (issue 122 delayed, 121 prompt). The last three earlier retained blocks at that time contain no B. The first four-origin history containing only post-return blocks appears at \(R+d+3\). A review newly authorized by restored support can first serve at \(R+2d\) (124 or 122). Return guarantees the possibility of new evidence, while realized discordances, an available search and a later upper crossing determine whether growth actually occurs. A pre-existing ticket continues with its original A comparisons. Before \(R+d\) the permanent and recovery legacy heads see identical histories. Even a different nomination at \(R+d\) cannot change their served A forecasts before \(R+2d\). The A-support head has the same A targets, A base and split witnesses throughout both scenarios.

For a fixed root split on feature \(X\), let \(p_-\) and \(p_+\) be the fresh probabilities of \(X=-1,D\) and \(X=+1,D\), with \(D\) a complete *latent* discordance. Conditional on \(m\) hash-visible A positions in the returned blocks, all of which also reveal B, the support failure probability is

\[
(1-p_-)^m+(1-p_+)^m-(1-p_--p_+)^m.
\]

On the subgroup law, integrating over the registered \(H,X,Z,V\) cube gives \(p_-=.242595585,\ p_+=.243401604\). Among the 24 fixed seed masks the first returned block contains 41–53 visible A readings. The resulting subgroup failure probabilities range from \(7.82\times10^{-7}\) to \(2.21\times10^{-5}\). In the first four returned blocks there are 182–206 visible readings, with failure probability at most \(1.99\times10^{-22}\). Across all five laws the corresponding maxima are \(2.38\times10^{-5}\) and \(3.38\times10^{-22}\). These are probabilities over independent case draws at fixed mask positions, for a prespecified predicate.

A-support has a simpler full-dictionary bound. Conditional on \(m\) known A rows, a given sign pair misses a particular two-sign cell with probability \((3/4)^m\). Across all 66 pairs, \(264(3/4)^m\) bounds the chance that *any* possible second split lacks a child, including after data-dependent choice of node. Every pure scored four-origin window actually available to either clock has 166–218 known A rows across the registered seed masks. Even at the minimum, the per-window bound is \(4.81\times10^{-19}\). This calculation uses the synthetic fair signs. Correlated public calendar predicates and natural gaps require direct counting.

## A review after its historical witnesses disappear

Fix seed 92100’s hash masks, a frozen root of offset zero, and a frozen stump with offsets \((-1,+1)\) on \(X\). The following prospective probabilities integrate over **new independent signs and A outcomes** under the registered law. The two functions and issue dates are specified in advance; no fitted nominee or original shadow scores enter this check. Under permanent outage, issue 28 is the last possible delayed legacy opening. B is absent in every following review stage, but the 48, 52, 46 and 46 known A readings can still decide the ticket. The true marginal remains at its original stable value throughout. To contrast this with a matched alternative, consider the same functions at the first delayed recovered search, issue 122, under persistent subgroup drift. Its stages contain 49, 55, 53 and 49 known A readings.

| Opening and truth | First possible service | Probability of upper on first release | Probability of upper by four releases | Probability of first upper exactly on fourth release | Probability of no boundary by four |
|---|---:|---:|---:|---:|---:|
| 28, stable root | 30 | [.00997, .01037] | [.01136, .01185] | [.0000198, .0000255] | [.000311, .000378] |
| 122, true subgroup stump | 124 | [.82541, .82926] | [.98924, .98971] | [.001432, .001670] | [.000198, .000246] |

The stable example gives a positive probability of first service precisely at the delayed clock’s global limit, issue 33, **if the ticket was nominated at 28**. The return example gives the conditional resolving power of those A readings for the specified hypotheses. Neither probability is the chance the adaptive study discovers that stump.

At the expiration boundary at most one previously opened split ticket can still determine a future installation. If its current received gain is \(g\), and the incumbent gives the correct conditional A law with conditionally independent row likelihoods, the conditional chance of a remaining upper crossing is at most \(\min(1,e^g/10)\). Apply the likelihood-ratio maximal inequality to the remaining releases, starting from its current likelihood ratio. The original .1 bound applies at nomination; being found still pending at a later issue can select a ticket with positive accumulated evidence. Before permanent expiration there are at most four distinct opening times on the prompt clock and three on the delayed clock, since a new review needs at least one release and two openings are separated by at least \(d\) issues. If the incumbent stays conditionally correct until the first false split, the chance that any of those split tickets falsely qualifies is bounded by \(1-.9^4\) or \(1-.9^3\), respectively, by conditioning successively at each nomination. These probability statements require the specified correct null. A warm grid fit need not satisfy it.

For every known hour the gain is the log ratio of the two Bernoulli masses at A, with eight equally likely \(H,V,X\) strata. The checker evaluates all 16 stratum/outcome atoms using 44-decimal outward intervals, rounds each gain to the nearest \(1/1024\) nat, and propagates its discrete mass by positive shift-and-add convolutions. After \(n\) known readings the prefix error is at most \(n/2048\). Moving each prefix up or down by that error brackets cumulative upper/lower crossing probabilities. Keeping prefixes strictly inside the contracted or expanded continuation bands brackets survival and each stage-specific first-upper event. Comparisons occur only at release ends. The numerical bounds allow another \(10^{-8}\) of absolute probability for floating-point arithmetic. With at most 206 updates of a normalized nonnegative vector, at most 16 multiply-adds per entry per update and fewer than \(2^{18}\) entries per stage, standard binary64 forward summation error is below this allowance; subnormal roundoff is negligible on that scale. [Four-stage computation](check_clock.py)

## What expired on the original public clock

We reconstructed all 26 *root* predicate supports from the west/east learner tapes and each issue’s last four due origins. These counts describe available calendar splits even when the incumbent was already branched or a ticket was pending. Under permanent east loss, the delayed January–June 2018 counts were **22, 22, 22, 22, 10, 0**. Prompt January–May counts were **22, 22, 22, 10, 0**. All later root legacy counts were zero. With natural east readings, some root predicates had legacy support on 31 of 48 delayed issues and 30 of 48 prompt issues. The last such issues were April and March 2021, respectively.

All 26 root predicates had A support on all 48 delayed issues and on 47 of 48 prompt issues under both east scenarios. The four released origins available for the last prompt issue, August–November 2021, had zero released west readings. With no A data, even the new rule had no supported root predicate on that issue.

The permanent delayed legacy tree opened splits in January and May 2018. The first installed in May. The second was still pending after June’s due release erased its historical support, then closed at the lower A boundary in July. The prompt legacy tree installed two early splits, in February and March. Both issued trees retained branches through December 2018. The delayed tree merged to a root in January 2019; the prompt tree merged once in December and returned to a root in January. This is a realized example of retaining a partition after new splits become impossible. [Public issues and decisions](../evaluation/issues.jsonl.gz) · [Sealed release records](../evaluation/execution_receipt.json)

## Controlled tickets and service in the released archives

The last warm origin alone still supported all twelve hypothetical root predicates in every one of the 24 seeds on both clocks. It contained all four combinations of every feature pair in 21 seeds. A-support had all these sign combinations in **every** scored four-release history on both clocks. The early legacy outcomes below are shared across the five laws and the permanent/recovery scenarios because their early data coincide. The counts appear once per clock to avoid treating those paths as independent replicates.

| Legacy split tickets across 24 seeds | Delayed | Prompt |
|---|---:|---:|
| Nominated before warm witnesses expired | 36 | 32 |
| Decided on the due release at expiry | 14 | 17 |
| Still pending after the expiry release | 10 | 7 |
| Upper / lower / horizon among tickets decided at or after expiry | 1 / 10 / 13 | 0 / 6 / 18 |
| Seeds ever serving a split under permanent B loss | 1 | 1 |

Under permanent loss, delayed seed 92115 nominated its split at 26, crossed on origin 29, first served at 31 and merged back to a leaf at 51. Prompt seed 92112 nominated at 24, first served at 27 and merged at 49. These were the only split installations. Both disappeared **before the drift at 56**; 23 seeds per clock never served any split. In contrast, the fixed warm-tree and topology-refit controls began with four leaves in all seeds and retained their commissioned partition. Both public warm controls also retained their four-leaf partition.

For every law, the **first returned B block** contained witnesses for \(X\) and for every other root predicate in all 24 seeds. Some depth-one locations still lacked a witness at that first return. Four returned blocks supplied all four two-sign cells for every feature pair in every seed. The table counts post-return legacy split installations, including repeated edits on one stream. A seed count in the next column records each seed at most once. These are confirmations, not claims that the installed split captures the generating change.

| Law | Seeds with entire two-feature dictionary supported by first returned block | Later legacy split installs, delayed / prompt | Seeds with any such install, delayed / prompt | Seeds first serving at earliest possible return issue, delayed / prompt |
|---|---:|---:|---:|---:|
| Subgroup \(X\) | 17 | 51 / 57 | 24 / 24 | 6 / 7 |
| Uniform | 18 | 15 / 30 | 9 / 15 | 0 / 0 |
| Meter B only | 15 | 18 / 31 | 11 / 15 | 0 / 0 |
| Interaction \(XZ\) | 19 | 34 / 33 | 14 / 12 | 0 / 0 |
| Stationary | 15 | 18 / 31 | 11 / 15 | 0 / 0 |

For subgroup drift, eight seeds per clock opened a split at the first issue receiving the returned B block. A historically available predicate and an immediately installed split are therefore distinct events even when support is universal. In all five laws, the archived permanent and recovery legacy A probabilities matched exactly through the issue before the earliest possible return-enabled service. The A-support probabilities matched through the entire deployment. [Controlled archive manifest](../prototype/results/controlled.json) · [Resource and timing receipt](../prototype/results/runtime.json)

Run the project Python on `research/growth_coordination_20261120/round_21/theory/check_clock.py` to check the history formula, hash masks and finite gate witnesses. Add `--archives --public` to verify the original controlled and public histories and service records. [Read-only checker](check_clock.py)
