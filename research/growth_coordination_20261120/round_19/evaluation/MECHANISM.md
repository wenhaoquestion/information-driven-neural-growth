# When an Elliott Bay forecast split entered service

The conditional grower installed two splits on each release clock. Its conditional loss was **39.858 nats lower than the adaptive root on the delayed clock and 43.710 lower on the prompt clock** across 2,663 complete hours when exactly one direction was busy. The fixed dictionary of stumps did better still, by 28.793 and 31.497 nats respectively. Of the four installed conditional splits, three beat the best historical unsplit parent in the first month of service. The fourth beat that parent at confirmation and lost 0.174 nat against it in February 2025. [All split comparisons](split_parent.csv) · [Scores and monthly trees](mechanism.json)

## The four installed conditional splits

History and confirmation use the conditional direction score. A positive gain is a reduction in loss. The “old” tree is the incumbent actually serving at nomination. For the “parent” comparison, only the edited leaf can change its coefficient. The other leaves and all splits remain fixed. The independent reconstruction tried all 11 allowed coefficients on the original ranking history and reproduced the selected parent in every case. The gate compares the nominee with the incumbent and requires a gain of at least ln(10), approximately 2.303 nats. The saved parent comparison measures how much additional benefit the split provided. [Review decisions](review_service.csv) · [Original prospective probabilities](shadows.csv.gz)

| Clock | Nominated → first served | Split at local hour | Historical discordant hours below / above cut within the edited leaf | History gain vs parent | Confirmation gain vs old | Confirmation gain vs parent | First service gain vs parent | Complete / discordant hours in first service |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Delayed | Aug → Oct 2024 | 14 | 5 / 2 | 1.837 | 9.688 | 0.444 | 5.049 | 744 / 37 |
| Delayed | Oct → Dec 2024 | 16 | 2 / 32 | 0.985 | 2.841 | 2.841 | 6.081 | 744 / 58 |
| Prompt | Jul → Aug 2024 | 14 | 5 / 2 | 1.838 | 13.703 | 2.789 | 0.372 | 741 / 25 |
| Prompt | Dec 2024 → Feb 2025 | 18 | 23 / 41 | 8.581 | 3.963 | 2.744 | −0.174 | 672 / 30 |

Both clocks began with a warm root offset of +1.5 on the log odds of northbound versus southbound busy given discordance. Their first split retained +1.5 before 14:00 and assigned −1.5 from 14:00 on. On the delayed clock, the second split put +1.5 on 14:00–15:59 and −1.5 from 16:00. On the prompt clock, the second split put +1 on 14:00–17:59 and −1.5 from 18:00. For the first delayed split, an unsplit refit accounted for 9.244 of the 9.688 confirmation nats. The ensuing held-out comparison still favored the split. [Original tree encodings and service intervals](state_runs.csv) · [Captured first-service probabilities](split_service.csv.gz)

| Clock | Initial root service | First split until next edit | Second split through Dec 2025 | Gain over frozen warm root across the holdout |
|---|---|---|---|---:|
| Delayed | 21 months, 2,112 discordant hours | 2 months, 89 discordant hours, +4.015 nats vs old | 13 months, 462 discordant hours, +22.030 nats vs old | 73.025 |
| Prompt | 19 months, 2,064 discordant hours | 6 months, 234 discordant hours, +39.769 nats vs old | 11 months, 365 discordant hours, +22.937 nats vs old | 91.760 |

An interval ends at the next installed edit. To attribute the full difference from a frozen warm root, keep comparing each installed tree with its predecessor through December 2025 on the original base forecasts. The delayed suffix gains sum to 50.995 + 22.030 = 73.025 nats. The prompt gains sum to 68.823 + 22.937 = 91.760. The same accounting recovered conditional, four-state and mean marginal loss differences for each of the nine deterministic trees. The growing model and the adaptive root were tied in 2023. Its annual conditional gains over the adaptive root were +45.147 and −5.289 in 2024 and 2025 on the delayed clock, and +26.155 and +17.555 on the prompt clock. [Service and suffix losses](state_runs.csv) · [Original probabilities and outcomes](panels.csv.gz)

## Waiting, rejection and competing policies

Across 36 target issues, a delayed release could change a subsequent issue 34 times. A prompt release could do so 35 times. In the table, upper crossings include terminal crossings. The installs column counts edits that actually reached a new issue. Counts combine all admissible edit types within each arm. [All stage scores, timestamps and retirement reasons](stage_service.csv) · [All decisions](review_service.csv)

| Clock | Gated arm | Reviews | Upper / lower / four-panel horizon / terminal censor | Edits installed | Shadow panels used / issued | Months with multiple leaves |
|---|---|---:|---|---:|---|---:|
| Delayed | Conditional grow | 8 | 2 / 1 / 4 / 1 | 2 | 24 / 27 | 15 |
| Delayed | Conditional root | 5 | 3 / 2 / 0 / 0 | 2 | 9 / 13 | 0 |
| Delayed | Marginal grow | 9 | 2 / 3 / 4 / 0 | 2 | 21 / 26 | 12 |
| Delayed | Marginal root | 5 | 2 / 1 / 1 / 1 | 2 | 12 / 15 | 0 |
| Delayed | Warm topology with refits | 8 | 3 / 3 / 2 / 0 | 2 | 17 / 22 | 36 |
| Prompt | Conditional grow | 9 | 2 / 2 / 4 / 1 | 2 | 29 / 29 | 17 |
| Prompt | Conditional root | 10 | 6 / 3 / 1 / 0 | 5 | 18 / 18 | 0 |
| Prompt | Marginal grow | 12 | 6 / 1 / 4 / 1 | 6 | 34 / 34 | 33 |
| Prompt | Marginal root | 7 | 4 / 1 / 1 / 1 | 4 | 16 / 16 | 0 |
| Prompt | Warm topology with refits | 9 | 2 / 2 / 5 / 0 | 2 | 29 / 29 | 36 |

On the delayed clock, 20 issued shadow panels arrived after the corresponding review had closed. The stage table retains their original predictions and retrospective scores. They contributed zero to decisions. The prompt clock discarded none. Terminal upper crossings gave the conditional root zero subsequent service on both clocks and the warm-topology arm zero subsequent service on the delayed clock. Both primary growers ended with a censored root-or-leaf refit review. In the prompt grower, the January and February 2024 rankings each had zero discordant training hours and zero eligible splits. Neither grew. In the delayed grower, the four panels for the November 2023 split nomination together supplied just one discordant observation. The review expired. [Stage evidence](stage_service.csv) · [Monthly support, eligible splits and candidate counts](mechanism.json)

The marginal-score grower installed one split and one merge on the delayed clock. On the prompt clock it installed three splits, two merges and one refit. First-service marginal gains against the best unsplit parent were +4.053 nats for the delayed split and −2.659, +0.026 and +1.137 for the prompt splits. The middle prompt comparison involved 187 complete hours and zero discordant hours. Marginal probabilities can change on concordant hours. The last prompt split reduced first-month marginal loss against its refitted parent, yet increased marginal loss by 21.355 nats against its incumbent over the four months before the next edit. These comparisons use different references and durations. [Split diagnostics](split_parent.csv) · [Installed intervals](review_service.csv)

Immediate editing installed 22 and 23 changes on the delayed and prompt clocks, including six splits per clock. On first service against the independently matched parent, delayed immediate splits had one gain, three losses and two ties within 1e−10 nat. Prompt immediate splits had three gains, two losses and one tie. Both warm-greedy trees started with three leaves. Their two greedy steps lost 8.807 and 17.696 conditional nats in January 2023 on the delayed clock, and lost 0.940 and 0.039 on the prompt clock. The first warm step was an intermediate tree. The second was the one retained for service. The unchanged base, fixed warm root and fixed warm tree each occupied one service run. The bank, month-of-year, pooled and independence controls have original probabilities and recorded losses for every issue. [Warm commissioning receipts](commission.json) · [First-service status of each candidate](split_parent.csv) · [All control scores](mechanism.json)

## Coverage and verification

The 17,882 complete hours out of 26,298 intended supplied all comparable joint and marginal scores. The conditional comparisons use the 2,663 discordant complete hours, of which 2,494 were northbound only. Annual discordant counts were 2,019 in 2023, 240 in 2024 and 404 in 2025. An additional 5,638 hours had only a north reading, four had only a south reading and 2,774 had neither. Availability and traffic mix both changed. The City describes equipment replacement in summer 2024 without an exact date. The timing of an installed split cannot identify a hardware effect. The intended-hour missing-completion bounds and top-K schedule outcomes are separate endpoints. [Source custody and outages](source/README.md) · [City catalogue](https://data.seattle.gov/d/4qej-qvrz) · [Registered endpoints](OUTCOMES_PROTOCOL.md)

The independent audit reconstructed the 72 calendar cells, routed every deterministic tree and rescored all archived incumbent, candidate and parent probabilities on the original complete pairs. In this tree family a directional offset preserves quiet, both-busy and total discordance mass. Each measured joint loss difference therefore matched its conditional loss difference in total nats. The five original input hashes matched the issuance receipt. The postprocessor and its synthetic tests were sealed separately after issuance began and before its author opened any original model ledger. Its outputs contain 127 reviews and immediate edits, 229 prospective stages, 91 service runs and 50 split-parent records. [Postprocessor seal](service_analysis_lock.json) · [Original execution receipt](execution_receipt.json) · [Output hashes](mechanism.json)
