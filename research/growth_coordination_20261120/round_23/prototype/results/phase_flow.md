# Which decisions affected the later subgroup phase?

Each cell sums actual switch contributions across all its origin and target blocks within a seed, then averages the 24 seeds. The two axes refer to different times. A decision made under common drift may earn most of its gain after subgroup drift begins. The intervals use paired seed standard errors.

| Original prefix | Switch decision phase | Target phase | Held contribution | Expected contribution |
|---|---|---|---:|---:|
| G_prefix | stable | stable | +0.18 [-0.09, +0.46] | +0.06 [-0.11, +0.22] |
| G_prefix | stable | phase_one | -0.88 [-2.28, +0.52] | -0.43 [-1.40, +0.53] |
| G_prefix | stable | phase_two | -0.99 [-2.39, +0.41] | -1.46 [-3.84, +0.91] |
| G_prefix | phase_one | phase_one | +2.73 [-0.28, +5.74] | +3.03 [+1.03, +5.04] |
| G_prefix | phase_one | phase_two | +12.01 [+5.02, +19.00] | +12.76 [+5.56, +19.96] |
| G_prefix | phase_two | phase_two | +1.21 [-0.42, +2.83] | +0.81 [-0.47, +2.09] |
| U_prefix | stable | stable | +0.18 [-0.09, +0.46] | +0.06 [-0.11, +0.22] |
| U_prefix | stable | phase_one | +0.17 [-0.73, +1.07] | +0.73 [-0.79, +2.25] |
| U_prefix | stable | phase_two | +0.22 [-0.10, +0.55] | +0.34 [-0.17, +0.86] |
| U_prefix | phase_one | phase_one | +1.68 [-1.34, +4.70] | +1.87 [-0.48, +4.22] |
| U_prefix | phase_one | phase_two | +11.70 [+4.18, +19.23] | +11.30 [+4.25, +18.34] |
| U_prefix | phase_two | phase_two | +0.30 [-4.01, +4.61] | +0.47 [-3.83, +4.77] |

[Seed-level contributions](phase_flow_seeds.csv) · [Both clocks, controls and near/later intervals](phase_flow_intervals.csv)
