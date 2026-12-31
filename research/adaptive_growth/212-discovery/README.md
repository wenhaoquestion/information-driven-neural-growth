# One receiver across eight rounds

[Paper](sharing.pdf) · [Source](sharing.tex) · [Question #212](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/212) · [Frozen protocol](PROTOCOL.md) · [Exact prices](price.json)

**Fixed and editable wiring tie conditional on buying** when placement
can depend on calibration. Choosing a constant site after the log
already gives this result. With purchase optional at 1/40 the sign of
the editing gain is open. It lies between zero and 0.003089 in full
expected cost, for every nonnegative change price. On 111 a charge of
1/40 per move permits **at most one change** in any optimal purchased
schedule. This is a bound on that conditional decision only.

## Full comparison

All 720 starts and eight ordered logs enter the reduction. Pay 3/16 for
calibration, 1/40 once per purchase even if idle, 1/8 per six-bit register,
1/40 per actual extra bit and 2 per changed input. Include all 24 squared
errors. Commit to eight locations before any service sign, with free
initial placement, a charge y for each consecutive change (also across
requests) and no return fee. The table rounds outwards and conditions
on the indicated hardware choice.

| Control | Fixed | Editable |
| --- | ---: | ---: |
| Decline | [4.932134, 4.999163] | [4.932117, 4.996074] |
| Buy, preselect a site | [4.947752, 5.018415] | [4.947752, 5.018415] |
| Buy, choose constant site after log | [4.947752, 5.018415] | [4.947752, 5.018415] |
| Buy, move freely | [4.945922, 5.015281] | [4.945922, 5.015281] |

The decline intervals also enclose both optional optima at every y.
After purchase an even site on 111 costs at most 6.630357562, below
the best actual change of 5199/784. Other logs already favor retention.
The full editing gain is the smaller of the no-port gap and the positive
part of the purchased bill minus editable decline. See the
[reduction](REDUCTION.md) and paper pp. 2–4. At y = 1/40, equality
requires at least 0.05559261 saved on the two-positive logs relative
to optimal narrow service. Saving 0.08809557 there would suffice.

**Price limits.** Compare to the best stationary choice including decline.
If post-log constant placement strictly beats preselection, the gain
over preselection persists at any price and its residual is below
0.009400. Otherwise the same cutoff applies to both controls. Movement
beyond post-log placement stops giving strict gain by 0.182790 per
change for fixed wiring and by 0.171808 for editable wiring. Both
cutoffs could be zero. Page 4 gives exact formulas in terms of the
conditional minima. No interpolation between two frozen policies is
needed.

## Decisive checks

* [All schedules and storage masks](last.json) give an unrestricted
  two-move retention floor of 6.580755550155 on 111. Add 2/40 and
  compare with the even witness. Three through five changes cost
  more. Plain forwarding removes any opening changes for free.
  The earlier [history calculation](context.json) reached only
  6.580337026158. The [neighbor charge](NEIGHBOR.md) prices a missing
  fresh sign on one path and cancels it on the next. The
  [reverse partition check](challenge.py) verifies the local tables
  and obtains all group floors independently of the six-reference
  recursion, three units of 1e-12 higher.
* The [design](DESIGN.md), [table format](TABLES.md), [programs](policies.json)
  and [search](search.json) were [sealed before replay](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/6da9d0190cf4ee558d5295e99566a9f6d9e2b1f6).
  [Execution](replay.py) uses the earlier two-order target scorer,
  independently of the local fitting objective. It recovers the exact
  [losses, fees and states](replay.json) for 16 programs. The
  [unpruned check](check.py) uses the same phase costs and verifies
  every schedule winner and tie count over 161,243,136 combinations.
* **Within this family**, the best purchased program uses an even site
  for both stationary controls. Free movement saves 0.003135 rounded
  to six decimals. The last tie occurs at
  5037708272981394737/722801061574108774400 per move. Both classes
  still decline at every y. The [price ledger](price.json) keeps all
  eight events including ties, full bounds and the different cutoffs.
  These witnesses do not certify strict movement gains over unrestricted
  stationary programs.

## Inputs and scope

[Prior layouts and programs](../188-discovery/README.md),
[zero-port certificate](../176-discovery/README.md) and
[paid permanent ports](../200-discovery/README.md) supply the controls.
The exact inputs are pinned in [PROTOCOL.md](PROTOCOL.md) and
[INPUTS.md](INPUTS.md). The count-two floor still comes from allowing
all six ports. [Reference credits](BOUNDS.md) and
[fuller conditioning](CONTEXT.md) improved some rows but left the
extremal comparison unresolved. The new narrow count-two witness
lowers the feasible cost from about 7.52585 to 7.51085 or less.

[Venkatakrishnan, Alizadeh and Viswanath, §2.3](https://arxiv.org/pdf/1512.01271#page=3)
schedule circuit configurations and durations with delay.
[Wang, Llorca, Tulino and Javidi, Theorem 1](https://arxiv.org/pdf/1802.06581#page=4)
give a long-run capacity result with reconfiguration penalties. The
finite route here cannot react to realized traffic. These proofs and
synthetic replays cover six sites with explicit information charges.
They leave [#100](../100-discovery/PROTOCOL.md) and prior evidence intact.
Discovery writes and review checks independently.

## Reproduce

Use Bash from this directory with the pinned Git base available,
GNU coreutils, Python 3.12.3 with assertions, NumPy 2.3.5 and Tectonic
0.17.0 for the PDF. This extracts the listed inputs, checks prior
layouts, stationary controls and lower tables, then regenerates the
search seal, execution, bounds, prices and paper in a fresh directory.
Expect both schedule digests to match, all eight events verified and
all byte comparisons to pass.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
base=ed4cd64b0f8bd55830fea51d60e86022c06dfa9e
out=$(mktemp -d)
for spec in PROTOCOL.md INPUTS.md
do
  sed -n '/^~~~text$/,/^~~~$/p' "$spec" | awk 'NF==2 {print $2}' |
  while read -r name
  do
    mkdir -p "$out/prior/$(dirname "$name")"
    git show "$base:research/adaptive_growth/$name" > "$out/prior/$name"
  done
  sed -n '/^~~~text$/,/^~~~$/p' "$spec" | awk 'NF==2' | (cd "$out/prior" && sha256sum --quiet -c -)
done
cp *.py *.md *.sha256 search.json policies.json sharing.tex "$out/"
(
  cd "$out"
  sha256sum -c seal.sha256
  mkdir layouts earlier paid
  cp prior/88-discovery/{layouts.py,bills.json} layouts/
  (cd layouts && python3 -B layouts.py)
  cmp layouts/layouts.json prior/88-discovery/layouts.json
  cp prior/188-discovery/{*.md,*.py,plans.json,search.json,seal.sha256} earlier/
  cp -r prior earlier/
  (cd earlier && sha256sum -c --quiet seal.sha256 && python3 -B replay.py && python3 -B verify.py)
  cmp earlier/replay.json prior/188-discovery/replay.json
  cmp earlier/bounds.json prior/188-discovery/bounds.json
  cp prior/200-discovery/{*.py,paths.json,detour.json,side.json} paid/
  cp -r prior paid/
  (cd paid && python3 -B audit.py)
  python3 -B search.py
  sha256sum -c seal.sha256
  python3 -B replay.py
  python3 -B floors.py
  python3 -B context.py
  python3 -B last.py
  python3 -B challenge.py
  python3 -B price.py
  python3 -B check.py
)
for f in replay.json floors.json context.json last.json price.json
do
  cmp "$f" "$out/$f"
done
(cd "$out" && SOURCE_DATE_EPOCH=1798588800 tectonic sharing.tex)
cmp sharing.pdf "$out/sharing.pdf"
~~~
