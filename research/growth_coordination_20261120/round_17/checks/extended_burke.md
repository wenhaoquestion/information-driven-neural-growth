# Could more releases confirm the frozen Burke–Gilman nominees?

Extending confirmation from one to eight releases added **two upper crossings under delayed release and one under prompt release** on the settled 2025 labels. All three decisions arrived before a later forecast issue. Under delayed release, the April nominee could first have served in December and the July nominee in October. Under prompt release, the June nominee could first have served in September. **Only the prompt August acceptance was robust to every completion of missing labels**. Its first release already cleared the threshold. [Frozen R16 nominees](../../round_16/checks/amplitude_replay.json) · [Per-release results](extended_burke.json)

Each of the 12 original monthly nominees on each clock starts its own hypothetical review against the empty residual. Its triple and full-precision coefficient stay fixed as both forecasts receive each successive month's original seasonal base. The gain is empty log loss minus nominee log loss. The first cumulative gain at or above $\ln 10$ accepts, and the first at or below $-\ln 10$ rejects. A review *holds* if it completes its horizon without either crossing. It is *censored* if the archive ends before it reaches a crossing or the requested horizon.

| Clock | Horizon | Starts with full horizon available | Full horizon releasable before a later issue | Accept | Reject | Hold | Censored | Acceptances with a later issue |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Delayed | 1 | 12 | 10 | 0 | 2 | 10 | 0 | 0 |
| Delayed | 8 | 5 | 3 | 2 | 5 | 1 | 4 | 2 |
| Prompt | 1 | 12 | 11 | 2 | 2 | 8 | 0 | 2 |
| Prompt | 8 | 5 | 4 | 3 | 4 | 3 | 2 | 3 |

Availability counts describe the issue calendar irrespective of whether a threshold was reached early. All 12 starts enter the disposition counts. With eight releases, five delayed reviews and three prompt reviews ended at a terminal receipt. None was an upper crossing. The delayed runs used 41 evidence panels across overlapping starts and would have issued 48 shadow panels if each review started in isolation. Seven shadows had already been issued when an earlier release closed their review. The prompt runs used 38 evidence panels and had no such extra shadows. These overlapping counts cannot be added into a single deployed review queue. [Issue and settlement receipts](../../round_16/evaluation/execution_receipt.json)

## First dispositions on known labels

For H=8, the number in parentheses counts releases used from that start. The final column for each clock names the original forecast issue immediately following release of that evidence. “Terminal” means the receipt arrived after the final 2025 issue. An issue following a rejection or hold is a calendar opportunity only. The nominee could serve there only following an acceptance.

| Nominee start | Delayed H=1 | Delayed H=8 | Following issue | Prompt H=1 | Prompt H=8 | Following issue |
|---|---|---|---|---|---|---|
| Jan | Hold | Reject (3) | May | Hold | Reject (2) | Mar |
| Feb | Hold | Reject (2) | May | Hold | Reject (2) | Apr |
| Mar | Hold | Reject (2) | Jun | Hold | Hold (8) | Nov |
| Apr | Hold | **Accept (7)** | **Dec** | Hold | Hold (8) | Dec |
| May | Hold | Hold (8) | Terminal | Hold | Hold (8) | Terminal |
| Jun | Hold | Censored (7) | Terminal | Hold | **Accept (3)** | **Sep** |
| Jul | Hold | **Accept (2)** | **Oct** | **Accept** | **Accept (1)** | **Aug** |
| Aug | Hold | Censored (5) | Terminal | **Accept** | **Accept (1)** | **Sep** |
| Sep | Reject | Reject (1) | Nov | Reject | Reject (1) | Oct |
| Oct | Reject | Reject (1) | Dec | Reject | Reject (1) | Nov |
| Nov | Hold | Censored (2) | Terminal | Hold | Censored (2) | Terminal |
| Dec | Hold | Censored (1) | Terminal | Hold | Censored (1) | Terminal |

The two delayed upper crossings were +2.505 nats for April's nominee through October and +2.672 for July's nominee through August. The three prompt upper crossings were +3.420 for June's nominee through August, +3.155 for July on its own panel and +2.366 for August on its own panel. July and August 2025 supply overlapping evidence across these comparisons. Each nominee remains tied to its own start, including when a different hypothetical review could start service in the same month. [Exact gains and earliest service issue](extended_burke.json)

## What missing outcomes could change

| Clock / horizon | Robust accept | Robust reject | Robust survival to horizon or archive end | Ambiguous first disposition | Some completion permits acceptance | Some completion permits acceptance before a later issue |
|---|---:|---:|---:|---:|---:|---:|
| Delayed / 1 | 0 | 2 | 4 | 6 | 6 | 5 |
| Delayed / 8 | 0 | 2 | 0 | 10 | 10 | 7 |
| Prompt / 1 | 1 | 2 | 3 | 6 | 7 | 6 |
| Prompt / 8 | 1 | 3 | 0 | 8 | 9 | 7 |

In the eight-release analysis, September and October nominees were robust rejections under either clock. The prompt January nominee also rejected under every completion, after the fully settled January and February issues. The prompt August nominee was the one robust acceptance on both horizons and could have served starting in September. Every other H=8 start permits at least two different dispositions. Missing completions are varied separately for each nominee's review. Outcomes shared across reviews can constrain which combinations are possible simultaneously.

For an individual direction-hour let $q$ be its original base probability and $u=\beta x$ its frozen signed shift. The gain for outcome $y$ is $yu-\log(1+q(\exp u-1))$. Its two possible values differ by $|\beta|$. The data adapter sums the known gains, missing-row minimum gains and missing-row counts separately for each fresh evidence block. The first-crossing solver tracks the surviving integer counts of upper missing contributions, removing paths as soon as either barrier is reached. Its exact attainable first-release sets are saved in the ledger. Independent checks reproduced each original one-month known gain and both one-month bounds within $10^{-9}$ nats, verified the true release issue or terminal receipt, and traced three feasible missing-label completions against the solver for every fixed nominee. [Scoring code](extended_burke.py) · [First-crossing method](first_crossing.md) · [Solver](first_crossing.py)

Reproduce with `python3 -B extended_burke.py` in this directory. This exploratory study uses the R16 Burke–Gilman archive and its predetermined continuous nominees. Its crossings give potential confirmation opportunities without estimating how a deployed sequence of installations would perform.
