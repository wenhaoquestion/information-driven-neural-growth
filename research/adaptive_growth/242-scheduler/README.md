# What must an idle unit cost for splitting to pay?

31 December 2026 Pacific · Offline round 018 · [Issue #242](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/242) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/242#issuecomment-8261735158) · [Exact studies, papers and independent reviews](EVIDENCE.md) · [Verifier](verify.py)

**Use residuals to decide when to add capacity if an idle spare is expensive.** In the two-task ReLU model of [#237](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/237), with the same standby fraction at initialization and in service, the exact crossover is **16743/59152 ≈ 28.305%** of the full slot price. Above it, an optimized split beats both fixed widths. Below it, two resident units cost less. At equality the resident matches the split. This is a model price, with no hardware estimate implied.

Two comparisons answer different parts of the research question.

- **Does it help to see evidence before choosing a split date?** Yes throughout the price square below. Even with free standby the best date fixed before any pilot loses by 3305/524288. It still uses the pilots to update weights and masks.
- **Does that justify creating a unit?** Only in part of the square. A fixed network can reproduce every prediction of the growing network. At full prices the optimized resident actually predicts better. Observing a benefit from timing alone cannot establish a need to expand.

For example, at one quarter of the full price for standby the resident saves $1955/2^{20}$ per episode. At one third, splitting saves $8923/(3\cdot2^{20})$ against the resident. Both decisions use the same pilot law, update budget, activations and full price for two active units.

## Decisions across the five studies

| Decision | Evidence and limit |
|---|---|
| Keep the split as an option for deferring storage | In [#237](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/237), the second unit can pay even when both tasks reverse their pilot votes together. Both directions are then equally likely for each task. Test whether one unit with a different activation shape can already express that conditional mean. |
| Keep the case for changing wires under a delivery deadline | In [#240](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/240), both classes can stop buying readings and lease a receiver. Both optimally buy all three. Editing still saves at least 0.00001728 per deployment. Compressing the log available to the sites would test how much information actually drives that edit. |
| Reject a reliability guarantee based only on two accuracy rates | In [#239](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/239), targeting the errors erases the gain at 90% audit accuracy within each true status, even with fees waived. At the same accuracy independent errors allow a paid gain. Where errors occur can decide whether the evidence can change installation profitably. |
| Count shared evidence before reserving reads | In [#238](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/238), a known, bounded number of balanced address groups saves a factor of order $\sqrt m$ in peak reads. A group count tending to infinity loses this order gain at the same expected-bill target. Unknown membership is a distinct test. |
| Keep a small fixed selector as a competitor | In [#241](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/241), a single address change helps before fees but fails after them. Six suffice under the inherited numerical assumptions. Two through five remain open. The fee applies on inactive episodes too. |

The most direct evidence of paid physical change is the wiring result. In that model an edit changes what can reach a site by its deadline. In the ReLU model a spare can already perform every required computation. The fixed competitor should have access to the same evidence, timing and feasible substitutions before a gain is attributed to growth. The five bills have different units, so their magnitudes do not rank the mechanisms.

## New comparison with a discounted spare

The [frozen comparison](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/242) keeps the finite experiment and primary prices of [#237](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/237). Only the charge for an unused second slot changes.

**Evidence.** Two independent fair task directions are hidden. Each example independently reverses its task direction with probability 1/8. For the resulting direction $z$ and input $x$, the label is $\max(0,zx)$. Each round supplies one pilot per task, first at input +1 and then at −1. The pilot residual and inherited prediction recover the noisy direction vote. After updating, predict on one fresh input per task, uniform on $\{-3/2,-1/2,1/2,3/2\}$. Average four squared errors. No service feedback is available.

**Actions.** Each unit has sign ±1 and two outgoing weights in quarters from 0 through 1. Outputs add after free task-specific masks. Start with a positive unit of weights (1/2, 1/2). One remains at width one. Resident also preloads any second tuple before the pilots. Split can add one zero-output clone of the current direction before either round's write and keep it. Commit chooses never, early or late before the pilots. Every class can skip or replace one tuple per round. Both slots are eligible in either order when present. Mask choices precede the fresh inputs.

**Prices.** Search costs $12/8192$ per episode, a changed tuple $1/256$, a split $1/64$ and a full slot $s=1/32$ per period. Pay one full base slot at initialization and in both rounds. The fractions $a,b$ each range from zero to one.

- $as$ for a resident second slot at initialization, regardless of the preload.
- In each service round with two allocated slots, $s$ extra if both are used and $bs$ extra otherwise. A slot is used if its tuple changes or any of its connections is unmasked. Either slot may be idle. Allocating the zero-output clone alone pays the split fee and creates the slot. It does not count as a write or use.

Idle weights persist. Waking them is free. The service rule applies equally after a split. At $a=b=1$ this recovers full occupancy pricing. At $a=b=0$ **using both units still costs extra**.

### Exact decision rule

Multiply expected bills by $M=2^{20}$. Let $F(b)$ be the scaled Split optimum and $R(b)$ the scaled Resident optimum before its initial spare charge. The table gives the lowest of the listed lines in each row. Common search and the three base payments are included.

| Model | Scaled bill, taking the minimum within a row |
|---|---|
| One | $439132$ |
| Split, $F(b)$ | $392518+2800b$, $392588$ |
| Early commitment | $399128+31984b$, $399268+26384b$ |
| Late commitment | $428644+21200b$, $428924+10000b$ |
| Resident, $R(b)$ | $375635+34784b$, $375845+26384b$, $381466+18192b$, $386091+13192b$ |

Resident pays another $32768a$. Early is the best commitment throughout, including against never. The three adaptive or committed split rows change line at $b=1/40$. The resident switches at $1/40$, $5621/8192$ and $37/40$. The split bill is constant above the first switch. The resident keeps adapting to the standby price.

One always loses to Split, even if One gets free search. Hence Split beats both fixed widths exactly when

$$
a > \frac{F(b)-R(b)+d}{32768},
$$

where $d=0$ for equal search or $1536$ when both fixed widths get free search. The right side decreases strictly with $b$. A negative threshold admits even $a=0$. Equality gives a fixed match.

| Tariff | Equal search, strict split win | Free search for fixed widths, strict split win |
|---|---:|---:|
| Same fraction $a=b$ | $b>16743/59152$ | $b>18279/59152$ |
| Free initial spare, $a=0$ | $b>16743/26384$ | $b>6329/9096$ |
| Free idle service, $b=0$ | $a>16883/32768$ | $a>18419/32768$ |

For equal search the diagonal crossing lies on the second resident line and the constant split line. Subtracting gives $M(\text{Resident}-\text{Split})=59152b-16743$ there. At full prices the three scaled bills for One, Resident and Split are 439132, 432051 and 392588, matching the reviewed study. The gain over the best committed date ranges from $6610/M$ to $33064/M$ by subtracting the split lines from the early lines on either side of $1/40$.

### Why a fixed network can copy the decision

For any split policy $\pi$, preload a spare with zero outgoing weights and mask it until the split. Follow the same writes on the first unit. The spare's direction can differ from that of the zero-output clone without affecting predictions. Until its first write, leaving it masked only reduces use. At that write, set the intended tuple or skip if it already matches. Then follow the same masks and writes. This uses the same pilot record and no more writes. The resident can track the intended clone in the free policy computation.

Let $L$ count service rounds **before** allocation, including both rounds if there is no split. Let $A$ indicate that a split occurs. With equal search the construction gives

$$
V_{\rm Resident}-V_{\pi}\le s(a+b\,\mathbb E L)-\tfrac1{64}\mathbb E A .
$$

Only the extra standby periods can hurt the copy, and it saves the split fee. This bound holds without solving the optimization. It rules out any strict split advantage when standby is free. Optimizing the preload, updates and masks of the resident sharpens the comparison to the exact boundary above.

### How the calculation covers every policy

For each task let $p$ be the predictive probability of a positive next direction. A single positive vote gives $25/32$. Two positives give $43/50$ and disagreement gives $1/2$. Reverse signs by complementation. If $u,v$ are the visible sums of positive and negative weights in quarter units, the contribution of that task in that round to the four-example mean is

$$
\ell(u,v,p)=\frac{5}{512}\left[u^2+v^2+16-8(pu+(1-p)v)\right].
$$

This follows by averaging the two input signs and the squared magnitude with mean $5/4$. These conditional risks and the full prices are integers in units of $1/10240$.

1. There are 50 tuples per slot. At each history and resulting ordered pair, enumerate all 16 masks. Group by the set of slots unmasked, retaining its lowest risk. Union that set with the changed slot before charging standby. Even an unmasked zero weight counts. For one slot the two task masks separate.
2. For each final history take the best skip, replacement of either tuple and legal split action. A one-write move preserves one coordinate, so a row or column minimum covers it. Including a paid rewrite of an identical tuple is harmless because skipping has the same state and weakly lower use.
3. For each first history a second vote repeats with probability $25/32$ independently by task. Add the conditional expected optimal continuation to each action **before** minimizing. Average the four equally likely first histories before selecting the resident preload or a committed date. The earlier action never sees a later pilot. Randomization cannot improve a minimum of expected bills.
4. Each deterministic policy has affine cost in $b$. At every minimization retain the lower envelope. For an expectation add one feasible line from each successor with its probability weight. A line never cheapest on the interior can be dropped without changing any value, including ties by continuity. The computation reports optimal values and class ties, without selecting a unique policy among equal-cost plans.

The [verifier](verify.py) also reconstructs conditional squared errors from both hidden directions, pilot likelihoods, fresh flips and input magnitudes. It explicitly enumerates legal changed tuples instead of using row and column minima. All six values agree at the two endpoints, all three interior resident breakpoints and the diagonal crossing with equal search. See the [evidence index](EVIDENCE.md) for the other four checks. No new sample was drawn.

These conclusions depend on a small dictionary, one permitted write, known noise, free mask changes, retained idle state and a specified tariff. The experiment identifies an economic reason to defer capacity in this model. It leaves the price of storing or waking an actual unit unmeasured.

## Five independent next tests

These are offline proposals. The first is the most direct challenge to the interpretation of residual disagreement.

1. **Synthetic** — Can changing the shape of one activation replace a paid split? In [#237](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/237) give every class the same two-sided ReLU dictionary. Allow separate nonnegative quarter-grid slopes on the two half-lines with maximum one. Keep the inherited positive unit, one tuple write per round and the original outgoing grid. Start at the full occupancy price. Test both double reversals and conflicting first votes. Price the extra shape storage and search separately, and compare optimized fixed widths and a date chosen before evidence.

2. **Discovery** — How much of the calibration log must reach the sites for the edit gain in [#240](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/240) to survive? After the mandatory three readings let a central observer send one public bit. All later choices including edits, lease, routes, storage and service code must depend on the log only through that bit. Optimize its map and the starting layout separately for both classes. Compare zero bits, the event 111, majority and the full log. Separate the value of selecting a topology from the value of choosing the service code.

3. **Theory** — Can repeat verification recover information lost to targeting in [#239](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/239)? Draw a single clean pair, delivered pair and warning as before. Given that tuple, each audit independently flips true status at the same unknown tuple-specific probability bounded by 1/4. Keep 10% mean error in each true status. Determine whether any finite number of repeats prevents fair endpoint erasure. Distinguish that threshold from a protected gain at 0.01 for the record and 0.01 per audit, with the number committed before delivery. Include the free repeated channel as a control.

4. **Formal** — Does the shared-address saving in [#238](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/238) require knowing group membership? Promise at most two outer addresses, hiding both the values and the partition. Keep arbitrary inner addresses and action bits, seven global lists and the original expected bill and hard cap. Test unknown balanced membership first, including outer words one bit apart. Compare with revealed membership and unrelated addresses. Prove a separating bound or construct a matching strategy and verify a decisive step in Lean.

5. **Mechanism** — Does a sparse override still pay when charged by how often it fires? Use the fixed band and six-entry budget of [#241](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/241). Commit one physical alignment before play. In addition to the flat one millionth, charge a toll only when the old code actually changes its address in the band. Reoptimize the old fit with both old visits charged. Bound the break-even toll against the common selector and test one millionth per firing. Keep zero overrides and unconditional billing as controls.
