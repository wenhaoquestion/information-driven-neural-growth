# Does a paid record survive retention drift?

[Issue #149](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/149) · Round 011 · Writer theory · Sole independent checker review

Analytic planning precedes outcome tests. Use public primary research,
offline mathematics and released inputs at `82862b189820e440597a250b934ab08bf0d73db7`.
Keep the [two-probe experiment](../137-theory/PROTOCOL.md),
[unaided rule](../101-theory/certificate.csv), [informed late value](../77-theory/README.md),
[protected installation rule](../113-theory/paper.tex) and
[advance](../125-theory/certificate.csv) and [selective](../137-theory/certificate.csv)
shared-rate comparisons. Integrate known laws. No outcome panels,
held data, field inputs, service feedback or simulations.

## What changes

Nature fixes hidden p in {5/8, 7/8}, q in [0,1] within 1/4 of p,
current retention r and historical retention h in [0,1] with
|r − h| ≤ δ before any policy coins. Only the radius δ is known.
Devices are independent given these parameters. Each draws X as
calibration source with probability q and Z otherwise. For service,
retain the calibration draw at that device's rate or redraw once
independently from q. Each triple has fresh independent fair signs
X,Z and copies the source sign with independent flip probability
1/8. Only triples and roles are visible.

Two current ordered probes share the current calibration draw and
use all eight recruitment units. Compare a single offer before the
probes to the same offer just after observing both, before installation.
The earlier decision may depend on private coins only. Pay 0.01
to observe one linked calibration and service pair from the historical
device. Declining reveals nothing from that device. Both classes
may use all available observations to randomize, fit and install.
Choose one input before service signs or install both for 1/2. Charge
1/32 per second read. Check optional and mandatory use. Pay actual
squared errors on 64 requests sharing the current service source.
First reads, fitting, computation and storage carry no extra charge.
Break single ties fairly. Decline payment, installation or extra reads
on ties except for specified mixtures.

Average excess cost above the realized-source oracle over probes,
coins, selection, fees, record and service before maximizing over
admissible p,q,h at each r. Require Wδ(r) ≤ W₀(r) + ε everywhere
using the separately maximized #107 baseline at its exact lambda_prior
and no_history_skip. Measure reduction from max(W₀ − V) to the
smallest feasible max(Wδ − V). Keep #81's informed late V.
Take ε down to zero at fixed δ.

## Decision and controls

* Compare reoptimized timings at δ = 1/4. Include δ = 0, 1 and
  intermediate checks at 1/8 and 2/5. Seek a sharp characterization
  of the radii supporting any gain. If only bounds follow, report
  the gap and seek a smaller positive radius if needed for separation.
* Under both timings, freeze all fits at the unaided working retention
  for each input choice, leaving installation free. Conversely refit
  on both branches with #107 installation on both, and with #107
  unpaid and #117 symmetric paid. These installation controls fix
  single choices and read both when installed.
* One violating population and rate pair defeats feasibility. An
  advance policy attaining the selective bound refutes separation.
  A single failure of the shared-rate policy cannot settle the
  reoptimized question. Preserve ties, nulls and failed alternatives.

## Proof and checks

Use joint distributions of the two rates at the feasible fair mix
as tests against every legal rule. Price the link by its effect on
the conditional service decision. Try adverse historical endpoints
and a movable interior protection contact. Check feasibility of
the test probabilities and all action switches. Derive actual
population dependence and bound continuous extrema. Distinguish
leading equality from exact equality at positive allowances.

Use CPython 3.12 with standard library and one thread. Rebuild
ordered likelihoods and bills, check the shared-rate intervals
and include ε = 0 and small positive purchases. Probe both p
values with feasible q endpoints, midpoints and the feasible fair mix.
Include current endpoints, both informed switches, interior extrema
and neighbors, historical interval endpoints and shared rates.
Challenge protection by overbuying. Target a coefficient gap below
0.000001 at the main radius. Grids alone do not certify a bound.

## Public arithmetic example for independent checking

    Let (R,H) be (0,1/4), (1/2,1/4), (1,3/4) with probabilities
    1/4, 1/2, 1/4. An event E occurs with probability
    (1 + 9 H / 16) / 8 conditional on (R,H). Find the covariance
    of R and H, the probability of E and the mean of R given E.
