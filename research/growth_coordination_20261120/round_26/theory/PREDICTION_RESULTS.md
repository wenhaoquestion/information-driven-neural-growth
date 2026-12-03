# Reconciliation of the pre-outcome predictions

**Three predictions failed.** The subset-capped common weight had slightly higher known-law held loss than the hourly-capped common weight on delayed band, and the fresh delayed Broadway primary was positive with fewer than 90% identical forecasts. The controlled casewise-versus-uniform predictions and both earlier-site forecasts were borne out. [Pre-outcome sheet](PREDICTIONS.md) · [Locked digest](predictions_lock.json)

| Sealed test | Result |
|---|---|
| Delayed band primary positive, observed and known-law; at least 18 improving seeds | Uniform minus casewise **+23.874 nats/seed** [21.749,25.999], all 24 observed seed contrasts positive. Known-law gain +23.849 [21.504,26.194], positive on 23. Quiet and busy contributed +15.040 and +8.834 observed. |
| Casewise retains 5%–50% of positive raw gain and both beat the bank | Casewise saved 45.468, raw growth 246.085 nats per seed against bank; fraction **18.48%**. Uniform saved 21.594. |
| Known-law subset beats hourly, by less than the primary | **Sign failed.** Hourly minus subset was −.003881 [−.011557,.003796]. It was smaller than the primary, as predicted. Observed gain was +.009077 [−.008644,.026798]. |
| Observed primary smaller in absolute value on both delayed controls | Single threshold −.344, stationary −.139, both below 23.874 in magnitude. |
| Fresh delayed Broadway primary nonpositive | **Sign failed.** Uniform minus casewise was **+.157551 nats** on 2,976 measured readings. A further 1,199 audit readings were missing, leaving full-completion bounds **[−13.486609,+.304250]**. |
| At least 90% of fresh delayed intended hours issue the same casewise and uniform probability | **Threshold failed.** The two forecasts agreed on 14,613 of 17,540 hours (**83.3124%**). |
| On delayed Fremont casewise harms less than raw growth; uniform beats casewise | Excess loss over bank was +100.314 for growth, +6.095 for casewise and +2.691 for uniform. Uniform minus casewise was −3.404. |
| Exact primary ties on both old Broadway clocks | Zero on both, with the underlying grower issuing the bank forecast everywhere. |

The 73,853 delayed controlled held readings give .007758 nats of primary gain per reading. Of the 23.874 nats per seed, −.017 arose before the change, +1.448 on the first 16 changed issues and +22.443 later. These 24 seeds were reused from Round 25. The confidence intervals are 1.96 paired seed standard errors. They do not apply to historical field hours. [Seed gains, all 22 policies, known-law risks and phase totals](path_results.json) · [All scored predictions](prediction_results.json)

**Observed field pricing and actual shift decisions.** On the new delayed window, losses for bank, grown, uniform and casewise were 152.598, 151.252, 152.530 and 152.372 nats. The measured primary arose on quiet hours. Three of the four months with a nonneutral candidate had no valid audit targets, so the observed gain gives little evidence about total-window ordering. The two primary schedules recorded equal busy hits there. Earlier delayed Fremont showed the distinction more clearly. Casewise saved 9.982 nats against bank on the hours casewise selected, but its own plan recorded 1,691 busy hits against the uniform plan’s 1,703. The envelope only compares loss on identical hours. [Field missingness, schedule comparisons and cost](FIELD.md) · [Finite counterexamples](DECISIONS.md)

The audit checked the independent arithmetic against 1,472 native score and seed comparisons and retained every single-threshold and stationary seed, including exact ties. [Executable audit](check_predictions.py)
