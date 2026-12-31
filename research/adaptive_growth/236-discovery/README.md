# Should calibration stop?

[Paper](stop.pdf) · [Source](stop.tex) · [Protocol](PROTOCOL.md) · [Exact bills and all stopping rules](stop.json) · [Issue #236](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/236)

**Every optimum buys all three readings.** Both classes reach the
literal public log 111 with probability 7/32. Either can start on
012345 or 014523. On the former, every editable optimum changes
three inputs on 111 alone. On the latter the change occurs on
000 alone. The two starts tie. No optimal stopping action ties.

Each class chooses its starting permutation before any reading.
Each may stop before paying the next 1/16 and may lease a mobile
three-bit receiver after stopping for 1/40. Even with those options
the [mandatory-three comparison](../224-discovery/README.md) holds
unchanged. The gain from allowing rewiring lies between **0.00001728
and 0.003089**. The individual cost intervals overlap. Subtract
only after cancelling the shared optimal service on mixed logs.

## Why pay after 11?

On start 012345, stopping then gives odds 9 to 1 for the other
order. The table prices decisions from that point, omitting past
readings. Every lease fee, move, register, extra bit and squared
error remains in the objective.

| Choice | Bound on remaining cost |
| --- | ---: |
| Stop and actually change the layout | ≥ 7.71 |
| Stop and keep it, declining the lease | ≥ 6.969166234125 |
| Stop and use a stationary lease | ≥ 6.972663672625 |
| Stop and use a moving lease | ≥ 6.991070107875 |
| Buy the final reading and use released fixed programs | ≤ 6.967601 |
| Buy it and change only on 111 | ≤ 6.957717 |

The fixed comparison clears the stop floor by more than 0.001566.
Scaling earlier prices alone gave only 6.950213688. When an even
site has no register, a single relay can be the only way to bring
two particular signs to a later prediction. The [new bound](PAIR.md)
prices its current use and the future loss together. The
[certificate](relay.json) covers every allocation. A second
[implementation](audit.py) checks the 2,664 phase costs and all
routes. [Check notes](CHECKS.md) include a failed test and its repair.

## What changes under a common rule?

The [layout calculation](layouts.json) covers all 720 starts, 64
storage masks and each actual change at all seven posteriors. With
zero readings either class can choose the final layout immediately.
They tie in [13053/2048, 27/4]. Requiring three gives the same
optima as letting either class optimize independently.

Among all 26 distinct deterministic common trees, ten give equality
and eight give a strict gain. For the last eight the interval still
includes zero. These buy the third reading on one agreeing pair
and stop at the other agreeing pair. [Page 8](stop.pdf#page=8)
gives an exact condition for strict saving. All eight are strictly
suboptimal. The exact terminal coding optima remain unknown.

The stopping argument uses the comparison in
[Novikov, Theorem 3](https://arxiv.org/pdf/0812.0159#page=9)
and is related to [Cheng and Huan, Theorem 3.1](https://arxiv.org/pdf/2509.21734#page=6).
The new work bounds service after each stop. This finite offline
result preserves [#100](../100-discovery/README.md) and all
released evidence. It gives no field or prospective conclusion.

## Reproduce

Run in Bash from this directory in a checkout containing the pinned
base. Use Python 3.12.3 with assertions enabled, NumPy 2.3.5, Git,
GNU patch, coreutils and optionally Tectonic 0.17.0 for the last two
commands. The script checks the [input hashes](INPUTS.md), replays
the sealed programs on both orders and checks the previous price
calculation. It takes the [narrow exclusion](../176-discovery/README.md)
and [mandatory lease certificate](../224-discovery/README.md) as
published results. All new phase tables are recomputed twice. No
optimization solver is required. For a short check of just the
decisions, use the same extraction through the input hash check,
copy stop.py, layouts.py, layouts.json and relay.json into the
fresh directory, run python3 -B stop.py there and compare stop.json.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
base=a9ea488ac691dfdd5d68ac652055cb60bb198803
out=$(mktemp -d)
sed -n '/^~~~text$/,/^~~~$/p' INPUTS.md | awk 'NF==2 {print $2}' |
while read -r name
do
  mkdir -p "$out/prior/$(dirname "$name")"
  git show "$base:research/adaptive_growth/$name" > "$out/prior/$name"
done
sed -n '/^~~~text$/,/^~~~$/p' INPUTS.md | awk 'NF==2' | (cd "$out/prior" && sha256sum --quiet -c -)
cp *.py stop.tex prices.json posterior.patch "$out/"
(
  cd "$out"
  mkdir control paid mobile lease
  cp prior/188-discovery/{verify.py,replay.json,search.json,plans.json} control/
  cp prior/200-discovery/{*.py,paths.json,detour.json,side.json} paid/
  cp prior/212-discovery/{*.py,*.md,*.sha256,*.json} mobile/
  cp prior/224-discovery/{bills.py,proof.json,routes.json} lease/
  for part in control paid mobile lease
  do
    cp -r prior "$part/"
  done
  (cd control && python3 -B verify.py)
  cmp control/bounds.json prior/188-discovery/bounds.json
  (cd paid && python3 -B audit.py)
  (cd mobile && sha256sum -c seal.sha256 && python3 -B replay.py && python3 -B price.py)
  cmp mobile/replay.json prior/212-discovery/replay.json
  cmp mobile/price.json prior/212-discovery/price.json
  (cd lease && python3 -B bills.py)
  cmp lease/bills.json prior/224-discovery/bills.json
  cp prior/200-discovery/paths.py scaled_paths.py
  cp prior/200-discovery/audit.py scaled_audit.py
  cp prior/224-discovery/groups.py grouped.py
  cp prior/224-discovery/verify.py cross.py
  patch --batch -p0 --fuzz=0 < posterior.patch
  python3 -B layouts.py
  python3 -B relay.py
  python3 -B audit.py
  python3 -B stop.py
)
for name in layouts.json relay.json stop.json
do
  cmp "$name" "$out/$name"
done
(cd "$out" && SOURCE_DATE_EPOCH=1798588800 tectonic stop.tex)
cmp stop.pdf "$out/stop.pdf"
~~~
