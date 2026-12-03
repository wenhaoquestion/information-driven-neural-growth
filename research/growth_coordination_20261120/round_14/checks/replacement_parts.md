# What paid for a qualified replacement?

After the original interaction retired, mutable-two qualified **224 replacements on the delayed clock and 350 on the prompt clock**. Every one proposed a false new signed term while the shared part of the two forecasts already contained the entire remaining truth, $V$. In **104 of 224** delayed and **153 of 350** prompt qualifications, adding the proposed term actually increased loss on the confirmation block. All 24 seeds exhibited this on each clock. Removing the incumbent term supplied enough gain to pass the registered replacement gate anyway. [Frozen event ledger](replacement_parts.csv.gz) · [Phase and seed counts](replacement_parts.json)

For example, on seed 91400's delayed clock, block 123 compared $S=(212,233)$ to $T=(211,233)$. ID 233 was the surviving true term. Removing 212 reduced loss from 46.380 to 34.260 nats. Adding 211 brought loss back up to 38.820. The composite gain of 7.560 nats cleared both $\ln 10$ and $\ln 20$, while the addition itself cost 4.560 nats. The registered gate installed the replacement at issue 125. [Event-level calculation](replacement_parts.csv.gz)

## Frozen threshold comparisons

For each archived incumbent $S$ and challenger $T$, let $K=S\cap T$ be their common signed entries. Write $d=L(S)-L(K)$, $a=L(K)-L(T)$ and $g=L(S)-L(T)=d+a$. Positive gain denotes lower loss. The registered qualification used $g\ge\ln 10$. The table applies each indicated test to **all frozen replacement comparisons** in that row. Counts include terminal qualifications.

| Clock and confirmation phase | Reviews | Registered $g\ge\ln 10$ | Of those, $a<0$ | $a\ge\ln 10$ | $d\ge\ln 20$ | $g\ge\ln 20$ | $g\ge\ln 10$ and $a\ge\ln 10$ | $g\ge\ln 20$ and $a\ge\ln 10$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Delayed, all phases | 1,310 | 259 | 109 | 166 | 250 | 161 | 39 | 30 |
| Prompt, all phases | 2,260 | 394 | 155 | 210 | 416 | 282 | 57 | 47 |
| Delayed, after retirement | 1,084 | 224 | 104 | 21 | 238 | 138 | 15 | 15 |
| Prompt, after retirement | 1,979 | 350 | 153 | 32 | 403 | 250 | 23 | 21 |

“True new term” means an exact signed ID in the law on the confirmation issue. All 1,084 delayed and 1,979 prompt post-retirement replacement proposals added a false ID. Among the 224 and 350 registered qualifiers, 201 and 323 added a term on an unrelated pair, respectively. The other 23 and 27 put a coefficient back on the retired original pair. None of the five delayed or seven prompt proposals to change the surviving true pair to a wrong coefficient qualified. Each clock had 24 qualifying replacements removing the exact original $U$, one per seed. Their new terms increased confirmation loss in **20/24 delayed and 23/24 prompt**. None of those 48 additions beat deletion alone by $\ln 10$. [Counts by new term and removed term](replacement_parts.json)

The coexistence phase shows the tradeoff. The original gate qualified 21 delayed and 23 prompt replacements that added an exact true ID. All 21 and 23 also cleared $\ln 10$ against the common substate. Requiring $\ln 20$ against the incumbent retained only 12 and 15. The stronger net threshold can discard true additions even when the additions have ample incremental support on that block. [Phase and truth breakdown](replacement_parts.json)

One illustrative disposition gives $T$ priority when $g\ge\ln 20$ and $a\ge\ln 10$. Otherwise it chooses $K$ when $d\ge\ln 20$, and $S$ in the remaining cases. Of the **originally qualified post-retirement** reviews, this assigns $(T,K,S)=(15,121,88)$ delayed and $(21,216,113)$ prompt. Of the 24 qualifying swaps per clock that removed $U$, it assigns $(0,21,3)$ and $(0,23,1)$. The audit preserves ties, failures and terminal rows. Of 22 delayed and 16 prompt terminal replacement reviews, four and five qualified under the original rule, with zero subsequent service. None passed the two tests for $T$ in the illustration. [Full menu dispositions](replacement_parts.json)

## Reconstruction and scope

The calculation reads the released primary add-then-retire-old archive, checks its SHA-256 against the verification receipt, and identifies nominations from the issued active and shadow IDs for all 24 seeds and both clocks. It scores $S$ and $T$ from their held probabilities on valid labels from that same issue. It reconstructs all three forecasts from the original issued base probability, packed features and signed full IDs, and uses the reconstructed $K$ forecast for its loss. The largest endpoint probability discrepancy was $1.11\times10^{-16}$. All 3,570 replacements matched the published review rows and dispositions, including failures and terminal releases. The gain identity held with zero observed residual. Published gains matched within $2.14\times10^{-14}$ nats. Phase is defined by the confirmation issue. Retirement starts at global issue 120, scored block 97. [Verified controlled ledger](../prototype/ledger_verification.json) · [Published reviews](../prototype/results/reviews.csv) · [Reproduction script](replacement_parts.py)

These retrospective choices hold each original proposal and its incumbent fixed. Changing an earlier disposition would change later incumbents, neighborhoods and review schedules. The counts measure what the frozen challenges supported on their confirmation blocks. They give no deployed loss, service duration or repeated-testing guarantee for a different gate.
