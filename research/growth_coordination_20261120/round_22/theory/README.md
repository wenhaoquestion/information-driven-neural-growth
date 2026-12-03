# When should a split have to beat its refitted parent?

**The extra hurdle helped the controlled deployment when both policies could fall back to the refitted parent.** Under two-block feedback it saved 14.256 nats per seed on the common-then-subgroup law across 73,573 withheld A readings. Its paired interval was [5.358, 23.155]. Disabling fallback reversed the effect to −41.033 nats per seed. On the public Chief Sealth archive none of the 8,615 withheld audit hours supplied a valid northbound reading. The issued primary probabilities were equal on every original target hour, giving zero paired gain over every completion. There is no measured field loss per valid reading. [Registered design](../BRIEF.md) · [Scored predictions, including the misses](PREDICTION_RESULTS.md)

On a shared review, let I be the incumbent, P the unsplit refit chosen from the original history, and T the nominated split. Write g(U,V) for V’s loss minus U’s loss on the same released A readings. Both primary rules close when g(T,I) reaches ±ln 20 or at the fourth release. The identity **g(T,I)=g(P,I)+g(T,P)** shows what the extra test can change. At an upper crossing the guard can deny T if g(T,P)<ln 10. It then serves P when g(P,I)≥ln 20 and otherwise keeps I. At other authoritative closes both rules make the same decision on the same history. A refit can improve a forecast while the new branch adds nothing. [Exhaustive decision cases](LOCAL_RISK.md)

| Question | Finding |
|---|---|
| What does a passing review establish? | Under a correct conditional likelihood for I, a split qualifies with probability at most 5% and either T or P with probability at most 10%. When P is true the guarded split bound is 10%. Under arbitrary within-panel dependence a false split can pass 50% of the time with every hourly marginal correct. These bounds concern one prespecified review. [Proofs and exact falsifiers](EVIDENCE.md) |
| How much can a small child prove? | With a quarter-logit difference on only 96 exposed rows the native example supplies .693386 nats of KL between T and P. Any 10%-size test has power at most .577586. The actual matched rule chooses the true split with probability .00003946. A separate four-reading example can cross each threshold individually but never both together. [Count reduction and information bounds](LOCAL_RISK.md) |
| What does waiting gain or cost? | At one reachable review, letting the candidate continue after an early whole-model close raises admission of a true split from 71.74% to 95.01%. Under true P it raises spurious admission from 2.41% to 3.08% and costs .366 nats through the first common fresh panel. [Exact joint distribution and service clock](PATIENCE.md) |
| Can a useful parent win every frozen comparison and still lose later? | Yes. In a two-feature construction the parent saves 2.975 nats across all 19 subsequent frozen comparisons. The unguarded learner uses its surviving split to learn two refinements and saves 33.101 nats on the full deployment. The independent count calculation matches all eight native paths across clocks and fallback settings. [Constructed deployment](PATHS.md) |
| What does a fixed alternative buy? | The correct X stump saves 3.595 expected nats per 64 hours over the best grid root in the asymmetric subgroup. The deployed fixed bank saves 5.977 withheld nats per seed against the guarded tree over the primary stream. Fallback-enabled arms already price P on the same review. Their later search volumes can differ substantially. [Oracle, deployed bank and work](BENCHMARKS.md) |

The pre-outcome expectation that the guard would help more on pure common shift than on persistent subgroup shift failed. The predicted decline in gain per withheld reading from the common phase to the asymmetric subgroup also failed. Phase-specific information about a fixed nominee alone cannot determine which nominees two independently evolving policies will reach. [Unedited predictions](PREDICTIONS.md) · [Original-issue comparisons](../checks/primary_controlled.json)

## Reproduction

From the repository root, run the following with the project Python environment. The first four checks use constructed finite experiments. The fifth also reads existing cost receipts and the original controlled archives. The last scores the sealed predictions from both assessment tables and compares them with the lead’s independent results. None launches a registered deployment.

~~~sh
r22=research/growth_coordination_20261120/round_22/theory
.venv/bin/python -B "$r22/check_local_risk.py"
.venv/bin/python -B "$r22/check_evidence.py"
.venv/bin/python -B "$r22/check_patience.py"
.venv/bin/python -B "$r22/check_paths.py"
.venv/bin/python -B "$r22/check_benchmarks.py" --archive
.venv/bin/python -B "$r22/check_predictions.py"
~~~

The finite probabilities are sums over all relevant outcomes evaluated in floating point. The controlled deployment intervals mean the paired mean ±1.96 sample standard errors across the 24 seeds. The public missing-outcome range is a deterministic completion bound. [Checker and output fingerprints](verification.json) · [Round 21 clean-reproduction reconciliation](../../round_21/theory/clean_reproduction.json)

To verify the recorded file and output fingerprints together, run `.venv/bin/python -B research/growth_coordination_20261120/round_22/theory/verify.py`. [Verifier](verify.py)
