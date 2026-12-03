"""Reconcile the original endpoint and wrapper resource ledgers without fitting a model."""
from collections import Counter
import gzip
import importlib.util
import json
from pathlib import Path
from statistics import mean

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / 'results'
PRIOR = HERE.parents[1] / 'round_17/prototype/resources.py'
spec = importlib.util.spec_from_file_location('fit_cost_reader', PRIOR)
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
sha, fmt, table = prior.sha, prior.fmt, prior.table

NATIVE = ('base', 'warm_anchor', 'bank', 'empty_h8', 'reference', 'proposal')
WRAPS = ('half', 'protected_small', 'protected', 'protected_large', 'no_reinvest', 'bayes')
PROTECTED = WRAPS[1:5]
MODES = NATIVE + WRAPS
LABELS = dict(zip(MODES, ('Base', 'Warm anchor', 'Fixed bank', 'Empty-start H8', 'Fixed warm reference',
                           'Warm-start H8 proposal', 'Fixed half', 'B = 0.64', 'B = 3.2', 'B = 12.8',
                           'B = 3.2, gains discarded', 'Bayesian lanes'), strict=True))


def phases(arm):
    w = arm['work']
    ordinary = arm['before_terminal_work']['scored']
    tail = {k: v - ordinary[k] for k, v in w['scored'].items()}
    steps = dict(warm_origin=w['warm'], cut=w.get('cut_work', {}), scored_ordinary=ordinary, terminal=tail)
    sparse = {k: {op: n for op, n in v.items() if n} for k, v in steps.items()}
    total = Counter()
    for part in steps.values():
        total.update(part)
    return sparse, total


def endpoint(man, row, d, ci, m, arrays, fit_inputs):
    W = man['warm_blocks']; N = man['block_rows']; J = man['width']; T = man['scored_blocks']; B = W + T
    arm = row['clocks'][str(d)]['policies'][m]
    w = arm['work']; cuts = w['cut_work']; parts, t = phases(arm)
    arrived = W - d + 1; warmfit = m in ('reference', 'proposal'); gated = m in ('empty_h8', 'proposal'); bank = m == 'bank'
    assert t['issue_blocks'] == t['release_blocks'] == B and t['terminal_releases'] == d
    assert t['issued_rows'] == t['valid_rows'] == t['base_probability_reads'] == B*N
    assert t['validated_input_signs'] == B*N*J and not w['pending_rows'] and not w['pending_payload_bytes']
    mi = NATIVE.index(m); current = arrays['residual_tuple_ids'][ci,mi]; A = w['anchor_id']
    assert w['warm']['raw_candidate_rows'] == arrived*N*(1+4*w['pair_count'])*(m != 'base')
    if m != 'base':
        rc = arm['commission']
        assert rc['arrived_warm_block_ids'] == list(range(arrived)) and rc['pending_warm_block_ids'] == list(range(arrived,W))
    assert cuts['archive_reread_bytes'] == cuts['archive_released_bytes'] == arrived*N*(J+9)*warmfit
    assert cuts.get('history_seed_bytes',0) == 4*N*(J+9)*(m=='proposal')
    ranks = arm['rankings']; history = [a['history_block_ids'] for a in ranks]
    assert all(list(h) == list(range(a['block_id']-d-3,a['block_id']-d+1)) for h,a in zip(history,ranks))
    assert np.flatnonzero(arrays['neighbor_counts'][ci,mi]).tolist() == [x['block_id'] for x in ranks]
    assert t['history_reread_rows'] == 4*N*len(ranks) and t['history_reread_bytes'] == t['history_reread_rows']*(9+J)
    if warmfit or gated:
        cols = np.asarray(w['eligible_physical_ids'])-1
        expected = prior.fit_work([list(range(arrived))] if warmfit else [], cols, fit_inputs, discount=True)
        expected.update(prior.fit_work(history,cols,fit_inputs))
        for k,v in expected.items():
            assert t['fit_'+('valid_rows' if k=='rows' else k)] == v, (m,k,v)
        assert t['fit_sign_multiplications'] == 2*expected['weighted_signed_reductions']
    expected_terms = 0 if bank else N*(int((current>0).sum()) + T*bool(A))
    assert t['served_nonempty_term_rows'] == expected_terms
    use = sum(e['used'] for e in arm['progress']); lost = sum(e['discarded'] for e in arm['progress'])
    assert t['used_shadow_panels'] == use and t['discarded_shadow_panels'] == lost and t['shadow_panels'] == use+lost
    assert t['review_loss_rows'] == 2*N*use and sum(e['installed'] for e in arm['reviews']) == t['installations']
    shadow = np.zeros(B,bool)
    if gated:
        gi = man['search_policies'].index(m)
        shadow = arrays['review_origins'][ci,gi]>=0
        assert np.flatnonzero(shadow).tolist() == [e['block_id'] for e in arm['progress']]
    payload = np.zeros(B,int)
    payload[:W] = (m!='base')*N*(8+J); payload[W:] = (bank or gated)*N*(8+J); payload += shadow*16*N
    assert t['pending_payload_bytes_written'] == sum(payload) and w['peak_pending_payload_bytes'] == max(np.convolve(payload,np.ones(d,int))[:B])
    assert w['history_numeric_bytes'] == 4*N*(J+9)*gated
    E = w['bank_entries']
    if bank:
        assert E == 1+8*w['triple_count'] and t['bank_expert_case_rows'] == T*N*E
        assert t['bank_history_weight_reads'] == 4*T*E and t['bank_weights_normalized'] == T*E and w['bank_vector_bytes'] == 4*8*E
    res = dict(raw_head_count=1,warm_anchor_candidate_rows=t['raw_candidate_rows'],cut_fit_winners=int(warmfit),
        original_cut_fit_rows=cuts['archive_reread_rows'],original_cut_reread_bytes=cuts['archive_reread_bytes'],
        transferred_history_bytes=cuts.get('history_seed_bytes',0),warm_archive_peak_bytes=w['peak_archive_bytes'],
        valid_input_rows=t['base_probability_reads'],validated_signs=t['validated_input_signs'],
        fits=t['fit_physical_tuples'],fit_lower=t['fit_lower_terms'],fit_upper=t['fit_upper_terms'],fit_interior=t['fit_interior_terms'],
        fit_bisections=t['fit_bisect_steps'],derivative_evaluations=t['fit_derivative_evaluations'],derivative_group_cells=t['fit_derivative_group_cells'],
        fit_outcome_tuple_products=t['fit_y_sign_products'],searches=len(ranks),history_rows=t['history_reread_rows'],history_bytes=t['history_reread_bytes'],
        served_term_rows=expected_terms,bank_experts=E,bank_scored_expert_rows=t['fine_grid_valid_entries'],bank_issued_expert_rows=t['bank_expert_case_rows'],
        bank_weights_normalized=t['bank_weights_normalized'],bank_weight_reads=t['bank_history_weight_reads'],bank_score_vectors_bytes=w['bank_vector_bytes'],
        shadows_issued=use+lost,shadows_used=use,shadows_discarded=lost,shadow_comparison_losses=2*N*use,
        gate_installs=t['installations'],gate_horizon=t['horizon_stops'],gate_terminal_censors=t['terminal_censored'],
        terminal_upper_uninstalled=t['terminal_qualified_uninstalled'],peak_numeric_state_bytes=w['peak_state_array_bytes'],
        final_numeric_state_bytes=w['state_array_bytes'],peak_pending_bytes=w['peak_pending_payload_bytes'],peak_history_bytes=w['peak_history_numeric_bytes'],
        component_kernel_workspace_bytes=w['peak_group_workspace_bytes'],catalog_python_bytes=w['entry_metadata_bytes'],
        eligible_python_bytes=w['residual_id_metadata_bytes'],commission_receipt_python_bytes=w['commission_receipt_metadata_bytes'])
    return dict(metrics=res,component_work_by_origin=parts)


def wrapper(man,row,d,ci,m,a,charges,dups,ends):
    W = man['warm_blocks']; N = man['block_rows']; T = man['scored_blocks']; B = W+T
    paths = row['clocks'][str(d)]['policies']; arm = paths[m]; w = arm['work']; parts,t = phases(arm)
    ptype = m in PROTECTED; bayes = m=='bayes'; mi = MODES.index(m); wi = WRAPS.index(m)
    r,p = a['probabilities'][ci,4:6]; mix = a['probabilities'][ci,mi]; x = a['exposures'][ci,wi]
    assert w['terminal'] and not w['pending_blocks'] and t['terminal_releases']==d
    assert t['issued_rows'] == t['valid_rows'] == t['d_rows'] == t['blend_rows'] == T*N+W*N and t['input_probability_reads']==2*B*N
    assert t['nontrivial_blend_rows']==N*int(np.sum((x>0)&(x<1))) and t['issued_divergent_rows']==np.count_nonzero(p!=r)
    assert t['emitted_nonreference_rows']==np.count_nonzero(mix!=r) and t['settled_benchmark_gain_rows']==B*N
    assert t['bayes_updates']==B*bayes and t['bayes_eligible_expert_rows']==2*B*N*bayes
    unit = 24 if ptype or bayes else 16
    assert t['pending_bytes_written']==t['pending_bytes_returned']==B*N*unit and w['peak_pending_payload_bytes']==d*N*unit
    assert len(arm['issues'])==len(arm['releases'])==B and np.array_equal(x,[j['exposure'] for j in arm['issues']])
    assert all(e['block_id']==i and e['terminal']==(i>=B-d) for i,e in enumerate(arm['releases']))
    div = np.any(p!=r,axis=1); dd = a['row_d'][ci]
    assert not np.any(div[:W+1])
    expected_gain = np.where(a['labels'],np.log(mix)-np.log(r),np.log1p(-mix)-np.log1p(-r)).sum(axis=1)
    realized = np.array([e['realized_gain'] for e in arm['releases']])
    np.testing.assert_allclose(realized,expected_gain,atol=3e-13,rtol=1e-12)
    wrapper_metrics = {k:t[k] for k in ('d_rows','blend_rows','nontrivial_blend_rows','issued_divergent_rows','emitted_nonreference_rows',
        'input_probability_reads','settled_benchmark_gain_rows','bayes_updates','bayes_eligible_expert_rows','price_calls','compressed_price_evaluations',
        'dense_equivalent_price_rows','dense_sum_checks','dense_sum_rows','bisection_steps','rounded_mixture_steps','actual_row_bound_checks','pending_bytes_written')}
    wrapper_metrics.update(wrapper_pending_bytes=w['peak_pending_payload_bytes'],wrapper_peak_bytes=w['peak_state_array_bytes'],
        equal_scored_panels=T-int(sum(div)),divergent_panels=int(sum(div)),zero_exposure_divergent=int(sum(div&(x==0))),
        partial_exposure_divergent=int(sum(div&(x>0)&(x<1))),full_exposure_divergent=int(sum(div&(x==1))),
        conditional_exposure_sum=float(x[div].sum()),realized_gain=float(realized.sum()),positive_release_gains=float(realized[realized>0].sum()),
        losses_on_adverse_releases=float(-realized[realized<0].sum()))
    if ptype:
        pi = PROTECTED.index(m); paid = a['protected_row_charges'][ci,pi]; quoted = a['issue_reservations'][ci,pi]
        np.testing.assert_allclose(paid,-np.log1p(-x[:,None]*dd),rtol=2e-13,atol=2e-14)
        np.testing.assert_allclose(paid.sum(axis=1),quoted,rtol=3e-15,atol=1e-14)
        realized_adverse = np.maximum(np.log(r)-np.log(mix),np.log1p(-r)-np.log1p(-mix))
        assert np.all(realized_adverse<=paid+1e-14)
        issues = arm['issues'];releases = arm['releases']
        groups = np.array([j['unique_prices'] for j in issues]); steps = np.array([j['price_iterations'] for j in issues])
        assert np.array_equal(groups,dups) and steps.sum()==t['bisection_steps']
        repeated = steps>70
        calls = div.astype(int)+steps+2*(steps>0)+2*repeated
        assert calls.sum()==t['price_calls'] and calls@dups==t['compressed_price_evaluations'] and N*calls.sum()==t['dense_equivalent_price_rows']
        assert t['dense_sum_rows']==N*t['dense_sum_checks']
        budgets = man['allowances'][m]
        reserve_before = np.array([quoted[max(0,k-d+1):k].sum() for k in range(B)])
        delta = np.minimum(0.,realized) if m=='no_reinvest' else realized
        settled = np.r_[0.,delta.cumsum()]
        free = budgets + settled[np.maximum(0,np.arange(B)-d+1)] - reserve_before
        caps = np.array([j['capacity'] for j in issues])
        np.testing.assert_allclose(caps,.5*free,atol=5e-11,rtol=5e-13)
        assert np.all(quoted<=caps) and np.all(x[charges<=caps-1e-12]==1)
        assert np.min(free-quoted)>=-1e-10 and abs(w['capital']-budgets-delta.sum())<5e-10 and w['outstanding']==0
        assert all(e['missing_charge']==0 for e in releases)
        prefix_free = [i[s] for i in issues+releases for s in ('free_before','free_after')]
        assert min(prefix_free)==w['min_free_capital'] and min(prefix_free)>=0
        wrapper_metrics.update(budget=budgets,total_reservations=float(quoted.sum()),peak_reservation=float(quoted.max()),
            peak_outstanding=max(i['outstanding_after'] for i in issues),min_free=w['min_free_capital'],final_capital=w['capital'],
            full_disagreement_price=float(charges.sum()),dense_rechecks=int(sum(repeated)),
            issue_group_sum=int(dups[div].sum()),released_liabilities=float(sum(e['reservation'] for e in releases)),
            terminal_returned_reservations=float(quoted[-d:].sum()),missing_charge=0)
    ref,prop = (ends[k]['metrics'] for k in ('reference','proposal'))
    comb = {k:v+prop[k] for k,v in ref.items()}
    # Between the pair's two warm fits, only the first head has dropped its archive.
    # At all other calls endpoints bound the state except for warm release transfer;
    # that transfer fits within the separately checked cut maximum on this fixed-size study.
    before = arm['cut_before_issue_work']['state_array_bytes']
    ref_cut = paths['reference']['work']['peak_cut_numeric_bytes'] + paths['proposal']['cut_before_issue_work']['state_array_bytes'] + before
    prop_cut = paths['reference']['cut_after_issue_work']['state_array_bytes'] + paths['proposal']['work']['peak_cut_numeric_bytes'] + before
    observed = arm['standalone_peak_numeric_bytes_at_call_boundaries']
    # For post-cut releases the two single-head peaks below bound every asynchronous intermediate.
    later_upper = sum(paths[k]['work']['static_array_bytes'] + paths[k]['work']['history_numeric_bytes'] + paths[k]['work']['peak_pending_payload_bytes']
                      for k in ('reference','proposal')) + w['peak_state_array_bytes']
    assert later_upper <= max(observed,ref_cut,prop_cut)
    comb.update(peak_numeric_state_bytes=max(observed,ref_cut,prop_cut),component_kernel_workspace_bytes=max(ref['component_kernel_workspace_bytes'],prop['component_kernel_workspace_bytes']),
        final_numeric_state_bytes=ref['final_numeric_state_bytes']+prop['final_numeric_state_bytes']+w['state_array_bytes'],
        sum_separate_peak_bytes=ref['peak_numeric_state_bytes']+prop['peak_numeric_state_bytes']+w['peak_state_array_bytes'],
        peak_at_component_boundaries_bytes=observed,reference_cut_with_others_bytes=ref_cut,proposal_cut_with_others_bytes=prop_cut,
        wrapper_and_endpoint_pending_byte_caps=ref['peak_pending_bytes']+prop['peak_pending_bytes']+w['peak_pending_payload_bytes'])
    return dict(metrics={**comb,**wrapper_metrics},endpoint_work_references=['reference','proposal'],wrapper_work_by_origin=parts)


def row_costs(man,row,a):
    z=(2*((a['feature_masks'][:,:,None]>>np.arange(man['width']))&1)-1).astype(np.int8)
    ret={};fit_cache={}
    for ci,d in enumerate(man['delays']):
        paths=row['clocks'][str(d)]['policies'];aid=paths['reference']['work']['anchor_id']
        if aid not in fit_cache:
            fit_cache[aid]=prior.fit_data(a['bases'],z,a['labels'],man['pair_entries'][aid],man['physical_terms'][1:])
        group={m:endpoint(man,row,d,ci,m,a,fit_cache[aid]) for m in NATIVE}
        assert paths['reference']['commission']==paths['proposal']['commission']
        r,p=a['probabilities'][ci,4:6];dd=a['row_d'][ci]
        rem=np.where(p>=r,(1-p)/(1-r),p/r)
        unique=np.array([len(np.unique(np.column_stack((da,co)),axis=0)) for da,co in zip(dd,rem)])
        prices=(-np.log1p(-dd)).sum(axis=1)
        for m in WRAPS:
            group[m]=wrapper(man,row,d,ci,m,a,prices,unique,group)
        for m in MODES:
            deps=['reference','proposal',m] if m in WRAPS else [m]
            times=Counter()
            for k in deps:
                times.update(row['timing'][str(d)][k])
            group[m]['attributed_registered_ms']={k.removesuffix('_ns'):v*1e-6 for k,v in times.items()}
        ret[str(d)]=group
    return ret


def run():
    src=OUT/'controlled.json';times=HERE/'timing.json';man=json.loads(src.read_text());tm=json.loads(times.read_text())
    assert man['freeze_sha256']==sha(HERE/'freeze.json') and tm['model_lock_sha256']==sha(HERE/'model_lock.json')
    assert list(MODES)==man['policies'] and len(man['seeds'])==24
    result=dict(status='PASS',hashes=dict(controlled=sha(src),timing=sha(times),reader=sha(Path(__file__)),fit_reader=sha(PRIOR),
            array_header_reader=sha(prior.PREVIOUS),case_archives=man['ledgers'],event_archives=man['event_ledgers']),
        scope='Read-only reconstruction of original seed/law/delay paths. Wrapper standalone endpoint counts charge reference and proposal once each per policy. Component work references are local to each seed/law/delay. Registered timings are attributed raw interval sums, with overlapping cut fields. Separate serial fixture measures each entire standalone entry point.',
        fixture={k:{f:v[f] for f in ('median_us_per_call','median_us_per_case','allocation_high_water')} for k,v in tm['arms'].items()},conditions={})
    sizes=Counter();cb=eb=er=0
    fields=('feature_masks','bases','labels','neighbor_counts','residual_tuple_ids','review_origins','probabilities','exposures',
            'row_d','protected_row_charges','issue_reservations')
    for law,grp in man['conditions'].items():
        cases=OUT/grp['archive'];events=OUT/grp['events'];per={}
        assert sha(cases)==man['ledgers'][cases.name] and sha(events)==man['event_ledgers'][events.name]
        sizes.update(prior.archive_sizes(cases,man['fields'],man['seeds']));cb+=cases.stat().st_size;eb+=events.stat().st_size
        with gzip.open(events,'rb') as lines,np.load(cases,allow_pickle=False) as loaded:
            for seed,line in zip(man['seeds'],lines,strict=True):
                row=json.loads(line);er+=len(line);assert row['law']==law and row['seed']==seed
                a={k:loaded[f'seed_{seed}_{k}'] for k in fields}
                per[str(seed)]=row_costs(man,row,a)
        avg={}
        for d in map(str,man['delays']):
            avg[d]={}
            for m in MODES:
                obs=[r[d][m]['metrics'] for r in per.values()]
                avg[d][m]={k:mean(r[k] for r in obs) for k in obs[0]}
        result['conditions'][law]=dict(per_seed=per,mean=avg)
        print(f'{law}: validated {len(per)} paired paths on both clocks',flush=True)
    result['external_audit_bytes']=dict(compressed_cases=cb,compressed_events=eb,uncompressed_events=er,uncompressed_array_bytes=sum(sizes.values()),fields=dict(sizes))
    (OUT/'resources.json').write_text(json.dumps(result,allow_nan=False,separators=(',',':'))+'\n')
    (HERE/'costs.md').write_text(report(result))


def report(result):
    groups=result['conditions']; primary=groups['replace']['mean']; d2=primary['2']; p=d2['protected']; r=d2['reference']; h=d2['proposal']; b=d2['bank']
    cols=lambda keys,v,n=0:' / '.join(fmt(v[k],n) for k in keys)
    def ratio(v):
        return v['conditional_exposure_sum']/v['divergent_panels'] if v['divergent_panels'] else 0.
    lines=['# What it costs to protect the forecast actually issued','',
        f"On the replacement law with a two-panel delay, the primary wrapper ran two warm selections over 220 physical triples. It then paid for {fmt(h['searches'],1)} proposal searches and {fmt(h['shadows_issued'],1)} fresh shadow panels per seed. The wrapper priced {fmt(p['compressed_price_evaluations'])} distinct-group losses, equivalent to {fmt(p['dense_equivalent_price_rows'])} row prices across all evaluations. Its exposure averaged {ratio(p):.3f} on panels where the ingredients differed. The full standalone policy peaked at {fmt(p['peak_numeric_state_bytes'])} bytes of retained numerical state.",'',
        'All figures are means of 24 entire paths per law and clock unless marked otherwise. Each path contains 24 warm panels and 192 scored panels of 64 intended and valid cases. A runner shared one reference/proposal stream across six wrappers and saved every issued output. The standalone charges below include two independent endpoint models per wrapper. [Per-seed resource receipt](results/resources.json) · [Case and event hashes](results/controlled.json)','',
        '## Warm selection, search and service','',
        'For a delay of two, 23 warm releases (1,472 rows) have arrived at commissioning. Delay one has all 24 (1,536 rows). Each nonbase endpoint scores 265 original anchor options against every arrived row. Both the fixed reference and the warm-start proposal reread their own archives of arrived labels and original inputs and select the same fitted residual. The proposal moves the most recent four blocks, 5,376 numeric bytes, into its rolling history by reference. The last warm block still pending under delay two reaches the proposal through its ordinary later release. All 24 actual warm releases and the final terminal settlements are charged.','']
    lines+=table(['Replacement policy','Delay','Original anchor case–options','Cut reread B','Scored searches','Fits, incl. cut','Endpoint / interior fits','Derivative evaluations','Served correction case–terms'],
        [(LABELS[m],d,fmt(v['warm_anchor_candidate_rows']),fmt(v['original_cut_reread_bytes']),fmt(v['searches'],1),fmt(v['fits']),
          fmt(v['fit_lower']+v['fit_upper'],1)+' / '+fmt(v['fit_interior'],1),fmt(v['derivative_evaluations']),
          'expert mixture' if m=='bank' else fmt(v['served_term_rows'])) for d,g in primary.items() for m in (*NATIVE,'protected') for v in [g[m]]])
    lines+=['',f"All six two-endpoint wrappers perform the same structural search and service. On delayed replacement each standalone wrapper validated {fmt(p['validated_signs'])} signs, reread {fmt(p['history_rows'])} earlier scored-or-warm rows across the four-block search windows and evaluated {fmt(p['derivative_group_cells'])} derivative–logit-group cells. Serving both endpoints cost {fmt(p['served_term_rows'])} case–terms, including both anchors whenever selected. A shadow is additional proposal work. Of {fmt(h['shadows_issued'],1)} original shadow panels, {fmt(h['shadows_used'],1)} supplied evidence and {fmt(h['shadows_discarded'],1)} had retired before their labels arrived. The {fmt(h['shadow_comparison_losses'])} comparison losses include both forecasts for each authoritative case.",'',
        f"The rolling bank normalized {fmt(b['bank_weights_normalized'])} expert weights, read {fmt(b['bank_weight_reads'])} historical score entries, and accounted for {fmt(b['bank_issued_expert_rows'])} expert–row probabilities at issue. Its four loss vectors for {fmt(b['bank_experts'])} experts used {fmt(b['bank_score_vectors_bytes'])} bytes after commissioning. The bank shares arithmetic across signed forecasts inside each independent bank. Its logical fit and service counts are distinct from the actual contractions reported in the event counters.",'',
        '## What each mixing rule added','',
        'On every issued case the mixing layer read both original forecasts, evaluated the worst-case disagreement and emitted one probability. It computed a realized benchmark-relative gain for each observed case on first release. In a protected rule, identical forecasts need no price evaluations. Otherwise the first trial prices full exposure. A partial solution bisects ordered binary64 values, then rechecks its lower endpoint and its immediate successor using the correctly rounded sum of all intended row charges. A disagreement between grouped-dot and dense summation triggers a second bisection using dense sums. Per-row adverse loss is checked for the emitted partial mixture and the probability is nudged toward the reference if rounding requires it.','']
    lines+=table(['Replacement wrapper','Delay','Divergent panels','Mean λ on divergent panels','Partial / full on divergent','Bisection steps','Group / dense-equivalent prices','Dense sum rows','Dense rebisections','Rounding nudges'],
       [(LABELS[m],d,fmt(v['divergent_panels'],1),f"{ratio(v):.3f}",cols(('partial_exposure_divergent','full_exposure_divergent'),v,1),
         fmt(v['bisection_steps']),cols(('compressed_price_evaluations','dense_equivalent_price_rows'),v),fmt(v['dense_sum_rows']),fmt(v.get('dense_rechecks',0),1),fmt(v['rounded_mixture_steps']))
         for d,g in primary.items() for m in WRAPS for v in [g[m]]])
    lines+=['','A fixed half and the Bayesian lanes also record row disagreements for audit. Neither solves a price constraint. Bayesian mixing additionally scores both experts on eligible rows and updates the original issue lane using the prespecified panel maximum as denominator. Identical warm forecasts count as actual computations, with zero resulting evidence. The JSON separates warm-origin, ordinary scored-origin and terminal costs. The cut fit has a separate entry.','',
        '### Primary allowance across all laws','',
        'Mean λ pools only panels with any unequal original probabilities. Reservations and realized gains below are measured in natural-log units. Repeated reservations reuse released capital, so their sum measures turnover. Gross adverse releases accumulate the magnitude of all negative realized panel gains. The last column gives mean final capital after every remaining issue settled.','']
    lines+=table(['Law','Delay','Divergent / equal scored panels','Mean λ if divergent','Dense-equivalent / grouped prices','Reservations issued & settled','Worst pending liability','Gross adverse releases','Minimum free / final capital'],
        [(law,d,cols(('divergent_panels','equal_scored_panels'),v,1),f"{ratio(v):.3f}",cols(('dense_equivalent_price_rows','compressed_price_evaluations'),v),
          fmt(v['total_reservations'],2),fmt(v['peak_outstanding'],2),fmt(v['losses_on_adverse_releases'],2),cols(('min_free','final_capital'),v,3))
         for law,g in groups.items() for d,models in g['mean'].items() for v in [models['protected']]])
    lines+=['','## Memory and elapsed time','',
        'The following retained-state peaks include the two independently populated catalogs’ numerical arrays, the original warm archives during fitting, the four-block proposal history, original pending inputs and comparison forecasts, and wrapper liabilities. The replacement wrapper peaks occur while the reference still holds its warm archive and the proposal has yet to perform its own fit. Summing the two separate model peaks would charge two mutually exclusive cut states. A protected wrapper stores the original reference, actual emission and original charges, 24 bytes per pending row. The Bayesian rule substitutes the original proposal for the charges and retains one eight-byte log-odds value per lane. The fixed half stores 16 bytes per pending row. A returned panel’s public arrays and the externally saved ledger have their own storage budgets.','']
    lines+=table(['Replacement policy','Delay','Numeric state peak B','Peak mixing state B','Largest counted endpoint kernel B','Catalog metadata B','First scored issue µs','Later issue µs','Ordinary / terminal release µs','Later issue traced scratch B'],
        [(LABELS[m],d,fmt(v['peak_numeric_state_bytes']),fmt(v.get('wrapper_peak_bytes',0)),fmt(v['component_kernel_workspace_bytes']),fmt(v['catalog_python_bytes']),
          fmt(ts['median_us_per_call']['cut_issue'],1),fmt(ts['median_us_per_call']['later_scored_issue'],1),
          cols(('scored_release','terminal_release'),ts['median_us_per_call'],1),fmt(ts['allocation_high_water']['later_scored_issue']['peak_over_endpoints_bytes']))
         for d,g in primary.items() for m,v in g.items() for ts in [result['fixture'][f'{m}_{d}']]])
    s=result['external_audit_bytes'];f=s['fields']
    lines+=['','Catalog metadata is separately scoped to reachable Python catalog records, with repeated objects counted once inside each endpoint graph. Adding the independently charged endpoint graph sizes can include shared Python constants. Eligible-ID and commissioning-receipt metadata are reported separately by path. The counters for endpoint kernel workspaces include their named numerical arrays. Temporary wrapper price groups, row-vector arithmetic, Python objects and returned arrays can also appear in the separate traced call measurements. [Standalone timing and allocation scope](timing.json)','',
        'Serial timing uses three rotated passes on 12 warm and 36 scored panels with missing cases, plus a matching allocation pass. The table shows median microseconds per native call. The first scored call includes actual commissioning, its first search if eligible and service. Later issue scratch is the largest observed traced allocation above both endpoints of a call. Original study measurements, collected while workers shared CPUs, are available separately as attributable elapsed time by path and stage. On the shared study runner, charging each complete wrapper’s component calls yields a standalone attribution. The serial fixture times the normal standalone API directly.','',
        f"The five controlled case archives occupy {fmt(s['compressed_cases'])} bytes compressed and {fmt(s['uncompressed_array_bytes'])} bytes of numerical payload. Original emitted probabilities account for {fmt(f['probabilities'])} payload bytes, rolling structural-bank weights for {fmt(f['bank_weights'])} and the four protected policies’ row charges for {fmt(f['protected_row_charges'])}. The five issue/release event journals occupy {fmt(s['compressed_events'])} bytes compressed and {fmt(s['uncompressed_events'])} bytes expanded. These are external records across the entire study."]
    return '\n'.join(lines)+'\n'


if __name__=='__main__':
    run()
