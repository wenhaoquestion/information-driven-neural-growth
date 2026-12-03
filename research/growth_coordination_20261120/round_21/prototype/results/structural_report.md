# Branch discovery from a single working meter

Under persistent subgroup drift and permanent B outage, A-supported growth served the exact A function in 1,495 of 3,840 post-change issues at the delayed clock. Legacy growth did so in 0. The number of seeds never serving a branch after onset was 0/24 and 24/24, respectively.

## Structural service on the permanent outage

Service counts the actual forecast during each of 160 changed issues on each of 24 seeds at the two-block delay. Effective predicate dependence requires a change in output for at least one pair of the 4,096 feature vectors differing at that coordinate. Full-joint correctness also requires the true conditional B distribution, which changes under second-meter drift.

| Law | Arm | Seeds never serving a branch | Signal / nuisance issues | Exact A / joint issues | Adopted split / refit / merge |
|---|---|---:|---:|---:|---:|
| subgroup | immediate | 0 | 3741 / 3273 | 351 / 351 | 129 / 3202 / 121 |
| subgroup | a_support | 0 | 3683 / 2001 | 1495 / 1495 | 65 / 43 / 26 |
| subgroup | legacy | 24 | 0 / 0 | 0 / 0 | 0 / 18 / 0 |
| subgroup | root | 24 | 0 / 0 | 0 / 0 | 0 / 22 / 0 |
| uniform | immediate | 0 | 0 / 3756 | 71 / 71 | 1319 / 1018 / 1319 |
| uniform | a_support | 0 | 0 / 2740 | 982 / 982 | 82 / 25 / 55 |
| uniform | legacy | 24 | 0 / 0 | 3544 / 3544 | 0 / 73 / 0 |
| uniform | root | 24 | 0 / 0 | 3544 / 3544 | 0 / 74 / 0 |
| second_only | immediate | 0 | 0 / 3825 | 5 / 0 | 1126 / 1572 / 1131 |
| second_only | a_support | 7 | 0 / 1828 | 1268 / 0 | 35 / 6 / 17 |
| second_only | legacy | 24 | 0 / 0 | 2023 / 0 | 0 / 14 / 0 |
| second_only | root | 24 | 0 / 0 | 1654 / 0 | 0 / 13 / 0 |
| interaction | immediate | 0 | 1268 / 3499 | 31 / 31 | 1020 / 1760 / 1018 |
| interaction | a_support | 8 | 196 / 1989 | 0 / 0 | 46 / 11 / 25 |
| interaction | legacy | 24 | 0 / 0 | 0 / 0 | 0 / 24 / 0 |
| interaction | root | 24 | 0 / 0 | 0 / 0 | 0 / 25 / 0 |
| stationary | immediate | 0 | 0 / 3825 | 5 / 5 | 1126 / 1572 / 1131 |
| stationary | a_support | 7 | 0 / 1828 | 1268 / 1268 | 35 / 6 / 17 |
| stationary | legacy | 24 | 0 / 0 | 2023 / 2023 | 0 / 14 / 0 |
| stationary | root | 24 | 0 / 0 | 1654 / 1654 | 0 / 13 / 0 |

## What each supported split added beyond refitting its parent

The table covers prospective split nominations from block 56 onward under permanent B outage. An accepted split competes with the frozen best unsplit historical parent on the same original issues. Confirmation and first-service gains use nats of parent loss minus split loss. The A audit gains use held-out A observations that supplied no evidence to the learner. Hour replacements and busy-hit differences refer to the two first-service six-hour A schedules.

| Law | Arm | Nominated / installed | Confirmation known / audit gain | First service known / audit gain | Positive first-service audit gains | First-service replaced hours / busy-hit gain |
|---|---|---:|---:|---:|---:|---:|
| subgroup | a_support | 502 / 64 | 184.87 / 32.29 | 85.41 / 35.49 | 42 | 142 / +27 |
| subgroup | legacy | 0 / 0 | 0.00 / 0.00 | 0.00 / 0.00 | 0 | 0 / +0 |
| uniform | a_support | 711 / 81 | 35.76 / -28.14 | -29.69 / -7.67 | 36 | 243 / -8 |
| uniform | legacy | 0 / 0 | 0.00 / 0.00 | 0.00 / 0.00 | 0 | 0 / +0 |
| second_only | a_support | 833 / 35 | 47.75 / -8.15 | -14.84 / -8.56 | 11 | 116 / +0 |
| second_only | legacy | 0 / 0 | 0.00 / 0.00 | 0.00 / 0.00 | 0 | 0 / +0 |
| interaction | a_support | 809 / 46 | 51.29 / -19.06 | -26.96 / -10.85 | 18 | 141 / +1 |
| interaction | legacy | 0 / 0 | 0.00 / 0.00 | 0.00 / 0.00 | 0 | 0 / +0 |
| stationary | a_support | 833 / 35 | 47.75 / -8.15 | -14.84 / -8.56 | 11 | 116 / +0 |
| stationary | legacy | 0 / 0 | 0.00 / 0.00 | 0.00 / 0.00 | 0 | 0 / +0 |

## Losing all legacy split support

This comparison starts with the first issue whose four most recent releases all suffered the B outage. It therefore starts at global issue 29 under delay two and 28 under delay one. In recovery it ends immediately before the release of block 120. Counts pool the five laws and all 24 seeds. Each arm is evaluated at its own free search issues and incumbent leaves. Effective locations require positive support in both children.

| Clock | Scenario | Arm | Searches | Legal leaf–predicate locations | A-eligible / legacy-eligible |
|---:|---|---|---:|---:|---:|
| 1 | permanent | a_support | 7042 | 90570 | 90570 / 0 |
| 1 | permanent | legacy | 9793 | 117766 | 117766 / 0 |
| 1 | recovery | a_support | 3496 | 44231 | 44231 / 0 |
| 1 | recovery | legacy | 4604 | 55498 | 55498 / 0 |
| 2 | permanent | a_support | 5354 | 71812 | 71812 / 0 |
| 2 | permanent | legacy | 8141 | 97992 | 97992 / 0 |
| 2 | recovery | a_support | 2684 | 35685 | 35685 / 0 |
| 2 | recovery | legacy | 3860 | 46620 | 46620 / 0 |

The archived rows include warm/adaptive first service, rejected nominations, every issued shadow and terminal and discarded stages. The window-level service archive retains the never-growing paths. Origin dates the proposal; decisive_origin dates the evidence that closed it; effective_issue is the first authorized service. Presenting the three dates separately keeps a terminal qualification from counting as deployment. [Ranked locations and support](structure_rankings.csv.gz) · [Window search totals](structure_search.csv) · [Per-seed service](structure_service.csv) · [Original shadow gains](structure_stages.csv.gz) · [All decisions](structure_reviews.csv.gz) · [First-service gain and selected hours](structure_first_service.csv.gz)
