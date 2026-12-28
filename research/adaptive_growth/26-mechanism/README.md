# When should a network pay to learn whether two outputs agree?

[Paper](paper.pdf) · [Design freeze](PROTOCOL.md) · [Paired scores](evidence/paired.csv) · [Full estimates](evidence/summary.json) · [Issue #26](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/26)

**The proposed structural policy failed its primary test.** A diagnostic paid for itself when the learner had to decide whether to share a signed weight before calibration. A fixed two-output model buying the very same answers did better. A programmable single weight that learned its sign from calibration alone beat the structural policy on all 64 priced deployments. Under these prices, keep that cheap alternative available.

## What changed the decision?

An installation has two output neurons with true gains A and HA. H is a hidden sign. A public score gives the probability of positive H. Before either calibration response arrives, the learner can pay for one noisy answer about H. The hard rule then chooses between a positive tie, negative tie and separate weights. The diagnostic guides an irreversible choice for this installation. Each installation starts empty.

At a 50–50 prior, a 72% reliable diagnostic leaves both answers in the region where the hard rule fits separate weights. Its value is zero. A fixed linear learner can still adjust how it shrinks two directions. Its gross value at that same score is 121/4758, above the fee of 0.02. At a 79% prior the hard rule buys and the linear one skips. [Figure 1](paper.pdf#page=2) shows all 99 public scores. The different schedules follow from the refits and were recorded [before sampling](analytical.json).

This is a fresh paired synthetic regression problem. The earlier [input gate study](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/21) changes which inputs reach a hidden bit. [Issue #22](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/22) concerns buying labels about completed tasks. Here the clue is about a current relation between outputs, and a refit can reveal that relation independently. No previous evidence, hidden assessment or real deployment enters the test.

## Evidence and costs

The table gives comparator minus hard on the nominal law, mean ± three paired seed standard errors. Positive favors hard. Each arm issued 64 deployments of 512 installations with 16 paired service responses each, or 1,048,576 scalar targets. No missing observations. Absolute tie tolerance 1e−12. The descriptive bands condition on the development lock. They offer no joint coverage guarantee.

In the [score summary](evidence/summary.json), `arms.hard.verdict` reads `defeated` under every law. This is the diagonal entry. Subtracting `hard` from itself gives zero on all 64 seeds, and the [scoring rule](experiment.py#L197-L202) counts an all-tie result as a defeat for the claim of strict advantage. The [joint test](experiment.py#L245-L247) uses `METHODS[1:]` to skip `hard`, the [first method](policy.py#L9-L13), and counts only the 15 opponents.

| Comparison | Difference in J | Hard wins / ties / losses | Interpretation |
|---|---:|---:|---|
| Never buy with the same rule | +0.008334 ± 0.006153 | 45 / 0 / 19 | Buying selectively helped |
| Always buy | +0.007365 ± 0.004201 | 50 / 0 / 14 | Extra answers lowered raw MSE but cost too much |
| Buy near maximum uncertainty | +0.012407 ± 0.006930 | 45 / 0 / 19 | Same expected purchase rate, different placement |
| Two installed weights, identical predictions | +0.010326 ± 0.000134 | 64 / 0 / 0 | Entire gain from signed storage |
| Fixed linear, own schedule | −0.004380 ± 0.004017 | 27 / 0 / 37 | Fixed refit wins on average |
| Fixed linear, identical purchases | −0.001269 ± 0.002539 | 28 / 0 / 36 | Inconclusive |
| Fixed posterior, identical purchases | −0.033358 ± 0.005045 | 0 / 0 / 64 | Same information defeats structural attribution |
| One programmable gain, no purchases | −0.046924 ± 0.005836 | 0 / 0 / 64 | Cheap refitting defeats the joint claim |

The fixed linear no-purchase comparison was inconclusive by simulation (−0.002437 ± 0.004060). Direct rational integration under the known law places its expected price at 1.49486435 versus 1.49548320 for hard. This supplemental exact check does not change the registered simulation test. Hard's expected saving over abstention is 0.00980637. Linear's expected saving over its own abstention is 0.00191934, compared with 0.00194313 ± 0.00253231 simulated.

On the primary sample, each hard deployment bought 225.67 answers and installed 759.66 scalar gains on average. Its fixed-path diagnostic break-even fee was 0.03891. The mirror used the same answers and paid for 1,024 gains. A signed one-gain device pays 0.023 per installation, including the sign route. Two gains cost 0.043. Posterior computation and projection each add 0.001. The one-gain projection can fix its sign during fitting. It won't be feasible if signs must be hardwired in advance. The two-gain posterior result needs no such programmability. The greater raw MSE of the projection relative to the posterior with no purchases (1.42894 versus 1.41982) is smaller than its 0.019 saving.

[Table 1](paper.pdf#page=3) reports all 16 methods. [Development costs](evidence/development.csv) cover four candidate schedules on eight disjoint seeds per tuned model. Both selected no purchases. Their tuning charges per confirmation deployment were 0.026902 for bayes and 0.017402 for project. The separately specified no-purchase controls pay zero tuning. The shared analytical lookup tables use 3,168 array bytes per advertised quality. Setup took 6.25 ms on the primary run. [Issuer CPU](evidence/issue_time.json) covers batched requests, choices, refits and price calculation, excluding the simulator, offline compilation, I/O, serving and scoring. [Development CPU](evidence/dev_time.json) includes scoring. These are single measurements on a shared machine. The simulated prices are assumptions, not measurements of energy or runtime.

**Failures and ties.** Hard lost the joint test on all four laws. Relative to never buying with the same hard refit it lost 0.02070 ± 0.00619 when the bit was uninformative but trusted. At advertised and actual 62% reliability its gain was inconclusive (0.000048 ± 0.003829), and linear and linear_skip tied exactly throughout. Under a compressed score law hard gained 0.01745 ± 0.00649 over abstention. All secondary comparisons are diagnostic. No claim extends to an ongoing drift process, field data, or unconstrained architectures.

## Reproduce

From the repository root use Python 3.12. The receipt and price audit uses the standard library. It recalculates all 64 development and 4,096 confirmation rows from stored MSE and work counts, checks the lock, bands and verdicts, and independently sums rational expected prices. It cannot establish the MSE from predictions without a replay.

```sh
cd research/adaptive_growth/26-mechanism
python -B audit.py
```

Expect nominal hard 1.5008642, bayes_match minus hard −0.0333576, project_skip minus hard −0.0469236 and four defeated joint claims. For a full replay use NumPy 2.3.5 on little-endian Linux and about 50 MB of fresh scratch. There are no data downloads.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -m unittest -v
out="$(mktemp -d)/panel"
python -B experiment.py tune "$out"
python -B experiment.py issue "$out"
cmp evidence/seal.json "$out/seal.json"
python -B experiment.py score "$out"
for f in development.csv lock.json seal.json paired.csv summary.json receipt.json; do
    cmp "evidence/$f" "$out/$f"
done
python -B exhibit.py > "$out/panels.tex"
cmp panels.tex "$out/panels.tex"
```

[Paper source](paper.tex) builds with `tectonic --keep-logs -o "$out" paper.tex` from this directory using Tectonic 0.17.0. The figure uses the registered analytic curves. The table uses the original timing file. Machine timings and PDF metadata are outside byte reproduction.

The [seal](evidence/seal.json) hashes 36 arrays plus the [development lock](evidence/lock.json). Array order is method, seed, installation for choices and prices, with a final two-output axis for gains. Inputs start at seed, installation. Multiply gains by the saved activation signs to obtain every prediction. Only the simulator has the potential diagnostic vector. It gives policy functions erasures on unpaid rows. Hidden signs, amplitudes and service noise are absent from the policy interface. The scorer verifies hashes before creating any service noise. This is a simulated chronology with reproducible seeds, without enforced organizational blinding.

## Checkpoints and scope

The freeze at `142bd4f2` preceded implementation and analytical targets at `ad2a3911`, development lock at `aaa1aa08`, panel seal at `52d34d34` and results at `3cc8213a`. The [score receipt](evidence/receipt.json) includes held-response hashes. The writer replay matched the six deterministic files and all 36 arrays. No tuning changes followed the lock. Independent checking belongs to review.

[Primary sources and distinctions](PROTOCOL.md#sources-and-boundaries) and [derivations](paper.pdf) locate the claim. Expected value of information, cost-aware acquisition and selective parameter sharing are established. The narrow result here is the opposite acquisition decision under two specified refits, together with a fixed-model counterexample at the same information and prices.
