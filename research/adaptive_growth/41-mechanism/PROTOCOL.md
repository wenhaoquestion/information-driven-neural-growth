# Can buying a sign change how many weights to install?

Offline round 002 · [#41](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/41) · mechanism. Design freeze before computing risks. This is a decision problem under a specified law. Use deterministic integration and proof, with no new random draws, empirical fitting, development search or simulated outcomes to unseal.

## Inputs and timing

Use the nominal law from [the released #26 protocol](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/336f8df40f92d8c2ca16779669dc7c3f05b2e1f9/research/adaptive_growth/26-mechanism/PROTOCOL.md) (SHA-256 `7b7c6408df377484e590a12cff3cff26b0cfa6a6fce84bc7a03a657018d9dae4`) and public mathematical literature only. No earlier scores enter the calculation.

1. One empty installation sees p uniform on 0.01, …, 0.99. Relation H is +1 with probability p, otherwise −1. The hidden gains are (A, HA) for an independent standard normal A. Every design can buy the same one binary diagnostic D for 0.020. Given H it is correct with probability 0.72 independently of all else. A nonbuyer learns nothing further at this stage.
2. Use the resulting probability r of H = +1 (p on skip). Commit slot count and any sign **before** calibration. Each one-slot design can select either (a, a) or (a, −a). Two slots allow any real pair. The only persistent output parameters are these installed gains and, if applicable, the selected sign. No sign rewrite, side computation at service or encoding two values in one real.
3. Observe both unit-input calibration labels, the hidden gains plus independent unit Gaussian noise. Each design uses its own minimum squared-error refit within its commitment, with the entire available history. Predict by multiplying the stored pair by the common service input (a fair random sign). Add independent unit Gaussian noise per output to form the service law. No service feedback. Score the expected mean of squared errors over 16 requests and both outputs plus charges per installation. Linearity gives the same expectation for the released 512-installation average.

## Price and alternatives

Sweep the all-in charge c ≥ 0 per installed scalar including fitting, storage and service. Highlight c = 0.021 from #26. With its 0.016 service component held constant, a storage and fitting fee s ≥ 0 corresponds to c = 0.016 + s. Lower c is a mathematical sensitivity. Charge 0.001 for a one-slot sign route and 0.001 each for policy lookup and posterior computation to **every** design (route only for one slot). The posterior mean is computed once. Retaining a predetermined component has no calibration-time search or extra projection fee. No development charges. Price fixed analytic tables as in #26, with no charge for offline derivation. Report the number of choices, computation used for checking and separate MSE, acquisition, routing, computation and capacity charges. These are model prices.

- **Late** can order one or two slots after any purchased answer. Omission saves c only if the second slot was never installed or reserved. Both are available on demand at the stated unit price.
- **Two** always installs two. **One** always installs one and sets its sign after any purchase. Both independently optimize buying at each p and c, as does Late. A two-slot reservation pays for both even when it copies a tied prediction. Two may ignore any information and implement any one-slot prediction using its two outputs.
- **Early** chooses the count based on p alone, but still optimizes purchase, sign and refit with the same opportunities as the fixed designs. This controls for a selection gain from p alone. **Skip** is Late without purchases. Also check uninformative diagnostics (known accuracy 1/2) and the consequence of compulsory two-slot reservation. Do not relax the sign deadline in the primary comparison.

## Falsifiers and verification

For each p optimize expected bill over all feasible deterministic plans, paying for the diagnostic only on buy. Randomization cannot reduce a minimum. On exact equality prefer skip, then two slots at a count tie and positive at a sign tie. Give Early priority to skip and then two if its optimized plans tie. Report ties explicitly. Resolve structural symmetries analytically. Retain unresolved intervals if strict signs cannot be certified.

1. Locate the prices where Late costs strictly less on average than **both** One and Two. Equality with either defeats the claim. Use the affine bills of complete plans to cover continuous prices. A grid cannot establish endpoints.
2. Ask the stronger question of whether Late also beats Early. Equality defeats the claim that observing the answer before choosing capacity matters. Separately test Late against Skip. Show a price breakdown at the released price and, if needed, interior witnesses for any additional regions. Preserve nulls and failures. Separate loss differences from charge differences.
3. Derive pre-calibration Bayes risks. Use explicit quadrature error control and outward enclosures for numerical boundary claims, targeting width below 1e−8. Cross-check with a different direct Gaussian calculation. Keep proof, illustrative floating-point checks and any public arithmetic replication distinct. No extrapolation to real hardware or field learning.
