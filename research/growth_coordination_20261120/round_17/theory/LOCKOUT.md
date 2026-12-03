# When eight confirmation blocks cost the next useful issue

On a possible strong-signal history, an eight-block coarse review keeps testing the wrong triple while a one-block review switches to the right one. With two-block feedback, the longer review costs **36.6480 expected nats** on fresh inputs at the states actually reached. On a second history, the fitted eight-block rule first installs its candidate on exactly the issue when the 16-block pulse ends. Both examples use the ordinary full-dictionary native head. [Model and timing](../prototype/API.md) · [Executable check](check_lockout.py)

All issue numbers are zero-based and include the 24 warm blocks. The true warm pair is \(A=z_0z_1\), the target triple is \(X=z_0z_1z_2\), and the main-effect coordinate is \(z_3\). Every illustrated input has exogenous sign −1, \(z_3=+1\), and \(A=+1\), giving base logit 0.25 and anchored logit 1.25. Every specified input and label has positive probability under the registered IID law. The examples specify possible histories, not their frequency across study seeds.

## One pending review prevents a better nomination

Let \(W=z_0z_1z_4\). Use 16 rows at each \((X,W)=(-,-),(-,+),(+,-),(+,+)\), with all coordinates except 2 and 4 equal to +1. The table gives successes out of 16 in this order. The true law adds \(-X\) from issue 56 onward.

| Issues | (−,−) | (−,+) | (+,−) | (+,+) |
|---|---:|---:|---:|---:|
| 0–55 | 12 | 12 | 12 | 12 |
| 56 | 16 | 8 | 16 | 8 |
| 57–81 | 16 | 15 | 10 | 8 |

The warm rules commission the correct pair on both clocks. A single atypical block, issue 56, makes \(-0.5W\) the first coarse nomination. All later blocks have signed success counts \(\sum yW=-3\) and \(\sum yX=-13\). For any balanced column \(w\), the gain over the anchored incumbent at coefficient \(d\) is
\[
d\sum yw-32[\psi(1.25+d)+\psi(1.25-d)-2\psi(1.25)],
\qquad \psi(v)=\log(1+e^v).
\]
Thus the wrong half-strength nominee earns **0.116416** nats per block and the right half-strength nominee earns **5.116416**. Eight blocks of the former total only 0.931330, below \(\log10\). While that original review is still open, the newly released four-block history already ranks \(-0.5X\) first on issue 60 under the delayed clock and 59 under the prompt clock. The gate cannot change its nominee in place.

| Delay | H=8 wrong nomination, evidence origins | H=8 next nomination → first service of \(-X\) | H=1 first service of \(-0.5X\), then \(-X\) | H=8 minus H=1 observed loss | H=8 minus H=1 full-cube risk |
|---:|---|---|---|---:|---:|
| 2 | 58, origins 58–65 | 67 → 69 | 62, 64 | +47.6668 | +36.6480 |
| 1 | 57, origins 57–64 | 65 → 66 | 60, 61 | +42.5504 | +32.3952 |

Loss differences sum issues 56–81. Observed loss uses the specified inputs and labels. Full-cube risk sums the serving states' expected losses on an independently drawn 64-row panel under each issue's generating law, integrating the label and all 8,192 feature-and-exogenous-sign cells. This values the two realized state paths. It does not average over alternative review histories.

Accumulation can also help a refit. With fitted amplitudes on these same delayed panels, both heads first serve coefficient −0.588357 on issue 62. The next nominee is −1. Its 1.753167 nats per fresh block miss the one-block threshold but clear the eight-block threshold after two releases. The longer rule serves −1 from issue 65, saving **15.7735** full-cube nats across issues 56–81. Thus the coarse lockout on this history does not establish a horizon ordering for fitted coefficients.

## A successful review first serves after the pulse disappears

Now make all 12 input signs +1 in every case. All triples give the same column on these panels, so lexicographic order picks the true physical tuple \(X\). The registered pulse coefficient is −0.625 on issues 56–71 and zero thereafter. Each block below has 64 valid cases.

**Coarse example.** Use 50 successes through issue 61, 34 on issue 62, 46 on issues 63–70, and 52 thereafter. The half-strength candidate's gain on a block with \(k\) successes is \(64[\psi(1.25)-\psi(0.75)]-0.5k\). Each 46-success block earns **0.363717**. Six releases fall short of the boundary and seven total **2.546018**.

| Delay | Nomination | Last used origin | First service | First issue back at empty | During pulse, cube / observed difference | After pulse through issue 81, cube / observed difference |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 64 | 70 | 72 | 75 | 0 / 0 | +4.4316 / +7.9088 |
| 1 | 63 | 69 | 70 | 73 | −4.3625 / +2.2726 | +1.4772 / +2.6363 |

Both differences are H=8 minus H=1 loss in nats. H=1 retains empty throughout. At delay two the longer rule serves the half correction on three null blocks. Its first review had already issued a shadow for origin 71 when origin 70 settled. Origin 71 would contribute **−2.636283** if appended, but the review had closed at its first crossing. The deletion review also discards its speculative shadow for origin 74. At delay one there is no overlapping shadow on either review. If the stream ends after issue 71, settlement of origin 70 still qualifies the delayed review, with zero future service.

**Fitted example.** Change the counts to 50 through issue 63, 43 on issues 64–70, and 52 thereafter. The delayed H=8 rule opens at 69 with \(d=\log(43/21)-1.25=-0.533322322\). Issues 69–70 earn **3.743040** together. The rule discards origin 71 and first serves its frozen amplitude at 72, after the change back to zero. It later accepts coefficients −0.368991 and +0.216337, first serving them on issues 76 and 79. Delayed fitted H=1 never installs. The delayed fitted H=8 path costs **9.9696 full-cube nats and 15.9066 observed nats** on issues 72–81. At delay one, both fitted heads retain empty throughout this variant.

## What the overlapping shadows cost

Each speculative panel produces 64 original challenger probabilities and writes two 64-entry float64 logit arrays for possible review, **1,024 additional pending bytes**. The native release of a discarded panel records zero evidence evaluations for that review. In the coarse pulse example H=8 issued 10 shadows at delay two, of which two were discarded, versus eight issued and all eight used at delay one. In the fitted pulse example delayed fitted H=8 issued 49 shadows across the scored prefix and discarded three (origins 71, 75, 78), charging 192 discarded prediction rows and 3,072 additional logit bytes on those issues. Prompt fitted H=8 issued 58 shadows, all used. H=1 can issue at most one shadow per review, even on the delayed clock.

The checker independently derives the rounded historical winners and bounded fitted coefficients from the distinct panel sign patterns. It compares every served prediction, shadow correction, review closure, cumulative gain, first effective issue, discarded origin and packet count against the native head for both horizons and clocks. It also checks the truncated terminal case. [Native implementation](../prototype/amplitude_head.py)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_17/theory/check_lockout.py
~~~
