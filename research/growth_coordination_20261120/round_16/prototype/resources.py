"""Reconstruct generator costs from original issued features, IDs, histories, queue and release receipts."""
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
from statistics import mean
from zipfile import ZipFile

import numpy as np

HERE=Path(__file__).resolve().parent
OUT=HERE/'results'
FIXED=('warm_two','warm_child','warm_flat')
GENERATED=('served_parent','warm_child','shifted_parent','ranked_generator')
ACTIVE=('immediate','served_parent','flat','shifted_parent','ranked_generator','pair_residual','named')
LABELS=dict(base='Base',warm_anchor='Warm anchor',warm_two='Fixed warm pair',warm_child='Fixed warm child',warm_flat='Fixed warm flat',
    immediate='Immediate flat',served_parent='Served parent',flat='Flat triples',shifted_parent='Shifted parent',ranked_generator='Ranked generator',
    pair_residual='Pair residual',named='Named diagnostic')


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def signatures(masks,physical):
    # Full-support signed monomials are distinct by orthogonality. On a finite case grid, ± columns
    # may coincide; normalize a packed physical column and its complement to one equivalence class.
    B,N=masks.shape
    assert N==64
    signs=np.unpackbits(masks.astype('<u2').view('u1').reshape(B,N,2),axis=2,bitorder='little')
    cond=[]
    for term in physical:
        negative=np.bitwise_xor.reduce(1-signs[:,:,list(term)],axis=2)
        bit=np.ascontiguousarray(np.packbits(negative,axis=1,bitorder='little')).view('<u8')[:,0]
        cond.append(np.minimum(bit,~bit))
    return np.stack(cond,axis=1)


def issue_aliases(library,sig):
    cols=np.array([(v-1)//4 for v in library[1::4]],dtype=int)
    if not len(cols):return np.ones(len(sig),dtype=int)
    order=np.sort(sig[:,cols],axis=1)
    return 1+4*(1+np.count_nonzero(order[:,1:]!=order[:,:-1],axis=1))


def check_kernel(allwork,scope,rows,count,order,anchor,generated,shared,*,historical):
    prefix=lambda name:allwork[scope+'_'+name]
    assert prefix('candidate_rows')==rows*(4*count+1)
    assert prefix('pair_products')==rows*count and prefix('contraction_terms')==rows*count*2
    units=rows if count or historical else 0
    assert prefix('base_losses')==units and prefix('anchor_products')==units*bool(anchor)
    assert prefix('offset_losses')==4*rows*bool(count)
    mult=rows*(count if generated else count*(order-1))
    extra=rows if count and generated and not shared else 0
    assert prefix('generator_products')==extra and prefix('sign_multiplications')==mult+extra


def reconcile(man,row,ci,mode,arrays,sig,unique):
    W,N,J,T=(man[k] for k in ('warm_blocks','block_rows','width','scored_blocks'))
    B=W+T; delay=man['delays'][ci]; oracle=mode=='named'
    clock=row['clocks'][str(delay)]
    arm=clock['oracle'] if oracle else clock['policies'][mode]
    w=arm['work']; warm=w['warm']; cut=w['cut_work']; online=arm['before_terminal_work']['scored']
    tail={k:v-online[k] for k,v in w['scored'].items()}
    allwork=Counter(warm)+Counter(cut)+Counter(online)+Counter(tail)
    assert warm['issue_blocks']==warm['release_blocks']==W
    assert online['issue_blocks']==T and online['release_blocks']==T-delay and tail['release_blocks']==delay
    assert not w['pending_blocks'] and not w['pending_payload_bytes'] and not w['pending_rows']
    assert allwork['issued_rows']==allwork['valid_rows']==allwork['base_probability_reads']==B*N and allwork['validated_input_signs']==B*N*J
    assert not tail['installations']
    P,Q=w['pair_count'],w['triple_count']; A=w['anchor_id']; cat=man['entries']; learn=mode!='base'
    arrived=W-delay+1; active=mode in ACTIVE; gated=active and mode!='immediate'
    archived=arrived*int(mode in FIXED); valid_warm=arrived*N*int(learn)
    assert arm['cut_before_issue_work']['pending_rows']==N*(delay-1)
    if learn:
        receipt=arm['commission']; assert receipt['arrived_warm_block_ids']==list(range(arrived)) and receipt['pending_warm_block_ids']==list(range(arrived,W))
        assert receipt['arrived_warm_valid_rows']==valid_warm and cut['original_ranking_entries']==1+4*P
    lib=tuple(arm['eligible_residual_ids']);m=(len(lib)-1)//4;assert len(lib)==4*m+1 and w['residual_physical_count']==m
    assert cut['generated_physical_terms']==m and cut['generated_signed_ids']==4*m
    assert tuple(w['eligible_ids'])==lib
    assert cut['archive_reread_rows']==archived*N and cut['archive_reread_bytes']==archived*N*(J+9)
    assert warm['warm_archive_bytes']==w['peak_archive_bytes']==cut['archive_released_bytes']==cut['archive_reread_bytes']
    assert allwork['raw_score_blocks']==arrived*int(learn) and allwork['residual_score_blocks']==archived
    check_kernel(allwork,'raw',valid_warm,P,2,None,False,False,historical=False)
    generator=w['generator_pair']; generated=generator is not None; shared=bool(generated and A and list(cat[A][:-1])==list(generator))
    order=len(cat[lib[1]])-1 if m else 2
    check_kernel(allwork,'residual',archived*N,m,order,A,generated,shared,historical=False)
    if oracle:
        def value(k):return arrays['oracle_'+k][ci]
    else:
        pi=man['policies'].index(mode)
        def value(k):return arrays[k][ci,man['search_policies'].index(mode) if k=='nominee_ids' else pi]
    libs=value('library_counts'); panel=value('panel_unique_counts'); neighbors=value('neighbor_counts')
    residual=value('residual_ids'); served=value('active_ids')
    assert np.all(libs[W:]==len(lib)) and np.all(libs[:W]==-1)
    if lib not in unique:unique[lib]=issue_aliases(lib,sig)
    assert np.array_equal(unique[lib][W:],panel[W:])
    reviews=arm['reviews'];ranks=arm['rankings'];scans=len(ranks)
    opened=(value('nominee_ids')>=0) if gated else np.zeros(B,bool)
    assert [e['block_id'] for e in reviews]==np.flatnonzero(opened).tolist()
    expect_scan=[t for t in range(W,B) if active and (delay==1 or not opened[t-1])]
    assert [r['block_id'] for r in ranks]==expect_scan and np.array_equal(np.flatnonzero(neighbors),expect_scan)
    assert int(neighbors.sum())==allwork['ranked_entries']==scans*len(lib)
    for r in ranks:
        t=r['block_id'];assert r['history_block_ids']==list(range(t-delay-3,t-delay+1)) and r['history_valid_rows']==4*N
    history_rows=scans*4*N;assert history_rows==allwork['history_reread_valid_rows']==allwork['history_reread_rows']
    assert 4*scans==allwork['history_reread_blocks'] and history_rows*(9+J)==allwork['history_reread_bytes']
    check_kernel(allwork,'history',history_rows,m,order,A,generated,shared,historical=True)
    assert allwork['served_nonempty_term_rows']==N*int((served>0).sum())
    assert allwork['served_anchor_products']==T*N*bool(A)
    assert allwork['served_residual_products']==N*int((residual>0).sum())
    terms={i:len(cat[i])-2 for i in lib[1:]}; served_mult=sum(terms.get(int(i),0) for i in residual)*N
    trial_ids=[e['nominee_id'] for e in reviews]
    sh_mult=sum(terms.get(int(i),0) for i in trial_ids)*N
    assert allwork['shadow_residual_products']==N*sum(bool(i) for i in trial_ids)
    assert allwork['forecast_sign_multiplications']==T*N*bool(A)+served_mult+sh_mult
    assert allwork['reviews']==len(reviews) and allwork['review_loss_rows']==2*N*len(reviews)
    assert tail['reviews']==sum(e['terminal'] for e in reviews) and tail['terminal_qualified_uninstalled']==sum(e['qualified'] and e['terminal'] for e in reviews)
    payload=np.zeros(B,dtype=np.int64);payload[:W]=(8+J)*N*learn;payload[W:]=(8+J)*N*active;payload+=16*N*opened
    peak=max(int(payload[max(0,t-delay+1):t+1].sum()) for t in range(B))
    assert allwork['pending_payload_bytes_written']==int(payload.sum()) and w['peak_pending_payload_bytes']==peak
    assert w['history_numeric_bytes']==w['peak_history_numeric_bytes']==4*N*(9+J)*active
    assert allwork['window_appended_bytes']==B*N*(9+J)*active
    t=row['timing'][str(delay)][mode]
    metrics=dict(physical_candidates=m,generated_signed_ids=4*m,eligible_states=len(lib),full_cube_unique=len(lib),
        mean_panel_unique=float(np.mean(panel[W:])),min_panel_unique=int(np.min(panel[W:])),aliased_scored_panels=int(np.count_nonzero(panel[W:]<len(lib))),
        catalog_at_cut_examined=cut['catalog_physical_examined'],warm_arrived_rows=valid_warm,warm_outstanding_rows=(delay-1)*N,
        warm_single_candidate_rows=allwork['raw_candidate_rows'],warm_residual_candidate_rows=allwork['residual_candidate_rows'],
        cut_replay_rows=archived*N,cut_replay_bytes=cut['archive_reread_bytes'],warm_single_multiplications=allwork['raw_sign_multiplications'],
        cut_multiplications=allwork['residual_sign_multiplications']+allwork['residual_anchor_products'],
        warm_and_cut_distinct_logloss=allwork['raw_base_losses']+allwork['raw_offset_losses']+allwork['residual_base_losses']+allwork['residual_offset_losses'],
        searches=scans,states_ranked=allwork['ranked_entries'],history_rows=history_rows,history_bytes=allwork['history_reread_bytes'],
        history_candidate_rows=allwork['history_candidate_rows'],history_physical_columns_by_row=allwork['history_pair_products'],
        history_candidate_sign_multiplications=allwork['history_sign_multiplications'],history_extra_generator_products=allwork['history_generator_products'],
        history_anchor_products=allwork['history_anchor_products'],history_distinct_log_losses=allwork['history_base_losses']+allwork['history_offset_losses'],
        history_contractions=allwork['history_contraction_terms'],served_term_rows=allwork['served_nonempty_term_rows'],
        issued_shadow_rows=allwork['shadow_rows'],forecast_sign_multiplications=allwork['forecast_sign_multiplications'],
        reviews=len(reviews),installs=allwork['installations'],immediate_edits=allwork['immediate_edits'],review_loss_rows=allwork['review_loss_rows'],
        terminal_reviews=tail['reviews'],terminal_qualified=tail['terminal_qualified_uninstalled'],
        pending_bytes_written=int(payload.sum()),peak_pending_bytes=peak,history_bytes_retained=w['history_numeric_bytes'],
        static_array_bytes=w['static_array_bytes'],cut_numeric_bytes=w['peak_cut_numeric_bytes'],peak_numeric_bytes=w['peak_state_array_bytes'],
        peak_group_workspace_bytes=w['peak_group_workspace_bytes'],catalog_python_bytes=w['entry_metadata_bytes'],
        library_python_bytes=w['residual_id_metadata_bytes'],commission_python_bytes=w['commission_receipt_metadata_bytes'])
    metrics.update({k.removesuffix('_ns')+'_ms':v*1e-6 for k,v in t.items()})
    phases=dict(warm_origin=warm,commission=cut,scored_ordinary=online,terminal=tail)
    return dict(metrics=metrics,work_by_phase={k:{op:v for op,v in w.items() if v} for k,w in phases.items()})


def archive_sizes(path,fields,seeds):
    sizes=Counter()
    with ZipFile(path) as z:
        assert len(z.namelist())==len(fields)*len(seeds)
        for name in z.namelist():
            label=name.split('_',2)[2][:-4]
            with z.open(name) as f:
                ver=np.lib.format.read_magic(f); read=np.lib.format.read_array_header_1_0 if ver==(1,0) else np.lib.format.read_array_header_2_0
                shape,_,dtype=read(f)
            n=int(np.prod(shape))*dtype.itemsize
            assert fields[label]['bytes']==n and fields[label]['shape']==list(shape) and fields[label]['dtype']==dtype.str
            sizes[label]+=n
    return sizes


def run():
    src=OUT/'controlled.json';times=HERE/'timing.json';man=json.loads(src.read_text());tm=json.loads(times.read_text())
    assert tm['model_lock_sha256']==sha(HERE/'model_lock.json') and man['freeze_sha256']==sha(HERE/'freeze.json')
    result=dict(status='PASS',scope='Original synthetic case/event archives with technical timing. Each policy/clock/seed separately commissioned. Named receives a prespecified true physical coordinate tuple. Native counters split by origin phase; measured times follow the calendar for the original study.',
        hashes=dict(source=sha(src),timing=sha(times),reader=sha(Path(__file__)),case_archives=man['ledgers'],event_archives=man['event_ledgers']),
        fixture={k:{f:v[f] for f in ('median_us_per_call','median_us_per_case','allocation_high_water')} for k,v in tm['arms'].items()},conditions={})
    physical=[e[:-1] for e in man['entries'][1::4]]; sizes=Counter(); event_bytes=case_bytes=event_raw=0
    fields=('feature_masks','neighbor_counts','residual_ids','active_ids','library_counts','panel_unique_counts','nominee_ids')
    fields=(*fields,*('oracle_'+k for k in fields if k!='feature_masks'))
    for law,grp in man['conditions'].items():
        path=OUT/grp['archive'];events=OUT/grp['events'];per_seed={}
        assert sha(path)==man['ledgers'][path.name] and sha(events)==man['event_ledgers'][events.name]
        sizes.update(archive_sizes(path,man['fields'],man['seeds']));case_bytes+=path.stat().st_size;event_bytes+=events.stat().st_size
        with gzip.open(events,'rb') as recs, np.load(path,allow_pickle=False) as stored:
            for s,text in zip(man['seeds'],recs,strict=True):
                event_raw+=len(text);row=json.loads(text);assert s==row['seed'] and row['law']==law
                a={k:stored[f'seed_{s}_{k}'] for k in fields}; sig=signatures(a['feature_masks'],physical); cache={}
                per_seed[str(s)]={str(d):{m:reconcile(man,row,ci,m,a,sig,cache) for m in (*man['policies'],'named')} for ci,d in enumerate(man['delays'])}
        means={}
        for d in ('2','1'):
            means[d]={}
            for m in (*man['policies'],'named'):
                obs=[t[d][m]['metrics'] for t in per_seed.values()];means[d][m]={k:mean(v[k] for v in obs) for k in obs[0]}
        result['conditions'][law]=dict(per_seed=per_seed,mean=means)
    result['external_audit_bytes']=dict(case_archives=case_bytes,event_archives=event_bytes,uncompressed_event_rows=event_raw,
        case_array_payload=sum(sizes.values()),by_field=dict(sizes),controlled_manifest=src.stat().st_size)
    (OUT/'resources.json').write_text(json.dumps(result,separators=(',',':'),allow_nan=False)+'\n')
    (HERE/'costs.md').write_text(report(result));print('Verified 2,640 operational and 240 named-diagnostic paths.')

def fmt(x,n=0):return f'{x:,.{n}f}'


def table(cols,rows):
    return ['| '+' | '.join(cols)+' |','|'+'|'.join('---' for _ in cols)+'|',*['| '+' | '.join(map(str,r))+' |' for r in rows]]


def report(result):
    cond=result['conditions'];primary=cond['shared']['mean'];g=primary['2'];p=g['served_parent'];flat=g['flat']
    lines=['# Cost of searching a generated triple library','',
        f"On the delayed shared-parent law, the served-parent library ranked {fmt(p['states_ranked'])} signed states per seed, compared with {fmt(flat['states_ranked'])} for flat search. Both policies serve at most one residual. At each scored issue their eligible libraries averaged {fmt(p['eligible_states'])} and {fmt(flat['eligible_states'])} states including empty. Across the full run the narrower library used {fmt(p['history_candidate_sign_multiplications'])} feature-sign multiplications for historical candidates, compared with {fmt(flat['history_candidate_sign_multiplications'])} for flat. These figures exclude the common warm-anchor fits and the separately reported anchor products.",'',
        'Means are over 24 paired seeds. One stream has 24 warm and 192 scored blocks, with 64 cases per block. Every policy constructs its own catalog at normal initialization and validates the full issued grid. The named comparator receives the true physical residual coordinate tuple in advance. [Per-seed costs](results/resources.json)','',
        '## Candidate counts, grouping and active search','']
    for d in ('2','1'):
        lines += [f'### Shared-parent law, delay {d}','']
        lines += table(['Policy','Physical residuals','Eligible / panel-unique states¹','Rankings','State–row comparisons, M','Historical sign multiplications²','Scalar historical log losses','Fresh reviews / installs'],
               [(LABELS[k],fmt(v['physical_candidates']),fmt(v['eligible_states'])+' / '+fmt(v['mean_panel_unique'],1),fmt(v['searches'],1),
                 fmt(v['history_candidate_rows']/1e6,3),fmt(v['history_candidate_sign_multiplications']),fmt(v['history_distinct_log_losses']),
                 fmt(v['reviews'],1)+' / '+fmt(v['installs'],1)) for k,v in primary[d].items()]);lines.append('')
    lines += ['¹ Eligible states include zero. On the complete independent cube each signed monomial gives a different function at the common q+A. The panel column independently packs the observed positive and negative patterns over each 64-case grid and counts them by coefficient magnitude. It includes every scored panel, including those with a pending review. Fixed arms show their commissioning libraries and perform zero deployment rankings.','',
        '² One flat triple requires two sign multiplications per row. The served-parent kernel uses the anchor product already calculated to offset the baseline, then multiplies it by one sign for each distinct extension. The shifted kernel pays once per row for a different generator and reuses it across all its extensions. For each search with nonempty candidates, four shifted row log losses and one baseline loss suffice. Two signed contractions per row and physical term recover the signed candidate totals. A later eligibility difference can change the number of searches and the number of times those scalar row losses are evaluated.','',
        f"On delay two, served parent made {fmt(p['searches'],1)} searches and reread {fmt(p['history_rows'])} history rows, compared with {fmt(flat['searches'],1)} and {fmt(flat['history_rows'])} for flat. Their per-seed projection work was {fmt(p['history_contractions'])} versus {fmt(flat['history_contractions'])} contraction terms. The candidate–case, sign-multiplication, scalar-loss and contraction figures measure different operations. The JSON includes the separately charged baseline-anchor products and original served and shadow term evaluations.",'',
        '## Construction, cut, service and retention','',
        'Initialization materializes the same 66 physical pairs, 220 physical triples and 1,145 full entries for every policy, including base. It also allocates a two-column numeric pair index. Each fitted arm computes the warm gains for the 265 empty/signed-pair options. At the cut, generated and flat triple arms both inspect the full 220-triple catalog. A nonempty served parent admits ten physical extensions. Flat admits all 220. The lower-order arm scans 66 pairs and excludes the physical anchor. Warm anchor and base skip residual catalog filtering. Construction elapsed time and measured scratch appear below.','']
    lines+=table(['Policy','Delay','Cut examined','Warm original / replay candidate-rows','Warm archive reread B','Scored served term-rows','History B','Peak pending B','Peak numeric B','Peak kernel workspace B'],
        [(LABELS[k],d,fmt(v['catalog_at_cut_examined']),fmt(v['warm_single_candidate_rows'])+' / '+fmt(v['warm_residual_candidate_rows']),fmt(v['cut_replay_bytes']),
          fmt(v['served_term_rows']),fmt(v['history_bytes_retained']),fmt(v['peak_pending_bytes']),fmt(v['peak_numeric_bytes']),fmt(v['peak_group_workspace_bytes']))
         for d in ('2','1') for k,v in primary[d].items()])
    lines+=['',f"The original Python catalog occupies {fmt(p['catalog_python_bytes'])} scoped bytes per head in this interpreter, including the original term tuples, all signed entries and rotation map. At delay two, {fmt(p['warm_arrived_rows'])} warm cases had arrived and 64 were outstanding. At delay one all 1,536 had arrived. Fixed warm pair, child and flat models reread q, features and valid labels for every arrived row. Adaptive models retain the last four releases, {fmt(p['history_bytes_retained'])} numeric bytes. A regular pending row holds 20 bytes for q and signs, with 16 additional bytes for the two original comparison logits on a nomination. Fixed scored models and the base retain FIFO row counts. The retained numeric peak and the maximum named arrays in the grouped kernel have separate scopes. Workspace includes the kernel inputs, sign-product matrix, shifted losses and explicitly counted contraction arrays. Transient fancy indexing, allocator overhead and interpreter temporaries are covered only insofar as the traced timing run observes them.",'',
        '## Changes across laws','',
        'Each cell gives mean eligible searches / reviews / installations per seed. The final column sums terminal qualifications across 24 seeds for served parent and flat. Terminal qualifications have no subsequent service. Other arm-by-law work and clock timings remain in the per-seed JSON.','']
    def trip(v):return ' / '.join(fmt(v[i],1) for i in ('searches','reviews','installs'))
    lines+=table(['Law','Delay','Served parent','Flat','Shifted parent','Pair residual','Named diagnostic','Parent / flat terminal approvals'],
        [(law.replace('_',' '),d,*(trip(g[k]) for k in ('served_parent','flat','shifted_parent','pair_residual','named')),
          fmt(24*g['served_parent']['terminal_qualified'])+' / '+fmt(24*g['flat']['terminal_qualified'])) for law,c in cond.items() for d,g in c['mean'].items()])
    lines+=['','## Native timing and external audit files','',
        'The separate serial fixture uses the normal constructor, issue and release methods under both clocks. It has 12 warm and 36 scored blocks of 48, 64 or 80 cases, including missing outcomes. Timings are median microseconds per call over three rotations. The first scored issue includes commissioning, the first search where applicable and service. Scratch is the highest traced allocation over both endpoints of a later scored issue on a separate replay with identical predictions and counters. The JSON also retains the registered run’s per-seed elapsed milliseconds. [Complete timing measurements](timing.json)','']
    lines+=table(['Policy','Delay','Construct µs','Warm issue / release µs','First scored issue µs','Later issue µs','Ordinary / terminal release µs','Later issue scratch B'],
        [(LABELS[k],d,fmt(ts['median_us_per_call']['construct'],1),fmt(ts['median_us_per_call']['warm_issue'],1)+' / '+fmt(ts['median_us_per_call']['warm_release'],1),
          fmt(ts['median_us_per_call']['cut_issue'],1),fmt(ts['median_us_per_call']['later_scored_issue'],1),
          fmt(ts['median_us_per_call']['scored_release'],1)+' / '+fmt(ts['median_us_per_call']['terminal_release'],1),
          fmt(ts['allocation_high_water']['later_scored_issue']['peak_over_endpoints_bytes'])) for d in (2,1) for k in LABELS for ts in (result['fixture'][f'{k}_{d}'],)])
    a=result['external_audit_bytes'];lines+=['',f"The five case ledgers occupy {fmt(a['case_archives'])} compressed bytes for {fmt(a['case_array_payload'])} bytes of numerical arrays. The five event ledgers occupy {fmt(a['event_archives'])} compressed bytes for {fmt(a['uncompressed_event_rows'])} uncompressed JSON-line bytes. The controlled manifest occupies {fmt(a['controlled_manifest'])} bytes. [Archive metadata](results/controlled.json)"]
    return '\n'.join(lines)+'\n'


if __name__=='__main__':run()
