# How much gain survived a cap on excess log loss?

On the delayed band, the casewise cap preserved **45.47 nats per seed** of the fully served learner’s **246.09-nat** gain over the bare bank. The fixed uniform mixture preserved **21.59 nats**. Both protected every individual hour against either binary outcome at the same allowance of log(21/20), about 0.04879 nats. Casewise therefore recovered **18.5%** of full growth’s gain, compared with 8.8% for uniform. These are ratios of totals across all 24 seeds. [Full scores and controls](results/tables.md)

## Registered comparisons

The primary difference is uniform loss minus casewise loss. The secondary is hourly-common loss minus subset-common loss. Each number below is a mean paired seed total on the entire held window. Intervals use 1.96 paired standard errors. All four strata reuse the original Round 25 cases and learning trajectories. They measure how issuance changes a previously studied deployment. [Registration](PROTOCOL.md) · [Individual seeds](results/primary_seeds.csv)

| Stratum | Uniform minus casewise, measured [95%] | Uniform minus casewise, generating law [95%] | Hourly minus subset, measured [95%] |
|---|---:|---:|---:|
| Delayed band | +23.874 [21.749, 25.999] | +23.849 [21.504, 26.194] | +0.0091 [−0.0086, 0.0268] |
| Prompt band | +23.042 [20.752, 25.332] | +23.069 [20.790, 25.348] | +0.0012 [−0.0011, 0.0035] |
| Delayed threshold | −0.344 [−0.891, 0.203] | −0.467 [−0.927, −0.007] | +0.0008 [−0.0231, 0.0246] |
| Delayed stationary | −0.139 [−0.363, 0.084] | −0.134 [−0.337, 0.069] | −0.0003 [−0.0009, 0.0002] |

All 24 delayed-band seeds favored casewise on measured loss. Its gain over uniform was **0.007758 nats per held hour** on 73,853 measurements. Quiet hours contributed 15.040 nats per seed and busy hours contributed 8.834. The across-target SD was 0.019968 nats. The known-law gain of 0.007750 per target had SD 0.019957 when drawing each hour’s label at its generating probability. Most of the observed gain came after the initial 16 changed issues, which contributed 1.448 nats per seed. The subsequent 144 issues contributed 22.443. [Label classes and dispersion](dispersion.md) · [Phase results](results/tables.md)

Relaxing the common-weight rule changed little on this cohort. The measured secondary gain was positive in all 24 seeds, ranging from about 0.000005 to 0.217024 nats. Its mean interval includes zero. The known-law secondary mean was **−0.0039** [−0.0116, 0.0038]. The separate rules had nearly identical retained movement and gains. [Unrounded paired results](results/primary.json)

## Growth, controls and loss protection

Across 58,031 delayed-band held hours with a native correction, casewise issued the full candidate on 269 and a partial correction on 57,762. The other 15,822 held hours had equal bank and candidate predictions. The mean per-hour movement fraction on changed hours was 12.74% for casewise and 4.76% for uniform. Casewise reduced loss against the bank on every seed, even though 180 individual held audits lost to the bank. Threshold offered a native correction on five seeds, stationary on two. Both controls had a negative average casewise gain against the bank. [Original exposure](exposure.md) · [Retention and adverse limits](risk.md)

On the delayed band the absolute measured losses were 1,934.216 nats per seed for the bank, 1,912.621 for uniform, 1,888.747 for casewise and 1,688.130 for full growth. The informed band reached 1,703.634 and the older guarded tree reached 1,624.162. Both beat the casewise forecast on average. The table retains the original calendar, rolling rate, global correction, direct and exhaustive pair, all other deployable alternatives and the generating-law reference. [All 22 absolute scores and paired comparisons](results/tables.md)

![Paired gain over the original bank across the four controlled strata](results/retained_gain.png)

Each issue has 64 intended hours and K=6. In each stratum the 4,608 actual held sets ranged from 6 to 29 hours. Seven had exactly six. The largest attainable delayed-band subset-arm mean excess over any actual held audit was 0.048440 nats per hour. The largest measured mean was 0.018796. For uncapped growth those maxima were 1.167236 and 0.398174. Each pair of extrema is taken across all audits and may refer to different issues. [Exact same-set prices and memberships](results/issue_bounds.csv.gz) · [Examples and witnesses](risk.md)

Protection of every set of at least K hours allows a larger price on a smaller set. At delayed-band seed 92500, issue 139, hour 9, the subset arm could have lost 0.072359 nats to the bank on a busy outcome. The measured quiet outcome saved 0.016327 nats. The worst attainable mean over the original 18-hour audit containing it was 0.026223. Across all four cohorts the largest attainable single-hour subset price was 0.090209 nats. The largest top-six mean was 0.048790 nats. An exact emitted-price check covered every one of 5,308,416 protected case rows. The independent fixtures test smaller and empty sets explicitly. [Literal fixture](FIXTURE.md)

## Execution and verification

The four stateless transforms consume one original issue at a time. First issuance committed 82,944 protected panels, including warm issues, before the retrospective assessor accessed labels or held masks. Both signed binary excess vectors and per-hour movement fractions are retained in 34,828,942 bytes of compact issue archives. Original bank, learner, review and comparator archives remain in the sealed Round 25 release. The public adapter pins the same numerical source as the controlled experiment. [Issue manifest](results/issuance.json) · [Numerical API](API.md) · [Public handoff receipt](evaluator_handoff.json)

First issuance took 18.69 seconds wall on six workers, including hashing and storage. Retrospective assessment took 56.67 seconds. On a delayed-band seed, the original bank and proposal together cost 266.16 ms. The measured casewise issuance calls added 305.38 ms, giving a separately measured component sum of 571.54 ms. The four-arm service shares the underlying learner and bank. Every arm retains zero cross-issue transform state. At extreme subnormal A probabilities, rounding can give an auxiliary joint cell zero mass. All controlled joints were scored successfully, and the Bernoulli guarantee applies directly to the issued A probability. [Per-seed costs](costs.md) · [Isolated timing and memory](timing.md)

Independent checks authenticated both common-weight endpoints, both binary outcomes, the original native score rows, issued forecasts, paired contrasts and actual held-set guarantees. The clean replay uses the original R25 tapes in place. [Independent ledger check](ledger_verification.json) · [Clean reproduction](REPRODUCTION.md) · [Delivery manifest](delivery.json)
