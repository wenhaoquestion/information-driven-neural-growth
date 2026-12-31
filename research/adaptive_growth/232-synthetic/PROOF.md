# Exact comparison for two noisy ReLU tasks

[Protocol](PROTOCOL.md) · [Decision and bills](README.md) · [Reconstruction](score.py) · [Independent optimizer](verify.py)

## Evidence and prediction loss

Write the pilot history as a string of signs in order A, B, A, B. At each pilot the active feature equals one, so its product with the residual recovers that residual exactly. Adding back the inherited prediction gives the label. At positive input a positive label means a positive vote. At negative input a zero label means a positive vote. History thus needs no knowledge of the hidden directions. In particular a previous write cannot change the common feature products.

One positive vote gives posterior probability 7/8 of a positive latent direction and hence probability 25/32 of another positive vote. With two positive votes the corresponding probabilities are 49/50 and 43/50. With mixed votes both are 1/2. Negating all votes complements each probability. The tasks are independent given the history because both prior and likelihood factor. The first pair is uniform. Each second vote reverses independently with probability 7/32 conditional on the first pair. This gives the late path mass $(1/2)(7/32)^2=49/2048$.

Let $p$ be a task's conditional probability of a positive next vote. Write $a,b$ for its visible summed positive and negative weights in **quarter units**, fixed before the input. Its contribution to the four-example loss in the current round is

$$
L(a,b,p)=\frac{5}{512}\left[a^2+b^2+16-8\{pa+(1-p)b\}\right].
$$

The two input signs have equal mass and the conditional second moment of the magnitude is 5/4. Squaring quarter weights contributes 1/16 and the four-example mean supplies another 1/4. The target coefficient is four on the matching sign and zero otherwise. Expanding the two squared errors gives the expression above. It is a conditional training objective computed from the public law. No realized test example enters the policy.

### Why the late split pays

After `++--` the first slot has positive direction and weights (3,3) in quarters. Both tasks now have $p=1/2$. The best one-slot refit has coefficient 2 on one side for each task. Its combined round loss is $2L(2,0,1/2)=120/512$. Skipping instead costs $130/512$ in loss, more than the refit including its $2/512$ write. Splitting and writing a negative unit with weights (2,2) gives $2L(3,2,1/2)=90/512$. Both active plans use one write. The extra storage and fee cost $24/512$, leaving **6/512** in savings. The signs reverse for `--++`.

## Finite optimum

There are 50 possible tuples per slot, four first histories and 16 complete histories. For a fixed initial state and prefix, the only relevant past state is the occupied tuples in slot order and, for Ordered, whether slot 2 was already written. The prefix gives the posterior. A mask changes neither future opportunities nor evidence. Minimize the sum of the two task losses over masks immediately for each resulting state.

1. In the last round enumerate every permitted split or skip, every permitted changed tuple or skip and all masks. Add the split fee, actual write and occupied slots.
2. In the first round enumerate the same eligible actions, adding to each current bill the expected optimal continuation for its resulting state. Minimize **after** averaging continuations over the second pilots for each current action.
3. Average over the four first pairs before choosing any second preload or committed date. Include initial storage and common search. A date chosen before evidence is one of never, 1 or 2. Randomizing over these dates cannot improve the minimum.

Backward induction covers every deterministic strategy for each mode. Randomized choices mix conditional bills at each decision and cannot reduce their minimum. Expected split and write counts add on the same branches, so lexicographic minimization implements the [tie rules](PROTOCOL.md#accounting-and-decision). Constant occupancy and fee terms for fixed dates and widths allow reusing these policies at every price. Initialization and both service periods are charged even on paths with skipped writes.

[fit.py](fit.py) uses integer mass for each hidden pair proportional to the product of 7 per agreeing pilot and 1 per disagreeing pilot, times 8 per missing pilot. At either decision depth the masses over all histories and hidden pairs sum to $4\cdot8^4$. For each prefix with mass $W$, its positive predictive numerator is over $8W$. This makes $8192 W L$ integral. A sealed action stores the split flag, changed slot (0 means skip), resulting tuples, mask integer and four coefficients in order A positive, A negative, B positive, B negative. The chosen coefficient times $|x|/4$ fixes every prediction. Identical policy tables share a digest in [policies.json](policies.json). The price integers have denominator 8192.

[score.py](score.py) reconstructs all 64 combinations of hidden pair and four pilot flips. It checks masks, actual changes and trajectories, including copy predictions on every input. It computes each squared error in sixty-fourths from the actual ReLU outputs and fresh targets on four inputs and two flips. Linearity of the paired mean permits summing the four test marginals separately. It first pairs each difference on common draws and then averages by regime. The signs describe exact expectations under the specified law. They provide no guarantee on a single path.

[verify.py](verify.py) instead takes the predictive probabilities above as input to an array of losses for each history. For each sign and task, attainable weights are the subset sums of its contributing slots. Independent masks make these minima simultaneous. A write of the first slot preserves the column of a two-slot array and a write of the second preserves the row. Compare the current cell with the appropriate row and column minima plus one write. Including the current cell in a paid minimum is harmless because a skip costs less. For Ordered, following a slot 2 write, drop the column search. Add a split by entering the two-slot array at the zero-output clone. Weight the four continuation values by products of 25 or 7 over 1024. For residents, sum over first pairs **before** minimizing over the preload.

The verifier scales risks by $25\cdot8192$ and encodes cost, split count and write count as three integer digits with radix 16384 for the lower two. The total weight is $4\cdot1024$, with at most one split and two writes per path. Neither count can carry. [All 24 comparisons](verification.txt) of optimum cost and counts agree with the scored tables. This checks values and both secondary objectives independently of the first enumerated representative.

## Resident construction

Start the second slot at (+1,0,0) and mask it until needed. Follow the same writes of slot 1. A new clone could have the opposite sign, but its zero weights keep its output zero. Until the first write of slot 2 the resident can keep its spare masked. On that write choose the same tuple, skipping if it already matches. Afterward copy every action and mask. A resident can compute the intended actions from the same history. It pays for six slot periods, never pays a split fee and uses at most the same writes. This works for any split strategy in the menu. When storage is free no such strategy can beat the best resident. For the sealed policies the write counts match path by path.

## Price region

Let $s$ denote storage per occupied slot period and $f$ the fee. The primary policy has expected splits $1073/2048$ and expected occupancy $3+2(1/2)+49/2048=8241/2048$. The fixed optima use three and six slot periods. Subtract the unchanged primary strategy's bill from each reoptimized fixed bill, using [the loss and write components](results.txt). Equal search cancels.

$$
G_1=\frac{11085}{131072}-\frac{2097}{2048}s-\frac{1073}{2048}f
$$

$$
G_2=-\frac{16705}{1048576}+\frac{4047}{2048}s-\frac{1073}{2048}f
$$

Within $[0,1/8]^2$ the sealed strategy wins both comparisons exactly where both expressions are positive. A zero on either line gives a fixed match and a negative value gives a cheaper fixed policy. Giving each fixed control free search subtracts $3/2048$ from each gap. The [corner checks](verification.txt) prove strict savings throughout the stated rectangle by affinity. Reoptimization of Split can only decrease its bill. The exact boundary outside this certificate for a continually reoptimized split policy remains open here.
