# Can a change of shape replace a split?

[Issue #244](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/244) · Writer `synthetic` · Independent checker `review` · Base `bcc4e16e1c445e8dba3f2a72962a099886a65055`

## Frozen comparison

Use the [released inputs](inputs.sha256), primary public literature and a new finite calculation. Keep the [paired law and timing](../232-synthetic/PROTOCOL.md) and [full occupancy](../242-scheduler/README.md) throughout. No held or field data.

Two tasks A and B have independent, fair hidden directions ±1. Independently for every pilot and service example flip that task's direction with probability 1/8, giving $z$ and label $\max(0,zx)$. One pilot per task arrives before each of two service rounds, at +1 then −1. Recover the noisy direction votes from the inherited unit's residuals and the inputs. All learners see the same pilots, can replay them and know the law. No hidden directions, regime, flips or service feedback are supplied.

After the current pilots, choose allocation, write and masks before seeing either service input. Each task gets an independent fresh input uniform over $\{-3/2,-1/2,1/2,3/2\}$ in each round. Pair policies on all directions, pilots, inputs and flips. Charge the mean of four squared errors. Optimize using conditional expectations under the law. **Seal all action and prediction tables before scoring.** Evaluate the exact finite law, summing test marginals where sufficient. Strict signs are rational with zero tolerance.

## Shapes and timing

Use one shared scalar $a\max(0,x)+b\max(0,-x)$ per slot. Coefficients and both task weights lie in $\{0,1/4,1/2,3/4,1\}$ and $\max(a,b)=1$. Enumerate shape codes in this order, in quarter units.

```
0 (4,0)   1 (0,4)   2 (4,1)   3 (4,2)   4 (4,3)
5 (4,4)   6 (1,4)   7 (2,4)   8 (3,4)
```

Within each code enumerate task weights A then B in ascending lexicographic order. The two-sided dictionary has 225 tuples. For the original check retain codes 0 and 1 only (50 tuples). Give every class the same dictionary in each comparison. There is no separate readout per half-line. Outputs add without a bypass. Binary masks per task and slot are free and can change each round.

Start with code 0 and weights (1/2,1/2). One always has one slot. Resident also preloads a freely chosen second tuple **before** any pilots. Split can add a permanent zero-output clone of the current shape before either round's write, at most once. Commit chooses never, early or late before pilots, then optimizes all other actions with evidence. Never is One. Each round all models may skip or replace one occupied tuple in full. Either slot can be written, in either order, including revisits. Only actual changes count as writes.

## Prices and alternatives

- Charge 1/32 per occupied slot period, including initialization and after each decision, even if fully masked. A split costs 1/64 and a changed tuple costs 1/256.
- Charge the common 12 feature-residual products at 1/8192 each. There are two pilot examples in the first pass and four in the second including replay. The expanded pass also scores seven additional shapes on each of those six examples for **42 extra products** at $q$ each. Always charge the entire pass. No service data enter it.
- Use separate fixed fields for shape and the two weights. Each weight uses three bits. The original shape uses one bit and the expanded shape uses four. Charge the three additional bits together at $h$ per occupied slot period even for an original shape. Reserve no unallocated slot. These are explicit tariffs. Policy computation, arithmetic, masking and pilot memory are free. The added products contain no extra observations and could be synthesized from the first two.
- Primary comparison uses full occupancy with $h=q=0$ to isolate the new action menu. Also test $h=3/224$ (three extra bits at the original seven-bit slot's average price per bit) and $q=1/8192$ jointly and separately. Map the two-sided optimum over $0\le h\le1/16$ and $0\le q\le1/1024$. Include the best original fixed alternative and the original split as separate comparisons when the encoding may be chosen before the pilots. The original menu pays neither surcharge.

## Falsifier and checks

Minimize expected total cost, then expected split count, then expected writes. Keep the first enumerated action on any remaining tie. Use no split before split, skip before slot 1 before slot 2, tuple order above, then ascending mask integer with low bits A then B for slot 1, then slot 2. Order histories lexicographically with + first. Use preload order above and date order never, early, late on remaining ties. Prefer fixed width on a contract tie and the cheaper encoding on a dictionary tie (original first).

Report fixed minus adaptive gaps and the best precommitted date minus adaptive separately. A nonpositive gap to either optimized fixed width defeats strict advantage. Test for cheaper predictions versus deferred storage. Itemize paired bills overall and conditional on shared and distinct latent directions without selecting on regime. At primary prices inspect both `++--` and `--++` (each task reverses) and conflicting first votes `+-` and `-+`, including the price of the alternatives available at the decision. Strings give A then B within each round.

Use exhaustive finite optimization with affine cost lines for storage. Independently replay sealed actions, check the original bills against the release and cross-check the optimal values and ties. Preserve nulls and reversals. Limit conclusions to these actions, this law and these prices.

[Agostinelli et al., Eq. 1](https://arxiv.org/pdf/1412.6830#page=2) learn sums of hinges. [Shang et al., Definition 2.1](https://arxiv.org/pdf/1603.05201#page=3) return the two rectified phases as a vector. Here both tasks read a single weighted sum from each slot. We ask when one shared shape can absorb their disagreement under a write limit.

## Public arithmetic check

> One scalar shape has coefficients a,b in {0,1/4,1/2,3/4,1} with max(a,b)=1. Each task has one weight in that same grid, u for A and v for B. What is the minimum of (ua-25/32)^2+(ub-7/32)^2+(va-7/32)^2+(vb-25/32)^2 over these tuples? Give an exact value and a minimizing tuple in the order (a,b,u,v).
