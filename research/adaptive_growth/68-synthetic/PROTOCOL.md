# Can a delayed audit replace a live input?

[Issue #68](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/68) · Writer `synthetic` · Independent checker `review` · Base `12a37eed1cc6fff0fa0bd1453e17028bc5b352e1`

## Fixed law and information

Use only the released [#57 protocol](../56-synthetic/PROTOCOL.md) and [benchmarks](../56-synthetic/README.md), their [#47 calculation](../43-synthetic/results.txt), primary public literature and fresh offline mathematics. SHA-256 in that order is `29498cc5c3501fc9d827e92cfa061bd6eae5063b7309810bc447fe0b133b56cb`, `f13136978eddd4fa3622602eb1347642764814a264e852cac58e51219180f8e4` and `25c67aa352ce0f2438f36cbfa3b6b3a8f68d979f8defab5ae25ff11335b9d295`. The older uninformative log integrates out. Compare the unrestricted planners. No finite-state restriction.

One fair hidden source persists throughout the **64 requests**. At each request X and Z are fresh independent fair signs. Y copies X in world I or Z in S and flips independently with probability 1/8. All policies know this law and the horizon. Price them on the same underlying deployment by integrating the full law, without sampling, missing requests or exclusions.

1. Choose the live input set before seeing either current sign. Pay for one live read through a common baseline and allow free source switching. Commit to the conditional mean given only the past and live signs.
2. Receive Y. For a delayed audit only, the skipped sign can now be purchased if the policy has access. An earlier commitment is binding. A purchased sign arrives before the next request, too late to revise the current prediction. No other release of skipped signs. Use only the policy's own history.
3. Sum squared errors, actual use charges and upfront access fees, even for idle access. Minimize expected total bill. Give each policy full replanning at every eligible history. Storage, computation, retrieval infrastructure beyond these fees and audit delivery are otherwise unpriced.

| Policy | Second input | Upfront fee | Use price |
|---|---|---:|---:|
| One | Never | 0 | 0 |
| Live | Optional before prediction, chosen before seeing either sign | 1/2 | 5/32 |
| Commit | Optional after prediction, ordered before seeing either sign | 1/2 | c |
| Select | Optional after prediction, ordered after seeing the live sign and Y | 1/2 | c |

Break exact audit ties by skipping, then break remaining source ties in favor of X. For Live choose one sign at a tie in read count alternatives, then X. Installation ties do not count as wins. The rules may use time and all past observations. No hidden world access or revision of completed predictions.

## Tests and stop rules

- For each delayed policy and each benchmark test strict installed savings over all c ≥ 0. Check zero first. If it fails, show why no higher price can win. Otherwise bracket the transition to no strict win with certified endpoints at most 0.00000002 apart. Prove coverage between tested prices using the optimized cost function. A tie at the boundary fails. Use prices from 0 to 64 in steps of 0.00000001 for root location by bisection or interpolation, without enumerating the entire grid. The upper end exceeds the cost of all remaining single predictions. A numerical locator may suggest endpoints. Certify final decisions and endpoint signs separately using integer bounds.
- Evaluate both policies at zero, 5/32 and all reported bracket endpoints. Report errors, expected read counts, use costs, operating costs, installed bills and selection gains. At 5/32 give the break-even upfront price against each benchmark. Compare Commit with Live at identical prices to isolate the cost of late delivery. Compare Select with Commit at identical delivery times to isolate the value of waiting to order.
- Freeze the decision map by backward induction on the known law, including source, prediction coefficients and both match-contingent branches. Bind the full mapping and source files to a digest, commit and push before replay. Pricing must verify the digest. Check forward under each world with raw triples and masked observations, mass conservation, posteriors, no final audit, release timing and agreement with backward bounds. Compare reconstructed One and Live to the published 12-place bills within 0.000000000001. Use exact fractions or directed bounds. If bounds overlap, prove equality, increase precision or report the comparison unresolved.
- Check the two-request case exactly. Derive conditional values and a price interval for a strict selection gain or show it is empty. Verify the following frozen small example by raw enumeration. Its only live input on the first request is X by symmetry, and the final request selects the more likely source (X at a tie), using the conditional mean in each case. The final request buys no audit.

## Related work and public arithmetic

Melville et al., [An Expected Utility Approach to Active Feature-value Acquisition](https://www.prem-melville.com/publications/afa-icdm-05.pdf), §2 and Algorithm 1, price missing feature values in labeled training data. Rahbar et al., [Efficient Online Decision Tree Learning with Active Feature Acquisition](https://ijcai.org/proceedings/2023/0463.pdf#page=3), §4.1 and Algorithm 2, update from queried features and a subsequent label. Here the current label can guide the purchase itself and both delayed policies have exactly the same delivery time.

> A hidden source is X or Z with equal prior and stays fixed for two requests. Each request has fresh independent fair signs X and Z. Y copies the source and flips independently with probability 1/8. On the first request observe X, predict, then observe Y. For each event Y=X and Y!=X, compute the expected reduction in the second request's squared error from learning the first Z now. On the second request choose one sign before seeing either, then predict Y by its conditional mean. Which first events justify paying 1/64 for the delayed Z? Give exact fractions and brief arithmetic.
