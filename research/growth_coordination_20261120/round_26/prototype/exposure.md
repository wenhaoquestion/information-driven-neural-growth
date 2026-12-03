# How much native growth was available and served?

Each row pools 24 original seeds over their 192 scored issues. The exposure table uses the original measured held hours. A changed hour has different bank and fully grown forecasts. Full or partial retention compares the printed forecast with those two original endpoints. Positive gain favors the served policy over its bank. The sharp sum is the greatest possible total excess loss over these same held hours, allowing either label independently.

| Stratum | Policy | Held hours | Native changed | Full / partial / none | Raw bank gain | Issued bank gain | Expected gain | Sharp harm sum | Observed harmed hours |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| band / 2 | uniform | 73,853 | 58,031 | 0 / 58031 / 0 | 5906.05 | 518.27 | 522.00 | 1368.27 | 11,401 |
| band / 2 | casewise | 73,853 | 58,031 | 269 / 57762 / 0 | 5906.05 | 1091.23 | 1094.37 | 2827.34 | 11,401 |
| band / 2 | common_hour | 73,853 | 58,031 | 0 / 58031 / 0 | 5906.05 | 820.36 | 825.41 | 2229.09 | 11,401 |
| band / 2 | common_subset | 73,853 | 58,031 | 0 / 58031 / 0 | 5906.05 | 820.58 | 825.32 | 2233.66 | 11,401 |
| band / 1 | uniform | 73,853 | 57,050 | 0 / 57050 / 0 | 6016.49 | 540.39 | 542.49 | 1410.41 | 10,939 |
| band / 1 | casewise | 73,853 | 57,050 | 321 / 56729 / 0 | 6016.49 | 1093.40 | 1096.15 | 2777.47 | 10,939 |
| band / 1 | common_hour | 73,853 | 57,050 | 0 / 57050 / 0 | 6016.49 | 835.20 | 837.74 | 2257.84 | 10,939 |
| band / 1 | common_subset | 73,853 | 57,050 | 0 / 57050 / 0 | 6016.49 | 835.23 | 837.74 | 2257.94 | 10,939 |
| threshold / 2 | uniform | 73,853 | 7,662 | 0 / 7662 / 0 | -63.76 | -0.32 | -0.39 | 41.01 | 3,951 |
| threshold / 2 | casewise | 73,853 | 7,662 | 2212 / 5450 / 0 | -63.76 | -8.58 | -11.59 | 345.04 | 3,951 |
| threshold / 2 | common_hour | 73,853 | 7,662 | 0 / 7662 / 0 | -63.76 | -3.98 | -3.83 | 208.34 | 3,951 |
| threshold / 2 | common_subset | 73,853 | 7,662 | 0 / 7662 / 0 | -63.76 | -3.96 | -3.90 | 213.56 | 3,951 |
| stationary / 2 | uniform | 73,853 | 2,868 | 0 / 2868 / 0 | -28.40 | -0.07 | -0.09 | 16.87 | 1,434 |
| stationary / 2 | casewise | 73,853 | 2,868 | 0 / 2868 / 0 | -28.40 | -3.41 | -3.31 | 139.93 | 1,434 |
| stationary / 2 | common_hour | 73,853 | 2,868 | 0 / 2868 / 0 | -28.40 | -2.42 | -2.18 | 105.81 | 1,434 |
| stationary / 2 | common_subset | 73,853 | 2,868 | 0 / 2868 / 0 | -28.40 | -2.43 | -2.19 | 106.10 | 1,434 |

## Measured losses and the sharp issue bound

Adverse seeds have positive total excess greater than 1e-8 nats. Adverse issues have positive excess greater than 1e-12 nats. Each maximum below refers to one original measured held set; the sharp bound is for that issue and the exact same hours. A zero maximum means no observed held issue had positive excess.

| Stratum | Policy | Adverse / tied / beneficial seeds | Adverse issues / all | Largest observed excess | Sharp bound on that set | Seed / issue / held | Sets below K |
|---|---|---:|---:|---:|---:|---|---:|
| band / 2 | uniform | 0 / 0 / 24 | 185 / 4608 | 0.0955 | 0.5276 | 92513 / 145 / 20 | 0 |
| band / 2 | casewise | 0 / 0 / 24 | 180 / 4608 | 0.5427 | 0.9047 | 92500 / 71 / 19 | 0 |
| band / 2 | common_hour | 0 / 0 / 24 | 191 / 4608 | 0.3190 | 0.6487 | 92500 / 45 / 17 | 0 |
| band / 2 | common_subset | 0 / 0 / 24 | 191 / 4608 | 0.3195 | 0.6498 | 92500 / 45 / 17 | 0 |
| band / 1 | uniform | 0 / 0 / 24 | 186 / 4608 | 0.1359 | 0.4369 | 92506 / 131 / 14 | 0 |
| band / 1 | casewise | 1 / 0 / 23 | 184 / 4608 | 0.6035 | 1.2685 | 92502 / 52 / 26 | 0 |
| band / 1 | common_hour | 0 / 0 / 24 | 191 / 4608 | 0.4900 | 0.9587 | 92502 / 52 / 26 | 0 |
| band / 1 | common_subset | 0 / 0 / 24 | 191 / 4608 | 0.4929 | 0.9642 | 92502 / 52 / 26 | 0 |
| threshold / 2 | uniform | 3 / 19 / 2 | 315 / 4608 | 0.1023 | 0.1578 | 92505 / 140 / 20 | 0 |
| threshold / 2 | casewise | 3 / 19 / 2 | 333 / 4608 | 0.4923 | 0.6831 | 92500 / 96 / 21 | 0 |
| threshold / 2 | common_hour | 3 / 19 / 2 | 320 / 4608 | 0.3190 | 0.6487 | 92500 / 45 / 17 | 0 |
| threshold / 2 | common_subset | 3 / 19 / 2 | 320 / 4608 | 0.3195 | 0.6498 | 92500 / 45 / 17 | 0 |
| stationary / 2 | uniform | 1 / 22 / 1 | 117 / 4608 | 0.0818 | 0.1518 | 92508 / 179 / 17 | 0 |
| stationary / 2 | casewise | 2 / 22 / 0 | 122 / 4608 | 0.4502 | 0.9270 | 92500 / 125 / 19 | 0 |
| stationary / 2 | common_hour | 2 / 22 / 0 | 120 / 4608 | 0.4162 | 0.6537 | 92500 / 90 / 17 | 0 |
| stationary / 2 | common_subset | 2 / 22 / 0 | 120 / 4608 | 0.4171 | 0.6551 | 92500 / 90 / 17 | 0 |

## Native opportunities

| Stratum | Seeds with native structural service / 24 | Seeds with changed probabilities / 24 | Native censored reviews |
|---|---:|---:|---:|
| band_d2 | 24 | 24 | 24 |
| band_d1 | 24 | 24 | 0 |
| threshold_d2 | 4 | 5 | 24 |
| stationary_d2 | 2 | 2 | 24 |

[Per-issue actual and worst-case loss](results/issue_bounds.csv.gz) · [Seed and phase exposure](results/seed_exposure.csv.gz) · [Native service and censoring](results/seed_native_service.csv.gz) · [Pooled exposure, adverse issues and phases](results/guarantee.json)
