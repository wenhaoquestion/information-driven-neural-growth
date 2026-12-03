"""Reconcile operational and audit-only S/K/T work against the registered forecasts and releases."""
from collections import Counter
import importlib.util
import json
from mmap import mmap, ACCESS_READ
from pathlib import Path
from statistics import mean

import numpy as np

HERE=Path(__file__).resolve().parent
OUT=HERE/'results'
PREVIOUS=HERE.parents[1]/'round_14/prototype/resources.py'
spec=importlib.util.spec_from_file_location('prior_resource_scopes',PREVIOUS)
prior=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
sha,header,rows,field_sizes=prior.sha,prior.header,prior.rows,prior.field_sizes
counts_for_state,phases,fmt,tab=prior.counts_for_state,prior.phases,prior.fmt,prior.tab
SEPARATE=('separate_no_fallback','separate')
GATES=('mutable_one','protected_two','joint','strict_joint',*SEPARATE)
COMPONENTS=prior.COMPONENTS
ADAPTIVE=(*GATES,'immediate')
LABELS={k:v for k,v in prior.LABELS.items() if k!='mutable_two'}
LABELS.update(joint='Joint',strict_joint='Strict joint',separate_no_fallback='Separate, no fallback',separate='Separate + fallback')
LAWS=prior.LAWS


def audit_arm(d,row,delay,mode,active,neighbors,nominee,cut_ids):
    W,T,N,J = (d[k] for k in ('warm_blocks','scored_blocks','block_rows','width'))
    B = W+T
    C = len(d['entries'])
    P = (C-1)//4
    clock = row['clocks'][str(delay)]
    arm = clock['policies'][mode]
    work = arm['work']
    anchor = arm['anchor_id']
    allparts = phases(arm)
    warm,cut,online,terminal = allparts.values()
    total = Counter()
    for p in allparts.values():
        total.update(p)
    early = W-delay+1
    later = delay-1
    physical = 2 if mode == 'mixture' else 1
    assert warm['issue_blocks'] == warm['release_blocks'] == W*physical
    assert online['issue_blocks'] == T*physical and online['release_blocks'] == (T-delay)*physical
    assert terminal['release_blocks'] == delay*physical and terminal['issue_blocks'] == terminal['installations'] == 0
    assert not work['pending_blocks'] and not work['pending_rows'] and not work['pending_payload_bytes']
    assert total['issued_rows'] == total['valid_rows'] == total['base_probability_reads'] == B*N*physical
    assert total['validated_input_signs'] == B*N*J*physical
    assert [r[0] for r in arm['releases']] == list(range(B))
    assert arm['cut_before_issue_work']['pending_rows'] == N*later*physical
    assert arm['before_terminal_work']['pending_rows'] == N*delay*physical
    if mode != 'base':
        receipt = arm['commission']
        assert receipt['arrived_warm_block_ids'] == list(range(early))
        assert receipt['pending_warm_block_ids'] == list(range(early,W))
        assert receipt['arrived_warm_valid_rows'] == N*early
        assert cut['original_ranking_entries'] == C*physical
    raw = early*physical*int(mode!='base')
    masked = C-4*bool(anchor) if mode != 'base' else 0
    res = early*int(mode=='warm_two')
    assert total['raw_score_blocks'] == raw and total['residual_score_blocks'] == res
    assert total['score_valid_expert_rows'] == N*(C*raw+masked*res)
    assert total['score_pair_products'] == N*(P*raw+((masked-1)//4)*res)
    assert cut['archive_reread_rows'] == res*N and cut['archive_reread_payload_bytes'] == res*N*(9+J)
    n_serve = int((active>0).sum())*N
    if mode == 'mixture':
        assert all(work['components'][c]['scored'] == clock['policies'][c]['work']['scored'] for c in COMPONENTS)
        for c in COMPONENTS:
            expected = clock['policies'][c]['work']
            branch = {k:v for k,v in work['components'][c].items() if k!='commission_receipt'}
            assert branch == expected
        assert work['mixture_warm']['issued_rows'] == W*N and work['mixture_scored']['issued_rows'] == T*N
        for stage,rows_in_phase in (('mixture_warm',W*N),('mixture_scored',T*N)):
            assert work[stage]['mixture_additions'] == work[stage]['mixture_multiplications'] == rows_in_phase
    assert total['served_nonempty_term_rows'] == n_serve
    branches = COMPONENTS if mode == 'mixture' else (mode,)
    counts = Counter()
    payload = np.zeros(B, dtype=np.int64)
    audit_payload = np.zeros_like(payload)
    for child in branches:
        a = clock['policies'][child]
        opened = np.zeros(B,dtype=bool)
        if child in GATES:
            nids = nominee[child]
            opened = nids[:,0]>=0
            reviews = clock['search'][child]['reviews']
            assert [e['block_id'] for e in reviews] == np.flatnonzero(opened).tolist()
            counts['reviews'] += len(reviews)
            counts['installs'] += sum(e['installed'] for e in reviews)
            counts['terminal_reviews'] += sum(e['terminal'] for e in reviews)
            counts['terminal_qualified'] += sum(e['terminal'] and e['qualified'] for e in reviews)
            counts['shadow_terms'] += int((nids[opened]>0).sum())*N
            counts['issued_shadow_rows'] += int(opened.sum())*N
            assert np.array_equal(cut_ids[child][:,0]>=0,opened)
            scope='decision_cut_' if child in SEPARATE else 'audit_cut_'
            for e in reviews:
                origin=e['block_id']
                origin_state,shared,target=(tuple(e[k]) for k in ('incumbent_state','cut_state','challenger_state'))
                assert shared==tuple(sorted(set(origin_state)&set(target)))
                assert tuple(i for i in cut_ids[child][origin] if i>0)==shared
                assert tuple(i for i in nids[origin] if i>0)==target
                replaced=shared not in (origin_state,target)
                assert replaced==(e['proposed_action']=='replace')
                branch=e['decision_branch']
                counts['branch_'+branch]+=1
                assert tuple(e['decision_state'])=={'S':origin_state,'K':shared,'T':target}[branch]
                assert tuple(e['result_state'])==(tuple(e['decision_state']) if e['installed'] else origin_state)
                if replaced:
                    counts[scope+'forecasts']+=1
                    counts[scope+'term_products']+=len(shared)*N
                    counts[scope+'sigmoid_rows']+=int(bool(shared))*N
                    counts[scope+'terminal_rows']+=int(e['terminal'])*N
                    counts['replacement_'+branch]+=1
                    payload[origin]+=8*N
                    if child not in SEPARATE:
                        audit_payload[origin]+=8*N
                else:
                    counts['cut_aliases']+=1
                counts['fallback_installed']+=int(branch=='K' and e['installed'])
                counts['terminal_approved_'+branch]+=int(e['terminal'] and e['qualified'])
                if e['installed']:
                    counts['confirmed_'+e['action']] += 1
        if child != 'base':
            payload[:W] += (8+J)*N
        if child in ADAPTIVE:
            payload[W:] += (8+J)*N
            payload += 16*N*opened
            scans = a['rankings']
            scan_ids = [x['block_id'] for x in scans]
            assert scan_ids == [t for t in range(W,B) if delay==1 or not opened[t-1]]
            counts['immediate_edits'] += len(a['edits']) if child=='immediate' else 0
            for r in scans:
                t = r['block_id']
                assert r['history_block_ids'] == list(range(t-delay-3,t-delay+1))
                assert r['history_valid_rows'] == 4*N
                groups, size = counts_for_state(child,r['incumbent_state'],a['anchor_id'],P)
                assert size == r['neighborhood_size']
                counts['groups'] += groups
                counts['neighbors'] += size
            counts['scans'] += len(scans)
            counts['adaptive_paths'] += 1
    assert counts['neighbors'] == int(np.sum(neighbors)) == total['neighborhood_states']
    assert counts['scans'] == total['neighborhood_searches']
    assert counts['groups'] == total['historical_remainder_groups']
    assert counts['neighbors']*4*N == total['neighborhood_state_valid_rows']
    assert counts['scans']*4 == total['window_reread_blocks']
    assert counts['scans']*4*N == total['window_reread_rows'] == total['window_reread_valid_rows']
    assert counts['scans']*4*N*(9+J) == total['window_reread_bytes']
    assert counts['scans']*4*N*P == total['historical_pair_products']
    assert counts['groups']*4*N == total['historical_base_losses']
    assert counts['groups']*4*N*4 == total['historical_offset_losses']
    assert counts['groups']*4*N*2*P == total['historical_contraction_terms']
    assert counts['groups']*C == total['group_candidates_computed']
    assert counts['reviews'] == total['reviews'] == total['nominations'] and counts['installs'] == total['installations']
    assert counts['terminal_reviews'] == terminal['reviews'] and counts['terminal_qualified'] == terminal['terminal_qualified_uninstalled']
    assert counts['immediate_edits'] == total['immediate_edits'] and counts['shadow_terms'] == total['trial_model_products']
    assert counts['issued_shadow_rows'] == total['shadow_rows'] and 2*N*counts['reviews'] == total['review_loss_rows']
    for action in ('insert','replace','delete'):
        assert counts['confirmed_'+action] == total['confirmed_'+action+'s']
    for prefix in ('decision_cut_','audit_cut_'):
        ncuts=counts[prefix+'forecasts']
        assert total[prefix+'forecasts']==ncuts
        assert total[prefix+'rows']==total[prefix+'base_logit_rows']==total[prefix+'loss_rows']==ncuts*N
        assert total[prefix+'pending_bytes']==ncuts*N*8
        assert total[prefix+'term_products']==counts[prefix+'term_products']
        assert total[prefix+'sigmoid_rows']==counts[prefix+'sigmoid_rows']
        assert terminal.get(prefix+'loss_rows',0)==counts[prefix+'terminal_rows']
    assert counts['cut_aliases']==total['cut_aliases']
    assert counts['replacement_T']+counts['replacement_K']+counts['replacement_S']==total['replacement_reviews']
    assert counts['branch_K']==total['fallback_approvals'] and counts['fallback_installed']==total['fallback_installs']
    expected_hist = counts['adaptive_paths']*4*N*(9+J)
    assert work.get('history_numeric_bytes',0) == expected_hist
    assert total['window_appended_bytes'] == counts['adaptive_paths']*B*N*(9+J)
    assert total['window_appended_bytes']-total['window_evicted_bytes'] == expected_hist
    assert total['pending_payload_bytes_written'] == int(payload.sum())
    peak_payload = max(int(payload[max(0,t-delay+1):t+1].sum()) for t in range(B))
    operational_payload=payload-audit_payload
    peak_operational_pending=max(int(operational_payload[max(0,t-delay+1):t+1].sum()) for t in range(B))
    if mode != 'mixture':
        assert work['peak_pending_payload_bytes'] == peak_payload
    else:
        assert work['peak_state_array_bytes'] == work['static_array_bytes']+expected_hist+peak_payload
    tx = row['timing'][str(delay)][mode]
    metrics = dict(physical_paths=physical, counted_rows=B*N*physical,base_probability_reads=total['base_probability_reads'],
        validated_signs=total['validated_input_signs'], warm_arrived_blocks=early,warm_outstanding_rows=N*later,
        cut_replay_rows=cut['archive_reread_rows'],cut_replay_bytes=cut['archive_reread_payload_bytes'],
        warm_expert_rows=total['score_valid_expert_rows'],warm_score_pair_products=total['score_pair_products'],
        warm_score_log_losses=total['score_base_log_losses']+total['score_offset_log_losses'],
        warm_score_contractions=total['score_projection_terms'],history_retained_bytes=expected_hist,
        history_appended_bytes=total['window_appended_bytes'],history_reread_valid_rows=total['window_reread_valid_rows'],
        history_reread_bytes=total['window_reread_bytes'],scans=counts['scans'],
        neighbor_states=counts['neighbors'],neighbor_case_losses=total['neighborhood_state_valid_rows'],
        historical_retained_groups=counts['groups'],group_candidates_computed=total['group_candidates_computed'],
        historical_scalar_log_losses=total['historical_base_losses']+total['historical_offset_losses'],
        historical_products=total['historical_pair_products'],historical_contractions=total['historical_contraction_terms'],
        served_term_case_rows=n_serve,served_terms_per_scored_row=n_serve/(T*N),shadow_terms=counts['shadow_terms'],
        shadow_rows=total['shadow_rows'],fresh_loss_rows=total['review_loss_rows'],reviews=counts['reviews'],installs=counts['installs'],
        confirmed_inserts=counts['confirmed_insert'],confirmed_deletes=counts['confirmed_delete'],confirmed_replaces=counts['confirmed_replace'],
        immediate_edits=counts['immediate_edits'],terminal_reviews=counts['terminal_reviews'],terminal_qualified=counts['terminal_qualified'],
        mixture_averages=B*N*int(mode=='mixture'),static_numeric_bytes=work['static_array_bytes'],
        final_numeric_bytes=work['state_array_bytes'],peak_numeric_bytes=work['peak_state_array_bytes'],
        peak_pending_rows=N*delay*physical,peak_pending_payload_bytes=peak_payload,
        catalog_python_bytes=work['entry_metadata_bytes'],eligibility_python_bytes=work['residual_id_metadata_bytes'],
        cut_receipt_python_bytes=work['commission_receipt_metadata_bytes'],cut_snapshot_float_payload_bytes=work['snapshot_float_payload_bytes'])
    for prefix in ('decision_cut_','audit_cut_'):
        for unit in ('forecasts','rows','term_products','pending_bytes','sigmoid_rows','loss_rows'):
            metrics[prefix+unit]=total[prefix+unit]
    metrics.update(cut_aliases=counts['cut_aliases'],replacement_reviews=total['replacement_reviews'],
        replacement_t=counts['replacement_T'],replacement_k=counts['replacement_K'],replacement_s=counts['replacement_S'],
        fallback_installs=counts['fallback_installed'],terminal_cut_approvals=counts['terminal_approved_K'],
        terminal_t_approvals=counts['terminal_approved_T'],standard_review_loss_rows=total['review_loss_rows'],
        operational_review_loss_rows=total['review_loss_rows']+total['decision_cut_loss_rows'],
        physical_review_loss_rows=total['review_loss_rows']+total['decision_cut_loss_rows']+total['audit_cut_loss_rows'],
        physical_pending_bytes_written=int(payload.sum()),operational_pending_bytes_written=int(operational_payload.sum()),
        peak_operational_pending_bytes=peak_operational_pending)
    metrics.update({k.removesuffix('_ns')+'_ms':v*1e-6 for k,v in tx.items()})
    return dict(metrics=metrics,work_by_phase={name:{k:v for k,v in c.items() if v} for name,c in allparts.items()})


def run():
    src,tpath=OUT/'controlled.json',HERE/'timing.json'
    timing=json.loads(tpath.read_text())
    assert timing['model_lock_sha256']==sha(HERE/'model_lock.json')
    result=dict(status='PASS',scope='Per independent policy, seed, law and clock. Nonzero native counters are retained per origin phase. Scored ordinary excludes the separately shown terminal settlement. Timing uses study calendar phases. Mixture physical counts sum the separately fitted components.',
                hashes=dict(controlled=sha(src),timing=sha(tpath),reader=sha(Path(__file__)),inherited_reader=sha(PREVIOUS)),
                fixture={k:{f:v[f] for f in ('median_us_per_call','median_us_per_case','allocation_high_water')} for k,v in timing['arms'].items()},conditions={})
    with src.open('rb') as f, mmap(f.fileno(),0,access=ACCESS_READ) as mm:
        d=header(mm)
        assert d['freeze_sha256']==sha(HERE/'freeze.json')
        result['hashes']['ledgers']=d['ledgers']
        for law in d['laws']:
            per_seed={}
            path=OUT/(law+'.npz')
            storage=d['audit_storage'][law]
            assert sha(path)==d['ledgers'][path.name]
            assert field_sizes(path,d['fields'])==storage['uncompressed_array_bytes']
            assert path.stat().st_size==storage['compressed_archive_bytes']
            with np.load(path,allow_pickle=False) as arr:
                for row in rows(mm,law,d['seeds']):
                    seed=str(row['seed']); prefix='seed_'+seed+'_'
                    a=arr[prefix+'active_ids']; mixed=arr[prefix+'mixture_component_states']
                    n=arr[prefix+'neighbor_counts']; ch=arr[prefix+'nominee_ids']; cuts=arr[prefix+'cut_ids']
                    per_seed[seed]={}
                    for ci,delay in enumerate(d['delays']):
                        nom={m:ch[ci,i] for i,m in enumerate(d['search_policies'])}
                        ks={m:cuts[ci,i] for i,m in enumerate(d['search_policies'])}
                        by_arm={m:audit_arm(d,row,delay,m,mixed[ci] if m=='mixture' else a[ci,i],n[ci,i],nom,ks)
                                for i,m in enumerate(d['policies'])}
                        per_seed[seed][str(delay)]=by_arm
            avg={}
            for delay in d['delays']:
                avg[str(delay)]={}
                for mode in d['policies']:
                    obs=[s[str(delay)][mode]['metrics'] for s in per_seed.values()]
                    avg[str(delay)][mode]={k:mean(v[k] for v in obs) for k in obs[0]}
            result['conditions'][law]=dict(mean=avg,per_seed=per_seed)
        fields=Counter()
        for v in d['audit_storage'].values():
            fields.update(v['uncompressed_array_bytes'])
        result['external_audit_bytes']=dict(ledgers_compressed=sum(v['compressed_archive_bytes'] for v in d['audit_storage'].values()),
            arrays_uncompressed=sum(fields.values()),fields_uncompressed=dict(fields),controlled_json=src.stat().st_size,
            per_law=d['audit_storage'])
    (OUT/'resources.json').write_text(json.dumps(result,separators=(',',':'),allow_nan=False)+'\n')
    (HERE/'costs.md').write_text(report(result))
    print('Reconciled all 2,640 original seed, law, policy and clock paths plus the 480 internal mixture branches.')


def report(data):
    conditions=data['conditions']; primary=conditions['add_retire_old']['mean']; g=primary['2']; j=g['joint']; s=g['separate']
    lines=['# The cost of testing the new term','',
        f"On the retire-original law with delay two, the separate gate issued a third original forecast on {fmt(s['replacement_reviews'],1)} replacement reviews per seed. It scored {fmt(s['decision_cut_loss_rows'])} additional cut-model outcomes and wrote {fmt(s['decision_cut_pending_bytes'])} additional bytes of cut logits to its pending queue. Its total validation cost was {fmt(s['operational_review_loss_rows'])} row log losses, compared with {fmt(j['operational_review_loss_rows'])} for joint. The relative total includes the change in nominations after the two gates began serving different states.",'',
        'Each mean covers 24 seeds. A single path issued 24 warm blocks and 192 scored blocks, with 64 valid cases per block. Both clocks preserve all outcomes and all terminal reviews. [Per-seed resource reconciliation](results/resources.json)','',
        '## One, two or three forecasts per review','',
        'Every nomination freezes S and T. On replacement the instrumented implementation also freezes and scores K. The separate gates use K in the decision. Standard gates use it for the registered audit. On insertion K equals S and on deletion K equals T, so the issued array and original loss are reused. Each additional replacement issue constructs a float64 K logit per row from the original q and signs. If K is empty its issued probability reuses q, while the native queue still retains the separately computed logit. [Review API](API.md)','']
    for d in ('2','1'):
        lines += [f'### Primary law, delay {d}','']
        lines += tab(['Policy','Searches','Legal states ranked','Reviews','Replacement reviews','K outcome rows, decision / audit','Operational validation losses','Installed K / all edits'],
             [(LABELS[k],fmt(v['scans'],1),fmt(v['neighbor_states']),fmt(v['reviews'],1),fmt(v['replacement_reviews'],1),
               fmt(v['decision_cut_loss_rows'])+' / '+fmt(v['audit_cut_loss_rows']),fmt(v['operational_review_loss_rows']),
               fmt(v['fallback_installs'],1)+' / '+fmt(v['installs']+v['immediate_edits'],1)) for k,v in primary[d].items()])
        lines += ['']
    lines += [f"On delay two the standard joint decision used {fmt(j['reviews'],1)} fresh S–T comparisons per seed. Instrumentation added {fmt(j['audit_cut_loss_rows'])} audit-only K outcomes. The separate gate used {fmt(s['reviews'],1)} S–T comparisons. It applied the {fmt(s['decision_cut_forecasts'],1)} replacement cuts and reused {fmt(s['cut_aliases'],1)} insertion/deletion aliases. Its {fmt(s['replacement_k'],1)} eligible K choices yielded {fmt(s['fallback_installs'],1)} live fallback deletions. Terminal approvals remain in the decision receipts.",'',
        '## Search, commissioning, storage and service','',
        'Every ready adaptive issue rereads four released blocks and scores each distinct legal one-edit state on the valid rows. Grouping alternatives by the term retained across a change allows four shifted log-loss values per row to cover all 66 candidate pairs. Warm selection separately scores 265 original entries on 23 arrived panels (1,472 rows) at delay two, or all 24 panels (1,536 rows) at delay one. Only fixed warm two replays every arrived warm panel around its first selected term. The mixture commissions two independent heads and averages 13,824 pairs of output probabilities, including warm service.','']
    lines+=tab(['Policy','Delay','Warm expert-rows','Cut replay rows','History rows reread','Historical scalar losses','Served / nominee term-rows','K term-rows, decision / audit','Peak pending B, decision / physical','Peak numeric B, physical'],
        [(LABELS[k],d,fmt(v['warm_expert_rows']),fmt(v['cut_replay_rows']),fmt(v['history_reread_valid_rows']),fmt(v['historical_scalar_log_losses']),
          fmt(v['served_term_case_rows'])+' / '+fmt(v['shadow_terms']),fmt(v['decision_cut_term_products'])+' / '+fmt(v['audit_cut_term_products']),
          fmt(v['peak_operational_pending_bytes'])+' / '+fmt(v['peak_pending_payload_bytes']),fmt(v['peak_numeric_bytes'])) for d in ('2','1') for k,v in primary[d].items()])
    lines += ['',f"Separate with fallback read {fmt(s['history_reread_bytes'])} logical history bytes at delay two, covering {fmt(s['neighbor_case_losses'])} candidate–case combinations per seed. Its grouped computation evaluated {fmt(s['historical_scalar_log_losses'])} historical scalar log losses and {fmt(s['historical_contractions'])} signed contraction terms. The joint path read {fmt(j['history_reread_bytes'])} history bytes and evaluated {fmt(j['historical_scalar_log_losses'])} historical scalar log losses. Fixed and base policies perform zero deployment searches.",'',
        'A four-block history holds 5,376 numeric bytes per adaptive path. The ordinary scored pending row holds 20 bytes of q and signs, a fresh S–T comparison adds 16 logit bytes, and a replacement adds eight K logit bytes. Decision-only peaks reconstruct each live FIFO with audit-only K bytes removed. Physical peaks count all buffers at their actual overlapping times. The fixed warm-two replay archive holds 30,912 bytes at delay two and 32,256 bytes at delay one. Reachable Python catalog sizes are 25,728 bytes per head and 51,456 bytes for the two independently costed mixture heads in the measured interpreter. Snapshot containers and static numeric arrays appear separately in the JSON.','',
        '## Replacement frequency across laws','',
        'Each cell gives mean replacement reviews / operational cut-model outcome evaluations per seed. Joint and strict joint run the cut solely for audit. Qualifying terminal branches are shown as totals across the 24 separate-with-fallback paths.','']
    def cut(v):
        return fmt(v['replacement_reviews'],1)+' / '+fmt(v['decision_cut_loss_rows'])
    lines+=tab(['Law','Delay','Joint','Strict joint','Separate, no fallback','Separate + fallback','Fallback installs/seed','Terminal T / K approvals'],
        [(LAWS[law],d,*(cut(arms[k]) for k in ('joint','strict_joint','separate_no_fallback','separate')),
         fmt(arms['separate']['fallback_installs'],2),fmt(24*arms['separate']['terminal_t_approvals'])+' / '+fmt(24*arms['separate']['terminal_cut_approvals']))
         for law,group in conditions.items() for d,arms in group['mean'].items()])
    lines+=['','## Native time and independent audit files','',
        'Three serial order rotations on a separate fixture supply median microseconds per native call. The 12 warm and 36 scored blocks vary from 48 to 80 rows and include partially and entirely missing outcomes. The first scored issue includes commissioning and the first eligible ranking. Each later issue time includes any prospective forecasts and every audit-only K constructed by the instrumented path. Scratch reports peak tracemalloc bytes above both endpoints of any later scored issue, on a separate identical replay. Registered per-seed timings are in the JSON. [Timing and allocation measurements](timing.json)','']
    lines+=tab(['Policy','Delay','Construct µs','Warm issue / release µs','First scored issue µs','Later issue µs','Ordinary / terminal release µs','Later issue scratch B'],
        [(LABELS[k],d,fmt(v['median_us_per_call']['commission'],1),fmt(v['median_us_per_call']['warm_issue'],1)+' / '+fmt(v['median_us_per_call']['warm_release'],1),
          fmt(v['median_us_per_call']['cut_issue'],1),fmt(v['median_us_per_call']['later_scored_issue'],1),
          fmt(v['median_us_per_call']['scored_release'],1)+' / '+fmt(v['median_us_per_call']['terminal_release'],1),
          fmt(v['allocation_high_water']['later_scored_issue']['peak_over_endpoints_bytes'])) for d in (2,1) for k in LABELS for v in (data['fixture'][f'{k}_{d}'],)])
    a=data['external_audit_bytes']; f=a['fields_uncompressed']
    lines+=['',f"The five compressed archives occupy {fmt(a['ledgers_compressed'])} bytes. Their uncompressed arrays occupy {fmt(a['arrays_uncompressed'])} bytes. Original K probabilities and signed IDs account for {fmt(f['cut_probabilities'])} and {fmt(f['cut_ids'])} bytes, including the placeholders for issues without a nomination. The original structured study receipt occupies {fmt(a['controlled_json'])} bytes. The independently reproducible numerical state and caller-retained archive have separate scopes. [Study outputs](results/controlled.json)"]
    return '\n'.join(lines)+'\n'


if __name__=='__main__':
    run()
