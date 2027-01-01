# Development record

## A different outside score

The split floor at 0.70 in [the prior check](../285-mechanism/decision.txt) drops below the feasible plus bill without a restriction to joint winners. It cannot exclude compensation by losing draws. The most informative question is whether the best new menu for every code separately can already be used before buying anything. Look for a score far enough from half that all induced priors favor plus, yet close enough that the decoder still needs the 20 core points. The Gate example suggested 0.86. Prove it for every common fit by tilting one assignment at a time at both ends of an interval of priors.

The initial 4,096-bin run gave positive tilt margins but failed the unmodified-column equality check against the earlier 16,384-bin inputs at both scores. The finer original inputs explain the difference. The new calculation uses 16,384 throughout and verifies the unchanged column against the released one. The coarser calculation contributes nothing to the decision.

## Price the trade at 0.70

Use the same first stage, including the clue choice, in each draw. Compare a supporting linear combination of average saving and conditional improvement with the contribution of each off map. A loser in average can still protect 0.70. Include the unrestricted masks before pruning. Bound a feasible loss using the frozen offers mixed with the original comparison. Check how the price changes if a draw can replace the off map. Preserve any inconclusive sign.

At 70 the rounded split test leaves 10,319 vectors. Applying the direct average bound to all of them, including zero edits, gives a strictly negative upper even on the best. A strictly improving draw therefore pays at least its query charge at 70. This is insufficient after randomization. The worst bound in the opposite direction comes from a zero-edit alternative, so excluding that alternative would also bias a numerical tradeoff.

I tested supporting slopes after the main exclusion. Without the conditional price on each edit, the 0.11 slope gave a lower bound near −7.75 millionths. Charging the edits and choosing 523/5000 where the competing bounds nearly meet gives a lower bound above −7.43. The offer construction gives an upper below 0.528. These are one-sided inequalities for a deterministic optimization problem. Choosing the slope after inspection has no statistical interpretation. No sign follows for mixtures.

## Cross-checks

The second calculation initially passed the reference total to the independent split search without subtracting the 36 plus columns. It returned no rows and stopped. Subtracting those columns passes the correct two-plus residual. A search over two six-coordinate halves now recovers the same 10,319 splits. A dynamic program over physical entries confirms the charged bounds. The code-wise credit check reproduces the 750 caps. A separate trial on the limiting vector 202400204400 allowed removing entries from orbits 0, 3, 9 and adding from orbit 7 (zero based). Under the earlier offer guarantee only the original choice reached 0.04. This is a restricted diagnostic with no optimality implication.

The unpriced map 002000240000 in the support calculation suggests a compensation example. Mix this second off map with the earlier selective example before play, keeping the Gate fit in both. The numbers in [the illustration](illustration.txt) use the released decimal moments without numerical margins. The small nominal average gain cannot establish a threshold result, and the Gate example has no certificate of common optimality.
