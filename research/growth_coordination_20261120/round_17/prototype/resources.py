"""Independent cost accounting for bounded fitting, complete fixed mixtures and delayed shadows."""
from collections import Counter
import gzip
import importlib.util
import json
from pathlib import Path
from statistics import mean

import numpy as np

HERE=Path(__file__).resolve().parent; OUT=HERE/'results'
PREVIOUS=HERE.parents[1]/'round_16/prototype/resources.py'
spec=importlib.util.spec_from_file_location('cost16',PREVIOUS);prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
sha,archive_sizes,fmt,table=prior.sha,prior.archive_sizes,prior.fmt,prior.table
LABELS=dict(base='Base',warm_anchor='Warm anchor',warm_fitted='Fixed warm fit',immediate_fitted='Immediate fit',bank='Fixed bank',coarse_h1='Coarse H1',
    coarse_h8='Coarse H8',fitted_h1='Fitted H1',fitted_h8='Fitted H8',fine_h8='Fine H8',pair_fitted_h8='Pair fit H8',named_h1='Named H1',named_h8='Named H8')


def fit_data(q,z,y,anchor,terms):
    eta=np.log(q)-np.log1p(-q)
    if anchor:
        i,j,d=anchor;eta+=d*(z[:,:,i]*z[:,:,j])
    # For +/-1 monomials and b=+/-1, L'(b) equals column-specific C +/- common D.
    plus=1/(1+np.exp(-eta-1));minus=1/(1+np.exp(-eta+1));strength=(plus+minus)/2-y
    spread=((plus-minus)/2).sum(axis=1)
    corr=np.empty((q.shape[0],len(terms)))
    for j,term in enumerate(terms):
        phi=np.prod(z[:,:,term],axis=2);corr[:,j]=(strength*phi).sum(axis=1)
    return eta,spread,corr


def fit_work(history,cols,pre,*,discount=False):
    eta,spread,corr=pre;ans=Counter();M=len(cols)
    for ids in history:
        ids=np.asarray(ids,dtype=int);G=np.unique(eta[ids]).size;n=len(ids)*eta.shape[1]
        weight=2.**(-np.arange(len(ids)-1,-1,-1)/4.) if discount else np.ones(len(ids))
        cc=weight@corr[ids][:,cols];D=float(weight@spread[ids]);lower=int((cc-D>=0).sum());upper=int((cc+D<=0).sum());inner=M-lower-upper
        evaluations=2*M+41*inner
        ans.update(calls=1,rows=n,physical_tuples=M,grouped_logits=G,group_tuple_cells=G*M,lower_terms=lower,upper_terms=upper,interior_terms=inner,
            derivative_evaluations=evaluations,derivative_group_cells=G*evaluations,bisect_steps=41*inner,weighted_signed_reductions=n*M,y_sign_products=n*M,objective_cells=G*M)
    return ans


def reconcile(man,row,d,ci,m,mi,a,pre):
    W,N,J,T=(man[k] for k in ('warm_blocks','block_rows','width','scored_blocks'));B=W+T
    arm=row['clocks'][str(d)]['policies'][m];w=arm['work'];warm=w['warm'];cut=w['cut_work'];ordinary=arm['before_terminal_work']['scored']
    terminal={k:v-ordinary[k] for k,v in w['scored'].items()};parts=dict(warm_origin=warm,cut=cut,scored_ordinary=ordinary,terminal=terminal)
    tally=Counter()
    for v in parts.values():tally.update(v)
    assert warm['issue_blocks']==warm['release_blocks']==W and ordinary['issue_blocks']==T and ordinary['release_blocks']==T-d
    assert terminal['release_blocks']==d and not terminal['installations'] and not w['pending_blocks'] and not w['pending_payload_bytes']
    assert tally['base_probability_reads']==tally['valid_rows']==B*N and tally['validated_input_signs']==B*N*J
    A=w['anchor_id'];arrived=W-d+1;learn=m!='base';bank=m=='bank';gated=m in man['search_policies'];adaptive=gated or m=='immediate_fitted';fixed=m=='warm_fitted'
    M=w['residual_physical_count'];E=8*M+1 if bank else 0;fit=fixed or ('fitted' in m and m!='warm_fitted') or m.startswith('named')
    lib=w['eligible_physical_ids'];assert len(lib)==M
    if learn:
        ar=arm['commission'];assert ar['arrived_warm_block_ids']==list(range(arrived)) and ar['pending_warm_block_ids']==list(range(arrived,W))
        assert ar['arrived_warm_valid_rows']==arrived*N and cut['original_ranking_entries']==1+4*w['pair_count']
    assert warm['raw_score_blocks']==arrived*learn and warm['raw_candidate_rows']==arrived*learn*N*(1+4*w['pair_count'])
    assert cut['archive_reread_rows']==arrived*N*fixed and cut['archive_reread_bytes']==cut['archive_released_bytes']==arrived*N*(9+J)*fixed
    assert arm['cut_before_issue_work']['pending_rows']==(d-1)*N
    ranks=arm['rankings'];scans=len(ranks);current=a['residual_tuple_ids'][ci,mi];neighbors=a['neighbor_counts'][ci,mi]
    assert np.flatnonzero(neighbors).tolist()==[r['block_id'] for r in ranks]
    hist=[r['history_block_ids'] for r in ranks]
    assert all(list(rowids)==list(range(r['block_id']-d-3,r['block_id']-d+1)) for r,rowids in zip(ranks,hist))
    assert tally['history_searches']==scans and tally['history_reread_rows']==tally['history_reread_valid_rows']==scans*4*N
    assert tally['history_reread_bytes']==scans*4*N*(9+J) and tally['ranked_representations']-cut['ranked_representations']==int(neighbors.sum())
    if fit:
        expected=fit_work([list(range(arrived))] if fixed else hist,np.asarray(lib)-1,pre,discount=fixed)
        for name,val in expected.items():assert tally['fit_'+('valid_rows' if name=='rows' else name)]==val,(m,name,val,tally['fit_'+('valid_rows' if name=='rows' else name)])
        assert tally['fit_sign_multiplications']==expected['weighted_signed_reductions']*(1 if m=='pair_fitted_h8' else 2)
    if m.startswith('coarse'):
        assert tally['history_candidate_rows']==(1+4*M)*4*N*scans and tally['history_contraction_terms']==2*M*4*N*scans
        assert tally['history_offset_losses']==4*4*N*scans
    if m=='fine_h8' or bank:
        nb=(4+B-arrived) if bank else 4*scans
        assert tally['fine_grid_valid_entries']==nb*(1+8*M)*N and tally['fine_offset_losses']==nb*N*8
        assert tally['fine_projection_terms']==4*M*nb*N
    if bank:
        assert tally['bank_score_blocks']==4+B-arrived and tally['bank_history_weight_reads']==4*E*T and tally['bank_weights_normalized']==T*E
        assert tally['bank_expert_case_rows']==T*N*E and tally['bank_weight_contractions']==T*N*16*M
        assert tally['bank_vectors_evicted']==tally['bank_vectors_appended']-4 and w['bank_vector_bytes']==4*8*E
        assert np.all(current[W:]==-1)
    progress=arm['progress'];reviews=arm['reviews'];used=[r for r in progress if r['used']];discard=[r for r in progress if r['discarded']]
    assert len(progress)==len(used)+len(discard);shadow=np.zeros(B,bool);gate_data=Counter()
    if gated:
        gi=man['search_policies'].index(m);orig=a['review_origins'][ci,gi];idx=a['shadow_indices'][ci,gi];pends=a['pending_review_blocks'][ci,gi];nom=a['nominee_tuple_ids'][ci,gi]
        shadow=orig>=0;assert np.flatnonzero(nom>=0).tolist()==[r['origin'] for r in reviews]
        assert np.flatnonzero(shadow).tolist()==[r['block_id'] for r in progress]
        blockoffs={e['block_id'] for e in reviews};prior_open=np.zeros(B,bool)
        for e in reviews:
            t=e['origin'];last=e['block_id'];h=w['horizon'];ss=e['issued_issue_ids'];remaining=set(e['discarded_issue_ids'])
            assert ss==list(range(t,t+len(ss))) and len(ss)<=h and ss[e['panels_used']-1]==last and len(ss)==e['panels_used']+len(remaining)
            assert all(orig[k]==t and idx[k]==j for j,k in enumerate(ss,1))
            end=min(B,last+d);prior_open[t+1:end]=True
            gate_data['extra_issued']+=len(ss)-1
            assert e['installed']==(e['reason']=='upper' and not e['terminal'])
        assert np.flatnonzero(~prior_open[W:]).tolist()==[r['block_id']-W for r in ranks]
        gate_data['cap_wait']=int(np.sum((pends>=0)&~shadow));assert tally['shadow_issues_rejected_at_cap']==gate_data['cap_wait']
    assert len(progress)==tally['shadow_panels'] and len(used)==tally['used_shadow_panels'] and len(discard)==tally['discarded_shadow_panels']
    assert tally['review_loss_rows']==2*N*len(used) and tally['discarded_shadow_valid_rows']==N*len(discard)
    assert sum(e['panels_used'] for e in reviews)==len(used) and sum(e['shadow_issues'] for e in reviews)==len(progress)
    assert sorted(i for e in reviews for i in e['discarded_issue_ids'])==[e['block_id'] for e in discard]
    for key,reason in [('upper_crossings','upper'),('lower_crossings','lower'),('horizon_stops','horizon'),('terminal_censored','terminal_censored')]:
        assert tally[key]==sum(e['reason']==reason for e in reviews)
    assert tally['installations']==sum(e['installed'] for e in reviews) and terminal['terminal_qualified_uninstalled']==sum(e['terminal'] and e['qualified'] for e in reviews)
    payload=np.zeros(B,dtype=int);payload[:W]=N*(J+8)*learn;payload[W:]=N*(J+8)*(bank or adaptive);payload+=16*N*shadow
    peak=max(payload[max(0,t-d+1):t+1].sum() for t in range(B));assert w['peak_pending_payload_bytes']==peak and tally['pending_payload_bytes_written']==payload.sum()
    assert w['history_numeric_bytes']==4*N*(9+J)*adaptive
    serve=N*(np.sum(current>0)+T*bool(A)) if not bank else 0;assert tally['served_nonempty_term_rows']==serve
    timing=row['timing'][str(d)][m]
    metrics=dict(physical_terms=M,warm_anchor_candidate_rows=warm['raw_candidate_rows'],cut_reread_rows=cut['archive_reread_rows'],cut_reread_bytes=cut['archive_reread_bytes'],
        warm_anchor_losses=warm['raw_base_losses']+warm['raw_offset_losses'],scans=scans,history_rows=scans*4*N,history_bytes=tally['history_reread_bytes'],
        ranked_representations=ordinary['ranked_representations'],fit_calls=tally['fit_calls'],fits=tally['fit_physical_tuples'],grouped_logits=tally['fit_grouped_logits'],
        fit_group_cells=tally['fit_group_tuple_cells'],fit_data_term_rows=tally['fit_y_sign_products'],fit_lower=tally['fit_lower_terms'],fit_upper=tally['fit_upper_terms'],
        fit_interior=tally['fit_interior_terms'],bisections=tally['fit_bisect_steps'],derivative_evaluations=tally['fit_derivative_evaluations'],derivative_group_cells=tally['fit_derivative_group_cells'],
        fine_case_entry_losses=tally['fine_grid_valid_entries'],fine_scalar_losses=tally['fine_base_losses']+tally['fine_offset_losses'],coarse_case_entry_losses=tally['history_candidate_rows'],
        coarse_scalar_losses=tally['history_base_losses']+tally['history_offset_losses'],bank_entries=E,bank_score_blocks=tally['bank_score_blocks'],bank_weight_reads=tally['bank_history_weight_reads'],
        bank_weights_normalized=tally['bank_weights_normalized'],bank_expert_rows_issued=tally['bank_expert_case_rows'],bank_weights_contracted=tally['bank_weight_contractions'],
        bank_block_scores_evicted=tally['bank_vectors_evicted'],bank_block_score_bytes=w['bank_vector_bytes'],bank_distinct_shifted_probs=tally['bank_offset_probability_rows'],
        served_term_rows=int(serve),reviews=len(reviews),shadow_panels=len(progress),used_shadows=len(used),discarded_shadows=len(discard),extra_issued=gate_data['extra_issued'],
        shadow_rows=N*len(progress),used_rows=N*len(used),discarded_rows=N*len(discard),used_validation_losses=2*N*len(used),cap_wait=gate_data['cap_wait'],
        installs=tally['installations'],refits=tally['refits'],immediate_edits=tally['immediate_edits'],upper=tally['upper_crossings'],lower=tally['lower_crossings'],
        horizon_stops=tally['horizon_stops'],terminal_censored=tally['terminal_censored'],terminal_upper=terminal['terminal_qualified_uninstalled'],
        history_retained_bytes=w['history_numeric_bytes'],peak_archive_bytes=w['peak_archive_bytes'],peak_pending_bytes=int(peak),peak_pending_rows=w['peak_pending_rows'],
        total_pending_bytes=int(payload.sum()),discarded_shadow_logit_bytes=16*N*len(discard),peak_state_bytes=w['peak_state_array_bytes'],group_workspace_bytes=w['peak_group_workspace_bytes'],
        catalog_python_bytes=w['entry_metadata_bytes'],eligible_python_bytes=w['residual_id_metadata_bytes'],cut_receipt_python_bytes=w['commission_receipt_metadata_bytes'])
    metrics.update({k.removesuffix('_ns')+'_ms':v*1e-6 for k,v in timing.items()})
    return dict(metrics=metrics,work_by_phase={k:{i:v for i,v in z.items() if v} for k,z in parts.items()})


def run():
    src=OUT/'controlled.json';times=HERE/'timing.json';man=json.loads(src.read_text());tm=json.loads(times.read_text());terms=man['physical_terms'][1:]
    assert tm['model_lock_sha256']==sha(HERE/'model_lock.json') and man['freeze_sha256']==sha(HERE/'freeze.json')
    result=dict(status='PASS',scope='Case and event archives for every operational path and both named diagnostics; Bayes uses generating probabilities. Native work uses original issue phase. Registered native elapsed times use calendar release phase. The known-tuple arms receive only the true physical ID.',
        hashes=dict(controlled=sha(src),timing=sha(times),reader=sha(Path(__file__)),header_reader=sha(PREVIOUS),cases=man['ledgers'],events=man['event_ledgers']),
        fixture={k:{f:v[f] for f in ('median_us_per_call','median_us_per_case','allocation_high_water')} for k,v in tm['arms'].items()},conditions={})
    sizes=Counter();cb=eb=er=0
    for law,grp in man['conditions'].items():
        archive=OUT/grp['archive'];events=OUT/grp['events'];seeds={};assert sha(archive)==man['ledgers'][archive.name] and sha(events)==man['event_ledgers'][events.name]
        cb+=archive.stat().st_size;eb+=events.stat().st_size;sizes.update(archive_sizes(archive,man['fields'],man['seeds']))
        fields=('bases','labels','feature_masks','residual_tuple_ids','neighbor_counts','nominee_tuple_ids','review_origins','shadow_indices','pending_review_blocks')
        with gzip.open(events,'rb') as f, np.load(archive,allow_pickle=False) as loaded:
            for s,b in zip(man['seeds'],f,strict=True):
                row=json.loads(b);er+=len(b);assert row['seed']==s and row['law']==law
                a={k:loaded[f'seed_{s}_{k}'] for k in fields};z=(2*((a['feature_masks'][:,:,None]>>np.arange(man['width']))&1)-1).astype(np.int8)
                seeds[str(s)]={}; cache={}
                for ci,d in enumerate(man['delays']):
                    aid=row['clocks'][str(d)]['policies']['warm_anchor']['work']['anchor_id']
                    if aid not in cache:cache[aid]=fit_data(a['bases'],z,a['labels'],man['pair_entries'][aid],terms)
                    seeds[str(s)][str(d)]={m:reconcile(man,row,d,ci,m,mi,a,cache[aid]) for mi,m in enumerate(man['policies'])}
        ag={}
        for d in ('2','1'):
            ag[d]={}
            for m in man['policies']:
                obs=[v[d][m]['metrics'] for v in seeds.values()];ag[d][m]={k:mean(t[k] for t in obs) for k in obs[0]}
        result['conditions'][law]=dict(per_seed=seeds,mean=ag)
    result['external_audit_bytes']=dict(compressed_cases=cb,compressed_events=eb,uncompressed_events=er,uncompressed_array_bytes=sum(sizes.values()),fields=dict(sizes),manifest=src.stat().st_size)
    (OUT/'resources.json').write_text(json.dumps(result,allow_nan=False,separators=(',',':'))+'\n');(HERE/'costs.md').write_text(report(result))
    print('Verified 2,640 operational and 480 named-diagnostic seed/law/clock paths.')

def report(res):
    allg=res['conditions'];primary=allg['weak']['mean'];g=primary['2'];f=g['fitted_h8'];c=g['coarse_h8'];b=g['bank']
    lines=['# What fitting and fresh confirmation cost','',
        f"On the delayed weak-effect law, fitted H8 searched {fmt(f['scans'],1)} times per seed and fitted {fmt(f['fits'])} physical-triple amplitudes. Coarse H8 searched {fmt(c['scans'],1)} times over 881 fixed residuals including empty. Fitted H8 issued {fmt(f['shadow_panels'],1)} shadow panels; {fmt(f['used_shadows'],1)} supplied evidence and {fmt(f['discarded_shadows'],1)} had already lost authority by first release. The installation counts were {fmt(f['installs'],1)} for fitted and {fmt(c['installs'],1)} for coarse.",'',
        'All means are per seed across 24 paired streams, each with 24 warm and 192 scored panels of 64 valid rows. The two named diagnostics know the correct physical triple throughout. [Complete per-seed resources](results/resources.json)','',
        '## Searching, fitting and serving the fixed bank','']
    for d in ('2','1'):
        lines += [f'### Weak law, delay {d}','']
        lines += table(['Policy','Scored searches','States ranked','Physical fits incl. cut','Endpoint / interior fits','Derivative evaluations, M','Derivative × logit groups, M','Grid case–state comparisons, M','Warm / scored served terms¹'],
            [(LABELS[k],fmt(v['scans'],1),fmt(v['ranked_representations']),fmt(v['fits']),fmt(v['fit_lower']+v['fit_upper'])+' / '+fmt(v['fit_interior']),
              fmt(v['derivative_evaluations']/1e6,3),fmt(v['derivative_group_cells']/1e6,3),fmt((v['fine_case_entry_losses']+v['coarse_case_entry_losses'])/1e6,3),
              '0 / '+('mixture' if k=='bank' else fmt(v['served_term_rows']))) for k,v in primary[d].items()]);lines.append('')
    lines += ['¹ Served terms count nonempty physical corrections times cases; warm panels all issue q. For grids, a case–state comparison is a mathematically evaluated expert loss. Coarse/fine use four/eight shared shifted row losses and two/four projections for all physical sign columns. The bank accumulates fine-grid score vectors by original block and reads four at each scored issue. Fitted models instead compute grouped counts of positive and negative monomial signs for each distinct anchor logit, and the signed sum of valid outcomes.','',
        f"At delay two, fitted H8 reread {fmt(f['history_rows'])} valid history rows per seed, expanded {fmt(f['fit_data_term_rows'])} observed row–tuple signs, and took {fmt(f['bisections'])} interior bisection steps. Each bounded fit evaluates both endpoints. Each interior fit then takes 41 bisections. The audit reconstructs those endpoint derivative signs from the original q, features and labels independently for every ranking. The number of distinct input logits determines how much grouped arithmetic each derivative requires. A separate high-cardinality native test uses 3,200 distinct logits, including discounted rows. [Bounded-fit and parity fixture](native_verification.json)",'',
        f"Each bank has {fmt(b['bank_entries'])} fixed experts. A delayed path evaluated {fmt(b['bank_expert_rows_issued'])} expert–case probabilities, normalized {fmt(b['bank_weights_normalized'])} weights and read {fmt(b['bank_weight_reads'])} original block-loss entries. Its issue kernel used {fmt(b['bank_distinct_shifted_probs'])} distinct shifted probabilities and {fmt(b['bank_weights_contracted'])} weighted sign contractions. Four rolling float64 score vectors required {fmt(b['bank_block_score_bytes'])} bytes, plus a separate log-prior vector. The bank scored {fmt(b['bank_score_blocks'])} source panels, including four originally arrived warm panels at the cut, the outstanding warm release and terminal scored panels. Dropping each oldest vector preserves exactly four released panels. The forecast ledger saves the full prelabel weight vector at every scored issue.",'',
        '## Evidence used, discarded and pending','',
        'A nomination freezes two correction functions. Each shadow issue evaluates both against the base then available. The counters below include all overlapping issues and all terminal releases. A retired shadow has zero authoritative scoring on first release; the original issued arrays remain available in the external archive. Unavailable searches are scored issues covered by an existing review. Cap waits are the subset with H shadow issues already issued, so there is no new shadow on that panel. Counts can be fractional because they are means across seeds.','']
    gates=('coarse_h1','coarse_h8','fitted_h1','fitted_h8','fine_h8','pair_fitted_h8','named_h1','named_h8')
    lines+=table(['Policy','Delay','Reviews','Unavailable searches / cap waits','Issued / used / discarded panels','Used log losses','Upper / lower / H / terminal censor','Installs / refits'],
         [(LABELS[k],d,fmt(v['reviews'],1),fmt(192-v['scans'],1)+' / '+fmt(v['cap_wait'],1),
           ' / '.join(fmt(v[s],1) for s in ('shadow_panels','used_shadows','discarded_shadows')),fmt(v['used_validation_losses']),
           ' / '.join(fmt(v[s],1) for s in ('upper','lower','horizon_stops','terminal_censored')),fmt(v['installs'],1)+' / '+fmt(v['refits'],1))
          for d in ('2','1') for k in gates for v in (primary[d][k],)])
    lines+=['',f"The delayed fitted H8 path spent 16 bytes on each pair of stored comparison logits per case. The discarded portion accounts for {fmt(f['discarded_shadow_logit_bytes'])} bytes written per seed and {fmt(f['discarded_rows'])} previously issued cases. Only the {fmt(f['used_rows'])} authoritative shadow cases contribute to its fresh comparison loss counts. All stages retain their original issue and review origin, including early rejections and truncation at the end of service.",'',
        '### Horizon-eight exposure across laws','',
        'The last two columns give total terminal upper approvals over 24 seeds. All terminal qualifying and censored paths remain present in the counts.','']
    def stage(v):return ' / '.join(fmt(v[k],1) for k in ('reviews','discarded_shadows','installs'))
    lines+=table(['Law','Delay','Coarse H8 reviews / discarded / installs','Fitted H8 reviews / discarded / installs','Coarse terminal upper','Fitted terminal upper'],
        [(law,d,stage(gs['coarse_h8']),stage(gs['fitted_h8']),fmt(24*gs['coarse_h8']['terminal_upper']),fmt(24*gs['fitted_h8']['terminal_upper']))
         for law,group in allg.items() for d,gs in group['mean'].items()]);lines+=['','## Construction, commissioning and memory','',
        'Every policy constructs its own physical/traditional signed catalog; every fitted path commissions the warm anchor on the 265 empty/signed-pair options. The two-block cut uses 1,472 arrived warm rows, leaving 64 outstanding; delay one uses all 1,536. Fixed warm fitting rereads every arrived q, sign vector and settled label with a four-block exponential half-life. Other adaptive paths retain only four rolling raw blocks. At the bank cut the raw archive of four blocks is converted to the four fine-grid score vectors. Native peaks count only owned numerical allocations in the declared model scope. Python catalog/receipt metadata, public return arrays and external audit storage have separate scopes.','']
    lines+=table(['Policy','Delay','Original warm candidate–rows','Cut archive reread B','Raw history B','Peak pending B','Bank score vectors B','Numeric state peak B','Largest counted kernel workspace B'],
        [(LABELS[k],d,fmt(v['warm_anchor_candidate_rows']),fmt(v['cut_reread_bytes']),fmt(v['history_retained_bytes']),fmt(v['peak_pending_bytes']),
          fmt(v['bank_block_score_bytes']),fmt(v['peak_state_bytes']),fmt(v['group_workspace_bytes'])) for d in ('2','1') for k,v in primary[d].items()]);lines+=['',
        'Kernel workspace counts the named arrays in the numerical implementation and excludes some temporary expressions; the traced measurements below use a separate endpoint-based scope. All heads validate 165,888 feature signs and read 13,824 q values on each synthetic path. A gated scored row stores 20 bytes for q and signs and 16 more if a shadow is issued. Original study timings and every native counter are separated by seed, law, clock, policy and origin phase in the JSON.','',
        '## Serial native timing and audit storage','',
        'A separate 12-warm/36-scored fixture includes variable row counts and missing labels. Three serial order rotations through the native methods supply median microseconds per call. First scored issue includes commissioning and its actual ranking or mixture service. The final column is the maximum traced transient allocation above both endpoints of any later scored issue. [Timing details](timing.json)','']
    lines+=table(['Policy','Delay','Construct µs','Warm issue / release µs','First scored issue µs','Later issue µs','Ordinary / terminal release µs','Later issue scratch B'],
        [(LABELS[k],d,fmt(ts['median_us_per_call']['construct'],1),fmt(ts['median_us_per_call']['warm_issue'],1)+' / '+fmt(ts['median_us_per_call']['warm_release'],1),
          fmt(ts['median_us_per_call']['cut_issue'],1),fmt(ts['median_us_per_call']['later_scored_issue'],1),
          fmt(ts['median_us_per_call']['scored_release'],1)+' / '+fmt(ts['median_us_per_call']['terminal_release'],1),fmt(ts['allocation_high_water']['later_scored_issue']['peak_over_endpoints_bytes']))
         for d in (2,1) for k in LABELS for ts in (res['fixture'][f'{k}_{d}'],)])
    storage=res['external_audit_bytes'];fields=storage['fields'];lines+=['',f"The five case archives occupy {fmt(storage['compressed_cases'])} bytes; their uncompressed numerical arrays occupy {fmt(storage['uncompressed_array_bytes'])} bytes. Bank weights alone account for {fmt(fields['bank_weights'])} bytes. Original incumbent and nominee shadow vectors account for {fmt(fields['shadow_probabilities']+fields['shadow_incumbent_probabilities'])} bytes including absent-shadow placeholders. The five event archives occupy {fmt(storage['compressed_events'])} bytes compressed and {fmt(storage['uncompressed_events'])} bytes as original JSON lines. [Published case and event digests](results/controlled.json)"]
    return '\n'.join(lines)+'\n'


if __name__=='__main__':run()
