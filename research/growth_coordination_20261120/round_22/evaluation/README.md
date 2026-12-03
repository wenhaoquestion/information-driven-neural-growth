# Could the parent test be evaluated on Chief Sealth Trail?

**The registered public loss comparison has no measured outcome.** Across all 48 scored months, January 2017–December 2020, the City archive contained no usable northbound or southbound pedestrian reading. The date hash had already designated 359 days spanning 8,615 intended audit hours. Zero busy and zero quiet readings were available to score. Each class’s mean loss and the primary gain in nats per held-out reading are undefined. The additive observed loss sum is empty. [Pre-acquisition evaluation](PROTOCOL.md) · [Source coverage by year and month](source/README.md) · [All original results](RESULTS.md)

The 35,056 intended target hours comprise 29,921 without a native row and 5,135 whose native rows lacked usable values for both pedestrian fields. Both directions had 16,770 valid, complete warm hours during 2014–16. Sixteen warm northbound readings reached the 25-passage threshold. The last valid pedestrian pair was November 30, 2015, at 23:00 Seattle time. This left all of 2016 without a valid warm reading as well. The City describes the sensor as out of service. The coverage dates describe the archive. The physical failure date is unknown. [City field definitions](source/catalog_metadata.json) · [Every intended timestamp and reason](source/assessment.csv.gz) · [Acquisition receipt](source/source_receipt.json)

### What the two policies actually did

The last four first-due warm releases contained no north readings on either clock. Both primary policies commissioned the same single leaf, with a −1.5 correction to the direct north log odds. In each of 48 scored months, each growing policy searched 11 unsplit coefficient choices. Across the deployment, none of 1,248 candidate split locations had a known north reading in both children. No split was nominated, no split review closed, and no split or fallback entered service. The two closures therefore have no empirical timing comparison at this site. The recorded structural tests separately exercise early whole-split closure, fallback, retained incumbents, threshold equality, empty stages and terminal decisions. [All fit opportunities](fit_support.csv) · [Issued and served states](state_runs.csv) · [Shared numerical fixtures](../prototype/FIXTURE.md)

The two rules issued exactly the same north and four-state probabilities in **all 35,056 scored hours on both clocks**. Thus their cumulative loss difference is exactly zero for every assignment of the unknown labels, including every completion of the 8,615 audit hours. Their 3,490 north-busy shifts and their 3,490 exclusive-direction shifts were also identical. Each plan individually could have covered anywhere from zero to 3,490 events. Their paired coverage difference is exactly zero. The archive provides no direct test of a proposed split. [Independent reconstruction from original issues](../checks/primary_public.json) · [Hour-level choices](shift_choices.csv.gz) · [Every feasible gain by class and period](north_gains.csv) · [Original paired joint scores](joint_gains.csv)

The strong fixed controls behaved differently. The table gives the gain in nats as comparator loss minus guarded loss on the designated audit hours. It also shows the full range of guarded hits minus comparator hits for each schedule. Every endpoint is achievable under some single assignment of the unknown states shared by both policies. Both clocks yielded the same bounds.

| Comparator | North forecast differs, hours | Audit loss gain, nats | North-busy shift gain, hits | Exclusive shift gain, hits |
| --- | ---: | ---: | ---: | ---: |
| Unguarded with fallback | 0 | [0, 0] | [0, 0] | [0, 0] |
| Refittable root | 0 | [0, 0] | [0, 0] | [0, 0] |
| Updating quarter calendar | 35,056 | [−12,902.70, +19.80] | [0, 0] | [−130, +130] |
| Fixed A stump bank | 35,056 | [−14,363.60, +24.42] | [−713, +713] | [−193, +193] |
| Pooled calendar | 35,056 | [−22,495.60, +40.25] | [−1,288, +1,288] | [−101, +101] |
| Calendar month | 35,056 | [−17,498.67, +39.51] | [−915, +915] | [−211, +211] |
| Rolling four-release rate | 35,056 | [−63,863.08, +5,965.75] | [−2,596, +2,596] | [−3,490, +3,490] |

The guarded tree changed the quarter calendar's probabilities by the same monotone correction across hours, preserving its ordering of candidate north shifts. The bank and rolling rate changed those selections. Neither the archive nor the sharp bounds determine which of these differing forecasts or schedules would have scored better. [All 105 policy pairs](north_gains.csv) · [Schedules and timing-direction changes](shift_gains.csv) · [Guard-by-fallback interaction](factorial_north_gains.csv)

### Design and interpretation

On the same released north measurements, both policies compare a proposed split with the serving incumbent until its cumulative gain crosses ±log(20), or until four releases have been observed. At closure, the guarded candidate must also gain log(10) over the best historically refitted unsplit parent. Both primary policies can serve that parent when its gain over the incumbent reaches log(20). Each policy’s later opportunities depend on its own earlier decisions. The full factorial comparison also disables fallback in each policy. Costs cover every attempted search, each actual release, the fixed controls and the evaluator’s separate diagnostic records. [Shared numerical rules](../prototype/API.md) · [Operational contract](CONTRACT.md) · [Decision and first-service audit](MECHANISM.md)

### Measured costs

On delayed feedback, guarded issue and release took 0.673 and 0.151 µs per intended hour. Unguarded took 0.830 and 0.164 µs. The figures are medians of three reordered standalone runs and include first-issue commissioning and terminal settlement. Both arms evaluated the same 528 unsplit choices during the scored period. Their combined head-plus-calendar numeric peak upper bound was 1,862,626 bytes per policy. Since neither reached a split review, the field timings cannot estimate the cost of deciding a contested split. Operating parent forecasts, audit-only parent forecasts and measured gate dispositions on this target all had zero rows.

The forecast audit archive used 10,603,501 compressed bytes for all policies and clocks together. The shadow and first-service files held only their headers, 130 and 159 compressed bytes respectively. These files were written outside the timed model calls. [Per-policy accounting](costs.csv) · [Shift selection costs](schedule_costs.csv) · [Raw timers and allocation peaks](standalone_costs.json) · [On-disk audit bytes](audit_storage.json)

### Reproduction

The program sealed the query, physical-hour and validity rules, north holdout, policy comparison and score definitions before the first City count request. The operational seal binds the completed native head and its inherited R21/R19 modules, the original City edition, the forecast worker, isolated execution, scorer and prices. The only source-derived learner input is a release tape with timestamp, north and south. Scored south is always withheld, and the worker cannot open the separate assessment archive. All scores use original joint probabilities and native binary north probabilities issued before feedback. [Pre-acquisition seal](protocol_lock.json) · [Numerical implementation seal](implementation_lock.json) · [Boundary audit](boundary.json)

Run these commands at the repository root using the project environment. The clean reproduction uses an empty temporary directory, rebuilds the original forecasts on both clocks and compares 36 deterministic artifacts by SHA-256. The independent verifier separately reconstructs original choices, costs and sharp endpoints. The original executions use a single native-library thread per worker.

```sh
study=research/growth_coordination_20261120/round_22/evaluation
.venv/bin/python -B "$study/source/verify_source.py"
.venv/bin/python -B -m unittest discover -s "$study" -p 'test_*.py'
.venv/bin/python -B "$study/reproduce.py"
.venv/bin/python -B "$study/verify.py"
```

The independent audit checked 209,400 assignments, 297,678 common-state bound witnesses and all 30 policy/clock prices. A separate invented stream exercised 22 matched split closures, including split, unsplit-parent and incumbent outcomes. Those fixtures validate the numerical decisions. They contribute no Chief Sealth observations. [Independent verification](verification.json)

To price another machine, keep its outputs in a fresh directory.

```sh
study=research/growth_coordination_20261120/round_22/evaluation
target_dir=$(mktemp -d)
.venv/bin/python -B "$study/execute.py" --output-dir "$target_dir"
.venv/bin/python -B "$study/outcomes.py" --directory "$target_dir"
.venv/bin/python -B "$study/execute.py" --prices-only --output-dir "$target_dir"
```

[Original execution](execution_receipt.json) · [Clean reproduction](reproduction.json) · [Independent verification](verification.json) · [Complete issue probabilities](panels.csv.gz) · [Original schedule assignments](schedule.csv.gz) · [Attaining completions](bounds_witness.csv.gz) · [Standalone cost records](standalone_costs.json)
