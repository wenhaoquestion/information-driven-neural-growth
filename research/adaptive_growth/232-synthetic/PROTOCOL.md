# When should a second ReLU become resident?

[Issue #232](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/232) · Writer `synthetic` · Independent checker `review` · Base `a9ea488ac691dfdd5d68ac652055cb60bb198803`

## Frozen question and law

Use [released context](inputs.sha256), primary public literature and this fresh finite synthetic experiment. Carry the [ordering control](../220-synthetic/PROTOCOL.md) into the learner. Optimize update order in every class before attributing any difference to adding a unit. No earlier assessment, held input or field data.

Choose two independent fair hidden directions $d_A,d_B$ in $\{-1,+1\}$. Shared and distinct features each have prior probability 1/2. For every example of task $j$ independently flip its direction with probability 1/8 and return $y=\max(0,d'_j x)$. Neither the direction, regime nor flip is observed. All learners know the law.

1. Before observations each model inherits the same first unit, direction +1 and outgoing weights (1/2,1/2). A second resident slot, when present initially, may be preloaded with **any** dictionary unit and weights before data, at no write cost. Initialization is chosen for the prior. Charge occupied slots once now.
2. For each of two rounds reveal one new pilot per task, at $x=+1$ in round 1 and $x=-1$ in round 2. The pilot label minus the inherited first unit's prediction gives a common residual. Recover the noisy direction vote by whether the reconstructed label is positive and the sign of the input. Keep all votes. Every model receives the same data, residuals and replay opportunity. No service feedback.
3. After the current pilots choose any permitted split, write and masks. Charge occupied slots for that round. Predict on a fresh test example per task, with $x$ uniform on $\{-3/2,-1/2,1/2,3/2\}$ independently across tasks and rounds, with new independent flips. No test example is used for search or fitting. Seal the full action and prediction tables before enumerating test outcomes. Score the mean of four squared errors. Pair every strategy on the same hidden directions, pilot draws, test inputs and test flips. Sum the finite law exactly, integrating independent test marginals when sufficient. Strict signs use exact rational differences, with no sampling threshold. Report both regimes without using them to select a policy.

## What each model can do

Each slot has one feature $\max(0,wx)$ with $w=+1$ or $-1$, and two independent outgoing weights in $\{0,1/4,1/2,3/4,1\}$. Outputs add, without intercepts. Allow free binary masks per task and slot at every round. Masked resident units still occupy storage. Outputs remain fixed within a round, before the test input. There is no external predictor or bypass.

- **One** keeps one unit. **Resident** keeps two. **Split** starts with one and may duplicate it once just before either write opportunity. The clone inherits the direction and has zero outgoing weights to preserve the function. It remains allocated. No other creation, eviction or deallocation.
- All models may skip or replace **one** occupied unit, including both outgoing weights, per round. Count one update only for an actual changed tuple. A unit can be revisited. Both two-unit programs can write in either order. The second round may replay both pilots of each task. Choose masks after writing. Initial preload precedes all pilots. A resident with a dormant second unit can follow a split trajectory by leaving that slot masked until needed and using the same writes. Verify this construction and charge the actual writes.
- **Commit** chooses never, round 1 or round 2 for splitting before any pilots. All its other decisions still use residuals. Compare against the best date and report all three. Also test a resident with nondecreasing written slot indices, skips ignored, to measure the effect of allowing reverse order. Include the resident copy of the main split policy, even if a different resident policy is better.

## Accounting and decision

The common search pass multiplies each of the two ReLU features by each available pilot residual every round. At unit magnitude the active product recovers the residual. Charge 1/8192 per feature-example product (4 then 8), including replay and skipped writes. This is a specified common sensing and search tariff. Computing the policy tables, applying the selected masks, arithmetic and pilot memory are free for all. Also test giving each fixed control this search for free. Updates cost 1/256 each. A split costs $f$ in addition to any write. Each occupied slot costs $s$ per period over the initialization and two service periods.

Optimize the expected sum of loss, split fee, search, storage and writes by exact backward induction over this finite menu. Primary prices are $s=1/32$, $f=1/64$. Check $s=f=0$, $s=0$ with the primary fee, and the primary storage price with $f=1/8$. Bound a strict region for the primary sealed split strategy against reoptimized fixed controls over $0\le s,f\le1/8$. Include ties and failures. Compare paired total differences and itemized bills overall and by regime at the primary prices. Choose fewer expected splits, then fewer expected writes and then the first enumerated plan on exact ties. Prefer fixed capacity on a contract tie. Enumerate + before −, weights ascending by task, no split before split, skip before writing slot 1 then 2, masks by ascending integer bit pattern (from the low bit, tasks A then B within each slot, slots in order), and never then 1 then 2 for dates.

A strict advantage requires both fixed controls to cost more. A legal fixed match defeats strict advantage. Separate the value of waiting for evidence from the value of deferring storage. Limit any optimality claim to the frozen actions, tariffs, timing and law. Independently replay the decisions and bills.

## Closest comparisons

[Yoon et al., Algorithm 1](https://arxiv.org/pdf/1708.01547#page=4) combine selective retraining, expansion and unit splitting. [Verbockhaven et al., Proposition 3.2](https://arxiv.org/pdf/2405.19816#page=7) optimize neuron additions to approximate a target update. Here the test is the price of retaining an otherwise usable spare when its update order is also optimized.

## Public arithmetic diagnostic

> A fair hidden direction independently flips with probability 1/8 on each observation. Given two positive votes, what is the probability of a positive direction and the probability of a positive third vote? What are the same two probabilities after one positive and one negative vote? Give exact fractions.
