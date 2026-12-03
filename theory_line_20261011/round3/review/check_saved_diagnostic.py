"""Read-only independent checks of saved Round 3 predictions and decisions."""
from pathlib import Path
import csv, json, hashlib
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def eligibility(kind, loss, base):
    gain = base-loss
    mean = float(np.mean(gain))
    sem = float(np.linalg.norm(gain-mean)/np.sqrt(len(gain)*(len(gain)-1)))
    if kind == 'continue':
        return True
    if kind == 'grow':
        return mean-.5*sem > .002
    return -mean <= .002


def main():
    with (ROOT/'results/allocation_events.csv').open() as f:
        rows = list(csv.DictReader(f))
    with (ROOT/'results/candidate_diagnostics.csv').open() as f:
        candidates = list(csv.DictReader(f))
    summary = json.loads((ROOT/'results/diagnostic_summary.json').read_text())
    types = {(r['task'],int(r['seed']),int(r['event']),int(r['order'])):r['kind']
             for r in candidates}
    provenance = {(r['task'],r['seed'],p['event']):p
                  for r in summary['runs'] for p in r['provenance']}
    count = dict(events=0, midpoint_state_hashes=0, policies=0,
                 per_example_coverage_comparisons=0)
    failures = {}
    for key in sorted(provenance):
        task,seed,event=key
        eventrows=[r for r in rows if (r['task'],int(r['seed']),int(r['event']))==key]
        with np.load(ROOT/'results/replayed_states'/f'{task}_{seed}_event{event}.npz') as s:
            orders=list(range(len(provenance[key]['states'])))
            losses={i:s[f'candidate{i}_final_loss'] for i in orders}
            widths={i:len(s[f'candidate{i}_p_b']) for i in orders}
            kinds={i:('continue' if i==0 else types[(*key,i)]) for i in orders}
            for st in provenance[key]['states']:
                i=st['order'];parts=[]
                for g in ('p','m','v','age'):
                    for k in ('w','b','v','c'):
                        parts.append(np.ascontiguousarray(s[f'candidate{i}_{g}_{k}']).tobytes())
                for k in ('ids','born'):
                    parts.append(np.ascontiguousarray(s[f'candidate{i}_{k}']).tobytes())
                parts.append(str((int(s[f'candidate{i}_step']),int(s[f'candidate{i}_next_id']))).encode())
                assert hashlib.sha256(b''.join(parts)).hexdigest()==st['midpoint_full_state_sha256']
                count['midpoint_state_hashes']+=1
            eligible={i:eligibility(kinds[i],losses[i],losses[0]) for i in orders}
            scores={i:float(np.mean(losses[i]))+.001*widths[i] for i in orders}
            winner=min((i for i in orders if eligible[i]),key=lambda i:(scores[i],widths[i],i))
            # Check each saved policy against exact endpoint data, without
            # importing the allocation function or reusing saved score values.
            for row in eventrows:
                eps=float(row['epsilon']);chosen=int(row['selected'])
                evaluated=json.loads(row['evaluated_orders']);discarded=json.loads(row['discarded_orders'])
                assert sorted(evaluated+discarded)==orders
                assert eligible[chosen]
                selected=min((i for i in evaluated if eligible[i]),key=lambda i:(scores[i],widths[i],i))
                assert selected==chosen and int(row['winner'])==winner
                regret=scores[chosen]-scores[winner]
                assert abs(regret-float(row['local_regret']))<1e-12
                assert (winner not in evaluated)==(row['missed_winner']=='True')
                assert sum(eligible[i] for i in discarded)==int(row['excluded_eligible'])
                assert sum(eligible[i] and scores[i]<scores[0] for i in discarded)==int(row['excluded_beneficial'])
                assert abs(float(row['full_remaining_work'])-float(row['used_remaining_refit_work'])
                           -float(row['diagnostic_overhead_work'])-float(row['net_remaining_work_saved']))<.1
                method=row['method']
                if method in ('coupled_universal','coupled_oracle'):
                    assert regret<=eps+1e-10
                count['policies']+=1
            for method in sorted({r['method'] for r in eventrows}):
                bad_candidates=0
                for i in orders[1:]:
                    lo=s[f'candidate{i}_{method}_lower'];hi=s[f'candidate{i}_{method}_upper']
                    bad=np.any(losses[i]<lo-1e-9) or np.any(losses[i]>hi+1e-9)
                    bad_candidates+=int(bad)
                    count['per_example_coverage_comparisons']+=len(lo)
                    if method in ('coupled_universal','coupled_oracle'):
                        assert not bad
                failures[(task,method)]=failures.get((task,method),0)+bad_candidates
        count['events']+=1
    result=dict(status='all passed',counts=count,
                failed_candidate_intervals={f'{k[0]}:{k[1]}':v for k,v in failures.items()},
                diagnostic_script_sha256=summary['script_sha256'],
                scope='Saved training-side arrays only; no trajectory rerun, no test access, no floating-point certification.')
    Path(__file__).with_name('saved_diagnostic_checks.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
