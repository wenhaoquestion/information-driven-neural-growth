# Before calibration, which inputs deserve a wire?

Design freeze for [#13](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/13), mechanism. Fresh offline simulation. No earlier study is an input. At registration no simulated outcomes or performance pilots have been run. The implementation will also be pinned before tuning.

## Intervention and prediction

A threshold neuron sends one bit to a scalar readout. Its fan-in costs something on every request. Choose its inputs and truth table **before** seeing a new task's calibration labels, then refit the readout from scratch. A feature with no mean signed gradient may be valuable if a short refit will reveal its sign. Predict that a discounted **second** moment of fit will help when the direction of the task persists while polarity changes. A stationary, sign-stable fit is unnecessary for that conjecture. The separate question is whether rewiring itself pays.

On the three-dimensional sign cube in lexicographic order, encode event A by h = (1_A − p)/sqrt(p(1−p)), p = |A|/8. Store its eight values for fitting. Search these 25 events in order, with axes in ascending order, combinations lexicographic, signs on the listed coordinates in + then − order and the first sign fixed positive.

1. Three individual positive literals.
2. Six signed two-literal conjunctions.
3. Twelve signed i AND (j OR k), with i first, j < k the remaining axes.
4. Four signed majorities.

Ties use first maximum. Support is the set of literals. At each task collect the eight calibration responses y and compute z = hᵀy/8 for each considered event. A decoder fitted with shrinkage s issues s z h(x). Keep an exponentially weighted average of z² for every candidate, initialized from the first task, updating by fraction a of the difference. This estimates transferable fit up to a common noise floor. No service labels feed any model.

The proposed **wire** policy maximizes (2s−s²) times this past average less 0.025 per serving input and 0.04 per input added or removed relative to the previous task. Initial installation is free for every policy. Coefficient or threshold changes on unchanged support are free of the edit charge. This is a myopic rule. Search cost is paid even when nothing changes.

## Data and clocks

Python 3.12, NumPy 2.3.5, float64, single thread. A deployment has four calibration-only warm tasks followed by 96 scored tasks, all chronological. Within each, a common balanced calibration batch has one example per cube vertex. Then serve 32 more full cubes (256 requests) with independent noise. The task's calibration and requests share a response law. Each noise draw is independent standard normal. Never pass future responses, true parameters, regime IDs or change points to any learner. The same cube design is known in advance. Seal the complete confirmation prediction panel (one value per vertex reused 32 times), choices, costs, source and input hashes before generating service noise for scoring. This is a reproducible simulation, without organizational blinding.

Each task has signal bᵀx, b = u d, where u is a fresh uniform sign. At a reset draw d by normalizing an iid standard normal three-vector, with probability 1/2 first scaling two randomly selected coordinates by 0.12. Reset on task zero and independently with probability 1/16 thereafter. This **drift** law is primary. Secondary laws change only the stated parts.

- **stationary** holds the first direction for all tasks.
- **rapid** resets at every task.
- **stable** fixes u = +1, preserving drift.
- **null** sets the signal to zero.
- **parity** replaces the signal by u times the product of all inputs, outside the linear model.

Use independent PCG64 streams via default_rng([13, law index, seed, channel]), laws in the order above from zero, channels 0 for latent variables, 1 for calibration noise and 2 for service noise. Freeze exact draw order in code. Tuning uses only drift seeds 100–107. Lock one configuration per policy for **all** laws before issuing confirmation seeds 1000–1047. No substitutions, early stopping, optional continuations or tuning on confirmation.

## Challengers

All see the same eight current calibration responses in time to fit their readout. The three-input weight learners can even use them to set their threshold neuron. No inherited state crosses deployments.

| Name | Rule |
|---|---|
| zero | No reads, predict zero. |
| one | Choose the strongest single literal by mean warm z², then refit only its decoder. |
| pair | Fix the two best warm literals by mean z². Keep updating the second moments within those two inputs, maximizing the past score over their two axes and two conjunctions. Always pay two reads. |
| dense | Fixed three inputs. Maximize the blend (1−b) history + b current z² over all 25, update the history, refit the decoder. |
| restart | Fixed three inputs. Discard history and refit by exhaustive current z² search within the same 25. |
| table | Stronger fixed lookup network. Same refit over all 127 nontrivial partitions modulo complement, enumerating masks 1–127 in cube order with vertex 0 as low bit. |
| mean | wire with squared moving mean of z replacing moving mean of z². |
| mirror | Fixed three-input neuron tracking exactly the wire choices through threshold weights, including the virtual edit penalty. Pay three reads and no physical edits. |
| indexed | Fixed programmable selector executing exactly those choices at the same read count and zero physical edit fee. Sensitivity to free addressing. |

Also include **axis**, a cheaper fixed indexed selector updated like pair over all three single literals, paying one read. A fixed port with free addressing is a distinct hardware assumption. Both emulations use wire's locked settings and incur its search. No gain in prediction over a correct emulation is possible. Dense can realize every sparse choice with strictly nonzero weights. Candidate restriction to 25 for the threshold refit will be checked against the population problem, without assuming finite-batch optimality.

For wire, pair, axis and mean cross a in (0.125, 0.33, 0.67, 1) with s in (0.6, 0.8, 1). Dense crosses a in (0.125, 0.5) with b in (0, 0.5, 0.9) and s in (0.6, 0.85). For one, restart and table take s from 0.3 to 1 inclusive in steps of 0.1. Minimize mean tuning deployment price including learning, reads and physical edits but excluding the fixed tuning charge. Break ties by listed grid order. Keep all tuning scores. No private hyperparameter search.

## Resource contract and test

Compare under common ceilings of one hidden bit, three input reads per request, 127 candidate fits per task, 12 settings per tuned method and the same labels. Report actual work. Charge a candidate fit (one length-eight projection, score and comparison where needed) at 0.0001 squared-error units **per task**, in addition to the read and edit rates above. Count every warm and subsequent projection, including search, history updates and training, once if reused. One and pair scan the three axes in warm-up, pair also initializes its selected two conjunction histories from those four batches. Zero, restart and table need no warm fits. Each service prediction uses one code evaluation and a scalar decoder except zero. The implementation can exploit repeated inputs. Prices are scenarios, not measured energy or hardware latency. Record CPU or elapsed times separately.

For a deployment with mean squared prediction error L over all 24,576 requests, R serving reads, E physical wire flips and P candidate fits, score

    J = L + 0.025 R/24576 + (0.04 E + 0.0001 P)/96 + tuning charge.

Amortize the **entire** tuning resource bill (same formula without L) across 48 independent deployments, per method, including each emulator as a standalone implementation of the wire search using its own physical costs. For sensitivity also show L alone, cost before tuning and what edit price cancels savings against mirror, holding predictions fixed. Report fan-in frequencies and test where any gains arise. Preserve unfavorable comparisons.

Use paired differences comparator minus wire across the 48 whole independent seeds. Quote mean, standard error, wins/ties/losses (absolute tolerance 1e−12) and mean ± 3 standard errors as a conservative descriptive simulation interval, without exact coverage claims. Abort on any missing/nonfinite case or emulator mismatch. **Primary decision** on drift requires the lower endpoint for J to exceed 1e−12 against every direct fixed-wiring rival (zero, one, pair, dense, restart, table and mirror). A negative upper endpoint against any defeats it. Otherwise inconclusive. Require the same lower-endpoint criterion against mean to support a specific second-moment advantage. Test axis and indexed separately to decide portability to freely addressable inputs, using the same rule. Secondary laws are diagnostic only. A structural advantage here can only be a conditional cost result. No claim about field performance, biological mechanisms or unrestricted neural networks follows.
