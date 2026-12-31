# Two requests per turn still beat informed full blocks

[Issue #208](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/208) · [Protocol](PROTOCOL.md) · [Unchanged replay](unchanged.txt) · [Position rules](rules.json) · [Bills](positioned.txt) · [Independent calculation](verification.txt) · [Proof](PROOF.md) · [Bounds](limits.txt)

**Two is the longest winning turn found. The largest possible winner is bounded between 2 and 32.** Both one and two requests per turn beat the optimal policy that finishes each pair before starting the next and sees the balance at entry. At 64, the [private sequential lower bound](../184-synthetic/bounds.txt) excludes a win. At 4, 8, 16 and 32, both tested policies lose. A coordinated change across pairs remains unresolved at those four lengths.

The [informed comparator](../172-synthetic/results.txt) costs 181.313310105069852 across 384 predictions. Three pairs share three rights to observe an extra sign. Each pair pays 0.008 even when it uses none. A grant costs 1/3. Only the applicant learns whether it succeeded. A denied applicant immediately chooses a free sign. Each learner receives feedback within its turn and retains its history across pauses.

## What a change of pair buys

A turn serves $b$ consecutive requests. Repeat the fixed order 1, 2, 3 until every pair has served 64. There are $192/b-1$ changes, counting no return at the end. Full blocks already require two. Subtracting those gives $192/b-3$ extra changes. Positive savings favor private turns. The table uses **millionths** for team savings and **billionths** for savings per extra change.

| Requests per turn | Extra changes | Original saving | Position-specific saving | Original per change | Position-specific per change |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 189 | 7.926756 | 7.926756 | 41.941 | 41.941 |
| 2 | 93 | 3.061847 | 3.964340 | 32.923 | 42.627 |
| 4 | 45 | −33.145455 | −21.065487 | −736.566 | −468.122 |
| 8 | 21 | −156.594004 | −49.067382 | −7456.857 | −2336.542 |
| 16 | 9 | −169.240354 | −16.297939 | −18804.484 | −1810.882 |
| 32 | 3 | −170.716046 | −0.620983 | −56905.349 | −206.994 |
| 64 | 0 | −181.251244 | −9.299023 | undefined | undefined |

At zero switching cost the one-request policy wins by the most. **Two-request turns tolerate the higher price per change** after tailoring the rules to position. The break-even charges for these policies lie in [0.000000041940510221, 0.000000041940510222] and [0.000000042627306534, 0.000000042627306535] respectively. Equality at the actual threshold ties the informed bill. A negative entry means that even free switching fails for that policy.

For example, at 42 billionths per change, one-request turns cost 7.938 millionths extra and lose. Two-request turns cost 3.906 millionths extra and retain about 0.05834 millionths. The unchanged two-request policy would lose at that price. Thus adjusting the rules reverses which of these schedules tolerates more switching cost. These are policy thresholds. The [global intervals](limits.txt) allow larger benefits.

## Where the differences come from

First we replayed the [sealed team program](../196-synthetic/policy.json) without alteration. The unit turn recovers the [previous comparison](../206-scheduler/README.md). The same three potential application streams compete in different orders. The number served and the final balance law stay fixed in distribution. Only the identity and timing of the funded reads change. The unchanged full-block rule loses to optimized private sequential service by at least 0.0001719503.

Then each position could change its decisions given the other two rules. The [opening calculation](PROOF.md#opening-choices) retains A reading X, B enrolling and renting both signs, and a paid bit each way after both first outcomes. B never installs. A prices the later request its grant might displace. Earlier and later positions have different opportunities even at the same local posterior. The optimization retains the original rule at all three positions for unit turns, changes positions 1 and 3 at two requests, and changes all three for longer turns.

| Requests per turn | Squared error | All charges | Mean denials | Total |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 178.711047473 | 2.602254705 | 0.124806 | 181.313302178 |
| 2 | 178.713467387 | 2.599838754 | 0.123149 | 181.313306141 |
| 4 | 178.720876168 | 2.592455003 | 0.120319 | 181.313331171 |
| 8 | 178.724047413 | 2.589311759 | 0.108025 | 181.313359172 |
| 16 | 178.728813834 | 2.584512569 | 0.101448 | 181.313326403 |
| 32 | 178.729729645 | 2.583581081 | 0.098970 | 181.313310726 |
| 64 | 178.729914660 | 2.583404745 | 0.098481 | 181.313319404 |

The [direct replay](verification.txt) gives both grids at higher precision. Each total includes 0.1875 in memberships, 0.375 in messages, 1.596316112638 in rentals and 0.024 in option fees. Remaining charges pay for grants. Position-specific full blocks cost 181.313319404093, inside the earlier private interval and slightly below its feasible upper endpoint. The global optimum at that length can improve this total by at most 0.000000016071.

The loss at 32 is smaller than at 16 or 64. A monotone cutoff cannot be inferred from these tests. Even allowing full private history and either single read, changing **any one pair** from the position-specific rules while holding the others fixed can save at most $10^{-20}$ at each length. For joint changes, granting three rights separately to every pair gives only a loose lower bound on cost. For 4 through 32 the resulting upper bound on possible team saving is 0.003687338115. This leaves global ties open. The result concerns this synthetic law with free search, memory and waiting. It shows that a fixed service order can improve access to useful observations without adding capacity.

[Simchi-Levi, Xu and Zhao](https://arxiv.org/abs/1911.01067) bound regret under action switching limits and inventory constraints. [Perchet et al.](https://arxiv.org/abs/1505.00369) study batched feedback. Here turns alter the order in which learners can spend shared rights while preserving immediate local feedback.

## Reproduce

[Freeze](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/92a6342b9179cebca367a1ed93c362141c5df880) · [First grid](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/9fbc2a19b4d93a09a8c5092d925d666e306a2b70) · [Seal before second grid](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/1fa5c42e2d223c3cc719d568aa4932584f3af07e)

From the repository root, use Bash and Python 3.12 with assertions enabled. The scripts use the standard library. Each script regenerates the policies it needs and checks the inherited receipts.

```bash
set -euo pipefail
cd research/adaptive_growth
sha256sum --quiet -c 208-synthetic/inputs.sha256
cd 208-synthetic
python3 -B replay.py | diff -u unchanged.txt -
python3 -B positions.py | diff -u rules.json -
python3 -B bills.py | diff -u positioned.txt -
python3 -B audit.py | diff -u verification.txt -
python3 -B limits.py | diff -u limits.txt -
```

The first script enumerates the changes in the public arithmetic diagnostic. The audit independently computes the active pair from the slot number, checks exact depletion and follows refused learners on single signs. Every directly priced bill interval must fit in the corresponding original interval.
