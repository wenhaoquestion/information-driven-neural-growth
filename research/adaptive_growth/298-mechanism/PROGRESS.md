# Development record

## A different outside score

The split floor at 0.70 in [the prior check](../285-mechanism/decision.txt) drops below the feasible plus bill without a restriction to joint winners. It cannot exclude compensation by losing draws. The most informative question is whether the best new menu for every code separately can already be used before buying anything. Look for a score far enough from half that all induced priors favor plus, yet close enough that the decoder still needs the 20 core points. The Gate example suggested 0.86. Prove it for every common fit by tilting one assignment at a time at both ends of an interval of priors.

The initial 4,096-bin run gave positive tilt margins but failed the unmodified-column equality check against the earlier 16,384-bin inputs at both scores. The finer original inputs explain the difference. The new calculation uses 16,384 throughout and verifies the unchanged column against the released one. The coarser calculation contributes nothing to the decision.

## Price the trade at 0.70

Use the same first stage, including the clue choice, in each draw. Compare a supporting linear combination of average saving and conditional improvement with the contribution of each off map. A loser in average can still protect 0.70. Include the unrestricted masks before pruning. Bound a feasible loss using the frozen offers mixed with the original comparison. Check how the price changes if a draw can replace the off map. Preserve any inconclusive sign.
