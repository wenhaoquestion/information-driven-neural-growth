| Method | Test accuracy | Test CE | Width | Dense params | Work (G proxy) | Learner s |
|---|---:|---:|---:|---:|---:|---:|
| Fixed 8 | 94.24% | 0.1897 | 8.00 | 610 | 0.655 | 0.231 |
| Fixed 32 | 95.66% | 0.1383 | 32.00 | 2410 | 2.544 | 0.345 |
| Scheduled random | 95.36% | 0.1543 | 48.00 | 3610 | 2.609 | 0.379 |
| Scheduled GradMax | 95.36% | 0.1513 | 48.00 | 3610 | 2.609 | 0.362 |
| Adaptive growth | 95.33% | 0.1486 | 24.67 | 1860 | 3.884 | 0.601 |
| Adaptive growth + deletion | 95.28% | 0.1492 | 21.83 | 1648 | 7.242 | 0.873 |
| Adaptive random + deletion | 95.55% | 0.1645 | 14.83 | 1122 | 4.659 | 0.778 |
| Fixed discovered width | 95.65% | 0.1400 | 21.83 | 1648 | 1.744 | 0.262 |
| Fixed discovered width, full budget | 95.83% | 0.1808 | 21.83 | 1648 | 7.242 | 1.048 |
