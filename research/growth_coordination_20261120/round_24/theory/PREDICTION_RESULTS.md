# How the pre-outcome predictions scored

Direct growth saved **84.815 nats per seed** against staged growth on the delayed controlled interaction, on 73,998 held A readings across 24 seeds. The registered paired interval was [61.353,108.278]. Twenty-three seeds favored direct, one favored staged and none tied. Against the immediately refitted exhaustive pair the average saving was **24.613** [20.032,29.193], with all 24 favoring direct. During the first 16 changed issues the immediate pair saved **7.439** [5.552,9.326]. These are comparisons of previously issued probabilities on the designated masks. [Sealed prediction sheet](PREDICTIONS.md) · [Digest recorded before outcome access](predictions_lock.json)

| Sealed check | Measured result | Direction |
|---|---|---|
| Delayed interaction, staged loss minus direct, empirical and conditional expected | +84.815 observed, +87.411 [64.615,110.207] expected. Quiet and busy contributed +39.758 and +45.057 observed. | Both matched |
| Delayed interaction, immediate pair minus direct, full and first 16 changed | +24.613 full, −7.439 early | Both matched |
| Ever actually serving {0,1} after change, delayed | 24/24 direct and 23/24 staged. Mean XZ service was 149.50 vs 97.75 of the 160 changed issues. | Matched |
| Bare bank and global refit minus direct, delayed interaction | Both +250.150 [241.000,259.300] | Both matched |
| Control-law staged minus direct below interaction | Main effect −4.993 [−8.849,−1.137], stationary −.139 [−1.523,1.244] | Both matched |
| Delayed Fremont, immediate pair minus direct | +284.887 on 4,775 held readings | Matched |
| Absolute delayed staged-minus-direct per reading, Fremont versus interaction | .018787 Fremont and .027508 controlled. The signed Fremont value was negative. | Matched |

Eleven prewritten directional checks appear in the machine-readable audit. Several use the same policies, seeds and targets. Counting matching signs is descriptive. In particular, predicting a smaller field contrast per reading left its sign open, and the field primary used a different comparator. [All signs, absolute policy losses, full controls, intervals and denominators](prediction_results.json) · [Executable audit](check_predictions.py)

## What differed across deployments?

The model comparison changed with both the signal and the feedback clock. On prompt controlled interaction the staged comparison remained positive at +68.330 [23.013,113.647], but immediate-pair minus direct was +2.196 [−28.709,33.102]. Direct lost to the bare bank on average on delayed main effect (−1.840 nats for bank minus direct) and stationary (−.714). The controlled delayed interaction point estimate was favorable against all deployable comparators, but differences from the earlier unguarded and guarded tree controls had intervals spanning zero. [Full controlled results](prediction_results.json) · [Cost of waiting and changing coefficients](SERVICE.md)

| Historical site and clock | N | Global minus direct | Staged minus direct | Immediate pair minus direct | Bare bank minus direct |
|---|---:|---:|---:|---:|---:|
| Fremont delayed | 4,775 | −111.574 | −89.707 | +284.887 | −100.314 |
| Fremont prompt | 4,775 | −20.024 | −20.024 | +162.177 | −43.071 |
| Thomas delayed | 4,125 | −45.980 | −11.220 | +261.305 | −45.980 |
| Thomas prompt | 4,125 | 0 | +48.822 | +75.566 | −24.794 |

The registered Fremont field primary was negative. The original quarter calendar had loss 1,473.363, the global residual 1,594.991, direct 1,706.566 and the immediate pair 1,991.453 on those 4,775 readings. Direct beat the immediate pair in each of the four historical cells and still lost to the bare bank in every one. On prompt Thomas the direct policy served the same forecast as the global refit. Under the unchanged budget of 1,746 intended hours per site, delayed direct plans realized 16 fewer busy hits than global on Fremont and 10 fewer on Thomas. The prompt differences were −15 and zero. The two historical windows were development cohorts already examined in earlier rounds. [Field pricing and served feature paths](FIELD.md) · [Official schedule counts](../evaluation/README.md) · [Conditional gate assumptions](GATE.md)
