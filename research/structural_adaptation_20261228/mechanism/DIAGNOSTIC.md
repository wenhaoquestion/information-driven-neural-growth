# Does free addressing explain the result?

**Exploratory check after scoring.** No separate advance registration for this calculation. The protocol, issued panels, original scores and all decisions in commit `3e311c0d5203af7fc1e248e5fa6e6d4be9ffc27f` are unchanged. Run `python -B audit.py "$out"` on a replay as described in the [README](README.md). [Output](diagnostic.txt)

## Charge the simpler rule for physical edits

Keep the original 48 drift pairs and the locked axis choices. For each deployment charge two flips for each successive change among the 96 serving tasks. The first installation stays free. Reproduce the choices for all 12 original axis configurations on all eight development seeds from the frozen code, pricing those changes too. Keep their original trials, settings, prediction error, reads and search costs. No tuning choice is revisited.

The resulting difference on seed i is

    J_axis,i − J_wire,i + 0.04 × (flips_i + 3024/48) / 96.

The 3,024 tuning flips include the separate runs at each decoder shrinkage, even when their choices coincide. Deployment averaged 19.75 flips. Mean price rises from 1.456764 to 1.491243, still below 1.578841 for wire. The paired difference is **−0.087598 ± 0.014148** (mean ± three seed standard errors). Free addressing explains 0.034479 of the 0.122077 original gap. An adaptive one-wire circuit already suffices to defeat the larger search on average in this repricing. It changes support and therefore is outside the registered fixed-wiring group.

## Why the menu can hurt

Both rules locked the same discount update fraction 0.33 and shrinkage 0.8. Hold each realized past and current teacher fixed. Integrate over a fresh current calibration and service noise, retaining the two choices made before calibration. For signal g on the eight vertices define Q(h) = (gᵀh/8)². The loss difference wire minus axis in expectation is 0.96 times Q(axis) − Q(wire). The two noise terms cancel. This is a one-task diagnostic averaged over encountered histories. A counterfactual intervening in those histories would be a different experiment.

Use the generating law **only here**, after scoring. With a known task direction the best of 25 improves on the best axis by 0.029094. The selected gate falls 0.119611 short of its own optimum, the selected axis 0.076039. Hence 0.119611 − 0.076039 − 0.029094 = **0.014479** up to rounding, favoring the simpler search even before prices. Contributions from one-, two- and three-input wire decisions are 0.001645, 0.004538 and 0.008295, each normalized over all 4,608 tasks. These conditional comparisons combine noise, lag and explicit switching penalties. They do not identify a pure multiple-testing effect.

## Mirror sensitivity from the protocol

With the issued paths fixed, the mean saving relative to the physically dense mirror vanishes at an edit price of **0.130722** per flip for deployment alone and **0.084718** including tuning. Divide 0.025 times total saved reads by 256 times total flips in the corresponding ledger. The common fit counts and identical predictions cancel. Replanning at those prices could change the paths.
