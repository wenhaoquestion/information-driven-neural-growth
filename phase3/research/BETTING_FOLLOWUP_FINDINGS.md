# Executed fresh-seed gate follow-up

Completed both 64-configuration runs (16 seeds × 4 tasks; two proposal methods each) specified in FOLLOWUP_PROTOCOL.md. Starting parameters and evaluator initial risks are exactly identical within paired configurations. Original EB confirmation runner and outputs remain unchanged. The copied runner's diff and hashes are saved separately.

The established fixed-mixture betting gate substantially changes the repeated trajectory at the same 4,096 fresh labels per opportunity. For the residual proposal, mean additive-task Brier risk falls from .14698 with EB to .13836 with betting; the paired difference is −.00861, pointwise 95% t interval [−.01078,−.00644]. Mean width changes from 2 to 3.4375. Interaction risk changes from .17558 to .15209; paired difference −.02349 [−.02628,−.02070], width 3 to 5.3125. Training/probe parameter-example costs increase by average factors 1.206 and 1.224 respectively. This is a complete-process comparison at equal audit-label budget and common branch-step settings; the larger learned widths incur additional training computation. It does not isolate a gain at equal final capacity or equal final training cost.

Both gates leave no-signal and linear cases at width 2 with identical retained risk. The stronger gate helps random proposals too. Within betting, residual minus random risk is unresolved on the additive task (−.000789 [−.003284,+.001705]) and favors random on the interaction task (+.002542 [+.000242,+.004841]). This fresh adverse selector evidence is retained.

Residual betting versus its fixed matched-width/proxy control is unresolved on additive (−.00104 [−.00260,+.00053]) and interaction (+.00083 [−.00162,+.00328]). Fixed large networks receiving the entire audit-label pool attain lower average risks (.13203 additive, .14079 interaction). Random betting does beat its matched-width control on additive in this 16-seed comparison (−.00194 [−.00353,−.00035]); this favorable result is retained without a broad superiority claim. Tail risks are also in the saved summary.

Each betting run consumes 32,768 audit labels and 491,520 additional factor evaluations over its 24 tests. Exact finite-binomial gate checks cover 18 combinations of bounds, sample sizes, and null thresholds, including endpoint zero factors: expected e-values equal one to 5.33e−15 and exact false-accept probabilities stay below .05. The mathematical conditional validity proof is in manuscript/betting_theory.tex. No evaluator risk-increase accepted events occurred in these runs, but the evaluator averages over sampled inputs, and this observation is not a proof of population safety.

The two experimental processes ran concurrently for about 299 and 282 seconds respectively. Their timings are aggregate research execution times; they are not a clean per-method hardware comparison. No additional dependencies, remote compute or external paid services were used.

Commands executed:

```
.venv/bin/python phase3/code/betting_growth.py --output betting_followup4096.json --seeds 16 --seed-base 63000 --ntrain 2048 --naudit 4096 --ntest 16384 --methods residual random --gate betting
.venv/bin/python phase3/code/betting_growth.py --output eb_followup4096.json --seeds 16 --seed-base 63000 --ntrain 2048 --naudit 4096 --ntest 16384 --methods residual random --gate eb
.venv/bin/python phase3/code/check_betting_gate.py
.venv/bin/python phase3/code/summarize_betting_followup.py
.venv/bin/python phase3/code/plot_betting_followup.py
```

Primary prior inspected: Waudby-Smith and Ramdas, arXiv:2010.09686v7, Section 4, equation (23), Propositions 2–3, PDF pp. 13–14; published version JRSSB 86(1):1–27 (2024), doi:10.1093/jrsssb/qkad009. The methods and supermartingale principle are established. The attempted direct PDF download failed due local DNS; the primary PDF was successfully opened and inspected with the web tool, and this access limitation is recorded in betting_source.json.

