"""Reconcile implementation, evaluator and counterfactual replay costs on original paths."""
from collections import Counter,defaultdict
import gzip
import json
from statistics import median

from analysis_common import CONDITIONS, LABELS, OUT, rows, write


def main():
    controlled=json.loads((OUT/'controlled.json').read_text())
    runtime=json.loads((OUT/'runtime.json').read_text())
    timings={(r['law'],r['delay'],r['seed']):r for r in runtime['streams']}
    counters={};cohorts=defaultdict(list);operations=[]
    with gzip.open(OUT/'controlled_paths.jsonl.gz','rt') as f:
        for line in f:
            p=json.loads(line);k=p['law'],p['delay'],p['seed'];w=p['engine_work']
            assert counters.setdefault(k,w)==w
            native=p['native'];acc=native['accounting']
            for phase in ('warm','cut_work','scored'):
                operations.append(dict(law=k[0],delay=k[1],seed=k[2],order=p['order'],scope='native_'+phase,
                    rankings=acc[phase]['rankings'],candidates=acc[phase]['ranked_candidates'],
                    issued=acc[phase]['issue_blocks'],released=acc[phase]['release_blocks'],
                    original_a_scores=acc[phase]['original_a_score_rows']))
            tail=Counter()
            for stage in native['terminal_work']:
                for value in stage.values():tail.update(value)
            operations.append(dict(law=k[0],delay=k[1],seed=k[2],order=p['order'],scope='native_terminal_subset',
                rankings=tail['rankings'],candidates=tail['ranked_candidates'],issued=tail['issue_blocks'],
                released=tail['release_blocks'],original_a_scores=tail['original_a_score_rows']))
            branch_tail=Counter()
            for s in p['switches']:
                for stage in s.get('suffix_terminal_work',[]):
                    for value in stage.values():branch_tail.update(value)
            operations.append(dict(law=k[0],delay=k[1],seed=k[2],order=p['order'],scope='suffix_terminal',
                rankings=branch_tail['rankings'],candidates=branch_tail['ranked_candidates'],issued=branch_tail['issue_blocks'],
                released=branch_tail['release_blocks'],original_a_scores=branch_tail['original_a_score_rows']))
    assert set(timings)==set(counters)
    for k,w in counters.items():
        assert w['suffix_issues']+w['skipped_suffix_issues']==w['possible_suffix_issues']
        assert w['changed_switches']+w['equal_switches']==384
        cohorts[k[:2]].append((w,timings[k]))
    write(OUT/'native_and_terminal_work.csv',operations)
    lines=['# Cost of revisiting a split decision','',
           'A complete stream prices both native endpoints, compares the two possible release transitions at every scored issue and replays each suffix whose learning state changed. The operating search and the computation needed to audit alternative paths are booked separately. The time in the following table includes the original input read, both prefix orders, assessment and serialization within the stream worker.','',
           '| Controlled law | Delay | Changed / ordinary switches | Executed / possible suffix issues | Median worker CPU, s | Median worker wall, s | Maximum worker RSS, MiB |',
           '|---|---:|---:|---:|---:|---:|---:|']
    for l,d in CONDITIONS:
        cohort=cohorts[l,d];assert len(cohort)==24
        total=lambda name:sum(w[name] for w,t in cohort)
        lines.append(f"| {LABELS[l]} | {d} | {total('changed_switches'):,} / {24*384:,} | {total('suffix_issues'):,} / {total('possible_suffix_issues'):,} | {median(t['cpu_ns'] for w,t in cohort)/1e9:.3f} | {median(t['wall_ns'] for w,t in cohort)/1e9:.3f} | {max(t['peak_worker_rss_bytes'] for w,t in cohort)/2**20:.2f} |")
    sums=Counter()
    for w in counters.values():sums.update(w)
    peaks={k:max(w[k] for w in counters.values()) for k in ('peak_live_head_numeric_bytes','peak_saved_head_numeric_bytes')}
    n=sums['possible_suffix_issues'];visited=sums['suffix_issues']
    phase=defaultdict(Counter)
    for r in rows(OUT/'controlled_work.csv'):
        if r['law']=='common_subgroup' and r['delay']=='2':
            key=r['window'],r['order']
            phase[key].update({k:int(v) for k,v in r.items() if k.endswith(('_ranked_candidates','_original_a_score_rows','_release_blocks')) or k in ('prefix_issues','actual_suffix_visits')})
    lines+=['',f"The cached-prefix all-switch workload contains {n:,} possible suffix issue visits. The optimized engine visited {visited:,} ({100*visited/n:.2f}%), avoiding {n-visited:,} visits. This measures eliminated work in issue units. The runner also executed {sums['native_warm_issues']:,} warm issues, {sums['native_scored_issues']:,} scored native issues and {sums['alternative_ordinary_releases']:,} same-origin alternative releases. There were {sums['head_clones']:,} snapshots and {sums['learning_digests']:,} operational state digests.",'',
        '## Primary search prices by target phase','',
        'The native column counts candidates ranked on issues actually served by the original prefix. The suffix column counts candidates ranked when a switched decision required a continuation. The alternative release duplicates the same-history gate evidence and any frozen A pricing on that release.','',
        '| Target phase | Order | Native issues | Suffix visits | Native / suffix candidates | Native / alternative release A loss terms |',
        '|---|---|---:|---:|---:|---:|']
    for w in ('stable','phase_one','phase_two','full'):
        for o in ('G_prefix','U_prefix'):
            r=phase[w,o]
            lines.append(f"| {w} | {o} | {r['prefix_issues']:,} | {r['actual_suffix_visits']:,} | {r['prefix_issue_ranked_candidates']:,} / {r['suffix_issue_ranked_candidates']:,} | {r['prefix_release_original_a_score_rows']:,} / {r['alternative_release_original_a_score_rows']:,} |")
    archives=sum(r['bytes'] for r in controlled['files'].values());whole=runtime['wall_ns']/1e9
    lines+=['',f"The six-worker run took {whole:.2f} wall seconds and {runtime['user_cpu_seconds']+runtime['system_cpu_seconds']:.2f} combined CPU seconds. The largest individual stream worker used {runtime['peak_single_worker_rss_bytes']:,} bytes of RSS. The coordinator reached {runtime['coordinator_rss_bytes']:,} bytes. Stream workers had independent lifetimes. These high-water marks do not identify the simultaneous peak of the full run.",'',
            f"Across individual streams the highest retained numeric head-buffer estimate, including simultaneously live snapshots, was {peaks['peak_live_head_numeric_bytes']:,} bytes. Saved checkpoints alone peaked at {peaks['peak_saved_head_numeric_bytes']:,} bytes. Those head-buffer counts exclude Python objects, the data tape, emitted traces and file I/O. The six deterministic exports together occupy {archives:,} bytes. The case and bank archives stay in Round 22.",'',
            '[Per-seed timing and memory](results/runtime.json) · [All per-phase work](results/controlled_work.csv) · [Native and terminal subsets](results/native_and_terminal_work.csv) · [Work and stage commitments](results/controlled_paths.jsonl.gz) · [Original output sizes](results/controlled.json)']
    (OUT.parent/'costs.md').write_text('\n'.join(lines)+'\n')
    receipt=dict(status='PASS',streams=len(timings),sum_counters={k:v for k,v in sums.items() if not k.startswith('peak_')},
                 peak_per_stream=peaks,deterministic_output_bytes=archives,wall_seconds=whole,
                 process_cpu_seconds=runtime['user_cpu_seconds']+runtime['system_cpu_seconds'])
    (OUT/'resource_verification.json').write_text(json.dumps(receipt,indent=2)+'\n')

if __name__=='__main__':main()
