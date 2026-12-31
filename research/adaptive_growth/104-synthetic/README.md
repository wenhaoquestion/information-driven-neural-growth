# One shared rental on the first request makes installation timing valuable

[Issue #104](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/104) · [Protocol](PROTOCOL.md) · [Proof](PROOF.md) · [Full replay](results.txt) · [Checks](checks.txt)

**The first strict timing gain occurs at h = 1.** With no contention both learners rent and never install. Even one constrained request changes the best enrollment pair. One learner keeps rental access. The other skips enrollment and can save **0.006392546503** over the best fixed dates by buying only after certain histories. That saving holds for each tested h from 1 to 8.

The main effect comes from deciding **who enrolls**. If both memberships are imposed, the first strict saving occurs only at h = 8 and is less than one millionth of a bill unit.

## Comparison

Two independent learners each face 64 requests. A persistent source X with probability 9/16 or Z otherwise supplies the outcome with a 1/8 flip. The signs are fresh, independent and fair. One live input per learner is included with free switching. Each learner can enroll before service for 1/16 and rent second reads at 9/32. A port costs 1/2 and permits immediate second reads at 5/32 per use. The first h requests allow at most one rental across the pair. Installed reads use no rental capacity.

Both classes can use the joint past to allocate the rental and choose both read sets before any current signs arrive. Predictions precede outcomes. The fixed class commits to a pair of purchase dates before service, including never. The adaptive class can also defer that commitment. Bills include both learners' squared errors and all fees. The last two columns hold enrollment fixed at two as a separate comparison.

| h | Best fixed | Best adaptive | Saving | Both enrolled, fixed | Both enrolled, adaptive |
|---:|---:|---:|---:|---:|---:|
| 0 | 60.766999794079 | 60.766999794079 | 0 | 60.766999794079 | 60.766999794079 |
| 1 | 60.844647673959 | 60.838255127456 | 0.006392546503 | 60.848843467058 | 60.848843467058 |
| 2 | 60.844647673959 | 60.838255127456 | 0.006392546503 | 60.848843467058 | 60.848843467058 |
| 3 | 60.844647673959 | 60.838255127456 | 0.006392546503 | 60.850294956818 | 60.850294956818 |
| 4 | 60.844647673959 | 60.838255127456 | 0.006392546503 | 60.852210208545 | 60.852210208545 |
| 5 | 60.844647673959 | 60.838255127456 | 0.006392546503 | 60.852721411878 | 60.852721411878 |
| 6 | 60.844647673959 | 60.838255127456 | 0.006392546503 | 60.853082049099 | 60.853082049099 |
| 7 | 60.844647673959 | 60.838255127456 | 0.006392546503 | 60.853357050548 | 60.853357050548 |
| 8 | 60.844647673959 | 60.838255127456 | 0.006392546503 | 60.853517158161 | 60.853516389486 |

At h = 0 both attain exactly twice the [single-learner optimum](../92-synthetic/results.txt). The slight difference from doubling the printed decimal comes from rounding. At positive h the best fixed dates are **never for the renter, request one for the nonmember**. The adaptive nonmember orders with probability 0.198893094774. Its earliest possible order is on request four and its latest on request 39. Exchanging the learners preserves total cost.

| Winning policy | Error | Expected orders | Rentals | Installed reads | Entry | Rental fees | Order fees | Installed fees |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| h = 0, either class | 59.160733 | 0 | 5.266726 | 0 | 0.125000 | 1.481267 | 0 | 0 |
| h = 1–8, fixed | 59.037719 | 1 | 2.633363 | 3.224288 | 0.062500 | 0.740633 | 0.500000 | 0.503795 |
| h = 1–8, adaptive | 59.833687 | 0.198893 | 2.633363 | 0.652724 | 0.062500 | 0.740633 | 0.099447 | 0.101988 |

The adaptive plan accepts higher error and spends less on installation and use. In [results.txt](results.txt), F and A denote fixed and adaptive. The digit is the number of memberships. The single-learner rows supply the components for the separate plans.

## Why one constrained request suffices

The unrestricted renter pays 30.383499897039 in expectation. With two members at least one must forgo rental on the first request. Even with unconstrained rental from request two onward, the cheapest bill of that member is 30.465343570018. This exceeds the nonmember's fixed first-date cost by 0.004195793098 and its adaptive cost by 0.010588339602. With only one member, that member can always rent. The two noncompeting policies remain feasible for all nine windows.

The [proof](PROOF.md) covers asymmetric dates and lotteries, and checks the first-request bound against the joint optimum. Buying earlier can replace later committed purchases at the same fee and can only free rental capacity. The calculation never assumes a greedy allocation. In fact, the greatest *current* reduction in expected loss from adding a second read to the best single sign is $9/64$, below even the installed charge $5/32$. Future learning is essential.

## A rare order when both learners enroll

Through h = 7 the fixed two-member rule attains the adaptive two-member bill. At h = 8 the first reachable difference occurs on request five when both learners have posterior odds 63/64 for X. One installs and both use second reads. The event has probability $790321/1073741824$. Its conditional saving of about 0.00104433 produces the entire two-member saving of **0.000000768675859**. Both two-member plans still lose to the one-member alternatives.

[Cohen and Parmentier, section 2.2](https://arxiv.org/pdf/2012.00645#page=5) describe independent partially observed components subject to shared constraints. [Ahmad et al., Theorem 1](https://arxiv.org/pdf/0811.0637#page=12) prove optimality of myopic sensing under particular Markov channel assumptions. Here access can change irreversibly and the capacity constraint expires. This synthetic comparison assumes known source laws and free filtering, communication, memory and switching. It prices a signal channel and gives no universal claim about installing neural parameters.

## Reproduction

Use Python 3.12.3, standard library only, assertions enabled. Run from this directory. The [freeze](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/0b6dadc17f8e32c791f02d482f6df278cf351dda) and [policy seal](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/91ad4a74ad9ad655c4be00f4c32db1614d7fba3c) preceded the main replay.

```bash
set -eo pipefail
python -B example.py
python -B plan.py | diff -u seal.json -
python -B replay.py | diff -u results.txt -
python -B checks.py | diff -u checks.txt -
```

The separate two-request diagnostic forces an installation on a specified joint event. Local enumeration and one isolated public arithmetic check agreed on two rentals, purchase probability and installed count 37/256, and total bill 274559672979/73132933120. The optimized comparisons use no forced purchase except where a fixed date binds.
