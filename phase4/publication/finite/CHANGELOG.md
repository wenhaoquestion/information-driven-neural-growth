# Scientific provenance and revision ledger

## Publication preparation of existing findings

- Read and audited P1's full source, included general-loss proof, code, raw results, bibliography, and archived primary sources.
- Applied supplied Wenyu Huang / University of California San Diego author block and PDF metadata.
- Removed chronology and internal search-confidence language; added precise comparisons with No (2019) and the Arutyunova–Röglin journal version (2025).
- Reproduced all original main numerical files byte for byte, rebuilt and inspected a 17-page editorial-only candidate, and clean-built its 9-file source archive.
- Preserved that completed state under `research/editorial_snapshot/` before further changes.

## New Phase IV mathematics

- Proved a scalar log-likelihood moment bound and derived a square-root entropy perturbation inequality. These are treated as analytic tools whose independent priority is not claimed.
- Used one-sided posterior replacement to prove the regrouping estimate `t <= 4 A + 4 C_gamma r`, where `A=D2*`, `r=D3*`, and `C_gamma=2+log(1/gamma)`.
- Balanced a refinement of optimal two-cell clustering against the hierarchy preserving the optimal three-cell pair, obtaining `2+2 sqrt(3+log(1/gamma))` for every four-state source.
- Combined that upper bound with the existing lower family to establish the matching worst-case order `Theta(sqrt(log(1/gamma)))` for deterministic and stochastic refinements. This closes an explicitly unresolved problem in original P1; it does not determine the sharp worst-case leading coefficient.
- Integrated complete proofs into `manuscript/sharp_source_mass.tex`; preserved the first derivation in `phase4/reviews/finite_sharp_rate_discovery.md` and the earlier logarithmic proof in the editorial snapshot.

## New actual calculations

- Seed 20260914: 4,000 entropy-vector cases with dimensions 2–16; 1,204 four-state distributions with target sizes 2–8 and explicit degeneracies; 14 cases recomputed at 90 decimal digits.
- All assertions passed. Largest tested squared Lipschitz fraction: 0.92884; gradient fraction: 0.93670.
- Saved complete raw inputs and outcomes. New figure shows proved universal envelopes and saved family values, with no claim of a numerical universal optimum.

## Independent review and limits

The lead and an independent adversarial theory agent separately checked the new inequality, replacement argument, zero-optimum cases, and empty-cell repair. The latter requested an explicit source-cell term in the regrouping proof; the final proof includes it. This is internal review, not author verification or external peer review. Bounded primary-source inspection did not identify an equivalent hierarchy-rate theorem, but it does not establish worldwide priority. Public release remains unapproved.
