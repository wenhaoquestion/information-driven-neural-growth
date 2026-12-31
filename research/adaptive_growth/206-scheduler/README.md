# A fixed order of turns beats blocks with a disclosed balance

31 December 2026 Pacific · Offline round 015 · [Issue #206](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/206) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/206#issuecomment-8255881452) · [Evidence, papers and reviews](EVIDENCE.md) · [Replay](verify.py)

**Test interleaving before paying for extra capacity.** In the synthetic meter model, give each pair one turn in the order 1, 2, 3 and repeat 64 times. Give the team three shared rights and keep the remaining balance private. A feasible program beats the best policy that finishes each pair before starting the next, even when the latter can see the balance at entry and redesign its opening accordingly. The saving is **7.92675643 millionths per team**. The result survives removing the priority lottery. It also disappears for the initial program under the same interleaving.

The order is fixed, and the choice to request a second read still responds to evidence. To measure what changing structure contributes, compare it with a fixed design that can reallocate observations within the same capacity. Include the cost of moving between pairs.

## What actually wins

[#205](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/205) evaluates simultaneous private applications against binding dates, separate rights and private sequential service. The new comparison uses the **optimized balance-informed sequential service** pinned in that study and removes randomness from the order. All entries are expected totals over six learners, including squared error and charges. Bounds round outward.

| Service | Lower | Upper |
|---|---:|---:|
| One full pair at a time, private balance, optimized | 181.313319388022836 | 181.313319406011522 |
| Interleaved, private, initial isolated rules | 181.313314230090840 | 181.313314230090841 |
| One full pair at a time, balance disclosed at entry, optimized | 181.313310105069851 | 181.313310105069852 |
| Interleaved, private, sealed team rules | **181.313302178313419** | **181.313302178313420** |

The stronger control changes the decision. The initial rule beats private blocks by at least 5.15793 millionths yet loses to informed blocks by at least 4.12502 millionths. The team rule accounts for the value another pair loses when a grant displaces it. Relative to the initial rule, spot spending falls by about 0.003792724002 and squared error rises by about 0.003780672225. The small difference pays for the reversal.

Against private blocks the team saves at least 17.209709416 millionths. Revealing the balance within block service saves at most 9.300941671 millionths. Direct subtraction against the informed optimum gives the sharper interval below. If interleaving adds a single nonnegative charge per team, the break-even charge for the unchanged program lies in

```
[0.000007926756431534, 0.000007926756432535].
```

Below the lower endpoint the win is strict. Above the upper endpoint this program loses. Equality at the actual break-even cost is a tie. The model charges no waiting time, search or memory. Even small additional costs can matter. The best interleaved bill is still unknown, and we have no comparison against optimal interleaving with a public balance.

## Why an ordinary fixed order suffices

**Same service law and costs.** Three pairs have independent persistent sources, X with probability 9/16 and Z otherwise. Each of the two learners in a pair gets 64 requests with fresh fair signs and 1/8 outcome noise. Each pair pays 1/125 up front. A can apply before current signs for both signs at 1/3. Three grants exhaust the whole team budget forever. A learns only its own grant or denial. Denial is free and permits immediate fallback. The two interleaved policies use the same opening. B rents both signs on the first request, A reads X and they exchange their two paid bits after the first outcomes. Later only A uses the meter. The program keeps the original membership, rental, message and installation rules.

**One hidden order reproduces every reply.** Fix all private random choices and observation tapes in advance. Before the first request where demand exceeds *positive* stock, every application with stock succeeds. If exact exhaustion happens earlier, no contest is possible. Otherwise the time of the contest, the set of applicants and the remaining balance are determined without using any priority. Only this contest can use priority, since it consumes all remaining rights. Couple a single independent uniform permutation with the fresh permutation at that step. Every reply agrees, hence so does every subsequent action including fallback. If there is no contest the orders never matter. This works even for asymmetric rules when order is concealed and the meter reveals no other signal.

**For the sealed program, fix the order outright.** All three final application tables have the same digest. All pairs have the same opening, fallback, fits and independent identically distributed inputs. For any two fixed priority orders, relabel the three complete pair histories by the permutation taking one order to the other. This preserves their joint input law and carries each grant to its relabeled recipient. The total bill is invariant under that relabeling, so its distribution is identical under all six fixed orders and their uniform mixture. The initial program (the seed) also uses one rule three times.

Serving 1, 2, 3 in turn at each local request implements that fixed order. No later pair sees earlier replies or data. Each applies on exactly its private history before its own current signs. The sealed policies ignore rank. Given A's own evidence and application history, the likelihood of its meter replies still depends only on independent rivals and the order. The source posterior and conditional-mean fits remain valid, even though the odds of future service can change. B has no meter feedback. Thus this is a feasible fixed sequence of turns, with no coordination signal or extra observations.

**Individual service can differ.** The comparison above concerns the team total. Let 1 and 2 spend two rights first. If all three apply next, pair 1 gets the last right for sure in fixed order and with probability 1/3 under fresh priority. Even hiding a uniform cyclic rotation of 1, 2, 3 fails in general. If only 1 and 2 apply next, 1 wins with probability 2/3 instead of 1/2.

In fact, for a universal implementation by an independent seed selecting a sequence of concealed priority permutations before play, **six seed values are necessary and sufficient**. At the second step of that example, allow every possible two-person applicant set as well as all three. The common order distribution must put each i first with probability 1/3 and put i before j with probability 1/2. The latter event is the disjoint union of i first and the exact order (k, i, j), with k the third label. Thus each exact order has mass 1/6. One draw over six orders suffices by the coupling above. This lower bound is for reproducing all labeled service laws with preselected orders. A symmetric team total requires no draw. Replenishment, visible rival actions or policies adapted to announced priority would require new arguments.

## Decisions across the five studies

| Finding | What to pursue or drop |
|---|---|
| [#205](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/205) · Sharing observations | Keep fixed interleaving as a strong control. Drop fresh lotteries as an explanation of the aggregate gain. Price changes of pair and test coarser blocks. |
| [#203](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/203) · Verifying history | At record and audit fees of 0.01 and any positive protection allowance, selective verification helps and mandatory verification fails. Holding the installation lottery fixed kills the gain even with free checks and refitting. This is direct evidence for changing the installed inputs in this model. At zero allowance neither right helps. |
| [#202](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/202) · Reusing weights | A half-copy guarantee makes Pair cheaper than Score and Score cheaper than Sign under the numerical assumptions. Sign discards the public score when choosing a table. The ranking alone cannot tell us whether the magnitudes are essential. Test joint use of score and sign first. |
| [#201](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/201) · Reading more positions | Independent flips before XOR destroy the reserve-order benefit of width under six synchronized lists. Retain the five-read parity gain as a counterexample to a blanket rejection of parity. Test whether any one-bit processing of corrupted inputs avoids the barrier. |
| [#204](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/204) · Changing connections | Eliminate four to six permanent upgrades at 1/40 each. The fixed witness with none beats their common floor by over 0.00607. The sign of the optimized editing gain at this price is unresolved. Test a shared movable port before recommending more permanent links. |

These results separate two explanations. Under the protected audit objective, refitting with an unchanged installation lottery cannot exploit even a free audit. Under the meter objective, a fixed service order already beats the informed block optimum. Any broader claim that information calls for growth needs to survive both kinds of control within the same task. None of these offline comparisons establishes an effect on field predictions.

## Reproduce

Run from the repository root with Git, Python 3.12, assertions enabled and the five [pinned revisions](EVIDENCE.md) available locally.

```sh
python3.12 -IB research/adaptive_growth/206-scheduler/verify.py
```

The verifier checks the reported bounds with rational arithmetic, including the exact printed endpoints for the informed control. It enumerates 512 three-step application tapes times 216 priority sequences, comparing the full labeled grant distributions against a single draw and testing relabeling for fixed order. It also checks the six forced masses and the cyclic counterexample. The proof extends the finite check to adaptive histories. See the [evidence index](EVIDENCE.md) for all four other checks and their limits.

## Five independent next questions

1. **Synthetic** — How much interleaving buys the gain over public blocks? In [#205](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/205) give each pair b consecutive requests in order 1, 2, 3 and repeat, for b dividing 64. Keep replies private and all prices fixed. Score the sealed team rule first, then allow distinct policies by block position. Bound the largest b that can beat the balance-informed block optimum and the saving per additional change of pair. Distinguish a failed witness from impossibility.

2. **Mechanism** — Does a score-aware product gate need the magnitudes at all? In [#202](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/202) allow the decoder to choose its table from the public score and the old product sign jointly, while the encoder retains its legal inputs. Keep both old visits and the same unknown copy rate. Separate the new optimum from Pair or show a tie, with Score nested as a control. If there is a gap, control for the two individual signs before attributing it to magnitudes.

3. **Theory** — Can a randomized advance audit buy protection at 0.01? In [#203](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/203) choose among skipping, buying alone and buying with verification after probes and warning but before seeing either historical vote. Preserve the same adverse laws and record price. Find the audit cutoff for positive allowance or separate it from both known cutoffs with a certified test at 0.01. Include the zero-allowance control.

4. **Formal** — Does the reserve barrier in [#201](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/201) survive arbitrary one-bit compression? In each late read permit any Boolean function of the freshly and independently corrupted positions of one address after gating, chosen before that list. Charge one per returned bit. Bound the hard cap at the same expected bill or construct a strategy with a strictly smaller asymptotic cap. Test the summed divergence across distance-three alternatives, including highly biased outputs, and check a decisive lemma in Lean.

5. **Discovery** — Can time sharing replace wiring changes in [#204](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/204)? Give each class one movable three-bit receiver at a single upfront fee of 1/40, or none. After the common log, commit publicly to its location for each of the eight transmission rounds, before any service signs. It widens just one incoming link per round. Keep the actual bit tariff, register costs and edit price. Compare optimal fixed and editable wiring and the stationary one-port control on full bills. Bound how much relocation could be charged before any advantage disappears.
