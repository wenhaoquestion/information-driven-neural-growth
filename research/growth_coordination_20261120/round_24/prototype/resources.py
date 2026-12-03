"""Report original search, bank, gate and monitoring work at their respective scopes."""
from collections import Counter,defaultdict
import csv
import gzip
import hashlib
import json
from statistics import mean
from zipfile import ZipFile
from scores import OUT,HERE,ORDER,LABELS,STRATA,write

RESIDUAL=('global','staged','direct','fixed_stump','fixed_pair')
# These elementary timings do not overlap; opening, closure etc. are descriptive subsets.
TIME_KEYS=('construct_ns','warm_issue_ns','scored_issue_ns','warm_release_ns','scored_release_ns','terminal_release_ns')
STAGES=(('warm_by_issue_time','before_warm','before_first_scored'),('first_scored_issue','before_first_scored','after_first_scored'),
        ('stable_remainder','after_first_scored','before_change'),('early_changed','before_change','before_post_early'),
        ('post_early_to_late','before_post_early','before_late'),('late','before_late','before_terminal'),
        ('terminal','before_terminal','final'))


def source_work(snapshot):
    return {phase:Counter(snapshot[phase]) for phase in ('warm','cut_work','scored','work') if phase in snapshot}


def combine(phases):
    total=Counter()
    for values in phases.values():total.update(values)
    return total


def main():
    manifest=json.loads((OUT/'controlled.json').read_text())
    times=json.loads((OUT/'runtime.json').read_text())
    spans={(r['law'],r['delay'],r['seed']):r for r in times['streams']}
    accounts=[];storage=[];primary=defaultdict(list);native=defaultdict(list);totalphase=0
    with gzip.open(OUT/'phase_costs.csv.gz','wt',newline='') as pf:
        phases=csv.writer(pf);phases.writerow(('law','delay','seed','policy','by_issue_time','original_model_phase','counter','units'))
        for law,delay in STRATA:
            stem=f'{law}_d{delay}';meta=manifest['conditions'][stem];arc=OUT/meta['archive'];ev=OUT/meta['events']
            with ZipFile(arc) as z:
                totals=defaultdict(Counter)
                for v in z.infolist():
                    field=v.filename.split('_',2)[2].removesuffix('.npy')
                    totals[field].update(members=1,npy_bytes=v.file_size,compressed_bytes=v.compress_size)
            storage.append(dict(law=law,delay=delay,case_bytes=arc.stat().st_size,event_bytes=ev.stat().st_size,
                                npy_members=totals))
            with gzip.open(ev,'rt') as f:
                for line in f:
                    case=json.loads(line);seed=case['seed'];rec=case['policies']
                    timed=spans[law,delay,seed]['policies']
                    bank=combine(source_work(rec['bank']['work']))
                    assert bank['bank_expert_rows_issued']>=192*64*1331
                    bank_ns=sum(timed['bank'][k] for k in TIME_KEYS)
                    for nm in ORDER:
                        if nm=='truth':continue
                        entry=rec[nm];final=entry['work'];ph=source_work(final);work=combine(ph);wsp=entry['work_snapshots']
                        log=Counter()
                        for stage,b,e in STAGES:
                            prior=source_work(wsp[b]);after=source_work(final if e=='final' else wsp[e])
                            for field,sums in after.items():
                                for c,v in sums.items():
                                    diff=v-prior[field][c]
                                    assert diff>=0,(nm,field,c)
                                    if diff:
                                        phases.writerow((law,delay,seed,nm,stage,field,c,diff));totalphase+=1;log[c]+=diff
                        assert log==work,(stem,seed,nm)
                        key=dict(law=law,delay=delay,seed=seed,policy=nm)
                        own_ns=sum(timed[nm][k] for k in TIME_KEYS)
                        ownpeak=final.get('peak_state_array_bytes',final.get('peak_numeric_payload_bytes',0))
                        bankpeak=rec['bank']['work']['peak_state_array_bytes']
                        row=dict(**key,own_call_ns=own_ns,bank_charge_ns=bank_ns if nm in RESIDUAL else 0,
                            standalone_call_ns=own_ns+(bank_ns if nm in RESIDUAL else 0),own_peak_state_bytes=ownpeak,
                            standalone_sum_of_buffer_peaks_bytes=ownpeak+(bankpeak if nm in RESIDUAL else 0),
                            own_peak_fit_workspace_bytes=final.get('peak_group_workspace_bytes',0),
                            own_peak_returned_ranking_metadata_bytes=final.get('peak_returned_ranking_metadata_bytes',0),
                            bank_expert_forecast_equivalents=bank['bank_expert_rows_issued'] if nm in (*RESIDUAL,'bank') else 0,
                            bank_expert_training_equivalents=bank['bank_expert_rows_scored'] if nm in (*RESIDUAL,'bank') else 0,
                            **{k:work[k] for k in ('ranked_candidates','structural_candidates','eligible_candidates','ineligible_candidates','global_fits',
                               'stump_fits','pair_fits','historical_grid_values','grouped_loss_row_offsets','scored_leaf_offset_options',
                               'candidate_objective_rows','history_bytes_read','penalty_terms','distinct_a_forecast_rows','role_reference_rows','shadow_role_rows',
                               'distinct_shadow_score_rows','review_loss_slots','used_review_blocks','completed_reviews','pending_wait_issues',
                               'terminal_censored','terminal_qualified_uninstalled','structural_installs','refit_installs','immediate_selections')},
                            **timed[nm])
                        if nm in RESIDUAL:
                            assert work['structural_candidates']==work['eligible_candidates']+work['ineligible_candidates']
                            assert work['openings']==len(entry['openings'])
                        accounts.append(row)
                        if law=='interaction' and delay==2:
                            primary[nm].append(row)
                            native[nm].append(work)
    write(OUT/'seed_resources.csv',accounts)
    pricing=json.loads((HERE/'timing.json').read_text())
    prices={(a['mode'],a['delay']):a for a in pricing['arms']}
    lines=['# Bank, search and confirmation costs','',
        'A common bank issued once per physical stream. The table shows means across all 24 delayed interaction seeds. The standalone column adds the measured bank construction, issue and first-release calls to each residual’s own calls. The bank row is the full native bank workload. The other historical controls start from the fixed exogenous base.','',
        '| Policy | Structural census | Penalized global / stump / pair fits | Historical offset losses | Forward role-loss slots | Own model ms | Standalone ms |',
        '|---|---:|---:|---:|---:|---:|---:|']
    for m in ('direct','staged','bank','global','fixed_pair','fixed_stump'):
        avg=lambda k:mean(r[k] for r in primary[m])
        lines.append(f"| {LABELS[m]} | {avg('structural_candidates'):,.1f} | {avg('global_fits'):.1f} / {avg('stump_fits'):.1f} / {avg('pair_fits'):.1f} | {avg('historical_grid_values'):,.0f} | {avg('review_loss_slots'):,.0f} | {avg('own_call_ns')/1e6:.2f} | {avg('standalone_call_ns')/1e6:.2f} |")
    bank_cost=mean(r['own_call_ns'] for r in primary['bank'])/1e6
    total_cost=bank_cost+sum(mean(r['own_call_ns'] for r in primary[m])/1e6 for m in RESIDUAL)
    lines+=['','The structural census counts examined topologies, including ineligible candidates. Each eligible historical fit can evaluate several leaves, 11 offsets per leaf and many physical rows. The same precomputed per-row offset losses can support multiple topology fits. The archived counters record this reuse, selection from refitted leaves, actual nominee and nested roles, prospective waits and terminal settlement. The native bank issues 16,355,328 expert-hour forecast equivalents per stream on the scored window and stores four 1,331-element recent expert-loss vectors.',
            f"Across warm and scored feedback the bank priced {mean(r['bank_expert_training_equivalents'] for r in primary['bank']):,.0f} expert-reading equivalents per delayed interaction seed. Serving the bank and all five residuals together consumed {total_cost:,.2f} ms per seed in measured model calls, which includes the common bank once.",'',
            '## Historical alternatives','',
            'Original native candidate counts include commissioning, refits, splits and merges when applicable. The constant calendar and direct rates price their supplied or estimated marginal without enumerating candidates. The known-law oracle serves as an assessment reference.','',
            '| Policy | Ranked candidate functions | Candidate-row evaluations | Known A readings | Native call ms | Peak retained numeric bytes |',
            '|---|---:|---:|---:|---:|---:|']
    for m in ('guarded','unguarded','immediate','root','base','pooled','rolling'):
        means=[mean(w[k] for w in native[m]) for k in ('ranked_candidates','candidate_score_rows','known_a_rows')]
        lines.append(f"| {LABELS[m]} | {means[0]:,.1f} | {means[1]:,.0f} | {means[2]:,.1f} | {mean(r['own_call_ns'] for r in primary[m])/1e6:,.2f} | {max(r['own_peak_state_bytes'] for r in primary[m]):,} |")
    lines+=['','## Residual buffers and terminal work','',
            'Each size is the maximum over the 24 paths of a model-reported numerical buffer or returned ranking record. The standalone retained column adds the peak retained residual buffers to the bank peak. The two component peaks can occur on different issues. Terminal call time uses the mean per stream over all final due releases.','',
            '| Policy | Peak retained bytes | Standalone retained bytes | Fit workspace bytes | Returned ranking bytes | Terminal release µs per stream, including bank |',
            '|---|---:|---:|---:|---:|---:|']
    tail_bank=mean(r['terminal_release_ns'] for r in primary['bank'])
    for m in ('bank','global','staged','direct','fixed_stump','fixed_pair'):
        values=[max(r[k] for r in primary[m]) for k in ('own_peak_state_bytes','standalone_sum_of_buffer_peaks_bytes','own_peak_fit_workspace_bytes','own_peak_returned_ranking_metadata_bytes')]
        tail=mean(r['terminal_release_ns'] for r in primary[m])+(tail_bank if m in RESIDUAL else 0)
        lines.append(f"| {LABELS[m]} | {values[0]:,} | {values[1]:,} | {values[2]:,} | {values[3]:,} | {tail/1e3:,.2f} |")
    lines+=['',
        '## Standalone timing on a separate fixed tape','',
        'Medians over three independent complete runs in a fresh process for each arm and delay. Values include both the live bank and the indicated residual. The opening column includes the full census and fitting cost of any unserved alternatives. Terminal release costs appear separately.','',
        '| Policy | Delay | Opening issue µs | Other scored issue µs | Ordinary scored release µs | Terminal release µs | Process peak RSS MiB |',
        '|---|---:|---:|---:|---:|---:|---:|']
    for name in ('bank','global','staged','direct','immediate_stump','immediate_pair'):
        for d in (2,1):
            p=prices[name,d];s=p['stages'];values=' | '.join(f"{s[k]['median_full_us']:.2f}" for k in ('opening_issue','other_scored_issue','scored_release','terminal_release'))
            lines.append(f"| {name} | {d} | {values} | {p['process_peak_rss_bytes']/2**20:.2f} |")
    case_bytes=sum(s['case_bytes'] for s in storage);event_bytes=sum(s['event_bytes'] for s in storage)
    lines+=['',f"The six-worker original run took {times['wall_ns']/1e9:.2f} wall seconds and {times['user_cpu_seconds']+times['system_cpu_seconds']:.2f} combined CPU seconds, including generation, native processing, archive assembly and original checks. The largest worker reached {times['peak_worker_rss_bytes']:,} bytes RSS. The case and event archives occupy {case_bytes:,} and {event_bytes:,} bytes. Separate buffer peaks in the resource table are sums of component high-water marks. Standalone process RSS includes the interpreter, numerical libraries, the fixed tape and outputs. The known-law oracle receives assessment information and has no operational cost estimate.",'',
        '[Each seed and standalone allocation](results/seed_resources.csv) · [Every nonzero cost by issue-time and original model phase](results/phase_costs.csv.gz) · [Timing samples](timing.json) · [Controlled runtime](results/runtime.json) · [Archive storage](results/storage.json)']
    (HERE/'costs.md').write_text('\n'.join(lines)+'\n')
    (OUT/'storage.json').write_text(json.dumps(dict(case_bytes=case_bytes,event_bytes=event_bytes,archives=storage),indent=2)+'\n')
    (OUT/'resource_verification.json').write_text(json.dumps(dict(status='PASS',paths=len(accounts),nonzero_phase_counters=totalphase,
              controlled_sha256=hashlib.sha256((OUT/'controlled.json').read_bytes()).hexdigest()),indent=2)+'\n')

if __name__=='__main__':main()
