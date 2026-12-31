# How often must seven lists exceed a read budget?

[Issue #271](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/271) · [Game](../259-formal/PROTOCOL.md) · [Original columns](../67-formal/PROTOCOL.md)

## Question and falsifier

Fix $d\ge3$, $n=2^d$, $m=\lceil d/\ln d\rceil$. Nature fixes a common outer word, exactly one row and coordinate in which to flip it, and arbitrary inner words and action bits before private randomization. Hide both indices, or reveal both while keeping the common word unknown. Exclude all-equal inputs from both guarantees.

A read names one row and one outer field, gated inner bit, field complement or oriented tagged probe. Each costs one and flips independently with probability $1/8$, including repeats. Commit each global list before seeing any of its replies. Allow joint randomization, arbitrary reuse, early stopping and at most seven lists, including on overruns. Require every action. Let $Q$ count **all** reads and $H$ all mistakes, including those on paths exceeding the announced budget $K$.

Minimize the order of $K$ subject to $\Pr(Q>K)\le\delta$ on each legal input and $B=\max\mathbb E[Q+2nH]=O(md\ln d)$ over those inputs. Test $\delta=d^{-3},\exp(-\sqrt d),2^{-d}$ and the hard cap on every seed and reply path. A legal smaller order falsifies a floor. A single legal violation of the tail limit or an unbounded expected ratio defeats a policy. Do not infer expected cost or tail probability under an auxiliary law from path support.

Compare the [hard reserve](../259-formal/README.md), full restart after rejection, and a staged retry which may spend more on a rare failed check. Test whether ordinary cost can be quadratic even at the middle tail. Separate truncating before an unaffordable list from paying for an overrun. Account for any added regret, simultaneous failures and arbitrary actions without decoding. Check the decisive truncation or transfer in Lean. Use public primary literature, released project work and new offline mathematics and synthetic counts only. No prediction panel.

## Finite test

At $d=8,m=4$ minimize the integer budget for each tail and the hard cap at total worst expected bill limits 480, 500 and 525. These are fixed menu comparisons. Choose one plan before nature moves. Include fair immediate guesses. Report the number of tied minimum budgets, minimize the exact bill among those, and retain all final ties. If infeasible report that result. Compare the following policies under the same pricing.

* **Hidden.** Reuse the full [Unique and Uniform menus](../259-formal/PROTOCOL.md#finite-comparison) without disclosures. Include both Trust and Check and all settings $(h,r,p,a,b)$, including zero slots. Keep their original timing, paid discarded reads and guesses.
* **Revealed.** Allow every hidden plan plus a pooled plan. Buy $h\in\{1,3,5,7,9\}$ copies per outer cell. Undo the known flip on the replies, pool all $4h$ raw votes per column by majority with independent fair ties and restore the flip on the resulting table. Use list two to buy three copies per inner bit on every assigned row. Use the confirmed branch of the same menus with $b=0,\ldots,4$, with no cell check.

Use majority votes, tag-zero validation, uniform subsets, uniform final orientations and fair guesses on excess as in the released menus. Compute the whole read distribution, with strict exceedance and exact rational prices. Enclose the irrational threshold rigorously. Check the optima using ordered outcomes. Report expected reads and overrun probabilities at the winning budgets. Contrast the actual bill with the generic regret allowance for cutting off these policies. The finite test prices existing schedules independently of any large-d tuning.

## Standalone arithmetic check

There are four independent rows with correct outer gates. On each row estimate eight arbitrary inner bits using three independent replies per bit and majority. Then validate by taking three replies to each of two probes and comparing their separate majorities. The two noiseless probe values agree if all eight bit estimates were correct and are opposite otherwise. Every reply flips independently with probability 1/8. Reject on unequal majorities. Retry every rejected row exactly once with the same fresh inner and validation procedure. Let R be the first rejection count and Z the number rejected again. For Q = 24 + 30 R + 45 min(Z,3), compute E[Q], Pr(Q > 159), and the least integer K with Pr(Q > K) at most each of 1/512, exp(-sqrt(8)), 1/256 and zero. Give formulas and nine decimal places for nonintegers.
