# Sharing past observations replaces a private port when the source is common

[Issue #116](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/116) · [Protocol](PROTOCOL.md) · [Proof](PROOF.md) · [All bills](results.txt) · [Order checks](audit.txt)

**With a common source, disclosure is worth about 2.11636 to a fixed-date pair and 2.10996 to an adaptive pair.** These are one-time fees for both learners over all 64 requests. With disclosure both classes enroll one learner, rent on the first request and never install. Their bills tie exactly. With independent sources disclosure is worth zero, and the original timing gain survives.

## What changes when histories are shared?

Each learner has its own fresh fair signs X and Z. A persistent index selects the sign copied by its outcome with a 1/8 flip. The index is X with probability 9/16. It is either common to both learners or drawn independently. One live sign is included per learner. A membership costs 1/16 and a rental costs 9/32. Only the first request limits the pair to one rental. Installing a port costs 1/2 once and 5/32 per second read. All purchase and read choices precede the current signs.

Private learners preassign the first rental opportunity and see only their own histories. Disclosure releases delivered observations and outcomes **after both predictions and both outcomes**. Skipped signs stay hidden. The fixed class chooses each binding installation date before service, including never, and still adapts all reads. The adaptive class may also condition purchases on its legal past.

| Source indices | Information | Best fixed bill | Best adaptive bill | Timing saving |
|---|---|---:|---:|---:|
| Independent | Private | 60.844647673959 | 60.838255127456 | 0.006392546503 |
| Independent | Disclosed, fee excluded | 60.844647673959 | 60.838255127456 | 0.006392546503 |
| Common | Private | 60.844647673959 | 60.838255127456 | 0.006392546503 |
| Common | Disclosed, fee excluded | 58.728290426152 | 58.728290426152 | 0 |

The first three rows share the same optimal local rules. With independent sources the partner adds no relevant evidence. Under privacy even a common source leaves each learner with the same local experiment. The shared-source private histories can be correlated, but their expected losses still add. The independent disclosed row reproduces [#105 at h = 1](../104-synthetic/results.txt).

| Winning rules | Error | Orders | Rentals | Installed reads | Entry | Rental fees | Order fees | Installed fees |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Local, fixed | 59.037719 | 1 | 2.633363 | 3.224288 | 0.062500 | 0.740633 | 0.500000 | 0.503795 |
| Local, adaptive | 59.833687 | 0.198893 | 2.633363 | 0.652724 | 0.062500 | 0.740633 | 0.099447 | 0.101988 |
| Common disclosed, either | 58.240167 | 0 | 1.513326 | 0 | 0.062500 | 0.425623 | 0 | 0 |

All entries are expectations. Under local rules one learner rents and the **nonmember** either installs immediately under fixed dates or orders on about 19.89% of paths under adaptive timing. With common disclosed evidence, even the fixed plan with no memberships and no purchases costs just 58.747800938588. One membership improves it by another 0.019510512436. A second membership raises the bill.

### An observation that changes the next read

Suppose A reads X and B rents both signs on request one, as in the common disclosed optimum. A's X matches its outcome. B's signs differ and B's outcome matches Z. A alone would put probability 9/13 on X. Combining the two likelihoods gives odds $(9/7)(7/4)(1/7)=9/28$, hence probability **9/37**. On request two the common policy reads Z for each learner and skips rental. A using only its own history under adaptive private timing would read X. The first predictions cannot benefit from the later disclosure.

## Optional disclosure at the same fee

Let $S$ be the common disclosed bill before the fee, $F$ the private fixed bill and $A$ the private adaptive bill. At a joint fee $g\ge0$ with a shared source, the optimized bills are $\min(F,S+g)$ and $\min(A,S+g)$. The following enclosures use unrounded totals.

| Break-even fee | Certified interval |
|---|---|
| Adaptive $\alpha=A-S$ | [2.10996470130387, 2.10996470130388] |
| Fixed $\beta=F-S$ | [2.11635724780723, 2.11635724780724] |

- **Through $\alpha$**, both classes can attain the disclosed bill. Timing saves zero. At $\alpha$ the adaptive class can also attain it privately, with a positive order probability.
- **Between $\alpha$ and $\beta$**, the adaptive class stays private and the fixed class buys disclosure. Timing saves $g-\alpha$.
- **From $\beta$ onward**, the full private saving $F-A$ applies. Its certified interval is [0.00639254650335, 0.00639254650336]. At $\beta$ the fixed class can choose either contract.

At an exact fee tie the convention declines disclosure. Both choices remain optimal there. The intervals bracket the two exact roots. There are no additional fee transitions. With independent sources both break-even fees are exactly zero. Free disclosure ties privacy, any positive fee selects privacy, and timing saves $F-A$ throughout.

## Checks and limits

The [proof](PROOF.md) reduces all binding date pairs and lotteries, including asymmetric plans, and explains why common-source disclosure requires a joint continuation. A second calculation considers every immediate order subset even if a port would sit idle. Over 1,036,288 joint time-belief nodes, the smallest certified premium for ordering versus making no further purchase is **0.119653796013**. Backward induction excludes any optimal purchase under common-source disclosure. The timing tie follows without rounding.

[Nayyar and Teneketzis](https://arxiv.org/pdf/0910.5264#page=1) study two observers learning a binary hypothesis with a final message. [Sudhakara et al., Theorem 1](https://arxiv.org/pdf/2104.10923#page=5) optimize communication and control using a coordinator. Here the disclosure decision is made once, while acquisition of new signals remains adaptive. These results concern the stated synthetic laws. They assume known probabilities, costless filtering and no extra cost for storage or transmission beyond the disclosure fee. They give no general result about neural parameter growth.

## Reproduce

Use Python 3.12.3, standard library only, with assertions enabled. Run from this directory. The [protocol](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/0ecc437e1f762c58dc34d871d82d0c8a6f24be61) and [policy seal](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/50fe1548f2db690bfaec1bc3b22cfc115dc1afcb) were pushed before the main replay.

```bash
set -eo pipefail
python -B example.py
python -B plan.py | diff -u seal.json -
python -B replay.py | diff -u results.txt -
python -B audit.py | diff -u audit.txt -
```

The [replay](results.txt) labels the local and pooled rules by timing class F or A and starting contract pair. N means no membership or port, R means rental membership and L means a port bought immediately. Slot order can be exchanged. The separate two-request diagnostic fixes all reads to X. Raw enumeration and one isolated public arithmetic check agreed on private error 3193127/985088, disclosed error 1569622649/489420800 and fee 3949722/114946975.
