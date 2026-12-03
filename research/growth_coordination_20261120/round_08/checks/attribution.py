"""Independent loss-by-acquisition-stage audit of the released R8 parity ledger."""
import hashlib
import itertools
import json
from pathlib import Path
import statistics

import numpy as np


HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "prototype"
STAGES = ("before_onset","waiting_for_first_probe","testing_true_pair","waiting_after_rejection",
          "capacity_blocked_without_pair","new_coordinate_zero","next_64_forecasts",
          "later_forecasts")
ARMS = ("growing", "fixed4", "full", "linear")


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def loss(y, p):
    return -y*np.log(p)-(1-y)*np.log1p(-p)


def run():
    path = DATA/"results.json"
    study = json.loads(path.read_text())
    source = DATA/"parity_ledger.npz"
    assert sha(source)==study["ledgers"][source.name]
    onset, warm, n = (study[k] for k in ("onset","warm_rows","scored_visits"))
    trials = study["conditions"]["parity"]["seeds"]
    ids = list(itertools.combinations(range(study["width"]),2))
    time = np.arange(1,n+1)
    stats = {stage:{} for stage in STAGES}
    groups = {}
    first_delays = []
    misses=early=full_before_true=first_test_wins=0
    with np.load(source,allow_pickle=False) as ledger:
        for trial in trials:
            seed = trial["seed"]
            prefix = f"seed_{seed}_"
            bases = ledger[prefix+"bases"][warm:]
            masks = ledger[prefix+"feature_masks"][warm:]
            y = ledger[prefix+"labels"][warm:].astype(float)
            forecast = ledger[prefix+"probabilities"]
            probes = ledger[prefix+"probe_ids"]
            assert len(probes)==len(y)==n
            true_pair = tuple(sorted((trial["A"],trial["B"])))
            true_id = ids.index(true_pair)
            def sign(feature):
                return 2*((masks>>feature)&1).astype(int)-1
            base_logit = np.log(bases)-np.log1p(-bases)
            logit = base_logit+.65*sign(trial["anchor"])+1.8*(time>=onset)*sign(true_pair[0])*sign(true_pair[1])
            q = 1/(1+np.exp(-logit))
            oracle_loss = loss(y,q)
            p = {arm:forecast[study["policies"].index(arm)] for arm in ARMS}
            observed = {arm:loss(y,pred) for arm,pred in p.items()}
            expected_excess = {arm:loss(q,pred)-loss(q,q) for arm,pred in p.items()}
            for arm in ARMS:
                assert abs(observed[arm].sum()-trial["policies"][arm]["loss_nats"])<1e-7
            events = trial["admissions"]
            assert [e["step"] for e in events] == sorted(e["step"] for e in events)
            admitted = next((e["step"] for e in events if tuple(e["pair"])==true_pair),None)
            true_tests = np.flatnonzero((probes==true_id)&(time>=onset))+1
            first_probe = int(true_tests[0]) if len(true_tests) else None
            cap = events[3]["step"] if len(events)>=4 else None
            assert trial["discovery"]["admitted_visit"]==admitted
            assert trial["discovery"]["first_post_onset_probe"]==first_probe
            state = np.full(n,"waiting_for_first_probe",dtype=object)
            if first_probe is not None:
                first_delays.append(first_probe-onset)
                state[time>=first_probe]="waiting_after_rejection"
                state[probes==true_id]="testing_true_pair"
            if cap is not None:
                state[time>cap]="capacity_blocked_without_pair"
                full_before_true += int(admitted is None or cap<admitted)
            if admitted is not None:
                first_test_wins += int(first_probe is not None and admitted-first_probe+1==64)
                early += int(admitted<onset)
                state[time==admitted+1]="new_coordinate_zero"
                state[(time>=admitted+2)&(time<=admitted+65)]="next_64_forecasts"
                state[time>=admitted+66]="later_forecasts"
            else:
                misses += 1
            state[time<onset]="before_onset"
            roster = trial["policies"]["fixed4"]["initial_pairs"]
            group = "fixed4_contains_true_pair" if list(true_pair) in roster else "fixed4_omits_true_pair"
            groups.setdefault(group,[]).append(float(observed["growing"].sum()-observed["fixed4"].sum()))
            for stage in STAGES:
                use = state==stage
                d=stats[stage]
                def add(k,v): d[k] = d.get(k,0)+v
                add("rows",int(use.sum()))
                add("oracle_log_loss",float(oracle_loss[use].sum()))
                for arm in ARMS:
                    add(arm+"_loss",float(observed[arm][use].sum()))
                    add(arm+"_observed_excess",float((observed[arm]-oracle_loss)[use].sum()))
                    add(arm+"_conditional_kl",float(expected_excess[arm][use].sum()))
                for other in ("fixed4","full","linear"):
                    add("growing_minus_"+other,float((observed["growing"]-observed[other])[use].sum()))
            assert sum(np.count_nonzero(state==stage) for stage in STAGES)==n
    def summarize(keys):
        data = {name:sum(stats[key][name] for key in keys) for name in stats[keys[0]]}
        data["per_seed_growing_minus_fixed4"] = data["growing_minus_fixed4"]/len(trials)
        data["per_seed_growing_minus_full"] = data["growing_minus_full"]/len(trials)
        return data
    summaries = {stage:summarize([stage]) for stage in STAGES}
    total = summarize(STAGES)
    assert abs(total["per_seed_growing_minus_fixed4"]-
               study["conditions"]["parity"]["summary"]["contrasts"]["growing_minus_fixed4"]["mean_nats"])<1e-8
    return dict(ledger_sha256=sha(source), results_sha256=sha(path), seeds=len(trials),
                onset=onset,full_horizon_per_seed=n, misses=misses,pre_onset_true_admissions=early,
                reached_cap_without_access_before_true_pair=full_before_true,
                post_onset_first_true_block_admissions=first_test_wins,
                first_probe_delay_min_median_max=[min(first_delays),statistics.median(first_delays),max(first_delays)],
                stages_pooled=summaries, whole_horizon_pooled=total,
                post_onset_pooled=summarize(STAGES[1:]),
                fixed4_subsets={k:dict(seeds=len(v),mean_whole_growing_minus_fixed4=statistics.mean(v))
                                for k,v in groups.items()},
                interpretation="The first served forecast uses the new pair with coefficient zero; its label trains that coordinate. "
                               "The next 64 forecasts and the later period quantify realized learning on disjoint visit sets. "
                               "Oracle comparisons use the simulator's known conditional law on these issued inputs. "
                               "Stage-grouped arm contrasts describe differences on the same rows and do not hold optimization histories fixed.")
if __name__=="__main__":
    result = run()
    (HERE/"attribution.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print("delay",result["first_probe_delay_min_median_max"],"groups",result["fixed4_subsets"])
    for name,m in result["stages_pooled"].items():
        print(name,m["rows"], *(round(m[k]/result["seeds"],4) for k in
                             ("growing_minus_fixed4","growing_minus_full","growing_observed_excess","growing_conditional_kl",
                              "fixed4_conditional_kl","full_conditional_kl")))
