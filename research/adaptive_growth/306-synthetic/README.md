# An extra pilot moves creation earlier

[Issue #306](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/306) · [Protocol](PROTOCOL.md) · [Sealed decisions](policies.json) · [Paired bills](results.txt) · [Proof](PROOF.md) · [Second search](verification.txt)

**Selective sensing eliminates delayed creation and increases the value of flexible width.** After conflicting votes, Adaptive pays 1/64 to retest the task voting negative. Confirmation triggers immediate creation. A contradiction rules out creation even if both regular votes later repeat. After agreement it skips the extra pilot and stays at one slot. A learner required to choose its purchase before the first votes always chooses skip.

The strongest fixed width, One, also benefits from buying evidence. Its gap to Adaptive grows from 806875/27665629184 to **16399565/6916407296**. Both fixed widths lose strictly on total cost. Evidence alone cannot replace the option to create in this experiment.

## Comparison on the same draws

The two tasks each give a noisy vote about which input direction matters. The learner gets one update per round. It may pay 687275/13508608 per slot and task to substitute the response on the opposite input. A new slot costs 1/64 plus 1/32 each remaining round and leaves the update free. All classes keep the same regular pilots, free masks and replay. The objective includes four equally weighted squared errors and all charges.

| Class | No purchase | Fixed purchase rule | Selective purchase | Selective minus Adaptive |
| --- | ---: | ---: | ---: | ---: |
| One | 0.351670 | 0.351670 | 0.350933 | 16399565/6916407296 |
| Resident | 0.397312 | 0.397312 | 0.397312 | 2697432539/55331258368 |
| Commit | 0.351670 | 0.351670 | 0.350933 | 16399565/6916407296 |
| Early | 0.387649 | 0.387649 | 0.387649 | 2162777269/55331258368 |
| Late | 0.379162 | 0.379162 | 0.376970 | 196483427/6916407296 |
| Wait | 0.351641 | 0.351641 | 0.350904 | 64791385/27665629184 |
| Adaptive | 0.351641 | 0.351641 | **0.348562** | 0 |

Totals are rounded to six places. The [itemized bills](results.txt) use exact fractions. Adaptive costs 2432092657/6916407296 without purchase and under the fixed rule. Its gaps to One, Resident and Commit in **each** of those regimes are respectively 806875/27665629184, 315880095/6916407296 and 806875/27665629184. Forcing a fixed buy on either task raises its cost to 19618231053/55331258368. Selective purchase lowers it to 19286349477/55331258368.

- **No purchase.** At the [two-policy crossing](../304-scheduler/EVIDENCE.md#when-creation-first-pays), continuing with One or creating immediately on conflict costs 3293661/8388608 conditional on conflict. Wait substitutes once, then creates only on a repeated conflict. The last decision saves 1291/13508608 there. Multiplying by the event probability $625/2048$ recovers the overall gap. Adaptive ties Wait. The tie between the two losing options does not make optimal timing ambiguous.
- **Advance choices.** Commit chooses never in all three regimes. Resident chooses preload (4,1,3,3) in quarters, tied with (1,4,3,3). All selected contracts leave signs unreserved and never install. Resident and Early always skip. With selective sensing, One, Commit, Wait and Late buy only on conflict and either task ties there. The frozen order selects A. Only Adaptive strictly prefers the negative task on both conflicts.
- **Error alone changes the ranking.** Selective One has lower squared error than Adaptive (0.204903 versus 0.206223). Both pay 1/128 on average for pilots. One uses 3025/4096 expected opposite evaluations against 175/4096 for Adaptive. The resulting fee savings cover Adaptive's higher error, writes, creation and occupancy.

## Which histories change?

The table gives Adaptive's full conditional bill, retaining the original advance decisions. A prefix records the first pair and then the purchase and answer. All rows integrate over the second regular pair.

| Prefix | Decision | Cost | Immediate creation minus waiting |
| --- | --- | ---: | ---: |
| `++0.`, `--0.` | Skip, keep one throughout | 1303193/4194304 | 301815/4194304 |
| `+-0.`, `-+0.` | No purchase control, wait | 2715220057/6916407296 | 806875/13832814592 |
| `+-B-`, `-+A-` | Negative confirmed, create now | 505657/1310720 | −12958277/2161377280 |
| `+-B+`, `-+A+` | Negative contradicted, keep one throughout | 336029217/864550912 | 20237705/432275456 |

On conflict the conditional costs **before the answer**, including the purchase fee where applicable, are 10690488449/27665629184 for retesting the negative vote, 10820071219/27665629184 for retesting the positive vote and 2715220057/6916407296 for skipping. All inequalities are strict. The [second search](verification.txt) checks all optimal unreserved Wait openings, including tied tuples. None of the last creation comparisons tie.

| No purchase → selective | Event | Probability over all draws |
| --- | --- | ---: |
| Delayed → immediate | Regular conflict repeats, extra vote confirms | 1075/4096 |
| Delayed → no creation | Regular conflict repeats, extra vote contradicts | 175/4096 |
| No creation → immediate | First conflict changes, extra vote confirms | 525/4096 |
| No creation → no creation | All other draws | 2321/4096 |

For instance, on regular votes `+-` then `+-`, a positive extra B vote prevents creation. The no-purchase learner never sees that answer. A first conflict has probability $1/2$. With $r=25/32$, the repeated conflict with an extra confirmation has mass $r^2(43/50)/2$. After contradiction the retested task is neutral, so the repeated conflict with contradiction has mass $(1-r)r/4$. Overall creation rises from $625/2048$ to $25/64$. The [paired check](accounting.txt) verifies every transition.

## Why retest the negative task?

The inherited slot responds to positive inputs. On `+-`, immediate creation keeps that slot and writes the clone. Its first predictions have coefficients (9,4) on A and (3,12) on B in sixteenths for the positive and negative input halves. Waiting rewrites the original slot and substitutes on B, yielding (12,3) and (3,12). Confirming the positive vote makes the first strategy's weaker positive response more expensive.

After **either** confirmation, Early and Wait both write twice. Early pays 85/2048 more for creation and occupied periods, saving exactly one opposite evaluation. Wait's conditional squared error is 24331/131072 in both cases. Early's is 247737/1310720 after negative confirmation and 128121/655360 after positive confirmation. Adding the fee difference makes Early strictly cheaper in the former case and **more** expensive by 266617/540344320 in the latter. After either contradiction Wait ties One and beats Early. The [calculation](accounting.py) checks both task orders.

This result is specific to the [synthetic law and prices](PROTOCOL.md), including the inherited orientation, tuple grid, free policy computation and single shared update. It gives no estimate for a trained network or field deployment. The distinction between choosing whether to sample and choosing the experiment follows [Naghshvar and Javidi](https://arxiv.org/abs/1211.2291). The downstream decision criterion connects to [Wan et al.](https://arxiv.org/abs/2602.05340). Here both experiments have identical confirmation probabilities, yet they differ in value for a permanent slot decision.

## Reproduce

[Freeze](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/02096adc03c019cf8514b305fc76d0de7f64e332) · [Decision seal](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/3c62a172723ed0944209d9b099a0edfef5b7d1da) · [First replay](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/c49a09623cfc7a0afe33707a782bf34b1bc0928e)

Use Bash from a full checkout with Python 3.12 and assertions enabled. Only fitting uses NumPy (tested with 2.3.5). No randomness or external service is needed.

```bash
set -euo pipefail
cd research/adaptive_growth
sha256sum --quiet -c 306-synthetic/inputs.sha256
cd 306-synthetic
python3 -B example.py
python3 -B fit.py | cmp - policies.json
python3 -B replay.py | diff -u results.txt -
python3 -B verify.py | diff -u verification.txt -
python3 -B accounting.py | diff -u accounting.txt -
```

Seal SHA-256 `5d23b8c1210b727a3e8cd7542ab9219c27325e90058763df9221f4fbe84e723f`. [Replay](replay.py) prints the overall bills, purchase alternatives, every reached prefix and the timing comparisons. The [second optimizer](verify.py) checks 220 conditional optima and all 81 selective maps for every eligible advance choice. A separate public arithmetic check agreed with [local enumeration](example.py) on seven predictive probabilities. It did not test the policy results.
