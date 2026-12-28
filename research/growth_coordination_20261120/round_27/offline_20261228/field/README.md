# Four missing busy hours can reverse both Broadway clocks

**Four is the minimum.** On the same 4,175 audit hours in Broadway 2019–20, the allocator loses to the menu on both feedback clocks if the following four missing northbound readings are busy and the other 1,195 missing readings are quiet. The 2,976 measured readings stay fixed. The full-audit gain is **−0.255633086142 nats delayed** and **−0.097650828452 nats prompt**. Positive gain means lower allocator loss.

| Hypothetical busy hour in Seattle | UTC |
| --- | --- |
| 2020-09-04T17:00:00-07:00 | 2020-09-05 00:00 |
| 2020-09-23T17:00:00-07:00 | 2020-09-24 00:00 |
| 2020-10-07T17:00:00-07:00 | 2020-10-08 00:00 |
| 2020-10-19T17:00:00-07:00 | 2020-10-20 00:00 |

The measured-only gains remain +0.177332 and +0.100646 nats respectively. This retrospective sensitivity check establishes a possible completion. It gives no probability that this completion occurred and makes no claim about future performance.

## Certificate of minimality

For each clock, start with its measured gain plus its quiet gains over all missing hours. For each missing hour compute the change in gain from quiet to busy, using the A bit of the released witness states. With exactly *j* missing busy hours, the sum of the *j* smallest changes gives the sharpest decrease from the starting total. Replacing any chosen change with a smaller unchosen change cannot raise that total. This gives the following single-clock lower bounds in nats.

| Missing busy hours | Delayed | Prompt |
| ---: | ---: | ---: |
| 0 | +0.331464289488 | +0.343469461204 |
| 1 | +0.172375970961 | +0.224410408914 |
| 2 | +0.013287652435 | +0.105351356625 |
| 3 | −0.121172716854 | +0.003850264086 |
| 4 | −0.255633086142 | −0.097650828452 |

Every prompt bound through three is strictly positive. Thus no common reversal can use fewer than four busy hours. The four-hour prompt minimizer above attains the delayed minimum too, as checked by summing the individual endpoints anew on the same timestamps. The tie rule chooses earlier physical hours first.

## Reproduce

From the project root with Python 3.12, run the two commands below. They use only the standard library and released files in Git.

```sh
field=research/growth_coordination_20261120/round_27/offline_20261228/field
python3 -B "$field/test_shared_clock.py"
python3 -B "$field/shared_clock.py"
```

The [protocol and input hashes](PROTOCOL.md) were committed before the shared calculation. The [checker](shared_clock.py) matched all 1,199 missing physical hours across clocks. The 455 nonzero changes matched the [committed timestamp digest](../../evaluation/source/verification.json) on each clock. The other 744 hours contributed zero on either label. All 2,400 lower endpoints agreed with the released curves within 3.56 × 10⁻¹⁵ nat, below the 10⁻¹⁰ tolerance. The [tests](test_shared_clock.py) check state decoding and reject a clock shifted by one hour at the daylight saving transition.

The computation sorts the missing hours by timestamp and by increment per clock, and scans the released summaries. It uses the measured subtotals as published in [the field results](../../evaluation/broadway_2019/RESULTS.md). It does not reconstruct individual measured labels or reissue either forecast.
