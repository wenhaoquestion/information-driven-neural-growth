# Checking the decision and the price boundary

[Protocol](PROTOCOL.md) · [Results](README.md) · [Exact replay](results.txt) · [Second calculation](verification.txt)

## Why disagreement differs from uncertainty

For a task with conditional probability $p$ of a positive service direction, the desired coefficients on the two rectified phases are $(p,1-p)$. The first pilot vote matches the hidden sign with probability 7/8. The next vote matches the first with probability $(7/8)^2+(1/8)^2=25/32$. After two matching votes, the posterior probability of the indicated latent sign is 49/50 and the predictive probability is 43/50. Opposite votes give 1/2 for both probabilities. The two task posteriors factor.

On either double reversal, each task needs (1/2,1/2). Shape (1,1) achieves both desired vectors with a single write. The round-one fit on either path has coefficients (12,3)/16 or their reverse for both tasks. Keeping these values incurs excess loss

$$
2\cdot\frac{5}{32}\big[(4/16)^2+(5/16)^2\big]=\frac{205}{4096}>\frac{1}{256}.
$$

The multiplier is $E[x^2]/(2\cdot4)=5/32$ for the two equally likely phases and the four-example mean. So a write is worth paying for. A zero-output clone alone cannot remove the error. The best forced creation writes the same exact prediction and pays an extra $1/32+1/64=3/64$. These histories each have probability $(1/4)(7/32)^2=49/4096$.

On conflicting first votes the target vectors are $(25,7)/32$ and $(7,25)/32$ up to order. Every single-slot output pair is collinear with $(a,b)$, including a masked zero. Squared distances to the entire line give a lower bound on the summed squared coefficient error.

$$
\frac{(25b-7a)^2+(7b-25a)^2}{1024(a^2+b^2)}
=\frac{81}{256}+\frac{350(a-b)^2}{1024(a^2+b^2)}.
$$

Shape (1,1) and both outgoing weights 1/2 attain the bound. This proves the single-round minimum even with continuous scaling. The [225-tuple check](example.py) verifies it by enumeration. The irreducible variance is common to both actions conditional on the pilots. The bound gives excess prediction loss $5/32$ times the coefficient error in this round. The optimal two-round decision also depends on the next write, masks and occupancy.

For instance, on `+-` the best **wait** action writes shape (1,1/2) with weights (3/4,1/2). It can split later and does so on `+-+-`. The best permanent one-slot action on `+-` writes the current-round minimizer. This distinction matters. At base prices the [paired conditional episode bills](results.txt) for immediate creation, waiting and permanent width one are respectively 3293661, 3404921 and 3406168 in units of $2^{-23}$. The reversed task order gives the same values. Conditioning on a four-vote history in the diagnostics fixes only the pilots. The first decisions remain functions of their two-vote prefixes.

## Optimizing every permitted strategy

A tuple index $25k+5u+v$ encodes shape code $k$ and outgoing weights $u/4,v/4$. A sealed policy lists the second preload (null when absent) and actions for the four first and sixteen complete histories. Each action gives the creation flag, changed slot (0 for skip), resulting indices, mask and four coefficients in sixteenths ordered A positive, A negative, B positive, B negative. Multiply the selected coefficient by $|x|/16$ for the prediction. The mask uses bit $2i+j$ for zero-based slot $i$ and task $j$. The seal shares identical tables by digest. It also records the alternatives for the two diagnostics.

Let $r,t$ be one task's two visible coefficients in sixteenths. The [fit](fit.py) multiplies each task's expected contribution to the four-example loss by $C=25\cdot8192$. Expanding squared errors conditional on the prefix gives the integer

$$
125(r^2+t^2+256)-4000pr-4000(1-p)t.
$$

Every mask can be optimized immediately since it has no effect on future evidence, tuples or charges. Optimize over the four subsets of slots per task. Use the lowest mask on equality. A one-slot state can be evaluated with an invisible zero as its second contribution.

- At the last decision with allocation fixed, minimize over skipping and writing each possible slot. The first write option varies the row index, the second varies the column. Any paid self-write is dominated by skipping. An allocation starts from the current shape with zero outgoing weights. Include its price separately.
- With two slots after the first decision, add to each first loss the optimal continuation for all four second pairs. The conditional weights are products of 25 or 7 divided by 1024 according to agreement with the first votes. Minimize over the first skip and both write orders. Average over first pairs **before** choosing a resident preload. Add storage and fee terms that are constant for each fixed allocation.
- With one slot after the first decision, enumerate its 225 possible resulting tuples (50 in the original). For each, enumerate the 16 subsets of the four second pairs that trigger creation. For equal expected extra occupancy retain the cheapest intercept, resolving ties by the protocol. The empty and full subsets give One and Late. Minimizing over all subsets gives Wait. Take the better of Wait and Early for each first pair to obtain Adaptive.
- Choose the best date from the three unconditional averages. Randomization cannot improve any minimum since it only mixes conditional bills. The vote prefix and current tuples suffice because service outcomes are never revealed and neither masks nor previous costs restrict future choices.

Every retained line is affine in $h$. The fit seals minimizers at every active intersection, both endpoints and interval midpoints. The original dictionary has no surcharge. The replay reads the seal, reconstructs pilot residuals on all four hidden pairs and 16 flip vectors, validates changes and masks and pairs exact fresh examples. For each service prediction it sums the four inputs and two possible flips with their probabilities. Linearity suffices for the paired mean. It checks all five original policies' itemized bills, counts and gaps in each of three groups against the [prior release](../232-synthetic/results.txt).

## Independent boundary check

[verify.py](verify.py) uses no fitting routine or conditional risk formula. It assigns each hidden pair and prefix integer mass equal to the product of 7 per agreement and 1 per disagreement, times 8 per missing pilot. Total mass at each depth is $4\cdot8^4$. It evaluates literal test errors for all attainable phase sums. For a pair of slots it minimizes over neither, either or both visible per task. Since order is unrestricted, the value is symmetric in the slots. A paid write can pair either surviving tuple with its best partner. In the last round the verifier compares creating with keeping at each prefix directly, without enumerating subsets. An empty clone's shape has no effect until replaced, so all zero-output clone values agree.

Costs are scaled by $2^{24}$ at the endpoints and the proposed tie. The two secondary counts occupy lower digits of radix 65536. At most 16384 splits and 32768 writes contribute to a weighted total, so neither can carry. Unpacking recovers the cost, expected splits and writes. The verifier matches the scored optima and preloads, and checks both forced-action gaps on each diagnostic.

Put $c=112507/16777216$. The primary four-period policy and One differ by $c-h$ in favor of the former. The verifier confirms the minimum of the entire menu at $0,c,1/16$ and confirms the tie decision at $c$. Each competing plan minus the four-period policy is affine in $h$ and nonnegative at 0 and $c$. Thus it is nonnegative throughout that interval. Use the same argument with One at $c$ and $1/16$. The extra search term is common. This proves the full price result without relying on a sampled grid or assuming the fit found all crossings.

## Choosing the dictionary before evidence

Let $A=5900047/16777216$ denote the expanded conflict policy's intercept. Expanded One has intercept $A+c$. The original adaptive optimum is $A+d$ with $d=381361/16777216$. The original fixed and committed alternatives cost strictly more than the original adaptive optimum. Expanded One is always the best expanded fixed width and the best expanded date, by its lower intercept and weakly smaller occupancy.

Since $d/4<c$, at $h=c$ the original adaptive option is already cheaper than expanded One even with free extra search. For higher prices the expanded bill only increases. The best adaptive bill with prior encoding choice is therefore

$$
A+\min(4h+42q,d).
$$

Expanded One exceeds this minimum by $c-h$ when $4h+42q\le d$. Here $h\le d/4$, so the gap is at least $c-d/4$. In the other region the gap is $c+3h+42q-d$. Because $3h+42q\ge 3(4h+42q)/4$, the same lower bound holds. At $h=d/4,q=0$ equality holds. Each original fixed or precommitted alternative exceeds its own adaptive optimum by more than this bound, as checked in [verification.txt](verification.txt). Thus **68667/67108864** is the tight minimum gap for both comparisons when all classes can choose their dictionary in advance. This choice is over the two specified encodings only. A mixture over encodings chosen before data cannot do better.
