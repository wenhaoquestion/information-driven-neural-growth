# Recovery training after a neural-unit split

Training the two children for 200 updates lowered population log loss in all 32 repetitions. The recovered split reached **0.506746 nat per prediction**, compared with **0.512362** for a width-two model trained from scratch for the same total of 400 updates. A matched random split reached **0.506695**. Choosing the direction using curvature improved the immediate average loss, but the two direction choices finished with comparable measured risks.

The earlier pilot motivated this follow-up. Both use the same synthetic two-unit teacher and the same 200 equally likely inputs. This study drew fresh independent training data and initializations for seeds 40000–40031. Each arm within a seed used the same 1,024 Bernoulli labels. We integrated the final conditional log loss over the full population. No labels were reserved for an approval gate. The primary comparison, recovery outcome and controls were specified before the smoke run. [Recorded design](DESIGN.md) · [Earlier immediate-action pilot](../neuron/RESULT_ZH.md)

| Training strategy | Risk immediately before recovery | Final risk | Hidden-unit updates |
|---|---:|---:|---:|
| Curvature split, 200 narrow + 200 wide | 0.552227 | 0.506746 | 600 |
| Random-direction split, 200 narrow + 200 wide | 0.564003 | 0.506695 | 600 |
| Exact symmetric clone, 200 narrow + 200 wide | 0.558584 | 0.557973 | 600 |
| Stay narrow, reset Adam at 200 | 0.558584 | 0.557893 | 400 |
| Width two from initialization, continuous Adam | 0.512583 | 0.512362 | 800 |
| Width two from initialization, reset Adam at 200 | 0.512583 | 0.513738 | 800 |

**Primary comparison.** The recovered curvature split minus uninterrupted width two averaged −0.005616 nat across paired seeds (Monte Carlo SE 0.002942, descriptive 95% paired t interval −0.011615 to +0.000384). The split won 19/32, with median paired difference −0.000080. Recovery reversed the ordering of the sample means seen in the immediate-action pilot. The interval includes zero, and these data leave the ordering across future draws of this teacher uncertain.

**Recovery and direction.** Training reduced loss from the immediate curvature split by an average of 0.045481 nat (32/32 improved, 95% descriptive interval 0.043215 to 0.047747). After recovery, curvature minus random split averaged +0.000051 nat (SE 0.000040, interval −0.000031 to +0.000133, curvature won 14/32). The initial direction ranking had little predictive value for the measured final difference. Both perturbed splits moved far below the symmetric clone and the width-one continuation. The same wide initialization with an optimizer reset worsened mean risk by 0.001376 relative to uninterrupted Adam. The teacher's Bayes risk is 0.498719.

All arms performed 400 full-batch updates at the same learning rate. Split arms reset both Adam moment estimates and step count when the children were created. The 600 versus 800 hidden-unit updates describe gradient work. Each narrow update counts one unit and each wide update counts two. Curvature selection adds one empirical six-dimensional splitting matrix and its eigendecomposition. No per-arm wall-clock or energy saving was measured. The fixed split axis used to construct this teacher favors the architecture under study. Transfer to other teachers, depths and multi-step growth remains unmeasured.

## Reproduce

From the project root, run the following with the existing NumPy environment. An optional output directory can be supplied with the flag shown in the script. Both stages acquire the shared training lock.

~~~sh
.venv/bin/python research/continuation_20261120/neuron_recovery/run.py smoke
.venv/bin/python research/continuation_20261120/neuron_recovery/run.py run
~~~

The smoke check reproduced the earlier optimizer's uninterrupted 400-step parameters exactly. It also checked the teacher logits, zero-perturbation function identity and persistence of clone symmetry. The first full run wrote the complete CSV and then hit a NumPy integer conversion error in JSON output. The serialization fix preserved that CSV byte for byte. The corrected run and a separate full replay also matched in the summary JSON. The successful training runs took about 1.22 and 1.23 seconds after interpreter startup and used under 40 MiB peak RSS. [Per-seed results](per_seed.csv) · [Paired estimates](summary.json) · [Run receipt](run_receipt.json) · [Replay verification](replay.json)
