"""Reconcile standalone R27 calls and combined native bank/growth cost on every original seed."""
import csv
import gzip
import io
from collections import defaultdict
from statistics import fmean,median
import numpy as np
from release import HERE,R25,R26,doc,dump,sha

OUT=HERE/'results'
PHASES={'whole':(0,216),'warm':(0,24),'scored':(24,216),'stable':(24,56),'early_changed':(56,72),'post_early':(72,216),'late':(120,216)}


def read_rows(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def save(path,rows):
    with path.open('wb') as raw, gzip.GzipFile(fileobj=raw,filename='',mode='wb',mtime=0) as z, io.TextIOWrapper(z,newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)


def main():
    man=doc(OUT/'issuance.json');rt=doc(OUT/'issue_runtime.json');ar=doc(OUT/'assessment_runtime.json')
    native={ (r['law'],int(r['delay']),int(r['seed']),r['policy']):r for r in read_rows(R25/'results/seed_resources.csv') }
    timers={(r['law'],r['delay'],r['seed']):r for r in rt['streams']}
    assert rt['issuance_sha256']==sha(OUT/'issuance.json') and len(timers)==96
    by=defaultdict(list);paths=[];phases=[];work_rows=[]
    for stem,meta in man['stems'].items():
        with np.load(OUT/meta['file']) as z:
            branch=z['path']
        for si,s in enumerate(man['seeds']):
            key=(meta['law'],meta['delay'],s)
            old=native[(*key,'domain_direct')]
            bank=int(native[(*key,'bank')]['standalone_call_ns'])
            extra=int(old['own_call_ns']);base=int(old['standalone_call_ns'])
            assert base==bank+extra and bank==int(old['bank_charge_ns'])
            total=base
            for ai,m in enumerate(man['arms']):
                tm=timers[key]['policies'][m]
                wall=np.asarray(tm['issue_time_ns']);cpu=np.asarray(tm['cpu_time_ns'])
                assert len(wall)==len(cpu)==216
                for phase,(lo,hi) in PHASES.items():
                    sel=slice(lo,hi);n=hi-lo
                    row=dict(stem=stem,seed=s,policy=m,phase=phase,issues=n,targets=n*64,
                        increment_wall_ns=int(wall[sel].sum()),increment_cpu_ns=int(cpu[sel].sum()),
                        increment_wall_us_per_target=float(wall[sel].mean()/64e3),increment_cpu_us_per_target=float(cpu[sel].mean()/64e3))
                    phases.append(row)
                for name in sorted(set(branch[si,ai])):
                    choose=(branch[si,ai]==name)
                    work_rows.append(dict(stem=stem,seed=s,policy=m,path=str(name),issues=int(choose.sum()),
                        increment_wall_ns=int(wall[choose].sum()),increment_cpu_ns=int(cpu[choose].sum()),
                        increment_wall_us_per_target=float(wall[choose].mean()/64e3),increment_cpu_us_per_target=float(cpu[choose].mean()/64e3)))
                added=int(wall.sum());total+=added
                r=dict(stem=stem,seed=s,policy=m,native_bank_ns=bank,native_proposal_increment_ns=extra,
                       native_standalone_ns=base,protected_increment_wall_ns=added,protected_increment_cpu_ns=int(cpu.sum()),
                       combined_standalone_wall_ns=base+added,scored_increment_wall_us_per_target=float(wall[24:].mean()/64e3),
                       scored_increment_cpu_us_per_target=float(cpu[24:].mean()/64e3),
                       combined_all_phases_ns_per_scored_target=(base+added)/(192*64),
                       bank_expert_forecast_equivalents=int(old['bank_expert_forecast_equivalents']),
                       bank_expert_training_equivalents=int(old['bank_expert_training_equivalents']),
                       raw_census=int(old['raw_census']),support_rows=int(old['support_rows']),review_loss_slots=int(old['review_loss_slots']),
                       original_numerical_component_peak_bytes=int(old['standalone_sum_of_buffer_peaks_bytes']),native_terminal_release_ns=int(old['terminal_release_ns']))
                paths.append(r);by[(stem,m)].append(r)
            by[(stem,'shared')].append(dict(combined_standalone_wall_ns=total))
    save(OUT/'resource_costs.csv.gz',paths);save(OUT/'resource_phases.csv.gz',phases);save(OUT/'resource_paths.csv.gz',work_rows)
    lines=['# Computational cost of allocating the loss allowance','',
           'Each standalone arm pays for the same original bank and domain-direct learner and its complete issuance call. The menu call constructs and compares both protected constituents. The allocator call includes its applicable shortcuts, general solve, rounding repair and certificate. The combined service sums the two independent new calls and charges the original bank and proposal once. Times for the old and new components were measured in separate executions.','',
           '| Stratum | Arm | Bank ms | Proposal increment ms | New calls ms | Combined ms | Scored µs / intended target | Scored CPU µs / target |',
           '|---|---|---:|---:|---:|---:|---:|---:|']
    for stem in man['stems']:
        for m in man['arms']:
            rs=by[stem,m]
            vals=[fmean(x[k] for x in rs)/1e6 for k in ('native_bank_ns','native_proposal_increment_ns','protected_increment_wall_ns','combined_standalone_wall_ns')]
            vals+=[fmean(x[k] for x in rs) for k in ('scored_increment_wall_us_per_target','scored_increment_cpu_us_per_target')]
            lines.append('| '+stem+' | '+m+' | '+' | '.join(f'{x:.3f}' for x in vals)+' |')
        fleet=fmean(x['combined_standalone_wall_ns'] for x in by[stem,'shared'])/1e6
        lines.append(f'| {stem} | Both with shared growth stack | | | | {fleet:.3f} | | |')
    forced=doc(OUT/'paired_solver_cost.json')
    lines+=['','## Cost of bypassing the cheap test','',
            'These calls use the same original inputs on the six registered issues of every seed. CPU times reduce sensitivity to other processes. Ratios divide the summed forced-general CPU by the summed default CPU within the default path. The default forecast hash also had to match the operational ledger.','',
            '| Default path | Issues | Median default CPU µs | Median forced CPU µs | CPU ratio | Largest objective difference, nats |',
            '|---|---:|---:|---:|---:|---:|']
    for k,v in forced['by_default_path'].items():
        med=v['medians_ns']
        lines.append(f"| {k} | {v['issues']} | {med['default_cpu_ns']/1e3:.3f} | {med['forced_cpu_ns']/1e3:.3f} | {v['ratio_of_cpu_totals']:.3f} | {v['max_value_difference']:.3g} |")
    def measured(x):
        return f"{x['wall_ns']/1e9:.2f} s wall, {x['user_cpu_seconds']+x['system_cpu_seconds']:.2f} s CPU and {x['peak_worker_rss_bytes']:,} bytes maximum worker RSS"
    compact=sum((OUT/m['file']).stat().st_size for m in man['stems'].values())
    lines+=['',f'First issuance and archive commitments used {measured(rt)}. Retrospective assessment, oracle and checks used {measured(ar)}. The four issue archives occupy {compact:,} bytes. CPU and wall observations are machine-specific.',
            '', 'The per-seed ledger retains bank and proposal search, support, review and terminal charges. The original baseline receipts include all native alternatives, four previous transforms and their memory. The per-issue R27 archive contains all numerical branch counters and certificates, including workspace and returned arrays. [Per-seed standalone cost](results/resource_costs.csv.gz) · [Phase times](results/resource_phases.csv.gz) · [Branch times](results/resource_paths.csv.gz) · [Paired forced solve](results/paired_solver_cost.csv.gz) · [R26 transform costs](../../round_26/prototype/costs.md) · [R25 learner costs](../../round_25/prototype/costs.md)']
    (HERE/'costs.md').write_text('\n'.join(lines)+'\n')
    dump(OUT/'resource_verification.json',dict(status='PASS',issuance_sha256=sha(OUT/'issuance.json'),issue_runtime_sha256=sha(OUT/'issue_runtime.json'),
                 native_source_sha256=sha(R25/'results/seed_resources.csv'),incremental_paths=len(paths),phase_rows=len(phases),branch_rows=len(work_rows),
                 timed_sample_sha256=sha(OUT/'paired_solver_cost.json'),checked_files={n:sha(HERE/n) for n in
                 ('costs.md','results/resource_costs.csv.gz','results/resource_phases.csv.gz','results/resource_paths.csv.gz')}))


if __name__=='__main__':
    main()
