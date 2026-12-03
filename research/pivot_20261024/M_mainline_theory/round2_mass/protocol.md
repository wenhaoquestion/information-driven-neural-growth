# M2 protocol and scope

Task P09-M2-SHANNON-MASS, 2026-10-25. Only this round2_mass directory is writable for the task; M1 and all historical phases remain read-only. The three STOP paths and THREADS/current plan were checked before work. Current plan is CONTINUE09_SHANNON_MASS_ZH.md.

Target: fixed binary Shannon negative entropy; exactly six distinct interior posteriors; positive normalized masses each at least gamma; same deterministic nested hierarchy at capacities at most 3 and 4; excess costs and the corresponding unrestricted flat optima. Determine the worst asymptotic order as gamma tends to zero. No change of loss, target alphabet, or total-risk denominator.

Analytic work began with the Phase4 upper/lower proof, Phase10 padding counterexample, and three independent analytical derivations. This note is an internal protocol written during those derivations, not an external preregistration. No numerical experiment has been run or selected. The plan is analytic proof plus independent mathematical challenge, with no need to repeat M1 certificates or perform a parameter search.

Upper route: maximum-mass representatives of fine-optimal cells, regrouping into coarse-optimal cells, the existing Phase4 square-root entropy perturbation inequality, and a rigorous bound on the aggregate Hellinger displacement. This is a tool extension, not by itself a sharp-order claim.

Lower route selected for the integrated proof: w=gamma=e^(−L), delta=sqrt(log(2)/L), eta=w L², epsilon=w². Four states of mass c=(1−2w)/4 at epsilon, eta, eta+epsilon, 1−epsilon; two states of mass w at delta and 1−delta. The proof must establish eventual ordering, all six positive masses, the two flat benchmarks, and a lower bound for every hierarchy, including noncontiguous cells and unused capacity. The additional three-heavy/three-rare construction is preserved as an independently found alternative, not counted as a numerical replication.

If a numerical check becomes necessary, freeze a separate single explicit scheme before execution; existing environment only, import-time thread limits, nonblocking shared TRAINING.lock, STOP check before and during each batch, first run <=30 s, cumulative task <=300 s and files <=128 MiB. No numerical search or run is currently authorized by this protocol beyond the task's conditional allowance. Save any failure without retuning it away.

Completion criterion: a complete asymptotic upper/lower theorem or a precisely delimited unresolved gap, explicit probability-family realizability, independent proof review, and a substantive next question. Novelty and sharp leading constants are separate from the asymptotic order. No external publication, new chats, other-line intervention or training.
