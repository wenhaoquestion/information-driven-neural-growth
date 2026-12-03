# R04-F02 finite source-mass envelope design

Status: draft source only; no strict or type/axiom audit credit yet.

Original target: `F01-sharp-source-mass-cor-sharp-mass-order`, phase4/publication/finite/manuscript/sharp_source_mass.tex, `cor:sharp-mass-order`.

The mathematical domain is all positive four-state source mass vectors, arbitrary finite target alphabets with arbitrary posterior zeros, and positive flat total-risk benchmarks at two and three states. `SourceMassEnvelope.Source` indexes all finite target cardinalities by a natural number; `canonicalSource_preserves_risks` and the separate exact reindexing module cover every other finite alphabet without changing any deterministic partition risk, flat benchmark, or channel risk.

`HierarchyChannels` constructs real deterministic channels from each hierarchy by bijectively labeling actual nonempty cells. Refinement is used to construct the coarsening map. No model inclusion or risk identity is an assumption. Generic entropy-mass nonnegativity bounds the stochastic infimum below, including unused output labels.

`SourceMassEnvelope` uses a finite minimum over all complete hierarchies and the actual infimum over every row-stochastic Fin4-to-Fin3 encoder and Fin3-to-Fin2 coarsener. Its envelopes are actual real suprema over the whole source class. A uniform source proves nonemptiness for every gamma <= 1/4. The fully proved source-mass hierarchy theorem gives boundedness above by K_gamma and genuine stochastic inclusion transfers the upper bound.

`SourceMassSharpOrder` converts the already derived deterministic and stochastic rare-family normalized limits into uniform positive lower constants. The exact substitution L=log(1/gamma) gives rareWeight(L)=gamma. The constructed source has all masses at least gamma and positive benchmarks. It therefore supplies actual members of both supremum sets. The theorem states common positive constants c,C,gamma0 with both envelopes between c sqrt(log(1/gamma)) and C sqrt(log(1/gamma)) on 0<gamma<=gamma0, the claimed Theta order. It uses C=6 and c=deterministicCoefficient/4; it does not claim the worst-case leading constant is sharp.

Compiler ownership: structural_proofs holds slot #2 for O2; root holds #1. These modules must remain draft-only until a slot is explicitly granted.
