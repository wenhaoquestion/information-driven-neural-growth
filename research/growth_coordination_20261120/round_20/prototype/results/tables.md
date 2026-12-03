# Results under paired direction outages

Each mean uses 24 seeds and all 12,288 scored physical hours per seed. Each model allocated six shifts on every panel, giving 1,152 scored assignments. Positive hit differences and negative log-loss differences favor the left policy. Intervals use 1.96 paired seed standard errors. All results here use latent assessment unless labelled feedback.

## Observed-reading tree minus complete-only tree

### 2-block feedback

| Law | Telemetry | Exclusive hit gain | Win/tie/loss | Expected hit gain | Busy hit gain | Joint NLL difference | Feedback NLL difference |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Heterogeneous direction | Random outage | +4.96 [-5.80, +15.71] | 13/0/11 | +10.35 [+2.36, +18.33] | +4.17 [-3.39, +11.72] | -77.63 [-124.48, -30.78] | -47.76 [-78.92, -16.60] |
| Heterogeneous direction | Complete telemetry | +0.00 [+0.00, +0.00] | 0/24/0 | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Heterogeneous direction | Report depends on observed north | +93.79 [+78.38, +109.20] | 24/0/0 | +97.28 [+83.01, +111.55] | +29.83 [+21.95, +37.72] | -1409.51 [-1502.17, -1316.85] | -933.87 [-987.38, -880.37] |
| Heterogeneous direction | Report depends on hidden south | +60.50 [+37.75, +83.25] | 21/0/3 | +59.04 [+36.04, +82.04] | +23.17 [+10.11, +36.22] | -979.79 [-1134.73, -824.85] | -228.90 [-283.49, -174.30] |
| Stationary | Random outage | +4.71 [-3.04, +12.45] | 12/2/10 | +5.93 [+1.24, +10.61] | +0.83 [-4.13, +5.79] | -111.43 [-154.88, -67.98] | -65.81 [-91.63, -39.99] |
| Stationary | Complete telemetry | +0.00 [+0.00, +0.00] | 0/24/0 | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Stationary | Report depends on observed north | +25.58 [+16.11, +35.06] | 20/1/3 | +23.24 [+18.37, +28.11] | -7.88 [-14.92, -0.83] | -1355.21 [-1391.14, -1319.27] | -824.40 [-848.33, -800.47] |
| Stationary | Report depends on hidden south | -2.83 [-7.89, +2.22] | 11/1/12 | -3.73 [-6.14, -1.32] | -2.92 [-8.80, +2.96] | -693.42 [-762.48, -624.36] | -52.55 [-67.10, -38.01] |
| Shared volume | Random outage | -4.79 [-13.84, +4.26] | 8/3/13 | +3.72 [-2.52, +9.96] | +4.04 [-1.77, +9.86] | -147.26 [-200.51, -94.00] | -110.76 [-150.68, -70.84] |
| Shared volume | Complete telemetry | +0.00 [+0.00, +0.00] | 0/24/0 | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Shared volume | Report depends on observed north | +24.29 [+15.74, +32.84] | 20/1/3 | +20.49 [+16.23, +24.76] | -5.71 [-10.32, -1.10] | -1061.83 [-1106.63, -1017.03] | -585.53 [-611.81, -559.26] |
| Shared volume | Report depends on hidden south | -4.50 [-10.46, +1.46] | 8/0/16 | -7.17 [-9.79, -4.55] | -7.25 [-13.31, -1.19] | -626.95 [-693.60, -560.30] | -92.20 [-107.54, -76.87] |

### 1-block feedback

| Law | Telemetry | Exclusive hit gain | Win/tie/loss | Expected hit gain | Busy hit gain | Joint NLL difference | Feedback NLL difference |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Heterogeneous direction | Random outage | +4.92 [-4.38, +14.21] | 14/0/10 | +9.16 [+1.76, +16.56] | -1.04 [-7.38, +5.30] | -69.89 [-133.40, -6.39] | -44.82 [-85.41, -4.23] |
| Heterogeneous direction | Complete telemetry | +0.00 [+0.00, +0.00] | 0/24/0 | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Heterogeneous direction | Report depends on observed north | +76.29 [+61.96, +90.62] | 24/0/0 | +84.18 [+70.22, +98.13] | +24.17 [+15.81, +32.53] | -1330.25 [-1409.69, -1250.81] | -886.82 [-934.98, -838.66] |
| Heterogeneous direction | Report depends on hidden south | +60.12 [+41.23, +79.02] | 22/0/2 | +61.81 [+43.10, +80.52] | +27.17 [+16.67, +37.67] | -1063.03 [-1181.25, -944.80] | -259.08 [-302.84, -215.32] |
| Stationary | Random outage | +2.29 [-7.95, +12.53] | 10/3/11 | +5.16 [-2.09, +12.42] | +0.42 [-6.11, +6.95] | -84.20 [-126.05, -42.34] | -53.16 [-80.16, -26.16] |
| Stationary | Complete telemetry | +0.00 [+0.00, +0.00] | 0/24/0 | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Stationary | Report depends on observed north | +20.42 [+12.76, +28.08] | 19/1/4 | +22.23 [+17.54, +26.92] | -6.29 [-10.93, -1.65] | -1372.43 [-1406.82, -1338.04] | -836.91 [-856.98, -816.85] |
| Stationary | Report depends on hidden south | -1.17 [-7.18, +4.85] | 13/1/10 | -3.05 [-4.90, -1.19] | -0.75 [-4.21, +2.71] | -721.50 [-767.16, -675.84] | -63.73 [-77.30, -50.17] |
| Shared volume | Random outage | +4.00 [-2.56, +10.56] | 14/0/10 | +1.93 [-3.74, +7.61] | -0.88 [-5.64, +3.89] | -55.75 [-89.72, -21.79] | -38.78 [-63.23, -14.34] |
| Shared volume | Complete telemetry | +0.00 [+0.00, +0.00] | 0/24/0 | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Shared volume | Report depends on observed north | +16.50 [+7.27, +25.73] | 18/0/6 | +15.75 [+11.77, +19.73] | -8.58 [-13.27, -3.90] | -1058.03 [-1098.62, -1017.44] | -584.47 [-609.58, -559.36] |
| Shared volume | Report depends on hidden south | -6.58 [-14.42, +1.25] | 10/0/14 | -7.42 [-10.32, -4.53] | -6.12 [-10.25, -2.00] | -711.54 [-765.35, -657.73] | -117.15 [-132.87, -101.43] |

## Ranking and confirmation on single readings

These differences change one objective while matching the other. The interaction is the extra effect of changing the gate when ranking already uses single readings.

### Random outages, 2-block feedback

| Law | Change | Exclusive hits | Expected exclusive hits | Joint loss |
| --- | --- | --- | --- | --- |
| Heterogeneous direction | observed rank complete gate | +8.46 [-2.18, +19.10] | +10.89 [+1.59, +20.19] | -85.80 [-137.69, -33.90] |
| Heterogeneous direction | observed rank observed gate | -2.38 [-10.23, +5.48] | +0.49 [-5.41, +6.39] | -62.72 [-131.55, +6.11] |
| Heterogeneous direction | observed gate complete rank | +7.33 [-1.13, +15.80] | +9.85 [+0.33, +19.38] | -14.92 [-91.42, +61.59] |
| Heterogeneous direction | observed gate observed rank | -3.50 [-10.82, +3.82] | -0.54 [-6.56, +5.47] | +8.16 [-29.90, +46.23] |
| Heterogeneous direction | interaction | -10.83 [-21.44, -0.23] | -10.39 [-21.57, +0.78] | +23.08 [-70.97, +117.13] |
| Stationary | observed rank complete gate | +10.58 [+2.96, +18.21] | +11.10 [+5.05, +17.14] | -155.05 [-205.10, -105.01] |
| Stationary | observed rank observed gate | -2.12 [-9.82, +5.57] | +2.65 [-1.69, +6.99] | -112.18 [-150.24, -74.12] |
| Stationary | observed gate complete rank | +6.83 [-1.95, +15.62] | +3.27 [-1.46, +8.01] | +0.75 [-46.61, +48.10] |
| Stationary | observed gate observed rank | -5.88 [-12.43, +0.68] | -5.17 [-10.07, -0.27] | +43.62 [+24.52, +62.72] |
| Stationary | interaction | -12.71 [-23.82, -1.59] | -8.44 [-16.09, -0.80] | +42.87 [-11.60, +97.35] |
| Shared volume | observed rank complete gate | -4.67 [-13.42, +4.09] | +0.85 [-7.52, +9.22] | -165.83 [-218.45, -113.21] |
| Shared volume | observed rank observed gate | -3.50 [-10.42, +3.42] | +3.06 [-2.24, +8.35] | -93.02 [-128.76, -57.29] |
| Shared volume | observed gate complete rank | -1.29 [-9.55, +6.96] | +0.66 [-5.95, +7.27] | -54.23 [-117.03, +8.57] |
| Shared volume | observed gate observed rank | -0.12 [-8.76, +8.51] | +2.87 [-3.97, +9.71] | +18.57 [-6.22, +43.36] |
| Shared volume | interaction | +1.17 [-9.81, +12.15] | +2.21 [-7.97, +12.38] | +72.81 [+4.12, +141.49] |

### Random outages, 1-block feedback

| Law | Change | Exclusive hits | Expected exclusive hits | Joint loss |
| --- | --- | --- | --- | --- |
| Heterogeneous direction | observed rank complete gate | +3.17 [-4.64, +10.98] | +2.61 [-2.67, +7.89] | -27.52 [-67.83, +12.79] |
| Heterogeneous direction | observed rank observed gate | +7.08 [-2.37, +16.53] | +6.64 [+0.01, +13.28] | -83.79 [-150.61, -16.97] |
| Heterogeneous direction | observed gate complete rank | -2.17 [-12.97, +8.64] | +2.52 [-5.17, +10.20] | +13.90 [-46.88, +74.68] |
| Heterogeneous direction | observed gate observed rank | +1.75 [-5.07, +8.57] | +6.55 [+0.58, +12.52] | -42.37 [-102.17, +17.42] |
| Heterogeneous direction | interaction | +3.92 [-5.95, +13.78] | +4.03 [-2.26, +10.33] | -56.27 [-126.19, +13.64] |
| Stationary | observed rank complete gate | -1.83 [-12.12, +8.46] | +4.22 [-2.69, +11.12] | -89.96 [-129.27, -50.64] |
| Stationary | observed rank observed gate | +7.42 [-0.79, +15.62] | +5.04 [+0.28, +9.79] | -111.44 [-141.98, -80.90] |
| Stationary | observed gate complete rank | -5.12 [-15.74, +5.49] | +0.13 [-7.89, +8.15] | +27.24 [-25.91, +80.39] |
| Stationary | observed gate observed rank | +4.12 [-1.55, +9.80] | +0.95 [-3.07, +4.96] | +5.76 [-22.26, +33.78] |
| Stationary | interaction | +9.25 [-3.00, +21.50] | +0.82 [-7.66, +9.30] | -21.48 [-75.99, +33.02] |
| Shared volume | observed rank complete gate | -0.25 [-6.97, +6.47] | -0.15 [-6.34, +6.04] | -67.21 [-99.83, -34.59] |
| Shared volume | observed rank observed gate | +5.08 [-4.29, +14.46] | +4.90 [-1.05, +10.84] | -89.37 [-117.60, -61.15] |
| Shared volume | observed gate complete rank | -1.08 [-10.11, +7.94] | -2.97 [-8.54, +2.60] | +33.62 [-4.39, +71.63] |
| Shared volume | observed gate observed rank | +4.25 [-1.44, +9.94] | +2.08 [-2.14, +6.30] | +11.46 [-3.12, +26.04] |
| Shared volume | interaction | +5.33 [-5.37, +16.04] | +5.05 [-1.59, +11.68] | -22.16 [-62.53, +18.21] |

## Per-policy performance

### Heterogeneous direction, random outage

| Policy | Hits d2 | Expected hits d2 | Joint / hour d2 | Cond. / discordant d2 | Feedback / hour d2 | Hits d1 | Expected hits d1 | Joint / hour d1 | Cond. / discordant d1 | Feedback / hour d1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Unedited joint base | 458.12 | 459.39 | 1.2688 | 0.6827 | 0.8195 | 458.12 | 459.39 | 1.2688 | 0.6827 | 0.8195 |
| Fixed warm root | 451.83 | 452.14 | 1.2694 | 0.6840 | 0.8199 | 450.50 | 450.77 | 1.2693 | 0.6838 | 0.8199 |
| Fixed warm tree | 452.46 | 455.63 | 1.2772 | 0.7000 | 0.8251 | 442.46 | 443.52 | 1.2763 | 0.6982 | 0.8246 |
| Complete / complete | 575.17 | 570.42 | 1.2419 | 0.6272 | 0.8015 | 581.12 | 577.63 | 1.2383 | 0.6198 | 0.7992 |
| Complete / observed | 582.50 | 580.27 | 1.2407 | 0.6247 | 0.8006 | 578.96 | 580.15 | 1.2395 | 0.6222 | 0.7999 |
| Observed / complete | 583.62 | 581.31 | 1.2349 | 0.6127 | 0.7970 | 584.29 | 580.24 | 1.2361 | 0.6151 | 0.7978 |
| Observed / observed | 580.12 | 580.77 | 1.2356 | 0.6141 | 0.7976 | 586.04 | 586.79 | 1.2326 | 0.6080 | 0.7955 |
| Complete-only root | 449.46 | 450.74 | 1.2703 | 0.6857 | 0.8205 | 450.29 | 449.77 | 1.2702 | 0.6856 | 0.8204 |
| Observed-reading root | 451.08 | 452.55 | 1.2695 | 0.6842 | 0.8200 | 449.33 | 446.29 | 1.2701 | 0.6853 | 0.8203 |
| Complete-only stump bank | 562.96 | 561.64 | 1.2562 | 0.6567 | 0.8111 | 558.25 | 562.31 | 1.2562 | 0.6566 | 0.8111 |
| Observed-reading stump bank | 594.79 | 589.52 | 1.2366 | 0.6162 | 0.7982 | 591.75 | 590.22 | 1.2362 | 0.6155 | 0.7979 |
| Immediate observed tree | 580.83 | 578.26 | 1.2418 | 0.6270 | 0.8015 | 584.79 | 580.51 | 1.2418 | 0.6269 | 0.8015 |
| Generating law | 601.29 | 601.29 | 1.2252 | 0.5927 | 0.7909 | 601.29 | 601.29 | 1.2252 | 0.5927 | 0.7909 |

### Heterogeneous direction, complete telemetry

| Policy | Hits d2 | Expected hits d2 | Joint / hour d2 | Cond. / discordant d2 | Feedback / hour d2 | Hits d1 | Expected hits d1 | Joint / hour d1 | Cond. / discordant d1 | Feedback / hour d1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Unedited joint base | 458.12 | 459.39 | 1.2688 | 0.6827 | 1.2688 | 458.12 | 459.39 | 1.2688 | 0.6827 | 1.2688 |
| Fixed warm root | 451.83 | 452.14 | 1.2694 | 0.6840 | 1.2694 | 450.50 | 450.77 | 1.2693 | 0.6838 | 1.2693 |
| Fixed warm tree | 452.46 | 455.63 | 1.2772 | 0.7000 | 1.2772 | 442.46 | 443.52 | 1.2763 | 0.6982 | 1.2763 |
| Complete / complete | 583.33 | 583.30 | 1.2330 | 0.6088 | 1.2330 | 588.54 | 585.85 | 1.2332 | 0.6092 | 1.2332 |
| Complete / observed | 583.33 | 583.30 | 1.2330 | 0.6088 | 1.2330 | 588.54 | 585.85 | 1.2332 | 0.6092 | 1.2332 |
| Observed / complete | 583.33 | 583.30 | 1.2330 | 0.6088 | 1.2330 | 588.54 | 585.85 | 1.2332 | 0.6092 | 1.2332 |
| Observed / observed | 583.33 | 583.30 | 1.2330 | 0.6088 | 1.2330 | 588.54 | 585.85 | 1.2332 | 0.6092 | 1.2332 |
| Complete-only root | 450.00 | 450.83 | 1.2695 | 0.6842 | 1.2695 | 449.62 | 449.66 | 1.2695 | 0.6841 | 1.2695 |
| Observed-reading root | 450.00 | 450.83 | 1.2695 | 0.6842 | 1.2695 | 449.62 | 449.66 | 1.2695 | 0.6841 | 1.2695 |
| Complete-only stump bank | 593.12 | 591.50 | 1.2310 | 0.6047 | 1.2310 | 591.92 | 592.42 | 1.2308 | 0.6042 | 1.2308 |
| Observed-reading stump bank | 593.12 | 591.50 | 1.2310 | 0.6047 | 1.2310 | 591.92 | 592.42 | 1.2308 | 0.6042 | 1.2308 |
| Immediate observed tree | 583.50 | 583.96 | 1.2367 | 0.6164 | 1.2367 | 589.79 | 585.50 | 1.2367 | 0.6164 | 1.2367 |
| Generating law | 601.29 | 601.29 | 1.2252 | 0.5927 | 1.2252 | 601.29 | 601.29 | 1.2252 | 0.5927 | 1.2252 |

### Heterogeneous direction, report depends on observed north

| Policy | Hits d2 | Expected hits d2 | Joint / hour d2 | Cond. / discordant d2 | Feedback / hour d2 | Hits d1 | Expected hits d1 | Joint / hour d1 | Cond. / discordant d1 | Feedback / hour d1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Unedited joint base | 458.12 | 459.39 | 1.2688 | 0.6827 | 0.9589 | 458.12 | 459.39 | 1.2688 | 0.6827 | 0.9589 |
| Fixed warm root | 451.83 | 452.14 | 1.2694 | 0.6840 | 0.9594 | 450.50 | 450.77 | 1.2693 | 0.6838 | 0.9593 |
| Fixed warm tree | 452.46 | 455.63 | 1.2772 | 0.7000 | 0.9653 | 442.46 | 443.52 | 1.2763 | 0.6982 | 0.9646 |
| Complete / complete | 488.88 | 486.89 | 1.3475 | 0.8453 | 1.0074 | 506.08 | 502.22 | 1.3409 | 0.8317 | 1.0035 |
| Complete / observed | 551.79 | 549.39 | 1.2701 | 0.6854 | 0.9586 | 557.46 | 555.25 | 1.2702 | 0.6857 | 0.9580 |
| Observed / complete | 551.79 | 549.92 | 1.2521 | 0.6482 | 0.9451 | 551.29 | 547.33 | 1.2532 | 0.6506 | 0.9462 |
| Observed / observed | 582.67 | 584.17 | 1.2328 | 0.6083 | 0.9315 | 582.38 | 586.40 | 1.2327 | 0.6081 | 0.9313 |
| Complete-only root | 432.42 | 429.88 | 1.3849 | 0.9225 | 1.0295 | 432.54 | 429.57 | 1.3868 | 0.9263 | 1.0307 |
| Observed-reading root | 454.25 | 453.45 | 1.2693 | 0.6837 | 0.9593 | 445.12 | 446.27 | 1.2698 | 0.6847 | 0.9597 |
| Complete-only stump bank | 551.00 | 550.13 | 1.3207 | 0.7899 | 0.9930 | 550.79 | 550.77 | 1.3209 | 0.7903 | 0.9930 |
| Observed-reading stump bank | 592.00 | 590.81 | 1.2345 | 0.6119 | 0.9328 | 589.75 | 591.68 | 1.2341 | 0.6111 | 0.9325 |
| Immediate observed tree | 576.88 | 582.07 | 1.2393 | 0.6219 | 0.9363 | 583.83 | 583.14 | 1.2390 | 0.6212 | 0.9361 |
| Generating law | 601.29 | 601.29 | 1.2252 | 0.5927 | 0.9258 | 601.29 | 601.29 | 1.2252 | 0.5927 | 0.9258 |

### Heterogeneous direction, report depends on hidden south

| Policy | Hits d2 | Expected hits d2 | Joint / hour d2 | Cond. / discordant d2 | Feedback / hour d2 | Hits d1 | Expected hits d1 | Joint / hour d1 | Cond. / discordant d1 | Feedback / hour d1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Unedited joint base | 458.12 | 459.39 | 1.2688 | 0.6827 | 0.9593 | 458.12 | 459.39 | 1.2688 | 0.6827 | 0.9593 |
| Fixed warm root | 451.83 | 452.14 | 1.2694 | 0.6840 | 0.9590 | 450.50 | 450.77 | 1.2693 | 0.6838 | 0.9593 |
| Fixed warm tree | 452.46 | 455.63 | 1.2772 | 0.7000 | 0.9655 | 442.46 | 443.52 | 1.2763 | 0.6982 | 0.9648 |
| Complete / complete | 514.71 | 516.66 | 1.3438 | 0.8374 | 0.9264 | 523.79 | 521.65 | 1.3477 | 0.8456 | 0.9268 |
| Complete / observed | 560.08 | 560.78 | 1.3008 | 0.7487 | 0.9134 | 568.12 | 567.24 | 1.2994 | 0.7460 | 0.9127 |
| Observed / complete | 540.88 | 542.15 | 1.3000 | 0.7470 | 0.9170 | 546.58 | 547.60 | 1.2935 | 0.7336 | 0.9144 |
| Observed / observed | 575.21 | 575.70 | 1.2641 | 0.6730 | 0.9077 | 583.92 | 583.46 | 1.2612 | 0.6670 | 0.9057 |
| Complete-only root | 457.88 | 459.13 | 1.3860 | 0.9248 | 0.9402 | 458.21 | 459.17 | 1.3871 | 0.9270 | 0.9398 |
| Observed-reading root | 457.75 | 459.07 | 1.3169 | 0.7819 | 0.9307 | 458.29 | 459.12 | 1.3170 | 0.7822 | 0.9303 |
| Complete-only stump bank | 576.79 | 577.90 | 1.3204 | 0.7891 | 0.9200 | 577.96 | 578.79 | 1.3205 | 0.7895 | 0.9198 |
| Observed-reading stump bank | 596.62 | 594.34 | 1.2562 | 0.6566 | 0.9033 | 594.25 | 595.34 | 1.2561 | 0.6564 | 0.9030 |
| Immediate observed tree | 586.12 | 586.79 | 1.2636 | 0.6720 | 0.9077 | 585.71 | 587.37 | 1.2639 | 0.6726 | 0.9073 |
| Generating law | 601.29 | 601.29 | 1.2252 | 0.5927 | 0.9255 | 601.29 | 601.29 | 1.2252 | 0.5927 | 0.9255 |

### Stationary, random outage

| Policy | Hits d2 | Expected hits d2 | Joint / hour d2 | Cond. / discordant d2 | Feedback / hour d2 | Hits d1 | Expected hits d1 | Joint / hour d1 | Cond. / discordant d1 | Feedback / hour d1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Unedited joint base | 470.79 | 473.47 | 1.2664 | 0.6778 | 0.8179 | 470.79 | 473.47 | 1.2664 | 0.6778 | 0.8179 |
| Fixed warm root | 460.21 | 464.07 | 1.2671 | 0.6791 | 0.8183 | 459.17 | 462.51 | 1.2669 | 0.6788 | 0.8182 |
| Fixed warm tree | 452.71 | 459.41 | 1.2750 | 0.6954 | 0.8237 | 456.33 | 460.35 | 1.2730 | 0.6914 | 0.8224 |
| Complete / complete | 451.29 | 452.70 | 1.2804 | 0.7066 | 0.8265 | 459.12 | 456.74 | 1.2784 | 0.7025 | 0.8256 |
| Complete / observed | 458.12 | 455.97 | 1.2804 | 0.7067 | 0.8268 | 454.00 | 456.87 | 1.2806 | 0.7071 | 0.8271 |
| Observed / complete | 461.88 | 463.79 | 1.2678 | 0.6805 | 0.8187 | 457.29 | 460.96 | 1.2711 | 0.6874 | 0.8210 |
| Observed / observed | 456.00 | 458.62 | 1.2713 | 0.6879 | 0.8211 | 461.42 | 461.91 | 1.2716 | 0.6884 | 0.8213 |
| Complete-only root | 458.38 | 463.30 | 1.2677 | 0.6805 | 0.8187 | 460.08 | 463.77 | 1.2687 | 0.6825 | 0.8194 |
| Observed-reading root | 460.79 | 464.11 | 1.2675 | 0.6799 | 0.8185 | 456.04 | 459.56 | 1.2674 | 0.6798 | 0.8186 |
| Complete-only stump bank | 466.79 | 467.05 | 1.2683 | 0.6817 | 0.8191 | 464.67 | 467.04 | 1.2684 | 0.6819 | 0.8192 |
| Observed-reading stump bank | 466.21 | 470.32 | 1.2673 | 0.6796 | 0.8185 | 467.17 | 470.34 | 1.2673 | 0.6797 | 0.8184 |
| Immediate observed tree | 446.33 | 448.49 | 1.2865 | 0.7193 | 0.8311 | 445.96 | 448.99 | 1.2874 | 0.7211 | 0.8314 |
| Generating law | 470.79 | 473.47 | 1.2664 | 0.6778 | 0.8179 | 470.79 | 473.47 | 1.2664 | 0.6778 | 0.8179 |

### Stationary, complete telemetry

| Policy | Hits d2 | Expected hits d2 | Joint / hour d2 | Cond. / discordant d2 | Feedback / hour d2 | Hits d1 | Expected hits d1 | Joint / hour d1 | Cond. / discordant d1 | Feedback / hour d1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Unedited joint base | 470.79 | 473.47 | 1.2664 | 0.6778 | 1.2664 | 470.79 | 473.47 | 1.2664 | 0.6778 | 1.2664 |
| Fixed warm root | 460.21 | 464.07 | 1.2671 | 0.6791 | 1.2671 | 459.17 | 462.51 | 1.2669 | 0.6788 | 1.2669 |
| Fixed warm tree | 452.71 | 459.41 | 1.2750 | 0.6954 | 1.2750 | 456.33 | 460.35 | 1.2730 | 0.6914 | 1.2730 |
| Complete / complete | 460.79 | 459.99 | 1.2693 | 0.6836 | 1.2693 | 462.04 | 458.57 | 1.2705 | 0.6862 | 1.2705 |
| Complete / observed | 460.79 | 459.99 | 1.2693 | 0.6836 | 1.2693 | 462.04 | 458.57 | 1.2705 | 0.6862 | 1.2705 |
| Observed / complete | 460.79 | 459.99 | 1.2693 | 0.6836 | 1.2693 | 462.04 | 458.57 | 1.2705 | 0.6862 | 1.2705 |
| Observed / observed | 460.79 | 459.99 | 1.2693 | 0.6836 | 1.2693 | 462.04 | 458.57 | 1.2705 | 0.6862 | 1.2705 |
| Complete-only root | 461.54 | 464.03 | 1.2671 | 0.6792 | 1.2671 | 457.92 | 461.34 | 1.2670 | 0.6789 | 1.2670 |
| Observed-reading root | 461.54 | 464.03 | 1.2671 | 0.6792 | 1.2671 | 457.92 | 461.34 | 1.2670 | 0.6789 | 1.2670 |
| Complete-only stump bank | 470.17 | 471.50 | 1.2670 | 0.6789 | 1.2670 | 471.62 | 471.49 | 1.2670 | 0.6789 | 1.2670 |
| Observed-reading stump bank | 470.17 | 471.50 | 1.2670 | 0.6789 | 1.2670 | 471.62 | 471.49 | 1.2670 | 0.6789 | 1.2670 |
| Immediate observed tree | 450.96 | 453.34 | 1.2801 | 0.7060 | 1.2801 | 448.12 | 454.14 | 1.2799 | 0.7056 | 1.2799 |
| Generating law | 470.79 | 473.47 | 1.2664 | 0.6778 | 1.2664 | 470.79 | 473.47 | 1.2664 | 0.6778 | 1.2664 |

### Stationary, report depends on observed north

| Policy | Hits d2 | Expected hits d2 | Joint / hour d2 | Cond. / discordant d2 | Feedback / hour d2 | Hits d1 | Expected hits d1 | Joint / hour d1 | Cond. / discordant d1 | Feedback / hour d1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Unedited joint base | 470.79 | 473.47 | 1.2664 | 0.6778 | 0.9571 | 470.79 | 473.47 | 1.2664 | 0.6778 | 0.9571 |
| Fixed warm root | 460.21 | 464.07 | 1.2671 | 0.6791 | 0.9576 | 459.17 | 462.51 | 1.2669 | 0.6788 | 0.9575 |
| Fixed warm tree | 452.71 | 459.41 | 1.2750 | 0.6954 | 0.9636 | 456.33 | 460.35 | 1.2730 | 0.6914 | 0.9622 |
| Complete / complete | 434.04 | 436.67 | 1.3816 | 0.9156 | 1.0280 | 435.92 | 436.52 | 1.3832 | 0.9189 | 1.0290 |
| Complete / observed | 447.75 | 453.58 | 1.2894 | 0.7253 | 0.9718 | 446.50 | 446.51 | 1.3052 | 0.7578 | 0.9816 |
| Observed / complete | 436.29 | 434.25 | 1.2901 | 0.7267 | 0.9732 | 427.21 | 430.63 | 1.2918 | 0.7303 | 0.9743 |
| Observed / observed | 459.62 | 459.91 | 1.2713 | 0.6879 | 0.9609 | 456.33 | 458.75 | 1.2715 | 0.6882 | 0.9609 |
| Complete-only root | 435.88 | 436.80 | 1.3833 | 0.9190 | 1.0289 | 436.00 | 436.49 | 1.3851 | 0.9229 | 1.0300 |
| Observed-reading root | 461.25 | 464.67 | 1.2672 | 0.6794 | 0.9577 | 455.50 | 459.50 | 1.2671 | 0.6792 | 0.9577 |
| Complete-only stump bank | 436.38 | 436.37 | 1.3453 | 0.8407 | 1.0084 | 434.17 | 436.18 | 1.3457 | 0.8414 | 1.0087 |
| Observed-reading stump bank | 471.67 | 470.61 | 1.2673 | 0.6796 | 0.9579 | 466.00 | 470.62 | 1.2672 | 0.6794 | 0.9578 |
| Immediate observed tree | 452.96 | 450.41 | 1.2838 | 0.7136 | 0.9702 | 444.62 | 451.37 | 1.2837 | 0.7135 | 0.9702 |
| Generating law | 470.79 | 473.47 | 1.2664 | 0.6778 | 0.9571 | 470.79 | 473.47 | 1.2664 | 0.6778 | 0.9571 |

### Stationary, report depends on hidden south

| Policy | Hits d2 | Expected hits d2 | Joint / hour d2 | Cond. / discordant d2 | Feedback / hour d2 | Hits d1 | Expected hits d1 | Joint / hour d1 | Cond. / discordant d1 | Feedback / hour d1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Unedited joint base | 470.79 | 473.47 | 1.2664 | 0.6778 | 0.9568 | 470.79 | 473.47 | 1.2664 | 0.6778 | 0.9568 |
| Fixed warm root | 460.21 | 464.07 | 1.2671 | 0.6791 | 0.9566 | 459.17 | 462.51 | 1.2669 | 0.6788 | 0.9569 |
| Fixed warm tree | 452.71 | 459.41 | 1.2750 | 0.6954 | 0.9634 | 456.33 | 460.35 | 1.2730 | 0.6914 | 0.9617 |
| Complete / complete | 469.96 | 473.12 | 1.3760 | 0.9040 | 0.9365 | 469.62 | 473.18 | 1.3794 | 0.9111 | 0.9367 |
| Complete / observed | 473.33 | 473.12 | 1.3525 | 0.8555 | 0.9330 | 470.17 | 473.10 | 1.3540 | 0.8585 | 0.9334 |
| Observed / complete | 473.67 | 472.39 | 1.3456 | 0.8412 | 0.9330 | 470.25 | 472.05 | 1.3380 | 0.8256 | 0.9316 |
| Observed / observed | 467.12 | 469.40 | 1.3195 | 0.7875 | 0.9322 | 468.46 | 470.13 | 1.3207 | 0.7899 | 0.9316 |
| Complete-only root | 470.54 | 473.22 | 1.3829 | 0.9183 | 0.9377 | 470.88 | 473.26 | 1.3840 | 0.9205 | 0.9373 |
| Observed-reading root | 470.42 | 473.15 | 1.3124 | 0.7728 | 0.9284 | 470.96 | 473.21 | 1.3153 | 0.7787 | 0.9277 |
| Complete-only stump bank | 472.00 | 473.38 | 1.3444 | 0.8388 | 0.9296 | 470.08 | 473.40 | 1.3449 | 0.8398 | 0.9295 |
| Observed-reading stump bank | 471.17 | 472.33 | 1.3022 | 0.7516 | 0.9306 | 468.58 | 472.34 | 1.3024 | 0.7521 | 0.9304 |
| Immediate observed tree | 463.42 | 465.20 | 1.3224 | 0.7934 | 0.9365 | 461.58 | 465.20 | 1.3228 | 0.7941 | 0.9363 |
| Generating law | 470.79 | 473.47 | 1.2664 | 0.6778 | 0.9568 | 470.79 | 473.47 | 1.2664 | 0.6778 | 0.9568 |

### Shared volume, random outage

| Policy | Hits d2 | Expected hits d2 | Joint / hour d2 | Cond. / discordant d2 | Feedback / hour d2 | Hits d1 | Expected hits d1 | Joint / hour d1 | Cond. / discordant d1 | Feedback / hour d1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Unedited joint base | 414.25 | 414.94 | 1.2287 | 0.6771 | 0.7871 | 414.25 | 414.94 | 1.2287 | 0.6771 | 0.7871 |
| Fixed warm root | 404.17 | 406.71 | 1.2292 | 0.6784 | 0.7874 | 403.71 | 405.34 | 1.2290 | 0.6781 | 0.7874 |
| Fixed warm tree | 396.54 | 402.62 | 1.2355 | 0.6947 | 0.7923 | 399.67 | 403.44 | 1.2340 | 0.6910 | 0.7914 |
| Complete / complete | 402.83 | 398.91 | 1.2450 | 0.7192 | 0.7994 | 397.96 | 400.52 | 1.2370 | 0.6986 | 0.7932 |
| Complete / observed | 401.54 | 399.57 | 1.2405 | 0.7078 | 0.7961 | 396.88 | 397.55 | 1.2397 | 0.7057 | 0.7956 |
| Observed / complete | 398.17 | 399.77 | 1.2315 | 0.6844 | 0.7891 | 397.71 | 400.37 | 1.2315 | 0.6844 | 0.7893 |
| Observed / observed | 398.04 | 402.63 | 1.2330 | 0.6883 | 0.7904 | 401.96 | 402.45 | 1.2324 | 0.6869 | 0.7900 |
| Complete-only root | 402.46 | 405.69 | 1.2303 | 0.6813 | 0.7883 | 403.46 | 405.62 | 1.2295 | 0.6792 | 0.7877 |
| Observed-reading root | 403.62 | 404.70 | 1.2295 | 0.6794 | 0.7878 | 400.88 | 402.28 | 1.2295 | 0.6793 | 0.7878 |
| Complete-only stump bank | 407.88 | 408.81 | 1.2301 | 0.6808 | 0.7882 | 405.46 | 408.72 | 1.2302 | 0.6811 | 0.7882 |
| Observed-reading stump bank | 413.79 | 411.57 | 1.2295 | 0.6794 | 0.7878 | 412.83 | 411.65 | 1.2295 | 0.6794 | 0.7877 |
| Immediate observed tree | 392.25 | 392.13 | 1.2467 | 0.7238 | 0.8004 | 392.96 | 392.54 | 1.2465 | 0.7232 | 0.8002 |
| Generating law | 414.25 | 414.94 | 1.1518 | 0.6771 | 0.7431 | 414.25 | 414.94 | 1.1518 | 0.6771 | 0.7431 |

### Shared volume, complete telemetry

| Policy | Hits d2 | Expected hits d2 | Joint / hour d2 | Cond. / discordant d2 | Feedback / hour d2 | Hits d1 | Expected hits d1 | Joint / hour d1 | Cond. / discordant d1 | Feedback / hour d1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Unedited joint base | 414.25 | 414.94 | 1.2287 | 0.6771 | 1.2287 | 414.25 | 414.94 | 1.2287 | 0.6771 | 1.2287 |
| Fixed warm root | 404.17 | 406.71 | 1.2292 | 0.6784 | 1.2292 | 403.71 | 405.34 | 1.2290 | 0.6781 | 1.2290 |
| Fixed warm tree | 396.54 | 402.62 | 1.2355 | 0.6947 | 1.2355 | 399.67 | 403.44 | 1.2340 | 0.6910 | 1.2340 |
| Complete / complete | 399.67 | 403.28 | 1.2315 | 0.6845 | 1.2315 | 401.79 | 404.90 | 1.2321 | 0.6860 | 1.2321 |
| Complete / observed | 399.67 | 403.28 | 1.2315 | 0.6845 | 1.2315 | 401.79 | 404.90 | 1.2321 | 0.6860 | 1.2321 |
| Observed / complete | 399.67 | 403.28 | 1.2315 | 0.6845 | 1.2315 | 401.79 | 404.90 | 1.2321 | 0.6860 | 1.2321 |
| Observed / observed | 399.67 | 403.28 | 1.2315 | 0.6845 | 1.2315 | 401.79 | 404.90 | 1.2321 | 0.6860 | 1.2321 |
| Complete-only root | 403.50 | 405.21 | 1.2293 | 0.6788 | 1.2293 | 402.62 | 404.22 | 1.2292 | 0.6784 | 1.2292 |
| Observed-reading root | 403.50 | 405.21 | 1.2293 | 0.6788 | 1.2293 | 402.62 | 404.22 | 1.2292 | 0.6784 | 1.2292 |
| Complete-only stump bank | 414.00 | 412.53 | 1.2293 | 0.6788 | 1.2293 | 413.75 | 412.52 | 1.2293 | 0.6788 | 1.2293 |
| Observed-reading stump bank | 414.00 | 412.53 | 1.2293 | 0.6788 | 1.2293 | 413.75 | 412.52 | 1.2293 | 0.6788 | 1.2293 |
| Immediate observed tree | 395.79 | 395.28 | 1.2421 | 0.7119 | 1.2421 | 395.25 | 394.93 | 1.2418 | 0.7110 | 1.2418 |
| Generating law | 414.25 | 414.94 | 1.1518 | 0.6771 | 1.1518 | 414.25 | 414.94 | 1.1518 | 0.6771 | 1.1518 |

### Shared volume, report depends on observed north

| Policy | Hits d2 | Expected hits d2 | Joint / hour d2 | Cond. / discordant d2 | Feedback / hour d2 | Hits d1 | Expected hits d1 | Joint / hour d1 | Cond. / discordant d1 | Feedback / hour d1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Unedited joint base | 414.25 | 414.94 | 1.2287 | 0.6771 | 0.9727 | 414.25 | 414.94 | 1.2287 | 0.6771 | 0.9727 |
| Fixed warm root | 404.17 | 406.71 | 1.2292 | 0.6784 | 0.9732 | 403.71 | 405.34 | 1.2290 | 0.6781 | 0.9731 |
| Fixed warm tree | 396.54 | 402.62 | 1.2355 | 0.6947 | 0.9780 | 399.67 | 403.44 | 1.2340 | 0.6910 | 0.9770 |
| Complete / complete | 380.04 | 382.79 | 1.3182 | 0.9081 | 1.0227 | 383.12 | 382.64 | 1.3201 | 0.9132 | 1.0239 |
| Complete / observed | 390.29 | 393.07 | 1.2610 | 0.7606 | 0.9905 | 386.33 | 386.64 | 1.2734 | 0.7925 | 0.9973 |
| Observed / complete | 372.71 | 374.01 | 1.2503 | 0.7329 | 0.9847 | 376.38 | 379.34 | 1.2493 | 0.7305 | 0.9843 |
| Observed / observed | 404.33 | 403.28 | 1.2317 | 0.6851 | 0.9750 | 399.62 | 398.39 | 1.2340 | 0.6910 | 0.9763 |
| Complete-only root | 381.75 | 382.92 | 1.3211 | 0.9157 | 1.0242 | 381.88 | 382.61 | 1.3230 | 0.9205 | 1.0254 |
| Observed-reading root | 400.46 | 402.88 | 1.2296 | 0.6796 | 0.9732 | 397.75 | 400.87 | 1.2295 | 0.6793 | 0.9731 |
| Complete-only stump bank | 382.50 | 382.41 | 1.2862 | 0.8256 | 1.0060 | 379.54 | 382.23 | 1.2866 | 0.8267 | 1.0062 |
| Observed-reading stump bank | 410.96 | 409.72 | 1.2296 | 0.6795 | 0.9733 | 410.38 | 409.68 | 1.2296 | 0.6796 | 0.9733 |
| Immediate observed tree | 385.92 | 389.76 | 1.2462 | 0.7223 | 0.9856 | 387.75 | 390.00 | 1.2461 | 0.7220 | 0.9855 |
| Generating law | 414.25 | 414.94 | 1.1518 | 0.6771 | 0.9011 | 414.25 | 414.94 | 1.1518 | 0.6771 | 0.9011 |

### Shared volume, report depends on hidden south

| Policy | Hits d2 | Expected hits d2 | Joint / hour d2 | Cond. / discordant d2 | Feedback / hour d2 | Hits d1 | Expected hits d1 | Joint / hour d1 | Cond. / discordant d1 | Feedback / hour d1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Unedited joint base | 414.25 | 414.94 | 1.2287 | 0.6771 | 0.9805 | 414.25 | 414.94 | 1.2287 | 0.6771 | 0.9805 |
| Fixed warm root | 404.17 | 406.71 | 1.2292 | 0.6784 | 0.9804 | 403.71 | 405.34 | 1.2290 | 0.6781 | 0.9806 |
| Fixed warm tree | 396.54 | 402.62 | 1.2355 | 0.6947 | 0.9860 | 399.67 | 403.44 | 1.2340 | 0.6910 | 0.9847 |
| Complete / complete | 412.04 | 414.60 | 1.3127 | 0.8940 | 0.9784 | 412.62 | 414.65 | 1.3162 | 0.9031 | 0.9790 |
| Complete / observed | 415.08 | 414.40 | 1.2933 | 0.8441 | 0.9741 | 412.33 | 414.57 | 1.2965 | 0.8524 | 0.9745 |
| Observed / complete | 415.50 | 413.53 | 1.2870 | 0.8277 | 0.9733 | 412.29 | 413.33 | 1.2816 | 0.8138 | 0.9713 |
| Observed / observed | 407.54 | 407.43 | 1.2617 | 0.7623 | 0.9709 | 406.04 | 407.23 | 1.2583 | 0.7535 | 0.9695 |
| Complete-only root | 413.96 | 414.69 | 1.3208 | 0.9150 | 0.9806 | 414.29 | 414.73 | 1.3219 | 0.9177 | 0.9802 |
| Observed-reading root | 413.83 | 414.63 | 1.2502 | 0.7327 | 0.9660 | 414.38 | 414.68 | 1.2518 | 0.7369 | 0.9656 |
| Complete-only stump bank | 411.33 | 414.83 | 1.2850 | 0.8227 | 0.9695 | 413.00 | 414.86 | 1.2855 | 0.8239 | 0.9695 |
| Observed-reading stump bank | 414.54 | 414.09 | 1.2460 | 0.7218 | 0.9680 | 411.17 | 414.12 | 1.2462 | 0.7225 | 0.9679 |
| Immediate observed tree | 402.75 | 404.53 | 1.2663 | 0.7742 | 0.9747 | 400.96 | 404.93 | 1.2667 | 0.7752 | 0.9745 |
| Generating law | 414.25 | 414.94 | 1.1518 | 0.6771 | 0.8577 | 414.25 | 414.94 | 1.1518 | 0.6771 | 0.8577 |

## Heterogeneous law, random outages

| Delay | Window | Exclusive hit gain | Same assignments | Flipped directions | New hours | Gain on shared hours | Hits on new hours | Hits on dropped hours |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | stable | -1.25 [-2.79, +0.29] | 171.50 | 0.92 | 19.58 | -0.21 | 6.96 | 8.00 |
| 2 | early | +1.96 [-0.88, +4.80] | 53.29 | 0.79 | 41.92 | 0.25 | 19.21 | 17.50 |
| 2 | late | +4.25 [-4.25, +12.75] | 376.25 | 1.00 | 486.75 | 0.17 | 256.54 | 252.46 |
| 2 | full | +4.96 [-5.80, +15.71] | 601.04 | 2.71 | 548.25 | 0.21 | 282.71 | 277.96 |
| 1 | stable | +0.08 [-1.04, +1.20] | 174.50 | 0.25 | 17.25 | 0.04 | 6.75 | 6.71 |
| 1 | early | +4.50 [+1.67, +7.33] | 46.33 | 0.50 | 49.17 | 0.17 | 24.29 | 19.96 |
| 1 | late | +0.33 [-7.44, +8.11] | 398.04 | 0.29 | 465.67 | 0.12 | 243.71 | 243.50 |
| 1 | full | +4.92 [-4.38, +14.21] | 618.88 | 1.04 | 532.08 | 0.33 | 274.75 | 270.17 |

## Which hit differences can the feedback identify?

The latent contrast is known in the simulation. The next two columns are means of sharp per-seed endpoints for fixed schedules, first using only the reported bits and then also the deterministic mask rule and its hash. These are completion bounds.

| Law | Feedback | Latent difference | From released readings | Also using mask rule |
| --- | --- | --- | --- | --- |
| Heterogeneous direction | Random outage | 4.96 | [-272.71, 278.42] | [-272.71, 278.42] |
| Heterogeneous direction | Complete telemetry | 0.00 | [0.00, 0.00] | [0.00, 0.00] |
| Heterogeneous direction | Report depends on observed north | 93.79 | [-273.21, 294.54] | [-273.21, 294.54] |
| Heterogeneous direction | Report depends on hidden south | 60.50 | [-36.58, 148.50] | [28.00, 86.04] |
| Stationary | Random outage | 4.71 | [-222.42, 227.08] | [-222.42, 227.08] |
| Stationary | Complete telemetry | 0.00 | [0.00, 0.00] | [0.00, 0.00] |
| Stationary | Report depends on observed north | 25.58 | [-263.42, 220.42] | [-263.42, 220.42] |
| Stationary | Report depends on hidden south | -2.83 | [-97.08, 91.00] | [-32.75, 27.12] |
| Shared volume | Random outage | -4.79 | [-254.00, 241.00] | [-254.00, 241.00] |
| Shared volume | Complete telemetry | 0.00 | [0.00, 0.00] | [0.00, 0.00] |
| Shared volume | Report depends on observed north | 24.29 | [-239.75, 195.25] | [-239.75, 195.25] |
| Shared volume | Report depends on hidden south | -4.50 | [-109.33, 99.79] | [-36.38, 28.96] |

## Losing a meter under two-block feedback

Each difference compares a policy under the named outage with the same policy under complete feedback on identical latent hours.

| Law | Outage | Complete tree | Observed tree | Complete bank | Observed bank |
| --- | --- | --- | --- | --- | --- |
| Heterogeneous direction | Random outage | -8.17 [-15.12, -1.21] | -3.21 [-10.06, +3.64] | -30.17 [-36.23, -24.10] | +1.67 [-4.04, +7.37] |
| Heterogeneous direction | Report depends on observed north | -94.46 [-109.01, -79.90] | -0.67 [-7.12, +5.78] | -42.12 [-49.86, -34.39] | -1.12 [-5.91, +3.66] |
| Heterogeneous direction | Report depends on hidden south | -68.62 [-86.76, -50.49] | -8.12 [-20.90, +4.65] | -16.33 [-20.93, -11.73] | +3.50 [-2.00, +9.00] |
| Stationary | Random outage | -9.50 [-17.19, -1.81] | -4.79 [-12.45, +2.87] | -3.38 [-7.90, +1.15] | -3.96 [-9.46, +1.54] |
| Stationary | Report depends on observed north | -26.75 [-35.19, -18.31] | -1.17 [-9.46, +7.13] | -33.79 [-42.86, -24.73] | +1.50 [-4.47, +7.47] |
| Stationary | Report depends on hidden south | +9.17 [+0.37, +17.97] | +6.33 [-0.50, +13.16] | +1.83 [-3.71, +7.38] | +1.00 [-3.97, +5.97] |
| Shared volume | Random outage | +3.17 [-4.51, +10.84] | -1.62 [-8.20, +4.95] | -6.12 [-11.53, -0.72] | -0.21 [-5.27, +4.85] |
| Shared volume | Report depends on observed north | -19.62 [-28.40, -10.85] | +4.67 [-2.13, +11.46] | -31.50 [-40.27, -22.73] | -3.04 [-7.94, +1.86] |
| Shared volume | Report depends on hidden south | +12.38 [+4.93, +19.82] | +7.88 [-0.63, +16.38] | -2.67 [-8.27, +2.93] | +0.54 [-3.84, +4.92] |

[All within-scenario paired comparisons](paired_intervals.csv) · [Latent and coarsened scores](seed_scores.csv) · [Mask strata](mask_strata.csv.gz) · [Availability comparisons](availability_comparisons.csv) · [Selected directions and hours](issued_schedules.npz)
