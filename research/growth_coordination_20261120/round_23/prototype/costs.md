# Cost of revisiting a split decision

A complete stream prices both native endpoints, compares the two possible release transitions at every scored issue and replays each suffix whose learning state changed. The operating search and the computation needed to audit alternative paths are booked separately. The time in the following table includes the original input read, both prefix orders, assessment and serialization within the stream worker.

| Controlled law | Delay | Changed / ordinary switches | Executed / possible suffix issues | Median worker CPU, s | Median worker wall, s | Maximum worker RSS, MiB |
|---|---:|---:|---:|---:|---:|---:|
| Common shift then subgroup | 2 | 107 / 9,216 | 14,974 / 889,344 | 0.920 | 1.273 | 61.73 |
| Common shift then subgroup | 1 | 123 / 9,216 | 16,754 / 889,344 | 0.991 | 1.449 | 67.03 |
| Persistent subgroup | 2 | 48 / 9,216 | 6,487 / 889,344 | 0.749 | 0.970 | 59.42 |
| Stationary | 2 | 38 / 9,216 | 3,895 / 889,344 | 0.645 | 0.788 | 58.84 |

The cached-prefix all-switch workload contains 3,557,376 possible suffix issue visits. The optimized engine visited 42,110 (1.18%), avoiding 3,515,266 visits. This measures eliminated work in issue units. The runner also executed 4,608 warm issues, 36,864 scored native issues and 36,864 same-origin alternative releases. There were 37,180 snapshots and 110,592 operational state digests.

## Primary search prices by target phase

The native column counts candidates ranked on issues actually served by the original prefix. The suffix column counts candidates ranked when a switched decision required a continuation. The alternative release duplicates the same-history gate evidence and any frozen A pricing on that release.

| Target phase | Order | Native issues | Suffix visits | Native / suffix candidates | Native / alternative release A loss terms |
|---|---|---:|---:|---:|---:|
| stable | G_prefix | 768 | 62 | 282,301 / 34,487 | 96,518 / 96,518 |
| stable | U_prefix | 768 | 76 | 269,815 / 31,508 | 95,914 / 95,914 |
| phase_one | G_prefix | 1,536 | 2,687 | 575,091 / 1,101,898 | 169,129 / 169,129 |
| phase_one | U_prefix | 1,536 | 2,334 | 745,260 / 1,183,277 | 174,197 / 174,197 |
| phase_two | G_prefix | 2,304 | 5,198 | 1,185,064 / 1,750,822 | 286,971 / 286,971 |
| phase_two | U_prefix | 2,304 | 4,617 | 438,830 / 1,005,515 | 228,242 / 228,242 |
| full | G_prefix | 4,608 | 7,947 | 2,042,456 / 2,887,207 | 552,618 / 552,618 |
| full | U_prefix | 4,608 | 7,027 | 1,453,905 / 2,220,300 | 498,353 / 498,353 |

The six-worker run took 29.86 wall seconds and 102.22 combined CPU seconds. The largest individual stream worker used 70,287,360 bytes of RSS. The coordinator reached 54,067,200 bytes. Stream workers had independent lifetimes. These high-water marks do not identify the simultaneous peak of the full run.

Across individual streams the highest retained numeric head-buffer estimate, including simultaneously live snapshots, was 304,384 bytes. Saved checkpoints alone peaked at 222,720 bytes. Those head-buffer counts exclude Python objects, the data tape, emitted traces and file I/O. The six deterministic exports together occupy 31,763,233 bytes. The case and bank archives stay in Round 22.

[Per-seed timing and memory](results/runtime.json) · [All per-phase work](results/controlled_work.csv) · [Native and terminal subsets](results/native_and_terminal_work.csv) · [Work and stage commitments](results/controlled_paths.jsonl.gz) · [Original output sizes](results/controlled.json)
