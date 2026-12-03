"""Charge each reissuance to its original live bank and proposal on the same seed."""
import csv
from collections import defaultdict
import gzip
import io
import json
from statistics import mean
import numpy as np
from release import HERE, OLD, doc, dump, sha

RES=HERE/'results'
PHASES={'whole':(0,216),'warm':(0,24),'scored':(24,216),'stable':(24,56),'early_changed':(56,72),'post_early':(72,216),'late':(120,216)}
# These are instantaneous quantities. Maxima summarize one standalone call.
PEAK_NAMES={'peak_product_integer_bits','returned_array_bytes','shared_input_array_bytes','exact_input_group_estimate_bytes',
            'post_issue_state_bytes'}


def write_rows(path,rows):
    with path.open('wb') as f, gzip.GzipFile(fileobj=f,filename='',mode='wb',mtime=0) as z, io.TextIOWrapper(z,newline='') as txt:
        writer=csv.DictWriter(txt,fieldnames=list(rows[0]))
        writer.writeheader();writer.writerows(rows)


def main():
    manifest=doc(RES/'issuance.json')
    timing=doc(RES/'issue_runtime.json')
    assert timing['issuance_sha256']==sha(RES/'issuance.json')
    with (OLD/'results/seed_resources.csv').open(newline='') as f:
        native={(r['law'],int(r['delay']),int(r['seed']),r['policy']):r for r in csv.DictReader(f)}
    measured={(r['law'],r['delay'],r['seed']):r for r in timing['streams']}
    assert len(measured)==96 and len(native)==96*17
    costs=[];phase=[];groups=defaultdict(list)
    for v in manifest['stems'].values():
        with np.load(RES/v['file']) as z:
            all_work=z['work']
        for si,s in enumerate(manifest['seeds']):
            k=(v['law'],v['delay'],s)
            base=native[(*k,'domain_direct')]
            bank=native[(*k,'bank')]
            bank_ns=int(bank['standalone_call_ns'])
            direct_ns=int(base['own_call_ns'])
            native_stack=int(base['standalone_call_ns'])
            assert bank_ns==int(base['bank_charge_ns']) and native_stack==bank_ns+direct_ns
            total_ns=0
            for pi,arm in enumerate(manifest['arms']):
                time=measured[k]['policies'][arm]
                wall=np.asarray(time['issue_time_ns'],dtype=np.int64)
                cpu=np.asarray(time['cpu_time_ns'],dtype=np.int64)
                assert len(wall)==len(cpu)==216 and (wall>0).all() and (cpu>0).all()
                added=int(wall.sum());total_ns+=added
                r=dict(law=k[0],delay=k[1],seed=s,policy=arm,original_bank_ns=bank_ns,original_proposal_increment_ns=direct_ns,
                       original_standalone_ns=native_stack,transform_ns=added,transform_cpu_ns=int(cpu.sum()),
                       combined_standalone_ns=native_stack+added,
                       original_peak_component_state_bytes=int(base['standalone_sum_of_buffer_peaks_bytes']))
                cols=manifest['work_fields']
                for j,col in enumerate(cols):
                    vec=all_work[si,pi,:,j]
                    r['transform_'+col]=int(vec.max() if col in PEAK_NAMES or 'peak' in col else vec.sum())
                for col in ('raw_census','eligible_distinct_partitions','support_rows','historical_grid_values','bank_expert_forecast_equivalents',
                            'bank_expert_training_equivalents','review_loss_slots','structural_installs','refit_installs','terminal_censored','terminal_release_ns'):
                    r['native_'+col]=int(base[col])
                assert r['transform_post_issue_state_bytes']==0
                for name,(i,e) in PHASES.items():
                    phase.append(dict(law=k[0],delay=k[1],seed=s,policy=arm,phase=name,issues=e-i,
                                      wall_ns=int(wall[i:e].sum()),cpu_ns=int(cpu[i:e].sum())))
                costs.append(r);groups[(k[0],k[1],arm)].append(r)
            groups[(k[0],k[1],'shared')].append(dict(combined_standalone_ns=native_stack+total_ns))
    write_rows(RES/'resource_costs.csv.gz',costs);write_rows(RES/'resource_phases.csv.gz',phase)
    lines=['# Standalone cost of bounded issuance','',
           'Every protected path pays for the original bank and served proposal once. The combined standalone time adds their original measured calls and the newly measured calls on the same seed. These components were timed in separate executions. Distinct seeds run concurrently. Elapsed call times therefore reflect host load. The native fit and terminal costs come from the original deployment. Transform state retained between issues is zero.','',
           '| Law / delay | Mode | Bank ms | Proposal increment ms | Transform ms | Transform CPU ms | Combined ms | Input bytes per issue | Returned bytes per issue |',
           '|---|---|---:|---:|---:|---:|---:|---:|---:|']
    for v in manifest['stems'].values():
        law,d=v['law'],v['delay']
        for arm in manifest['arms']:
            obs=groups[(law,d,arm)]
            times=[mean(r[c] for r in obs)/1e6 for c in ('original_bank_ns','original_proposal_increment_ns','transform_ns','transform_cpu_ns','combined_standalone_ns')]
            words=' | '.join(f'{t:.2f}' for t in times)
            sizes=[max(r['transform_'+c] for r in obs) for c in ('shared_input_array_bytes','returned_array_bytes')]
            lines.append(f'| {law} / {d} | {arm} | {words} | {sizes[0]:,} | {sizes[1]:,} |')
        fleet=mean(r['combined_standalone_ns'] for r in groups[(law,d,'shared')])/1e6
        lines.append(f'| {law} / {d} | All four sharing bank and proposal | | | | | {fleet:.2f} | | |')
    a=doc(RES/'assessment_runtime.json')
    def stage(data):
        return f"{data['wall_ns']/1e9:.2f} s wall, {data['user_cpu_seconds']+data['system_cpu_seconds']:.2f} s CPU, {data['peak_worker_rss_bytes']:,} bytes maximum worker RSS"
    orig=sum((OLD/'results'/n).stat().st_size for n in doc(OLD/'results/controlled.json')['ledgers'])
    compact=sum((RES/v['file']).stat().st_size for v in manifest['stems'].values())
    lines+=['',f'First issuance including archive authentication, commitment generation and storage used {stage(timing)}. Retrospective assessment and commitment checks used {stage(a)}. Those process peaks include Python, tape slices, ledgers and outputs. [Controlled issuer](study.py) · [Assessment](assess.py)',
            '',f'The four original case archives occupy {orig:,} bytes in their original location. The four compact issue archives occupy {compact:,} bytes, including both price vectors, movement fractions, work and commitments. Source lookup, checks, timing and assessment have separate receipts.',
            '', 'Per-seed resource rows carry the original census, support, grid, bank, review and terminal counters. Work columns ending in bytes for returned arrays, input arrays and exact groups give per-call maxima; integer-product bit width also reports a maximum. Other event counters sum across the 216 original issues. The separate phase table gives incremental calls in the original windows. [Standalone per-seed costs](results/resource_costs.csv.gz) · [Phase times](results/resource_phases.csv.gz) · [All 17 deployment comparator costs](../../round_25/prototype/results/seed_resources.csv) · [Native resource definitions](../../round_25/prototype/costs.md) · [Isolated measurement and allocations](timing.md)']
    (HERE/'costs.md').write_text('\n'.join(lines)+'\n')
    dump(RES/'resource_verification.json',dict(status='PASS',original_resource_sha256=sha(OLD/'results/seed_resources.csv'),
         original_issuance_sha256=sha(RES/'issuance.json'),issue_runtime_sha256=sha(RES/'issue_runtime.json'),
         assessment_runtime_sha256=sha(RES/'assessment_runtime.json'),standalone_paths=len(costs),
         phase_rows=len(phase),shared_fleets=len(measured),input_bytes=orig,compact_issue_bytes=compact,
         checked_files={str(p.relative_to(HERE)):sha(p) for p in (HERE/'costs.md',RES/'resource_costs.csv.gz',RES/'resource_phases.csv.gz')}))


if __name__=='__main__':
    main()
