# Three registered allocation stress panels

Each panel contains 64 intended cases with bank probability 0.5 and a six-hour budget of 0.292741 nats. Gains below are bank loss minus policy loss, summed over the whole panel. The all-zero and all-one columns price two possible label vectors; the true column averages losses with the predeclared generating probabilities. All costs use the actual issued floats.

## Near uniform

| Policy | Top-six risk | Largest hourly risk | Self-valued loss | True expected loss | True gain | All-zero gain | All-one gain | Median CPU µs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| bank | 0.000000 | 0.000000 | 44.361420 | 44.361420 | 0.000000 | -0.000000 | -0.000000 | — |
| grown | 5.063820 | 0.843970 | 33.436071 | 33.436071 | 10.925348 | -12.506132 | -12.317480 | — |
| uniform | 0.165108 | 0.027518 | 43.404727 | 43.404727 | 0.956693 | -0.026387 | -0.020287 | 357.5 |
| casewise | 0.292741 | 0.048790 | 42.704756 | 42.704756 | 1.656663 | -0.072645 | -0.072645 | 364.5 |
| common_hour | 0.292741 | 0.048790 | 42.713082 | 42.713082 | 1.648337 | -0.077241 | -0.066524 | 377.5 |
| common_subset | 0.292741 | 0.048790 | 42.713082 | 42.713082 | 1.648337 | -0.077241 | -0.066524 | 558.5 |
| menu | 0.292741 | 0.048790 | 42.704756 | 42.704756 | 1.656663 | -0.072645 | -0.072645 | 1227.5 |
| allocator | 0.292741 | 0.048790 | 42.704756 | 42.704756 | 1.656663 | -0.072645 | -0.072645 | 1838.0 |
| forced_general | 0.292741 | 0.048790 | 42.704756 | 42.704756 | 1.656663 | -0.072645 | -0.072645 | 4308.5 |
| oracle | 0.292741 | 0.048790 | 42.704756 | 42.704756 | 1.656663 | -0.072645 | -0.072645 | 1841.5 |

The menu chose casewise. Default allocation used equal_cap in 1843.6 µs median elapsed, and forcing the general procedure used 4344.4 µs. Their self-valued losses differ by 0 nats. The independently bounded default and oracle excesses are at most 3.82e-15 and 3.82e-15 nats per issue.

## Rare aligned

| Policy | Top-six risk | Largest hourly risk | Self-valued loss | True expected loss | True gain | All-zero gain | All-one gain | Median CPU µs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| bank | 0.000000 | 0.000000 | 44.361420 | 44.361420 | 0.000000 | -0.000000 | -0.000000 | — |
| grown | 4.968024 | 4.605170 | 43.545275 | 43.545275 | 0.816144 | -9.177124 | 4.950629 | — |
| uniform | 0.064985 | 0.048290 | 44.301476 | 44.301476 | 0.059944 | -0.258641 | 0.255716 | 199.5 |
| casewise | 0.292741 | 0.048790 | 44.176727 | 44.176727 | 0.184693 | -3.122571 | 2.977281 | 209.5 |
| common_hour | 0.065654 | 0.048790 | 44.300885 | 44.300885 | 0.060535 | -0.261269 | 0.258285 | 215.0 |
| common_subset | 0.292741 | 0.221889 | 44.126134 | 44.126134 | 0.235285 | -1.114621 | 1.061743 | 284.5 |
| menu | 0.292741 | 0.221889 | 44.126134 | 44.126134 | 0.235285 | -1.114621 | 1.061743 | 834.5 |
| allocator | 0.292741 | 0.212370 | 44.125967 | 44.125967 | 0.235453 | -1.225040 | 1.171724 | 3581.0 |
| forced_general | 0.292741 | 0.212370 | 44.125967 | 44.125967 | 0.235453 | -1.225040 | 1.171724 | 3497.0 |
| oracle | 0.292741 | 0.212370 | 44.125967 | 44.125967 | 0.235453 | -1.225040 | 1.171724 | 3626.0 |

The menu chose common_subset. Default allocation used general in 3621.4 µs median elapsed, and forcing the general procedure used 3498.8 µs. Their self-valued losses differ by 0 nats. The independently bounded default and oracle excesses are at most 3.88e-16 and 3.88e-16 nats per issue.

## Rare reversed

| Policy | Top-six risk | Largest hourly risk | Self-valued loss | True expected loss | True gain | All-zero gain | All-one gain | Median CPU µs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| bank | 0.000000 | 0.000000 | 44.361420 | 44.361420 | 0.000000 | -0.000000 | -0.000000 | — |
| grown | 4.968024 | 4.605170 | 43.545275 | 49.404058 | -5.042639 | -9.177124 | 4.950629 | — |
| uniform | 0.064985 | 0.048290 | 44.301476 | 44.424288 | -0.062869 | -0.258641 | 0.255716 | 193.5 |
| casewise | 0.292741 | 0.048790 | 44.176727 | 44.691402 | -0.329982 | -3.122571 | 2.977281 | 202.0 |
| common_hour | 0.065654 | 0.048790 | 44.300885 | 44.424939 | -0.063519 | -0.261269 | 0.258285 | 211.0 |
| common_subset | 0.292741 | 0.221889 | 44.126134 | 44.649583 | -0.288164 | -1.114621 | 1.061743 | 279.0 |
| menu | 0.292741 | 0.221889 | 44.126134 | 44.649583 | -0.288164 | -1.114621 | 1.061743 | 802.5 |
| allocator | 0.292741 | 0.212370 | 44.125967 | 44.650189 | -0.288770 | -1.225040 | 1.171724 | 3396.5 |
| forced_general | 0.292741 | 0.212370 | 44.125967 | 44.650189 | -0.288770 | -1.225040 | 1.171724 | 3405.5 |
| oracle | 0.000000 | 0.000000 | 44.361420 | 44.361420 | 0.000000 | -0.000000 | -0.000000 | 385.0 |

The menu chose common_subset. Default allocation used general in 3398.0 µs median elapsed, and forcing the general procedure used 3411.7 µs. Their self-valued losses differ by 0 nats. The independently bounded default and oracle excesses are at most 3.88e-16 and 0 nats per issue.

The benchmark warms every implementation once and records twelve interleaved calls per policy, alternating order on successive repetitions. Costs include the native joint lift, repair and certificate. Each objective uses all 64 intended rows; these fixtures are analytic examples. [Full precision and repair costs](stress.json) · [Registered inputs](allocator_fixture.json)
