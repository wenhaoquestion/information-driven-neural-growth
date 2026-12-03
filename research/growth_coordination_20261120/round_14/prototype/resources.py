"""Reconcile counted work against original rankings, issued states, nominations and stored ledgers."""
from collections import Counter
from hashlib import file_digest
import json
from mmap import mmap, ACCESS_READ
from pathlib import Path
from statistics import mean
from zipfile import ZipFile

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / 'results'
GATES = ('mutable_one', 'protected_two', 'mutable_two')
COMPONENTS = ('protected_two', 'mutable_one')
ADAPTIVE = (*GATES, 'immediate')
LABELS = {'base':'Base','warm_anchor':'Warm anchor','warm_two':'Fixed warm two','immediate':'Immediate two',
          'mixture':'50:50 mixture','mutable_one':'Mutable one','protected_two':'Protected two','mutable_two':'Mutable two'}
LAWS = {'add_retire_old':'Retire original','add_retire_new':'Retire newer','persistent_add':'Keep both',
        'replace':'Replace','stationary':'Stationary'}


def sha(path):
    with path.open('rb') as f:
        return file_digest(f, 'sha256').hexdigest()


def header(source):
    start = source.find(b'"conditions":{')
    end = source.rfind(b',"ledgers":')
    assert 0 < start < end
    return json.loads(source[:start] + b'"conditions":{}' + source[end:])


def rows(source, law, seeds):
    key = ('"' + law + '":{"seeds":[').encode()
    pos = source.find(key)
    assert pos >= 0
    pos += len(key)
    decoder = json.JSONDecoder()
    for s in seeds:
        take = 2**21
        while True:
            try:
                row, size = decoder.raw_decode(source[pos:pos+take].decode('ascii'))
                break
            except json.JSONDecodeError:
                if pos+take >= len(source):
                    raise
                take *= 2
        assert row['seed'] == s and row['law'] == law
        yield row
        pos += size
        if s != seeds[-1]:
            assert source[pos:pos+1] == b','
            pos += 1
    assert source[pos:pos+1] == b']'


def field_sizes(path, fields):
    result = dict.fromkeys(fields, 0)
    with ZipFile(path) as z:
        for name in z.namelist():
            field = name.split('_',2)[2][:-4]
            with z.open(name) as f:
                version = np.lib.format.read_magic(f)
                read = np.lib.format.read_array_header_1_0 if version == (1,0) else np.lib.format.read_array_header_2_0
                shape, _, dtype = read(f)
            result[field] += int(np.prod(shape))*dtype.itemsize
    return result


def counts_for_state(mode, state, anchor, pair_count):
    protected = anchor if mode == 'protected_two' else 0
    cap = 1 if mode == 'mutable_one' or (mode == 'protected_two' and not anchor) else 2
    assert len(state) <= cap and (not protected or protected in state)
    # Each retained subset independently allows empty or four coefficients per unused pair.
    # All overlaps between alternative retained subsets are the original state alone.
    retained_sizes = [len(state)] if len(state) < cap else []
    retained_sizes.extend(len(state)-1 for a in state if a != protected)
    candidates = sum(1+4*(pair_count-size) for size in retained_sizes) - (len(retained_sizes)-1)
    return len(retained_sizes), candidates


def phases(arm):
    work = arm['work']
    online = arm['before_terminal_work']['scored']
    terminal = {k:v-online[k] for k,v in work['scored'].items()}
    return dict(warm_origin=work['warm'], cut=work['cut_work'], scored_ordinary=online, terminal=terminal)


def audit_arm(d,row,delay,mode,active,neighbors,nominee):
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
            for e in reviews:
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
    expected_hist = counts['adaptive_paths']*4*N*(9+J)
    assert work.get('history_numeric_bytes',0) == expected_hist
    assert total['window_appended_bytes'] == counts['adaptive_paths']*B*N*(9+J)
    assert total['window_appended_bytes']-total['window_evicted_bytes'] == expected_hist
    assert total['pending_payload_bytes_written'] == int(payload.sum())
    peak_payload = max(int(payload[max(0,t-delay+1):t+1].sum()) for t in range(B))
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
    metrics.update({k.removesuffix('_ns')+'_ms':v*1e-6 for k,v in tx.items()})
    return dict(metrics=metrics,work_by_phase={name:{k:v for k,v in c.items() if v} for name,c in allparts.items()})


def run():
    src,tpath=OUT/'controlled.json',HERE/'timing.json'
    timing=json.loads(tpath.read_text())
    assert timing['model_lock_sha256']==sha(HERE/'model_lock.json')
    result=dict(status='PASS',scope='Per independent policy, seed, law and clock. Nonzero native counters are retained per origin phase. Scored ordinary excludes the separately shown terminal settlement. Timing uses study calendar phases. Mixture physical counts sum the separately fitted components.',
                hashes=dict(controlled=sha(src),timing=sha(tpath),reader=sha(Path(__file__))),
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
                    n=arr[prefix+'neighbor_counts']; ch=arr[prefix+'nominee_ids']
                    per_seed[seed]={}
                    for ci,delay in enumerate(d['delays']):
                        nom={m:ch[ci,i] for i,m in enumerate(d['search_policies'])}
                        by_arm={m:audit_arm(d,row,delay,m,mixed[ci] if m=='mixture' else a[ci,i],n[ci,i],nom)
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
    print('Reconciled all 1,920 original seed, law, policy and clock paths plus the 480 internal mixture branches.')


def fmt(x,p=0):
    return f'{x:,.{p}f}'


def tab(columns,rows):
    return ['| '+' | '.join(columns)+' |','|'+'|'.join('---' for _ in columns)+'|',
            *['| '+' | '.join(map(str,row))+' |' for row in rows]]


def report(result):
    cond=result['conditions']; primary=cond['add_retire_old']['mean']; g=primary['2']; m=g['mutable_two']; p=g['protected_two']; b=g['mixture']
    lines=['# What one-edit search costs','',
        f"On the add-then-retire-original law with two-block delay, mutable two ranked {fmt(m['neighbor_states'])} legal states per seed across {fmt(m['scans'],1)} eligible issues. Protected two ranked {fmt(p['neighbor_states'])} across {fmt(p['scans'],1)}. Mutable two evaluated {fmt(m['historical_scalar_log_losses'])} distinct historical row log losses in its grouped kernel, {fmt(m['historical_scalar_log_losses']/p['historical_scalar_log_losses'],2)} times the protected cost. The 50:50 mixture evaluated {fmt(b['historical_scalar_log_losses'])} through its two gated paths and averaged {fmt(b['mixture_averages'])} pairs of output probabilities across warm and scored service.",'',
        'Each mean below covers 24 seeds. One path issued 24 warm and 192 scored blocks of 64 rows. A case–state comparison counts one legal state evaluated on one valid history row. The grouped arithmetic reuses four offsets across 66 pairs. [Per-seed receipts](results/resources.json)','',
        '## History and held-forward service','']
    for delay in ('2','1'):
        lines += [f'### Primary law, delay {delay}','']
        lines += tab(['Policy','Searches','Legal states','Case–state comparisons, M','History rows reread','Historical scalar losses','Served term-rows','Fresh reviews / installs'],
                  [(LABELS[k],fmt(v['scans'],1),fmt(v['neighbor_states']),fmt(v['neighbor_case_losses']/1e6,2),
                    fmt(v['history_reread_valid_rows']),fmt(v['historical_scalar_log_losses']),fmt(v['served_term_case_rows']),
                    fmt(v['reviews'],1)+' / '+fmt(v['installs'],1)) for k,v in primary[delay].items()])
        lines.append('')
    lines += [f"Each two-block mutable-two search read 256 valid rows. The head logically reread {fmt(m['history_reread_bytes'])} stored bytes per seed, computed {fmt(m['historical_products'])} signed pairs and used {fmt(m['historical_contractions'])} contraction terms. Its {fmt(m['historical_retained_groups'])} retained subsets gave {fmt(m['group_candidates_computed'])} candidate totals before masking occupied-pair offsets and the duplicate incumbent. Service applied {fmt(m['served_terms_per_scored_row'],2)} pair corrections per scored row and computed {fmt(m['shadow_terms'])} prospective term-rows. Each completed review scored two original issued logits on 64 outcomes.",'',
        'A two-slot incumbent permits two ways to keep one term and vary the other. Mutable two can rank 521 states from a two-term incumbent or 525 from a one-term incumbent. Protected two with a nonempty anchor can rank 261 and mutable one 265. The incumbent appears once in each combined ranking. A delay-two nomination consumes the next issue’s search opportunity while its fresh block is outstanding. A delay-one nomination resolves in time for the next search. Immediate selection searched all 192 issues on both clocks. [Ranking and release rules](API.md)','',
        '## Warm work and resident memory','',
        'The two-block cut had 23 arrived warm panels (1,472 rows) and 64 outstanding rows. The one-block cut had all 24 (1,536 rows). Each adaptive path fits the original 265-entry EW table to arrived warm outcomes and rereads the last four releases for its first deployment edit. Additional warm outcomes enter the four-block history on actual release. Fixed warm two rereads the full arrived archive around its chosen anchor. That archive held 30,912 bytes at the two-block cut and 32,256 bytes at the one-block cut.','']
    lines += tab(['Policy','Delay','Warm expert-rows incl. replay','Cut reread rows','Resident history B','Peak pending B','Peak numeric B','Python catalog B'],
        [(LABELS[k],d,fmt(v['warm_expert_rows']),fmt(v['cut_replay_rows']),fmt(v['history_retained_bytes']),fmt(v['peak_pending_payload_bytes']),
          fmt(v['peak_numeric_bytes']),fmt(v['catalog_python_bytes'])) for d in ('2','1') for k,v in primary[d].items()])
    lines += ['',
        'Each adaptive history retains four × 64 rows at 21 bytes per row (float64 q, 12 int8 signs and one int8 label). A scored adaptive pending row holds 20 bytes for q and signs, plus two float64 logits for a fresh comparison. One comparison per gated path can be outstanding. Base retains FIFO row counts. Fixed heads require q and signs during warm training, then use only row counts for scored settlement. Numeric peaks include the coexisting resident arrays. The mixture receipt cross-checks each child’s work against its standalone path. Its catalog cost adds each independently instantiated learner’s Python object sizes. Shared interpreter objects can appear in both scopes.','',
        'Each physical path validates 165,888 signs and reads 13,824 base probabilities. The mixture doubles both counts. Learned heads retain the original commissioned score table, eligibility IDs and cut receipt. The JSON gives separate static-array totals, history retention, cut snapshot float payloads and scoped Python metadata. Transient scratch and external audit files appear below.','',
        '## Law and clock dependence','',
        'Each cell gives eligible searches / fresh reviews / installed edits per seed. The final column sums terminal reviews and qualifications across all 24 seeds. Terminal releases settle the original prospective forecasts and enter the released history. Their qualifications have no effect on service.','']
    def events(v):
        return ' / '.join(fmt(v[k],1) for k in ('scans','reviews','installs'))
    lines += tab(['Law','Delay','Mutable one','Protected two','Mutable two','Mutable-two terminal reviews / qualified'],
        [(LAWS[law],d,events(agent['mutable_one']),events(agent['protected_two']),events(agent['mutable_two']),
          fmt(24*agent['mutable_two']['terminal_reviews'])+' / '+fmt(24*agent['mutable_two']['terminal_qualified']))
         for law,r in cond.items() for d,agent in r['mean'].items()])
    lines += ['','## Native timings and audit storage','',
        'The timing fixture has 12 warm and 36 scored blocks of 48, 64 or 80 cases, including missing outcomes. Values are median microseconds per native call in three serial order rotations. The cut issue includes selection and first service. Scratch gives the highest traced allocation above both endpoints of any later scored issue, from a separate pass. The per-seed JSON also contains elapsed milliseconds from the registered runs. Their internal cut timer is a subset of first-issue time. [Serial timing fixture](timing.json)','']
    arena=result['fixture']
    lines+=tab(['Policy','Delay','Construct µs','Warm issue / release µs','First scored issue µs','Later issue µs','Scored release µs','Terminal µs','Issue scratch B'],
        [(LABELS[k],d,fmt(v['median_us_per_call']['commission'],1),fmt(v['median_us_per_call']['warm_issue'],1)+' / '+fmt(v['median_us_per_call']['warm_release'],1),
          fmt(v['median_us_per_call']['cut_issue'],1),fmt(v['median_us_per_call']['later_scored_issue'],1),fmt(v['median_us_per_call']['scored_release'],1),
          fmt(v['median_us_per_call']['terminal_release'],1),fmt(v['allocation_high_water']['later_scored_issue']['peak_over_endpoints_bytes']))
         for d in (2,1) for k in LABELS for v in (arena[f'{k}_{d}'],)])
    s=result['external_audit_bytes']; fields=s['fields_uncompressed']
    lines+=['',f"The five compressed prediction archives occupy {fmt(s['ledgers_compressed'])} bytes. Their uncompressed array payloads occupy {fmt(s['arrays_uncompressed'])} bytes, including {fmt(fields['mixture_components'])} for the two probability paths and {fmt(fields['shadow_probabilities'])} for prospective forecasts. The original controlled JSON occupies {fmt(s['controlled_json'])} bytes. [Registered archive and receipts](results/controlled.json)"]
    return '\n'.join(lines)+'\n'


if __name__=='__main__':
    run()
