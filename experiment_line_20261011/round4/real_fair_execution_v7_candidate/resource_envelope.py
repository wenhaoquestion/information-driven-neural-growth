"""E19 candidate scalar/schema resource derivation. Never imports or executes target code.

This module constructs symbolic JSON shapes, not training data or evidence.
Its CLI writes only the owner's resource proof; it never issues an admission.
Source inspection uses AST and bytes only. Native-runtime work is a declared
trust boundary, not a zero-cost term. Final source pins require owner stability.
"""
from pathlib import Path
import ast
import hashlib
import json
import math

KIB = 1024
MIB = KIB*KIB
C, P, O, V = 766, 5950, 15958, 1544
EPOCHS, EVENTS, WIDTH, BATCHES = 238, 24, 48, 25
MAX_INT = 2**256-1
F = -1.7976931348623157e308
SHA = 'f'*64
GROUPS = ('p','m','v','age')
KEYS = ('w','b','v','c')
BASE = Path(__file__).absolute().parent


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',',':'), ensure_ascii=True, allow_nan=False).encode()


def bytes_of(value):
    return len(canonical(value))


class Ref:
    """Symbolic shape/dtype only. No array allocation or contents."""
    def __init__(self, shape, dtype='<f8', scalar=False):
        self.shape = list(shape)
        self.dtype = dtype
        self.scalar = scalar
    def plain(self):
        return dict(id=SHA,dtype=self.dtype,shape=self.shape,
                    nbytes=math.prod(self.shape)*(1 if self.dtype=='|b1' else 8))


def tag(value):
    if isinstance(value,Ref):return dict(t='scalar' if value.scalar else 'array',ref=value.plain())
    if type(value) is dict:return dict(t='dict',v=[[k,tag(v)] for k,v in sorted(value.items())])
    if type(value) in (tuple,list):return dict(t='tuple' if type(value) is tuple else 'list',v=[tag(v) for v in value])
    return dict(t='atom',v=value)


def snapshot(value):
    return dict(version=2,tree=tag(value))


def plain(value):
    if isinstance(value,Ref):return value.plain()
    if type(value) is dict:return {k:plain(v) for k,v in value.items()}
    if type(value) in (list,tuple):return [plain(v) for v in value]
    return value


def state(h=WIDTH):
    shapes=dict(w=(36,h),b=(h,),v=(h,6),c=(6,))
    return {g:{k:Ref(s,'<i8' if g=='age' else '<f8') for k,s in shapes.items()} for g in GROUPS}|dict(
        ids=Ref((h,),'<i8'),born=Ref((h,),'<i8'),step=3000,next_id=128)


def context():
    return dict(current=state(),best=state(),alternatives=[state() for _ in range(5)])


def packed(value):
    if isinstance(value,Ref):
        if not value.shape:return value
        row=math.prod(value.shape[1:])*(1 if value.dtype=='|b1' else 8)
        stride=max(1,345600//row)
        offsets=list(range(0,value.shape[0],stride))+[value.shape[0]]
        return dict(dtype=value.dtype,shape=value.shape,row_offsets=offsets,
                    chunks=[Ref((z-a,*value.shape[1:]),value.dtype) for a,z in zip(offsets,offsets[1:])])
    if type(value) is dict:return {k:packed(v) for k,v in value.items()}
    if type(value) in (list,tuple):return type(value)(packed(v) for v in value)
    return value


def stacked_states(n,h):
    s=state(h)
    return dict(fields={g:{k:Ref((n,*r.shape),r.dtype) for k,r in s[g].items()} for g in GROUPS},
        ids=Ref((n,h),'<i8'),born=Ref((n,h),'<i8'),steps=Ref((n,),'<i8'),next_ids=Ref((n,),'<i8'))


def epoch_witness():
    s=stacked_states(25,48)
    return dict(schema='E14-epoch-batch-witness-v1',complete=False,count=25,**s,
        batch_ids=Ref((3102,),'<i8'),batch_offsets=Ref((26,),'<i8'),clipped_cumulative=Ref((25,),'<i8'))


def rank_meta():
    # tolerance can be numpy.float64; its scalar tag is longer than float atom.
    return dict(event=24,width=48,eligible=48,path='tie_fallback',fallback=False,
        tolerance=Ref((),scalar=True),minimum_adjacent_gap=F,unit_chunk_size=1)


def rank_witness():
    scores=[(F,47,127)]*48
    row=dict(physical_index=47,stable_id=127,score=F)
    m=rank_meta()
    return packed(dict(schema='E14-rank-witness-v1',complete=False,
        cached_start=dict(eligible=Ref((48,),'<i8'),hidden=Ref((3102,48)),logits=Ref((3102,6)),
                          base=Ref((3102,)),event=24,probation=2),
        cached_finish=dict(scores=scores,absolute_bound=Ref((3102,6)),scale=F,tolerance=Ref((),scalar=True),
                           gaps=Ref((47,)),ambiguous=False,metadata=m),
        rank_finish=dict(scores=scores,base=Ref((3102,)),metadata=m),
        cached_units=[row]*48,cached_losses=Ref((48,3102)),fallback_base=Ref((3102,)),
        fallback_units=[row]*48,fallback_losses=Ref((48,3102)),fallback_states=stacked_states(48,47)))


def data_spec():
    return dict(provenance='existing_landsat_development',split_seed=20114001,training_sha256=SHA,
        split_sha256=SHA,d=36,c=6,n=3102,g=662,v=671,sha256=SHA,array_sha256=[SHA]*6,
        row_order_sha256=[SHA]*3,preprocessing='saved_fit_only_mean_and_population_std',mean_sha256=SHA,std_sha256=SHA)


def metric(n,correctness=False):
    return dict(losses=Ref((n,)),ce=F)| (dict(correct=Ref((n,),'|b1'),accuracy=F) if correctness else {})


def history_record():
    return dict(epoch=120,ce=F,accuracy=F,width=48,step=3000,state_sha256=SHA,new_best=False)


def event_record():
    return dict(end_epoch=120,event_clock=24,kind='delete',width_before=20,
        proposed_width=20,admitted=False,predecision_spent=2**63-1,
        reservation=2**63-1,total_cap=2**63-1,extra_cap=2**63-1,
        action='continue',width_after=20,paired_mean_gain=F,paired_se=F)


def terminal_payload():
    cat='cached_ranking_and_possible_fallback'
    operations=[dict(name='fit/candidate/20114300/00765/'+cat,category=cat,reserved=2**63-1,
                     committed_total=2**63-1)]*(C-1)
    return dict(status='complete_failure_free',arm='candidate',seed=20114300,selected_state=state(),
        selected_epoch=120,terminal_epoch=120,terminal_step=3000,history=[history_record()]*25,
        events=[event_record()]*6,operations=operations,work=2**63-1,development=metric(671,True),
        data=data_spec(),selected_state_sha256=SHA)


def proposal():
    factors=dict(residual=Ref((3102,6)),product=Ref((6,36)),svd_input=Ref((6,36)),
        svd_u=Ref((6,6)),singular_values=Ref((6,)),svd_vh=Ref((6,36)),qr_input=Ref((6,5)),
        qr_q=Ref((6,5)),qr_r=Ref((5,5)),row_norms=Ref((48,)),mean_norm=F)
    return (Ref((5,6)),dict(singular_values=[F]*6,scale=F,matrix_sha256=SHA,
        randomized=False,qr_executed=True,event=24,observed_factors=factors))


def literal_assignment(filename, name):
    tree=ast.parse((BASE/filename).read_text())
    for n in tree.body:
        if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets):
            return ast.literal_eval(n.value)
    raise ValueError('missing literal '+filename+':'+name)


def guard_shape():
    # Read only actual literals; no import/exec of guarded project source.
    text=(BASE/'bounded_events.py').read_text();tree=ast.parse(text)
    values={}
    def num(n):
        if isinstance(n,ast.Constant):return n.value
        if isinstance(n,ast.Name):return values[n.id]
        if isinstance(n,ast.BinOp):
            a,b=num(n.left),num(n.right)
            return {ast.Add:lambda:a+b,ast.Sub:lambda:a-b,ast.Mult:lambda:a*b,ast.Pow:lambda:a**b}[type(n.op)]()
        if isinstance(n,ast.Dict):return {num(k):num(v) for k,v in zip(n.keys,n.values)}
        raise ValueError('unsupported scalar AST')
    for n in tree.body:
        if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name):
            try:values[n.targets[0].id]=num(n.value)
            except (ValueError,KeyError,TypeError):pass
    limits=values.get('DEFAULT_LIMITS')
    if limits is None:
        for n in ast.walk(tree):
            if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='EventBudget' and n.args and isinstance(n.args[0],ast.Dict):
                limits=num(n.args[0]);break
    if not limits:raise ValueError('actual guard limit dictionary not found')
    failure=dict(family='x'*128,reason='limit exceeded',attempted_amount=MAX_INT)
    shape=dict(events=dict(limits=limits,used=limits,failure=failure),
               runtime_reads=dict(limits={'runtime_read':2097152},used={'runtime_read':2097152},failure=failure),
               attempt_bound_reads=dict(limits={'bound_file_hash':4096,'spec_verify':8,'bound_file_set':16},
                    used={'bound_file_hash':4096,'spec_verify':8,'bound_file_set':16},failure=failure))
    return shape,limits


def schema_bounds():
    row=dict(kind='continue',state=state(),width=48,order=4,**metric(662),score=F,
             mean_gain=F,empirical_se=F,eligible=False)
    values=dict(checkpoint=dict(record=history_record(),checkpoint=state(),gate_losses=Ref((662,)),gate_correct=Ref((662,),'|b1')),
        epoch_stream=[Ref((128,),'<i8')]*25,gate=metric(662),initialization=state(),proposal=proposal(),
        rank=dict(summary=([(F,47,127)]*48,Ref((3102,)),rank_meta()),rank_witness=rank_witness()),
        restore_development=dict(selected_state=state(),development=metric(671,True)),
        screened_decision=dict(amounts=[4,5],eligible=48),selector=row,screening_sort=[row,row],
        candidate_decision=dict(kind='delete',amount=4,hp=20,legal=False),
        deletion_norms=Ref((20,)),paired_selection=row,
        state_copy=state(),train=dict(summary=(25,25),batch_witness=epoch_witness()))
    lengths={k:bytes_of(snapshot(dict(value=v,state=context()))) for k,v in values.items()}
    lengths['before']=bytes_of(snapshot(context()))
    lengths['terminal']=bytes_of(snapshot(dict(value=terminal_payload(),state={})))
    # Float length 129 is a guarded envelope, not an assumption of only 78-digit integers.
    io_names=('read_bytes hashed_bytes written_bytes serialization_seconds validation_seconds fsync_calls opens stats directory_scans').split()
    pool_names=('read_bytes hashed_bytes written_bytes opens stats fsync_calls directory_scans entry_type_checks strict_guards unique_objects_hashed object_bytes_hashed encoded_objects_hashed encoded_array_bytes new_objects reused_objects detached_array_bytes retained_bytes max_retained_bytes append_peak_bytes temporary_peak_bytes snapshot_metadata_hash_bytes metadata_cache_hits metadata_cache_misses metadata_cache_parses snapshot_schema_walks metadata_cache_evictions metadata_cache_oversize metadata_cache_entries metadata_cache_ref_slots').split()
    io_names+=['pool_'+k for k in pool_names]
    io_map=bytes_of({k:0 for k in io_names})+len(io_names)*(129-1)
    guards,limits=guard_shape()
    # Effective map (INCLUDING five future pins) is checked <=65536 UTF-8 bytes.
    # ASCII-escaped encoding <=3*UTF8 encoding, including astral characters.
    effective_sources_ascii=3*65536
    identity=effective_sources_ascii+8192 # fixed config/scalar/path/limits, shown separately in artifact.
    lengths.update(io_map_with_float129=io_map,guard_snapshot=bytes_of(guards),
                   effective_sources_ascii=effective_sources_ascii,cohort_identity=identity)
    return lengths,values,limits


def report_shapes():
    tol=dict(atol=F,rtol=F)
    epoch=dict(epoch=120,branch='ordinary_after_refusal',independent_gradient_adam_checks=25,
        rows=3102,batches=25,final_batch_rows=30,parameter_updates=25*(43*48+6),clipped_batches=25,
        maximum_gradient_norm=F,max_abs_error=F,complete_batch_coverage=False,tolerance=tol)
    metrics=dict(partition='development',metric_forward_checks=1,rows=671,width=48,max_abs_error=F,tolerance=tol)
    rank=dict(cached_units_checked=48,fallback_triggered=False,fallback_units_checked=48,
        fallback_coverage='actual_all_eligible_units',ranking_forward_checks=50,cached_deleted_logits_checks=48,
        max_abs_error=F,complete_executed_branch_coverage=False,tolerance=tol)
    labels=['residual_from_actual_model_and_data','matrix_product','svd_operand','svd_left_orthogonality',
        'svd_right_orthogonality','svd_reconstruction','svd_right_residual','svd_left_residual',
        'qr_orthogonality','qr_reconstruction','qr_upper_triangular','outgoing_row_norms','mean_norm',
        'consumed_svd_directions','scaled_direction_orthogonality']
    prop=dict(event=24,width=48,k=5,matrix_shape=[6,36],singular_values=[F]*6,scale=F,
        scale_clipped_low=False,scale_clipped_high=False,near_zero_singular_values=6,
        qr_random_draw_observed=False,rng_replayed=False,factors_recomputed=False,residual_forward_checks=1,
        identity_checks={k:dict(max_abs_error=F,reference_max_abs=F,tolerance=F) for k in labels},max_abs_error=F,
        tolerance=dict(atol=F,rtol=F,rule='max absolute residual <= atol + rtol * max absolute reference'))
    relations=dict(epochs=[epoch]*238,metrics=[metrics]*170,ranks=[rank]*24,proposals=[prop]*24)
    # Candidate6events/2branches; generic width/relation ceilings retained.
    branch=dict(kind='continue',initial_state=state(),final_state=state(),losses=Ref((662,)))
    event=dict(end_epoch=120,before_state=state(),eligible_count=48,admitted=False,branches=[branch]*2,selected_order=1)
    call=dict(category='cached_ranking_and_possible_fallback',cost=2**63-1,epoch=120,end_epoch=120,
        width=48,source_width=48,target_width=48,amount=5,eligible=48,fallback=False,widths=[48,48],
        learning_rate=F,stream_id=SHA,alternatives=4,selected_epoch=120)
    fit=dict(arm='candidate',seed=20114300,initial_state=state(),terminal_state=state(),terminal_epoch=120,
        checkpoints=[dict(epoch=120,state=state(),gate_losses=Ref((662,)),gate_correct=Ref((662,),'|b1'))]*25,
        selected_epoch=120,selected_state=state(),development=dict(losses=Ref((671,)),correct=Ref((671,),'|b1')),
        events=[event]*6,calls=[call]*C,streams=[dict(epoch=120,indices=Ref((3102,),'<i8'))]*120)
    bindings=dict(call='fit/candidate/20114300/00765/cached_ranking_and_possible_fallback',receipt_sha256=SHA,
        state_sha256=SHA,partition='development',row_order_sha256=SHA,members=[Ref((671,)),Ref((671,),'|b1')])
    files={}
    for i in range(C):
        for leaf in ['before.json','output.json','intent.json','receipt.json']:
            files['calls/'+str(i+1).zfill(8)+'_'+'f'*16+'/'+leaf]=SHA
    for leaf in ['intent.json','receipt.json']:files['stages/00000001_'+'f'*16+'/'+leaf]=SHA
    for leaf in ['cohort.json','registry.json','stage_registry.json','plan.json','completion.json','.journal.lock',
                 'objects/FORMAT.json','objects/objects.pack','objects/admissions.jsonl']:files[leaf]=SHA
    # Distinct symbolic IDs make the file-index upper reproducible. They are not evidence.
    exported={'arrays/'+format(i,'064x')+'.bin':dict(sha256=SHA,bytes=2*MIB) for i in range(6420)}
    content=dict(fit=fit,terminal=terminal_payload(),data=data_spec(),actual_total=2**63-1,
        counts={'x'*64+str(i):2**63-1 for i in range(24)},relation_audit=relations,
        metric_provenance=[bindings]*170,journal_inventory=files,
        bindings=dict(runtime_admission=dict(path='x'*4096,sha256=SHA),worker_result_sha256=SHA,
                      learner_seal_sha256=SHA,actual_return_sha256=SHA,source_spec=dict(path='x'*4096,sha256=SHA)))
    manifest=dict(schema='E14-partial-export-v1',scope='incomplete_real_development_cohort',
        complete_main_cohort=False,utilities_complete=False,scientific_acceptance=False,
        public_scientific_validator_called=False,data_partitions={n:{k:Ref((3102,36)) for k in ('x','y','indices')}
            for n in ('fit','gate','development')},content=content,files=exported)
    return dict(epoch_row=bytes_of(epoch),metric_row=bytes_of(metrics),rank_row=bytes_of(rank),
        proposal_row=bytes_of(prop),relation_report=bytes_of(relations),fit_projection=bytes_of(plain(fit)),
        export_manifest=bytes_of(plain(manifest)),journal_inventory=bytes_of(files),
        worker_result_bound=65536,audit_result_bound=bytes_of(relations)+65536,
        relation_counts=dict(epochs=238,metrics=170,ranks=24,proposals=24))


def metadata_families(shapes):
    # Use measured schema lengths where tight and upward-rounded independent maxima elsewhere.
    # Count both the previous final and the newly written temp at atomic replacement.
    rows=[]
    def row(name,size,retained,writes,basis):
        rows.append(dict(family=name,max_record_bytes=size,retained_count=retained,publication_count=writes,
                         retained_bytes=size*retained,cumulative_payload_bytes=size*writes,basis=basis))
    row('before',shapes['before'],C,C,'One context before each call; 2+5 states, 18 arrays/state.')
    row('ordinary_output',32768,C-25,C-25,'Checked <=32768 including candidate decision/norm/paired selector; old24rank reservation retained.')
    row('rank_output',65536,24,24,'Complete all-eligible fallback packed schema 63761.')
    row('terminal_output',262144,1,1,'Checked candidate events with generic766operations; no sources/guards/origins in terminal.')
    row('intent',4096,C,3*C+P,'Initial +returned +closed +each5950 actual successful progress callback.')
    row('receipt',16384,C,C,'Two 38-key scalar maps at129chars each +fixed core/name/hash/cost fields.')
    row('registry',262144,1,C+1,'Initial and one replacement per call, <=766 fixed name/hash rows.')
    row('stage_registry',1024,1,2,'One admitted stage; initial plus append.')
    row('stage_intent',8192,1,2,'One actual data/config stage request; open+closed.')
    row('stage_receipt',131072,1,1,'766 ASCII names conservatively128bytes each plus fixed hashes/cost fields.')
    row('cohort',shapes['cohort_identity']+1024,1,1,'effective source map<=65536 UTF8->196608 ASCII, fixed identity8192.')
    row('plan',16384,1,1,'Fixed plan with bounded theory pin path<=4096 UTF8, fixed scope/arm/seed.')
    row('pool_format',16384,1,1,'Versioned bounded limit map and fixed absolute path.')
    row('completion',196608,1,1,'766 fixed call-name/hash pairs,38scalar counters,6fixed hashes.')
    row('lock',0,1,1,'Empty Journal lock file; opens/flocks/closes counted, no fsync in Journal._locked.')
    return rows


def refs_in(value):
    if isinstance(value,Ref):return 1
    if type(value) is dict:return sum(refs_in(v) for v in value.values())
    if type(value) in (list,tuple):return sum(refs_in(v) for v in value)
    return 0


def application_ledger(shapes,reports,limits):
    """Additive primitive ledger. Subset rows are explanatory, not added twice."""
    rows=[]
    def row(name,count,read_bytes=0,write_bytes=0,hash_bytes=0,parse_bytes=0,
            serialize_bytes=0,fsyncs=0,opens=0,stats=0,basis='',plane='primitive'):
        rows.append(dict(name=name,count=count,read_bytes=read_bytes,write_bytes=write_bytes,
            hash_bytes=hash_bytes,parse_bytes=parse_bytes,serialize_bytes=serialize_bytes,
            fsyncs=fsyncs,opens=opens,stats=stats,basis=basis,plane=plane))
    # Eight roles dominates lease/O/C/G/A/W/N/audit, with no restart or second attempt.
    roles=8
    runtime_reads=roles*2097152
    row('runtime.read',runtime_reads,read_bytes=runtime_reads*(128*MIB+1),
        hash_bytes=2*runtime_reads*128*MIB,parse_bytes=runtime_reads*2*MIB,
        serialize_bytes=3*runtime_reads*2*MIB,opens=runtime_reads,stats=(4096+2)*runtime_reads,
        basis='READ_EVENTS before every read;cap<=128MiB; at most one parse and canonical/hash pair per returned buffer. Source/control/manifest/readback subsets included here.')
    bootstrap=roles*8*8
    row('bootstrap_checked_reads',bootstrap,read_bytes=bootstrap*(2*MIB+1),hash_bytes=bootstrap*2*MIB,
        parse_bytes=bootstrap*128*KIB,opens=bootstrap,stats=(4096+2)*bootstrap,
        basis='8 initializes/role;4 checked bootstrap module loads;direct entry grant/spec/entry/helper4; all2MiB bound dominates specific16/128KiB.')
    project=roles*limits['project_exec']
    row('actual_project_import_bytes',project,read_bytes=project*(2*MIB+1),hash_bytes=project*2*MIB,
        opens=project,stats=(4096+2)*project,basis='Each accepted exec_module hashes actual read bytes; aliases never deduplicated.')
    # Manifest bytes are runtime.read subset. Exact frozen member sizes improve this row later.
    manifest=json.loads((BASE/'metadata/RUNTIME_DEPENDENCIES.json').read_bytes())
    members=manifest['files'];runtime_total=sum(x['bytes'] for x in members.values());runtime_member=max(x['bytes'] for x in members.values())
    runtime_hashes=roles*(limits['runtime_manifest_verify']*len(members)+limits['numpy_create']+limits['numpy_exec']+limits['numpy_final_row'])
    runtime_payload=roles*(limits['runtime_manifest_verify']*runtime_total+
        (limits['numpy_create']+limits['numpy_exec']+limits['numpy_final_row'])*runtime_member)
    row('runtime_manifest_and_numeric_alias_digests',runtime_hashes,read_bytes=runtime_payload+runtime_hashes,
        hash_bytes=runtime_payload,opens=runtime_hashes,stats=(4096+2)*runtime_hashes,
        basis='16 complete verifies plus create/exec/final-row events per role; full max-member bytes for each alias; manifest parsing is runtime.read subset.')
    capreads=roles*limits['capability_reads']
    row('attempt_capability_reads',capreads,read_bytes=capreads*(MIB+1),hash_bytes=capreads*MIB,
        parse_bytes=capreads*MIB,serialize_bytes=capreads*MIB,opens=capreads,stats=2*capreads,
        basis='attempts._read charged before read; 1MiB +growth byte; pre/post fstat; canonical+SHA on each read.')
    boundhash=roles*4096
    row('attempt_bound_file_hashes',boundhash,read_bytes=boundhash*(16*MIB+1),hash_bytes=boundhash*16*MIB,
        opens=boundhash,stats=(4096+2)*boundhash,basis='BOUND_EVENTS.bound_file_hash; includes repeated spec/source pin checks with no cache subtraction.')
    access=roles*limits['journal_access']
    row('capability_identity_json_roundtrips',access*4,hash_bytes=access*MIB,
        parse_bytes=access*3*MIB,serialize_bytes=access*4*MIB,
        basis='Each access may rebuild 3 identity components via _copy and hash1 exact spec; 1MiB each dominates bounded duplicated identity. File-read JSON charged separately.')
    control=limits['control_read']
    row('journal_CONTROL_reads',control,read_bytes=control*(2*MIB+1),parse_bytes=control*2*MIB,
        opens=control,stats=2*control+limits['journal_environment'],
        basis='Numeric Journal only; _bytes bounded2MiB, control_read charged before read; STOP stat every environment event. Runtime.control reads are already runtime.read.')
    metadata_reads=8*V+5*C+5+16
    row('journal_live_metadata_reads',metadata_reads,read_bytes=metadata_reads*(2*MIB+1),
        parse_bytes=metadata_reads*2*MIB,hash_bytes=metadata_reads*2*MIB,opens=metadata_reads,stats=2*metadata_reads,
        basis='8fixed metadata/validate +5new call records/call +5setup +16failure headroom from finite catches; 2MiB bound dominates registry/completion.')
    row('journal_full_sources_initial_final',256,read_bytes=2*16*MIB+256,hash_bytes=2*16*MIB,
        opens=256,stats=512,basis='Initial+complete source validation, <=128effective sources, <=16MiB total; subsequent checks use exact cached source sizes.')
    tails=V+C+4
    tailbytes=tails*(496*MIB+16384)
    row('pool_tail_and_strict_validation',3*tails,read_bytes=tailbytes,hash_bytes=tailbytes,
        parse_bytes=tails*16*MIB,serialize_bytes=tails*16*MIB,opens=3*tails,stats=6*tails,
        basis='Every validate plus pre-receipt tail +4initial/failure; full480MiBpack+16MiBlog+FORMAT bound each visit even though tails normally smaller.')
    snapshots=2*C+2
    encoded=snapshots*4096
    row('repeated_array_encoding_before_dedup',encoded,hash_bytes=encoded*(MIB+512),
        serialize_bytes=encoded*512,basis='2 snapshots/call plus call/stage partial2; each max4096members; every actual array tbytes/hash charged before reuse check. 512typedheader overhead.')
    rawvisits=C*128+24*(refs_in(rank_witness())+38)+6420+20+52+2
    row('audit_repeated_member_memory_reads',rawvisits,read_bytes=0,hash_bytes=rawvisits*(MIB+512),
        basis='Allcalls128refs each dominates ordinary/checkpoint/edit/proposal/train(44+84). Add whole rank packed refs+state36+base2, export6420,return20,selecteddigest52,metrics2. These are retained-memory accesses, not filesystem reads; hash upper dominates every repeated digest.')
    row('audit_member_copy_bytes',rawvisits,serialize_bytes=rawvisits*MIB,
        basis='Worst each Raw.read creates full byte slice; no view/dedup discount. Array arithmetic itself separate.',plane='memory_copy')
    histories=4
    row('full_history_seal_and_parser',histories,read_bytes=histories*(2*640*MIB+MIB),
        hash_bytes=histories*(2*640*MIB+MIB)+496*MIB,parse_bytes=640*MIB,
        opens=histories*(4*C+11),stats=histories*(4*(4*C+11)+2000),
        basis='Learner seal1,audit reseal2,FrozenFiles1; each fullpass<=Journal bytes plus at most one failing growing file bounded by Journal cap+one1MiB chunk. Parser additional typed pack/log hash. No whole-history cache discount.')
    exportbytes=32*MIB
    row('export_readback',6421,read_bytes=exportbytes+6421,hash_bytes=2*exportbytes,
        parse_bytes=4*MIB,serialize_bytes=4*MIB,opens=6421,stats=4*6421+2,
        basis='One retained manifest+6420arrays; whole export<=32MiB. SHA/raw andtypedSHA both counted; manifest parse+canonical.')
    row('raw_input_once_and_retained_input',32,read_bytes=2*MIB+65536+3*2*MIB+32,
        hash_bytes=2*MIB+65536+8*2*MIB,parse_bytes=4*65536,serialize_bytes=2*65536,
        opens=32,stats=32*(4096+2),basis='One raw train+split; saved input9arrays+manifest auditload/finalhash and manifest pins. No raw data read is performed by this derivation.')
    row('origins_artifacts',4,read_bytes=4*(2*MIB+1),hash_bytes=4*2*MIB,
        parse_bytes=2*2*MIB,serialize_bytes=4*2*MIB,
        basis='2save readbacks+2learner verification reads; manifest pin4 included runtime.read. Kept here as explicit conservative overlap, not subtracted.',plane='documented_overlap')
    export_helpers=2*12000+18
    row('partial_export_direct_canonical_and_typed_hash',export_helpers+2,
        hash_bytes=export_helpers*(2*MIB+512),serialize_bytes=export_helpers*512+2*4*MIB,
        basis='put before dedup:at most12000refs,9partition payloads plus9partition ID creation;readback<=12000refs. Typed headers<=512B;two full manifest canonicalizations<=4MiB each. Direct partial_export.canonical is not a codec guard entry.')
    row('fixed_real_data_state_proposal_digests',5+54+24,
        hash_bytes=5*4*MIB+4*MIB+54*MIB+24*6*36*8,
        serialize_bytes=5*4*MIB+4*MIB+54*MIB+24*6*36*8,
        basis='Five RealDevelopmentData.validate calls:load1,Fitter constructor1,initialize1,retainedload1,Bridge1;each digest6arrays+9exact hashes<4MiB. Initial load scaling/index/constructed digest extra4MiB. Engine26+worker1+Bridge26+audit1=54state digests each<1MiB;24proposal6x36float64 matrix hashes. Copies charged as serialize/memory-copy upper; no RNG/kernel operation simulated.',plane='direct_digest_and_memory_copy')
    row('startup_failure_and_admission_policy_direct_json',roles*8+16*runtime_reads,
        serialize_bytes=roles*8*65536+16*runtime_reads*2*MIB,
        basis='Startup<=8initializations/role:three32x96char keylists,11allowlisted32char values and fixed labels fit64KiB. Admission validation per load has<=16fixed pin/source-map serializations;associate each load with at least1guarded runtime.read. A rejected128source x4096UTF8 map before aggregate-size check still<2MiB. These helpers do not call codec.take.',plane='documented_runtime_read_subset')
    # Shared guards charge each actual helper before work, including nested
    # canonical/parse calls and each alias; no unproved AST-callsite multiplier.
    codec_limits=literal_assignment('codec_bounds.py','LIMITS')
    codec_count=roles*codec_limits['codec']
    hash_count=roles*codec_limits['array_hash']
    member_count=roles*codec_limits['member_read']
    failed_codec_bytes=32768*(6*16384+2048)
    row('guarded_codec_helpers',codec_count,parse_bytes=codec_count*4*MIB,
        serialize_bytes=codec_count*4*1024**3,
        basis='Actual codec_bounds.take at each shared codec entry;4GiB dominates bounded32768node failure prefix3288334336. Fileparse max4MiB used conservatively. Counts include canonical-required nested entries; no dedup.',plane='conservative_codec_overlap')
    row('guarded_hash_helpers',hash_count,hash_bytes=hash_count*4*1024**3,
        basis='Actual shared array_hash event includes generic SHA and typed object SHA. Uniform4GiB dominates640MiB wholefile and bounded failedcodec prefix, not merely1MiB typed arrays.',plane='conservative_hash_overlap')
    row('snapshot_summary_direct_json_parse',hash_count,parse_bytes=hash_count*262144,
        basis='Each ObjectPool.summarize_bytes invokes the guarded ObjectPool._hash before any cache lookup or its one direct json.loads; per accepted snapshot<=256KiB. Count every hash as a possible cache miss; never claim cache credit.',plane='documented_hash_event_subset')
    row('guarded_member_reads',member_count,serialize_bytes=member_count*MIB,
        basis='Raw.read charged beforecounter mutation including virtual hit;Pool.read_member charged separately.1MiB per validated typed member. This is in-memory byte slicing/reading, not repeated filesystem IO.',plane='memory_copy_overlap')
    codec_majorants=dict(codec=32*4096*1048576+64*(2*C+2)*32768+32*(4096*2*18000)+16*524288+16*2097152+32*4*200000,
        array_hash=(2*4096+8)*18000+(2*C+2)*4096+P*4096+4*12000+128*48,
        member_read=2*V*C*4+(2*C+2)*4096+128*C+24*(4096+38)+12000)

    return rows,dict(roles=roles,manifest_members=len(members),manifest_bytes=runtime_total,
        manifest_max_member_bytes=runtime_member,raw_member_visits=rawvisits,
        codec_limits=codec_limits,codec_headroom_majorants=codec_majorants,
        failed_codec_output_prefix_bytes=failed_codec_bytes)



def seal_bound(shapes):
    # Independent root derivation reproduced as ordinary literal arithmetic.
    # L44 bounds each relative path; actual call names are conservatively <=128ASCII.
    files=4*C+11;dirs=C+4
    filemap=2+files*(44+2+1+64+2)+(files-1)
    directorylist=2+dirs*(44+2)+(dirs-1)
    inventory=filemap+directorylist+128
    completion=2+C*(128+2+1+64+2)+(C-1)+shapes['io_map_with_float129']+2048
    total=1319+inventory+shapes['cohort_identity']+completion
    return dict(files=files,directories=dirs,max_relative_path=44,filemap=filemap,
        directories_json=directorylist,inventory=inventory,completion=completion,
        identity=shapes['cohort_identity'],fixed_seal_fields=1319,total=total,limit=MIB,
        formula='1319+[2+F*(44+2+1+64+2)+(F-1)+2+D*(44+2)+(D-1)+128]+204800+[2+C*(128+2+1+64+2)+(C-1)+5809+2048]')


def storage_envelope(shapes,reports):
    families=metadata_families(shapes)
    retained=sum(r['retained_bytes'] for r in families)
    cumulative=sum(r['cumulative_payload_bytes'] for r in families)
    # FORMAT is already a pool append; lock is not an atomic metadata replacement.
    atomic=sum(r['publication_count'] for r in families if r['family'] not in ('pool_format','lock'))
    success_pack=473820031
    admission=O*596
    # An unsuccessful suffix may fill the independently bounded append-only pool.
    # Five possible Journal emergency publications (call2,stage2,admission1) are
    # summed although source poisoning makes some mutually exclusive.
    failure_publications=5
    failure_metadata=failure_publications*262144
    success_peak=success_pack+admission+retained+262144
    failure_peak=480*MIB+16*MIB+retained+failure_metadata+262144
    aux=32*MIB+2*MIB+4*MIB+MIB+MIB+9*MIB+65536+2*16384
    return dict(families=families,metadata_retained_bytes=retained,
        metadata_cumulative_payload_bytes=cumulative,journal_atomic_success_count=atomic,
        journal_emergency_publications=failure_publications,largest_old_plus_new_atomic_extra=262144,
        pool_success_pack_bytes=success_pack,pool_success_admission_bytes=admission,
        pool_failure_append_only_bytes=496*MIB+16384,
        journal_success_peak=success_peak,journal_failure_peak=failure_peak,journal_limit=640*MIB,
        ordinary_auxiliary_reserved=aux,
        ordinary_aggregate_failure_peak=failure_peak+aux+8192,
        ordinary_aggregate_limit=704*MIB,
        protected_reserve=64*MIB,aggregate_limit=768*MIB,
        worker_limit=800*MIB,outer_limit=8*MIB,overhead_limit=8*MIB,
        external_closure_reserve=64*MIB,preparation_limit=16*MIB,batch_limit=1024*MIB,
        batch_partition_sum=(800+8+8+64+16)*MIB,
        failed_write_rule='No refund; prefix temps and pending reservations retained. Largest one successful atomic temp is additional to all prior final files; failure suffix permits one temp per attempted emergency publication. Never double entire tree.')



def outside_and_accounting(ledger,publications,limits):
    lease_reads=262144+19
    lease_read_bytes=549769117709+6504454
    polls=dict(outer_startup=8192,outer_work=262144,outer_cleanup=8192,outer_summary=8192,
        coordinator_startup=8192,coordinator_work=262144,coordinator_cleanup_1=8192,
        coordinator_cleanup_2=8192,coordinator_cleanup_3=8192,guardian_work=262144,
        observer_shared_work=262144,driver_work=262144)
    total_polls=sum(polls.values())
    # Application-source path/census traversal API upper. Already counted
    # read opens remain separate from new writable/lock/directory handles.
    payload_calls=publications['total_aggregate_payload_publications']
    generations=publications['counter_generations']
    write_opens=publications['total_fsync_calls']+payload_calls+generations+65536+6
    read_opens=sum(r['opens'] for r in ledger)+lease_reads+publications['counter_read_transactions']
    path_api=(read_opens+write_opens+total_polls+8*limits['project_exec'])*(2*4096+64)
    census_passes=2*payload_calls+2*publications['counter_read_transactions']+4096+64
    census_entries=census_passes*(16000+2000+1)
    global_events=8*sum(limits.values())
    codec_events=8*(2**38+2**30+2**28)
    runtime_events=8*2097152
    bound_events=8*(4096+8+16)
    guard_attempts=global_events+codec_events+runtime_events+bound_events+total_polls+8*4096
    # take/checked-int operations are plain fixed-size integer comparisons and
    # assignments, never recursively charging another codec or writing a file.
    # Checked float fields only occur in snapshot/validation timers;129B each.
    float_checks=16*(2*C+2+V+4096)
    rows=[dict(name='canonical_lease',read_bytes=lease_read_bytes,
        hash_bytes=lease_read_bytes,parse_bytes=(262144+9)*2*MIB+212992,
        serialize_bytes=6*65536,write_bytes=6*65536,fsyncs=12,
        note='Hash upper also includes read buffers that are only parsed; candidate P+19reads/P+12parses with extra6504454readbytes/212992parsebytes;publication included already in publication_ledger, do not add write/fsync twice.'),
        dict(name='aggregate_counter',read_bytes=publications['counter_read_bytes'],
             parse_bytes=publications['counter_read_bytes'],serialize_bytes=publications['counter_serialized_write_bytes'],
             note='Every before/after writer accounts for its own persistent4096B counter; repeated constructors/reconcile included.'),
        dict(name='ephemeral_application_channels',read_bytes=8*(65536+4096)+4098,
             write_bytes=8*16384+4096+16,
             note='Capture cap plus first rejected4096B chunk per role;one4096B handoff+EOFreads;bounded explicit source diagnostics/ready/life/status/stdout. Automatic interpreter/native traceback and kernel pipe buffers remain native boundary, never presumed retained evidence.')]
    rows.append(dict(name='checked_float_scalar_serialization',serialize_bytes=129*float_checks,
        note='CheckedCounters finite float validation invokes json.dumps before accepting the scalar; at most16float fields per retained/validation/operation diagnostic map. Separate from later record canonicalization.'))
    totals={k:sum(r.get(k,0) for r in ledger)+sum(r.get(k,0) for r in rows) for k in ('read_bytes','hash_bytes','parse_bytes','serialize_bytes')}
    totals['write_bytes']=publications['total_application_written_bytes']+rows[2]['write_bytes']
    totals['fsync_calls']=publications['total_fsync_calls']
    totals['open_api_calls_upper']=read_opens+write_opens
    totals['path_metadata_api_calls_upper']=path_api
    totals['census_entry_visits_upper']=census_entries
    totals['positive_io_calls_upper']=totals['read_bytes']+totals['write_bytes']+read_opens+write_opens
    return dict(rows=rows,total_upper=totals,poll_regions=polls,total_poll_iterations=total_polls,
        census_pass_upper=census_passes,guard_take_attempts_upper=guard_attempts,
        fixed_integer_guard_operations_upper=64*guard_attempts,
        checked_float_json_calls_upper=float_checks,checked_float_json_bytes_upper=129*float_checks,
        module_name_visits_upper=8*(65536+9*16384)+8*limits['project_install']*128,
        finder_mapping_visits_upper=8*limits['project_install']*128,
        finder_flat_lookups_upper=8*limits['project_find'],
        process_census_pid_visits_upper=total_polls*65536,
        process_census_call_upper=2*total_polls,
        process_identity_metadata_api_upper=4*65536*total_polls,
        limits='These are conservative application API/event/byte upper bounds, with explicit documented overlap. They are not exact observed totals or machine-throughput/RSS guarantees. Positive short IO loops charge at least1byte each; zero/negative return fails. File/dir construction has fixed literal paths and bounded target member inventory. No hostile same-user concurrent mutation guarantee.')


def obligations():
    return [
      'The exact prospective spec must bind this equation source, envelope, proposal, policy and current complete source map; envelope must not pin final spec or itself.',
      'Effective source inventory including spec/review/entry/coordinator/grant <=128 rows, UTF8 canonical map<=65536, cumulative bytes<=16MiB. Bootstrap/import/Journal source reads use2MiB; attempts bound-file hashing uses16MiB. Do not generalize the2MiB subset to every evidence path.',
      'Runtime entry retains exact candidate seed/slot; no retry of consumed screened slot; roles<=8, numerical process and audit sequential, no live peer command during target ownership.',
      'Failure suffix may deny publication after resource/guard failure. Successful emergency evidence and exact interrupted OS work are not guaranteed.',
      'Native interpreter/stdlib/NumPy/dyld/OS lock/cache/poll internals are explicit unknown trust-boundary costs, never subtracted or claimed zero.',
      'Source/event arithmetic is not a throughput, continuous-RSS or independent F24 execution approval. Future exact byte pins and F24 decision remain required.'
    ]



def worker_result_schema(shapes):
    trial=BASE/'runs/FAIR01_main_20114300_candidate_attempt01/attempt/outputs/real_trials'/('f'*24)
    # Successful N enforces its fixed aggregate root before handoff; paths are
    # these literals plus24hex trial identity, not arbitrary 4096-byte fields.
    # Startup supports11 actual keys; use16 ASCII names128chars and16 allowed
    # values128unicode chars plus worst4096UTF8 runtime-path ASCII expansion.
    startup=dict(boundary='E15.W.before_numeric_supervisor',environment_exact=False,
        keys=['x'*128+str(i) for i in range(16)],fixed_values={'x'*128+str(i):'\uffff'*128 for i in range(16)},
        pid=MAX_INT,ppid=MAX_INT,pgid=MAX_INT,sid=MAX_INT,runtime='\uffff'*2048,
        version=[MAX_INT]*3,isolated=False,no_site=False,no_bytecode=False)
    exit_record=dict(schema='R04-E05-R1-attempt-v1',claim_sha256=SHA,start_sha256=SHA,
        child_pid=MAX_INT,parent_pid=MAX_INT,exit_code=-MAX_INT,reaped=False,unresolved_process=False,
        mock_process_fixture=False,observed_at_ns=MAX_INT,observation='owned Popen.poll/waitpid')
    poll={('x'*64+str(i)):dict(limits={'iterations':8192},used={'iterations':8192},
        failure=dict(family='iterations',reason='limit exceeded',attempted_amount=MAX_INT)) for i in range(8)}
    guards,_=guard_shape()
    # Extra newly shared codec snapshot has only3 fixed keys; maximal record
    # uses78digit rejected amount and all3 operational limit/use integers.
    guards['codec_events']=dict(limits={'codec':2**38,'array_hash':2**30,'member_read':2**28},
        used={'codec':2**38,'array_hash':2**30,'member_read':2**28},
        failure=dict(family='member_read',reason='limit exceeded',attempted_amount=MAX_INT))
    origin=dict(path=str(BASE/'runs/FAIR01_main_20114300_candidate_attempt01/attempt/NUMERIC_ORIGINS_LEARNER.json'),
        sha256=SHA,bytes=2*MIB,count=2048)
    report=dict(kind='E15-real-candidate-fit-worker',success=False,slot='FAIR01/main/20114300/candidate/attempt01',seed=20114300,
        trial_root=str(trial),journal_root=str(trial/'journal'),seal_path=str(trial/'SEAL.json'),seal_sha256=SHA,
        return_path=str(trial/'RETURNED.json'),return_sha256=SHA,data_manifest_path=str(trial/'actual_input/MANIFEST.json'),
        data_manifest_sha256=SHA,learner_seconds=F,raw_entry_seconds=F,raw_training_loads=1,scientific_acceptance=False,
        selected_width=48,selected_epoch=120,proxy=2**63-1,io_observed={},startup_environment=startup,terminal_step=3000,
        validated_trial_roots=[],numeric_module_origins=origin,guard_events=guards,poll_events=poll,numeric_exit=exit_record,
        numeric_exit_sha256=SHA,child_report_sha256=SHA,numeric_supervision_seconds=F,attempt_spec_sha256=SHA)
    # Replace empty io_observed2bytes with the exact129char/key bound, avoiding
    # invented scalar values. This is a schema-size witness, never a run report.
    length=bytes_of(report)-2+shapes['io_map_with_float129']
    return dict(whole_result_schema_bytes=length,rounded_bound=65536,
        startup_schema_bytes=bytes_of(startup),guards_schema_bytes=bytes_of(guards),
        poll_schema_bytes=bytes_of(poll),numeric_exit_schema_bytes=bytes_of(exit_record),
        source_of_lengths='Exact report keys; fixed successful aggregate/trial paths; intentionally overlong16 startup keys/values;129scalar token IO map;8pollregions;3codec guards.',
        actual_local_hard_cap='BoundedTree ordinary remaining31MiB minus numericconsole;65536 is derived schema upper, not an existing local cap')


def publication_ledger(storage,reports):
    # Every aggregate reserve/settlement persists its own counter separately.
    atom=storage['journal_atomic_success_count']+storage['journal_emergency_publications']
    pool=3*18000+3
    capability=9
    ordinary=10+2+2+6421+1+2 #input,return/seal,origins,export,closure,guardfail
    q=atom+pool+capability+ordinary
    counter_generations=2*q+1
    # 4 constructors include firstcreation; 2reconciles are read/lock-only.
    counter_reads=2*q+4+2
    # Directory creation is a separate once-per-directory term, not per file.
    new_directories=2000+4096
    # Payload fsync: Journal2, pool1, capability file+ancestor2*8+1=17,
    # ordinary durable_replace4. Aggregate counter2transactions*6 each.
    # All capability paths have <=8 beneath-root components; actual <=3.
    aggregate_fsync=2*atom+pool+17*capability+4*ordinary+6*(2*q)+4+2*(4+2)+2*4+2*new_directories
    # Journal._locked only opens/flocks/closes; it adds no fsync. Four
    # Aggregate constructors also sync their requested existing directory+parent.
    counter_bytes=counter_generations*4096
    metadata_payload=storage['metadata_cumulative_payload_bytes']+5*262144
    nonjournal_payload=9*MIB+2*MIB+MIB+MIB+4*MIB+32*MIB+65536+2*16384
    payload_bytes=metadata_payload+(496*MIB)+nonjournal_payload
    # Direct supervision table:11exclusive files plus1fresh atomic result.
    direct_bytes=4096+376832+65536+65536 #CLAIM+10partition+Wresult+console
    direct_fsync=24+65536
    audit_result_bytes=reports['audit_result_bound']
    audit_result_fsync=2
    lease_payload=6*65536
    total_written=payload_bytes+counter_bytes+direct_bytes+audit_result_bytes+lease_payload
    return dict(journal_atomics=atom,pool_appends=pool,capability_publications=capability,
        other_aggregate_publications=ordinary,total_aggregate_payload_publications=q,
        counter_generations=counter_generations,counter_read_transactions=counter_reads,
        counter_serialized_write_bytes=counter_bytes,counter_read_bytes=counter_reads*4096,
        counter_parse_count=counter_reads,counter_serialization_count=counter_generations,
        aggregate_payload_write_bytes=payload_bytes,aggregate_fsync_calls_upper=aggregate_fsync,
        supervision_fixed_publications=12,supervision_console_append_max=65536,
        supervision_payload_bytes=direct_bytes,supervision_fsync_calls=direct_fsync,
        audit_result_publications=1,audit_result_payload_bytes=audit_result_bytes,audit_result_fsync_calls=2,
        lease_publications=6,lease_payload_bytes=lease_payload,lease_fsync_calls=12,
        total_application_written_bytes=total_written,total_fsync_calls=aggregate_fsync+direct_fsync+audit_result_fsync+12,
        source_equations=dict(Q='(7*C+P+9+5)+(3*18000+3)+9+(10+2+2+6421+1+2)',
            counters='2*Q+1 counter generations;2*Q+4constructors+2reconcile reads',
            fsync='2*atom+pool+17*9+4*other+6*(2*Q)+4+2*(4+2)+2*4+2*(2000+4096) +24+65536+2+12'),
        historical_comparison=dict(former_three_component_formula='13*(3*O)+14*(7*C+P)+2*C',
            former_three_component_fsyncs=13*(3*O)+14*(7*C+P)+2*C,
            scope='782262 is the same prior success-only pool/call/call-directory subtotal, not full pipeline. Current total adds setup/capabilities/export/own counter/supervision/audit/lease/failure18000object capacity. Do not add subtotal to current total.'),
        no_double_count='Counter transaction6 is added globally once; do not also add13/14full pool/Journal multipliers. W4records from supervision83fsync subtotal are inside capability9, not added again.',
        failure_rule='One root attempt; no retry. Call2/stage2/admission1 emergency publications are summed safely. Failure uncertainty can suppress later publications; no successful failure dump guarantee.')



def audit_result_schema(reports):
    # Exact outer report keys; arbitrary-width counters use the accepted78digits.
    # Relation rows have their independent mechanically sized maximum above.
    trial=BASE/'runs/FAIR01_main_20114300_candidate_attempt01/attempt/outputs/real_trials'/('f'*24)
    origin=dict(path=str(trial.parent.parent/'NUMERIC_ORIGINS_LEARNER.json'),sha256=SHA,bytes=2*MIB,count=2048)
    countmap={('x'*64+str(i)):MAX_INT for i in range(40)}
    metricmap={('x'*64+str(i)):F for i in range(16)}
    physical={('x'*64+str(i)):MAX_INT for i in range(12)}
    report=dict(kind='E15-real-candidate-retained-evidence-audit',passed=False,scientific_acceptance=False,
        slot='FAIR01/main/20114300/candidate/attempt01',seed=20114300,worker_result_sha256=SHA,
        learner_seal_sha256=SHA,actual_return_sha256=SHA,return_equality=False,full_source_history_readback=False,
        integrity_contract='E15-live-prefix-v1',journal_bytes=640*MIB,journal_files=4*C+11,
        partial_export=dict(root=str(trial/'partial_export'),manifest_sha256=SHA,bytes=32*MIB,files=6421,
            complete_main_cohort=False,scientific_acceptance=False),counts=countmap,
        physical_forward_counts=physical,metrics=metricmap,actual_proxy_cost=2**63-1,numeric_audit={},
        aggregate_counter={},aggregate_physical_bytes=768*MIB,aggregate_physical_files=16000,
        member_io={k:MAX_INT for k in ('reads','read_bytes','copy_bytes_upper','max_member_bytes')},
        audit_export_seconds=F,startup_environment={},no_raw_dataset_read=False,no_learner_or_rng=False,
        complete_main_cohort=False,utilities_complete=False,validated_trial_roots=[],
        observer_process_acceptance_required=False,numeric_module_origins=origin,
        learner_numeric_module_origins=origin,guard_events={})
    # Four empty object tokens replaced with proved independent component sizes.
    wr=reports['worker_result_schema']
    overhead=bytes_of(report)-4*2+4096+wr['startup_schema_bytes']+wr['guards_schema_bytes']
    return dict(non_relation_schema_bytes=overhead,non_relation_bound=65536,
        whole_schema_bytes=overhead+reports['relation_report'],
        whole_bound=65536+reports['relation_report'],
        basis='Exact outer keys;40count keys each64characters/78digits dominates24actual;16metrics and12physical fields dominate8/6; aggregate counter4096; same oversized startup/guard schema as worker; full relation200918 retained.')


def returned_schema():
    # Ordinary tolist() output, not snapshot refs. Only scalar schema values are
    # constructed here, never scientific rows, random arrays or target state.
    def value(r):
        if r.scalar:return F
        atom=F if r.dtype=='<f8' else (False if r.dtype=='|b1' else 3000)
        def nested(d):return atom if not d else [nested(d[1:]) for _ in range(d[0])]
        return nested(r.shape)
    def convert(v):
        if isinstance(v,Ref):return value(v)
        if type(v) is dict:return {k:convert(q) for k,q in v.items()}
        if type(v) in (list,tuple):return [convert(q) for q in v]
        return v
    r=dict(schema='E15-actual-return-v1',slot='FAIR01/main/20114300/candidate/attempt01',
        name='fit/candidate/20114300',arm='candidate',seed=20114300,selected_state=state(20),
        selected_state_sha256=SHA,selected_epoch=120,terminal_step=3000,
        history=[history_record()]*25,events=[event_record()]*6,work=2**63-1,development=metric(671,True))
    # NumPy scalar in ranking metadata becomes native float under ordinary().
    n=bytes_of(convert(r))
    return dict(ordinary_scalar_schema_bytes=n,limit=MIB,
        float_token_bytes=len(str(F)),float_count=3*(43*20+6)+671+2*6+2*25,
        integer_array_values=(43*20+6)+2*20,
        source='Exact FitResult ordinary serialization keys; all state/development arrays expanded as scalar schema placeholders only; age/ID/born values padded to3000 and floats to longest finite token.')


def source_pins():
    # Current source is read/hash only. Final spec/self/artifact omitted here.
    paths=list(sorted(BASE.glob('*.py')))
    paths += [BASE/'metadata/RUNTIME_DEPENDENCIES.json',BASE/'metadata/RESOURCE_LIMIT_PROPOSAL.json']
    return {str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths if p!=Path(__file__).absolute()}


def candidate_delta():
    # Structural upper, never a predicted or observed candidate outcome.
    coordinates=43*20+6
    state_json=3*coordinates*25+coordinates*5+2*20*5+484+1024
    development_json=671*25+671*6+512
    return dict(geometry=dict(opportunities=6,growths=3,deletions=3,width=8+3*4,
        calls=322,epochs=132,progress=132*25,snapshots=2*322,validations=2*322+12,
        metric_forwards=25+2*6+1,proposal_residual_forwards=3),
        full_checkpoint=dict(arrays=18,parameter_coordinates=coordinates,
            binary_array_bytes=(4*coordinates+2*20)*8,state_json_upper=state_json,
            development_json_upper=development_json,history_json_upper=25*512,
            events_json_upper=6*1024,outer_json_upper=2048,
            returned_json_upper=state_json+development_json+25*512+6*1024+2048),
        lease_increment=dict(reads=6,read_bytes=6504454,hashes=6,hash_bytes=6504454,
            parses=3,parse_bytes=212992,write_bytes=0,serialize_bytes=0,fsyncs=0,
            publications=0,retained_temporary_delta=0),
        finder=dict(mapping_entries=128,logical_string_bytes=128*(256+4096+64),
            install_rows=8*8*128,flat_lookups=8*16384,extra_root_resolves=8*1024),
        prospective_activity_publication=dict(executed=False,authorized=False,
            excluded_from_runtime_totals=True,publications=1,serialize_bytes=65536,
            write_bytes=65536,fsyncs=2,retained_plus_temp=131072,
            readback_reads=1,readback_bytes=65537,readback_hash_bytes=65536),
        interpretation='Generic E16 geometry remains conservative; F22 exact-source acceptance is not inherited. Candidate output shapes are separately represented. Initial activation reads precede lease monotonic anchor;895seconds does not bound whole invocation. Future activation publisher command/authority is not frozen.')


def derive():
    shapes,values,limits=schema_bounds()
    reports=report_shapes();reports["worker_result_schema"]=worker_result_schema(shapes)
    reports["audit_result_schema"]=audit_result_schema(reports);reports["returned_schema"]=returned_schema()
    storage=storage_envelope(shapes,reports)
    ledger,codec=application_ledger(shapes,reports,limits)
    checks=dict(terminal_metadata=shapes['terminal']<=262144,rank_metadata=shapes['rank']<=65536,
        ordinary_metadata=max(v for k,v in shapes.items() if k not in ('terminal','rank','cohort_identity','effective_sources_ascii'))<=32768,
        worker_result=reports['worker_result_schema']['whole_result_schema_bytes']<=65536,
        audit_result=reports['audit_result_schema']['non_relation_schema_bytes']<=65536,
        returned=reports['returned_schema']['ordinary_scalar_schema_bytes']<=MIB,
        seal=seal_bound(shapes)['total']<=MIB,export_manifest=reports['export_manifest']<=4*MIB,
        codec_headroom=all(codec['codec_headroom_majorants'][k]<codec['codec_limits'][k] for k in codec['codec_limits']),
        failed_codec_prefix=codec['failed_codec_output_prefix_bytes']<4*1024**3,
        journal_peak=storage['journal_failure_peak']<storage['journal_limit'],
        ordinary_aggregate_peak=storage['ordinary_aggregate_failure_peak']<storage['ordinary_aggregate_limit'],
        aggregate_plus_protected=storage['ordinary_aggregate_failure_peak']+storage['protected_reserve']<storage['aggregate_limit'],
        batch_partitions=storage['batch_partition_sum']<=storage['batch_limit'],
        historical_fsync_subtotal=13*(3*O)+14*(7*C+P)+2*C==782262)
    if not all(checks.values()):raise ValueError('resource equation inequality failed: '+str(checks))
    return dict(schema='E19-candidate-recomputable-application-resource-envelope-v1',
        task='R04-E19-CANDIDATE-INTEGRATION01',slot='FAIR01/main/20114300/candidate/attempt01',
        state='candidate_source_equations_ready_for_independent_fixture_and_review',complete=False,
         source_equations_recomputed=True,candidate_delta=candidate_delta(),
        inequality_checks=checks,completion_scope='Finite source-level application resource upper bounds under exact stated trust boundary; not a successful run, elapsed-time/RSS guarantee, or F24 acceptance.',
        execution_admission=False,target_executed=False,scientific_acceptance=False,
        dimensions=dict(calls=C,progress=P,new_objects=O,validations=V,epochs=EPOCHS,batches=25,rank_events=24,width=48),
        scalar_guards=dict(integer_max=str(MAX_INT),integer_decimal_digits=78,signed_delta_digits=79,
            finite_float_token_guard=129,actual_float_repr_symbol_bytes=len(str(F)),
            note='CheckedCounters rejects before mutation; failure keeps prior accepted scalar map and explicit unknown residual. 129 is runtime checked, not an assumed actual counter width.'),
        schema_bytes=shapes,report_schema_bytes=reports,learner_seal=seal_bound(shapes),storage=storage,
        application_ledger=ledger,publication_ledger=publication_ledger(storage,reports),
        outside_and_self_accounting=outside_and_accounting(ledger,publication_ledger(storage,reports),limits),codec_derivation=codec,event_limits=limits,source_pins=source_pins(),
        own_equation_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        obligations=obligations(),open_items=['Independent resource fixture and F24 review pending; no execution admission.','Future ACTIVE publisher command/authority unfrozen.','895second post-anchor limit excludes initial validation; no whole-invocation time/RSS guarantee.'],
        pending_authority=['Independent F24 exact source/resource review','Exact future spec/review/entry/coordinator/grant pins and conjunctive Stage2 authority'],
        excluded_native_unknown=['OS/dyld/cache/interpreter internals','native NumPy/BLAS/SVD/QR implementation work',
            'actual bytes consumed by failed OS operations before an error cannot always be observed; application requested byte ceilings remain the upper bound'],
        finite_float_proof='Python binary64 finite shortest decimal uses<=17significant digits; sign1+decimal point1+exponent marker1+exponent sign1+3exponent digits gives<=24characters. Numeric schema uses a24character negative extreme. CheckedCounters additionally rejects tokens>129characters beforemutation;int0..2**256-1 is78digits, signed subtraction79.')


def main():
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    modes=parser.add_mutually_exclusive_group()
    modes.add_argument('--emit-json',action='store_true',help='read-only derive to stdout; caller owns approved bounded capture')
    modes.add_argument('--check',action='store_true',help='read-only comparison with resources/RESOURCE_ENVELOPE.json')
    modes.add_argument('--write',action='store_true',help='owner resource artifact only; separately approved fixture required')
    args=parser.parse_args();result=derive();out=BASE/'resources'
    if args.check:
        if json.loads((out/'RESOURCE_ENVELOPE.json').read_bytes())!=result:raise SystemExit('resource equation mismatch')
        print(json.dumps(dict(read_only_check=True,execution_admission=False)))
    elif args.write:
        out.mkdir(parents=True,exist_ok=True)
        (out/'RESOURCE_ENVELOPE.json').write_bytes(json.dumps(result,indent=2,sort_keys=True,ensure_ascii=False).encode()+b'\n')
        (out/'RESOURCE_ENVELOPE.md').write_text('E19 candidate source equations; no admission.\n'+json.dumps(result['outside_and_self_accounting']['total_upper'],sort_keys=True)+'\n')
        print(json.dumps(dict(written=str(out/'RESOURCE_ENVELOPE.json'),execution_admission=False)))
    elif args.emit_json:print(json.dumps(result,sort_keys=True,ensure_ascii=True,separators=(',',':')))
    else:print(json.dumps(dict(state=result['state'],schema_bytes=result['schema_bytes'],candidate=result['candidate_delta'],execution_admission=False)))


if __name__=='__main__':
    main()
