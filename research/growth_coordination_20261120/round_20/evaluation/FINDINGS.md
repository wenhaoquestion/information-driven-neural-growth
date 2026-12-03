# What the pedestrian counters established

The archive supplied 5,590 northern readings in 5,831 target hours. All were below the busy threshold, including 5,566 readings of exactly zero. The southern counter supplied no usable reading. The administrative outage hid 2,351 otherwise known northbound readings and left 3,239 available to the masked learner. [Source coverage](source/README.md)

The primary pair each chose 581 shifts. Under masked, delayed feedback, their sharp difference in exclusive events was **[0, 129] hits**, and no complete observed pair supplies a realized difference. The schedules reversed direction on 44 shared hours and each selected 94 hours absent from the other plan. The observed-reading tree added 129 southbound slots and retained every southbound slot chosen by the complete-only tree. Northbound changes contribute zero under every admissible completion. May through August contributed the entire possible gain. Completing every naturally unknown reading as quiet gives equal coverage. Other completions give more south-only events on the observed-reading tree’s shifts. The original ordinary-busy schedules had equal coverage under every compatible completion. [Monthly schedules and paired bounds](shift_contrasts.csv)

### Which model changes helped?

| Telemetry | Feedback | Observed tree minus complete tree, full exclusive hits | Same pair, supplied Δ nats | Observed tree minus observed root, supplied Δ nats | Tree minus root, full exclusive hits |
| --- | --- | ---: | ---: | ---: | ---: |
| masked | delayed | [0, 129] | -274.20 | -54.85 | [-4, 26] |
| masked | prompt | [0, 178] | -378.57 | +10.05 | [0, 0] |
| natural | delayed | [0, 138] | -525.23 | -121.78 | [0, 31] |
| natural | prompt | [0, 171] | -688.10 | +4.87 | [-7, 0] |

The masked delayed tree saved 274.20 nats against complete-only growth on the 3,239 supplied readings. The fixed observed-reading stump bank nevertheless saved a further 131.06 nats against that tree. The tree’s exclusive coverage difference against the bank was [-65, 0]. The pooled calendar saved 840.48 nats against the tree here and had the lowest supplied-reading loss on all four branches. Changing the fitting objective alone left the complete-gated partial-fit tree on the same served path as the complete-only tree. With prompt feedback the observed-reading root also improved on its growing counterpart in supplied-reading loss. [Raw score comparisons](coarsened_scores.csv)

Using the same naturally archived readings to score both paths isolates the effect of suppressing telemetry. The masked observed-reading tree lost 26.93 nats under delayed release and 10.75 under prompt release. The complete-only tree issued identical probabilities across scenarios on both clocks. [All same-policy telemetry comparisons](telemetry.csv)

Every accepted split from the fully observed-reading tree lost against its separately fitted unsplit parent on both its used confirmation releases and the first served issue. The gate compared the proposed split with its actual incumbent. Recalibrating that incumbent could therefore explain the gate’s positive evidence. [Matched split and parent comparisons](split_parent.csv) · [Full 15-policy results and costs](RESULTS.md)

Rebuild this interpretation with `python3 -B research/growth_coordination_20261120/round_20/evaluation/public_summary.py` after the outcome and split receipts exist.
