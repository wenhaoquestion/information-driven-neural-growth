"""One new stdlib-only source-derived payload arithmetic certificate.

No target imports, dynamic eval/exec, arrays, model/data payload or learner runs.
Abstract nodes contain integer counts only, never numerical model values.
"""
from dataclasses import dataclass
import datetime
import hashlib
import json
from pathlib import Path
import time
import traceback

OUT = Path(__file__).resolve().parent
BASE = OUT.parent
PROJECT = BASE.parents[2]
RUN = BASE / 'runs' / 'attempt_002'
RUN.mkdir(parents=True, exist_ok=False)
started = time.perf_counter()
(RUN / 'source.py').write_bytes(Path(__file__).read_bytes())
PRIOR_SCALAR_SECONDS = 0.0062513750162906945


@dataclass(frozen=True)
class Node:
    size: int
    nodes: int = 1
    depth: int = 0
    states: int = 0
    aux: int = 0
    residual: int = 0


def atom(length):
    return Node(17 + length, residual=17 + length)


I = atom(32)  # source accounting integers <= 10**15; oversized allowance
F = atom(32)  # finite binary64 JSON; includes sign/exponent
BOOL = atom(5)
NULL = atom(4)


def string(bound=80):
    return atom(2 + bound)  # actual payload strings are safe ASCII


def q(key):
    return len(json.dumps(key, ensure_ascii=True).encode())


def container(children, overhead):
    return Node(overhead + sum(x.size for x in children),
                1 + sum(x.nodes for x in children),
                1 + max((x.depth for x in children), default=-1),
                sum(x.states for x in children), sum(x.aux for x in children),
                overhead + sum(x.residual for x in children))


def seq(values, kind='list'):
    return container(values, (19 if kind == 'list' else 20) + max(0, len(values)-1))


def dic(**fields):
    return container(list(fields.values()), 19 + max(0, len(fields)-1) + sum(3+q(k) for k in fields))


def array(shape, itemsize=8):
    count = 1
    for dim in shape:
        count *= dim
    length = count * itemsize
    shape_bytes = 2 + max(0, len(shape)-1) + sum(len(str(x)) for x in shape)
    return Node(20 + 101 + 5 + len(str(length)) + shape_bytes, aux=1)


def typed_scalar():
    # rank_cached tolerance: np.float64, shape=(), nbytes=8, dtype='<f8'.
    # Independent component upper bounds for the native-float / typed-scalar union:
    # size<=130, aux<=1, native residual<=49. Keeping all three is conservative;
    # their separate cohort sum may double-count, which cannot underestimate.
    return Node(21 + 101 + 5 + 1 + 2, aux=1, residual=F.size)


def state(h):
    groups = {g: dic(w=array((5,h)), b=array((h,)), v=array((h,6)), c=array((6,)))
              for g in ['p','m','v','age']}
    tree = dic(**groups, ids=array((h,)), born=array((h,)), step=atom(3), next_id=atom(3))
    assert tree.nodes == 25 and tree.aux == 18
    formula = 2661 + 4*len(str(40*h)) + 6*len(str(8*h)) + 4*len(str(48*h)) + 14*len(str(h)) + 6
    assert tree.size + 21 == formula
    return Node(tree.size, tree.nodes, tree.depth, states=1, residual=0)


def ctx(alternatives=0, current=True, best=True):
    return dic(current=STATE if current else NULL, best=STATE if best else NULL,
               alternatives=seq([STATE]*alternatives))


def output(value, context):
    return dic(value=value, state=context)


def metrics(accuracy=False):
    fields = dict(losses=array((2,)), ce=F)
    if accuracy:
        fields['accuracy'] = F
    return dic(**fields)


def row(full=False, midpoint=False):
    fields = dict(kind=string(8), state=STATE, width=I, order=I)
    if full or midpoint:
        fields.update(losses=array((2,)), ce=F, score=F)
    if full:
        fields.update(mean_gain=F, empirical_se=F, eligible=BOOL)
    return dic(**fields)


def ranked_meta():
    return dic(event=I, width=I, eligible=I, path=string(32), fallback=BOOL,
               tolerance=typed_scalar(), minimum_adjacent_gap=F, unit_chunk_size=I)


def fixture():
    return dic(provenance=string(24), generator_seed=I, d=I, c=I, n=I, g=I, v=I, sha256=string(64))


def history():
    return dic(epoch=I, ce=F, accuracy=F, width=I, step=I,
               state_sha256=string(64), new_best=BOOL)


def candidate_event():
    return dic(end_epoch=I, event_clock=I, kind=string(8), width_before=I,
               proposed_width=I, admitted=BOOL, predecision_spent=I, reservation=I,
               total_cap=I, extra_cap=I, action=string(8), width_after=I,
               paired_mean_gain=F, paired_se=F)


def screened_event():
    return dic(end_epoch=I, event_clock=I, width_before=I, width_after=I,
               action=string(8), screened_keep=I, survivor_orders=seq([I,I]),
               rank=ranked_meta(), structural_midpoint_count=I)


def terminal(arm, operations):
    events = ([candidate_event()]*6 if arm=='candidate' else
              [screened_event()]*24 if arm=='screened' else [])
    op = dic(name=string(80), category=string(40), reserved=I, committed_total=I)
    payload = dic(status=string(24), arm=string(9), seed=I, selected_state=STATE,
        selected_epoch=I, terminal_epoch=I, terminal_step=I, history=seq([history()]*25),
        events=seq(events), operations=seq([op]*operations), work=I,
        development=metrics(True), fixture=fixture(), selected_state_sha256=string(64))
    return output(payload, dic())


def summarize(n):
    return dict(envelope_bytes=n.size+21, tagged_nodes=n.nodes, max_tagged_depth=n.depth,
                full_state_occurrences=n.states, auxiliary_typed_references=n.aux,
                logical_typed_references=18*n.states+n.aux, nonstate_nontyped_bytes=n.residual+21)


try:
    control = PROJECT/'research/continuous_20261012/CONTROL.json'
    assert json.loads(control.read_text())['mode'] == 'active'
    assert not any(p.exists() for p in [PROJECT/'STOP', PROJECT/'STOP.json', control.parent/'STOP', control.parent/'STOP.json'])
    prior_receipt = json.loads((BASE/'runs/attempt_001/receipt.json').read_text())
    assert prior_receipt['cumulative_scalar_seconds'] == PRIOR_SCALAR_SECONDS
    assert hashlib.sha256((BASE/'runs/attempt_001/source.py').read_bytes()).hexdigest() == prior_receipt['source_sha256']
    expected_manifest = '9259c3d6ecd0c4dcaabece7a635498b3648cee31ddebc4e42cf4a5334d1a20d6'
    assert hashlib.sha256((BASE/'source/MANIFEST_v1.json').read_bytes()).hexdigest() == expected_manifest
    manifest = json.loads((BASE/'source/MANIFEST_v1.json').read_text())
    selected = json.loads((BASE/'INTAKE.json').read_text())['selected_text_files']
    for member in selected:
        payload = (BASE/'source'/member['path']).read_bytes()
        assert len(payload)==member['bytes'] and hashlib.sha256(payload).hexdigest()==member['sha256']
    STATE = state(48)
    before = {f'fit_ctx_{a}_alternatives':ctx(a) for a in range(6)}
    before['initial_fit_ctx'] = ctx(0,False,False)
    endpoint = dic(immediate=F, recovered=F)
    unit = dic(id=I, born=I, immediate_delta=F, recovered_delta=F)
    utility_ctx = dic(selected=STATE, continuation=STATE, deleted=STATE, endpoints=seq([endpoint]*20))
    before['utility_ctx'] = utility_ctx
    ordinary_values = {
        'initialize_copy':STATE,
        'checkpoint':dic(record=history(), checkpoint=STATE),
        'stream':seq([array((2,))]),
        'train':seq([I,I],'tuple'),
        'candidate_decision':dic(kind=string(8), amount=I, hp=I, legal=BOOL),
        'screened_decision':dic(amounts=seq([I,I]), eligible=I),
        'proposal':seq([array((5,6)),dic(singular_values=seq([F]*5),scale=F,
                       matrix_sha256=string(64),randomized=BOOL,qr_executed=BOOL,event=I)],'tuple'),
        'norms':array((20,)),
        'gate':metrics(),
        'rank':seq([seq([seq([F,I,I],'tuple')]*48),array((2,)),ranked_meta()],'tuple'),
        'screening_sort':seq([row(),row(midpoint=True)]),
        'selection':row(full=True),
        'restore':dic(selected_state=STATE,development=metrics(True)),
        'utility_bookkeeping':seq([unit]*20),
        'utility_terminal':dic(fit=string(32),units=seq([unit]*20),
            absolute_recovery_epochs=seq([I,I]),feasibility_passed=BOOL,work=I,
            complete_unit_count=I,reserved_upper=I),
        'cohort_certificate':dic(fit_names=seq([string(32)]*3),status=string(24),
            feasibility_passed=BOOL,synthetic_only=BOOL),
    }
    # Max contexts overapproximate widths/branch positions; no favorable branch is assumed.
    trees = dict(before)
    for name,value in ordinary_values.items():
        context = (utility_ctx if name.startswith('utility') else dic() if name=='cohort_certificate' else ctx(5))
        trees['output_'+name] = output(value,context)
    nonterminal = {name:summarize(node) for name,node in trees.items()}
    max_residual = max(row['nonstate_nontyped_bytes'] for row in nonterminal.values())
    assert max_residual < 16*1024
    terminals = {arm:summarize(terminal(arm,ops)) for arm,ops in [('candidate',321),('screened',771),('scratch',267)]}
    assert terminals['screened']['auxiliary_typed_references'] == 25
    assert terminals['screened']['logical_typed_references'] == 43
    assert typed_scalar().size == 130
    assert max(row['envelope_bytes'] for row in terminals.values()) < 512*1024
    assert max(row['tagged_nodes'] for row in terminals.values()) < 32768
    assert max(row['max_tagged_depth'] for row in terminals.values()) <= 5
    assert max(row['envelope_bytes'] for row in nonterminal.values()) < 512*1024
    # Procedure upper census; all repetitions here are count arithmetic, not simulated training.
    census = [dict(procedure='candidate',calls=322,states=1566,aux=146),
              dict(procedure='screened',calls=772,states=8172,aux=362+24+24),
              dict(procedure='scratch',calls=268,states=1092,aux=122),
              dict(procedure='candidate_utility_h20',calls=108,states=31*21,aux=43),
              dict(procedure='scratch_utility_h20',calls=108,states=31*21,aux=43),
              dict(procedure='cohort_certificate',calls=1,states=0,aux=0)]
    N=sum(x['calls'] for x in census); S=sum(x['states'] for x in census); A=sum(x['aux'] for x in census)
    refs=18*S+A
    assert (N,S,A,refs)==(1579,12132,764,219140)
    distinct_rows = [
        ('candidate_training',132*16,132*(384*20+192)),
        ('screened_training',240*16,240*(384*48+192)),
        ('scratch_training',120*16,120*(384*20+192)),
        ('utilities_training',84*16,84*(384*20+192)),
        ('candidate_structural',6*14,6*400*20),
        ('screened_structural',96*14,96*400*48),
        ('utility_removals',40*14,40*400*19),
        ('initializations',3*18,2*(400*8+192)+(400*20+192)),
        ('proposals',27,3*48*4+24*48*5),
        ('candidate_norms',3,3*8*20),
        ('screened_rank_baselines',24,24*16),
        ('screened_rank_tolerance_scalars',24,24*8),
        ('retained_gate_development_losses',241,241*16),
        ('two_sample_permutations',2,2*16),
    ]
    U=sum(x[1] for x in distinct_rows); pack=sum(x[2] for x in distinct_rows)
    assert U==11579 and pack==9336208
    assert U>8192 and U<12288 and pack<96*1024**2
    max_array=48*6*8
    header=41+5+len(str(max_array))+(2+1+len(str(48))+len(str(6)))
    pair=509+header+len(str(pack))+2*len(str(U))
    admission=U*pair
    assert header==56 and pair==582 and admission<16*1024**2
    snapshot_metadata=S*STATE.size + A*136 + (2*N-3)*(16*1024) + sum(x['nonstate_nontyped_bytes'] for x in terminals.values())
    # Ordinary JSON record allowances are shape bounds derived in METADATA_AND_PREMISES.md.
    call_intents=N*4096
    call_receipts=N*12288
    name_q=82
    registry=25+(N-1)+N*(102+name_q+len(str(N)))
    stage_count=6
    stage_registry=25+(stage_count-1)+stage_count*(102+name_q+1)
    stage_intents=stage_count*4096
    stage_receipts=83*N+2048*stage_count
    completion=150*N+8192
    cohort=256*1024
    plan=64*1024
    format_bytes=16*1024
    terms=dict(snapshot_metadata=snapshot_metadata,closed_call_intents=call_intents,
        call_receipts=call_receipts,registry=registry,stage_registry=stage_registry,
        closed_stage_intents=stage_intents,stage_receipts=stage_receipts,
        completion=completion,cohort_identity=cohort,optional_plan=plan,
        pool_FORMAT=format_bytes,pool_pack=pack,pool_admissions=admission)
    retained=sum(terms.values())
    max_replaced_target=max(registry,stage_registry,4096)
    peak=retained+max_replaced_target+8192
    assert retained<256*1024**2 and peak<256*1024**2
    assert registry<8*1024**2 and completion<8*1024**2
    assert 83*772+2048 <512*1024
    # Coarse read envelopes with explicit bound on non-append public operations.
    extra_full_ops=10000
    old_visit_pairs=N*(N+1)//2
    single_scan_equivalent_upper=(N+extra_full_ops+2)*retained
    # Native scalar range proof uses intentionally generous source-expression bounds.
    scalar_lemma=dict(P_lt=600,A_lt=10000,epoch_lt=1000000,evaluate_lt=100000,
        copy_lt=100000,proposal_lt=1000000,rank_cached_lt=1000000,
        rank_fallback_lt=10000000,screened_event_bound_lt=100000000,
        natural_accumulated_work_lt=10**15,default_caller_cap_equals=10**15,ordinary_counter_decimal_allowance=32,
        extra_public_operations_bound=extra_full_ops)
    result=dict(task_id='R04-E05-PAYLOAD-THEORY-02',version=2,status='conditional_source_payload_bound',
        source_manifest_sha256=expected_manifest,nonterminal_abstract_schemas=nonterminal,
        terminal_abstract_schemas=terminals,max_nonterminal_residual_bytes=max_residual,
        state_envelope_bytes_h20=state(20).size+21,state_envelope_bytes_h48=STATE.size+21,
        procedure_census=census,calls=N,stages=stage_count,full_state_occurrences=S,
        auxiliary_references=A,logical_references=refs,maximum_reachable_snapshot_refs=163,
        scalar_correction=dict(source='numerics.py:591-598; engine.py:263-300,345-352; object_pool.py:713-739',
            rank_events_upper=24,distinct_scalar_objects_upper=24,scalar_bytes_each=8,
            rank_return_occurrences=24,fit_terminal_occurrences=24,scalar_node_bytes=130,
            extra_retained_loss_objects=0,incidental_scalar_equality_assumed=False),
        distinct_object_census=[dict(category=k,objects=u,raw_bytes=b) for k,u,b in distinct_rows],
        distinct_objects_upper=U,pack_bytes_upper=pack,maximum_array_bytes=max_array,
        object_header_bytes_upper=header,admission_pair_bytes_upper=pair,admission_log_bytes_upper=admission,
        retained_terms=terms,retained_bytes_upper=retained,
        max_old_atomic_target_upper=max_replaced_target,precheck_margin_bytes=8192,
        successful_peak_and_prechecks_bytes_upper=peak,
        logical_file_count_with_optional_plan=4*N+2*stage_count+9,
        extra_public_operations_bound=extra_full_ops,append_record_visits_upper=old_visit_pairs,
        single_scan_equivalent_read_upper=single_scan_equivalent_upper,
        read_limitations='Not all syscall/hash/serialization reads; exact history sum is sequence-dependent. Extra-operation allowance must be bound by the future harness. No wall-time inference.',
        scalar_length_lemma=scalar_lemma,
        default_object_capacity_certified=False,default_object_exhaustion_proved=False,
        proposed_reviewed_object_capacity=12288,proposed_journal_logical_bytes=256*1024**2,
        wrapper_reserve_proposal_bytes=64*1024**2,combined_proposed_ceiling_bytes=320*1024**2,
        current_execution_admitted=False,new_target_imports=0,new_numerical_array_calls=0,
        scope='Successful one-seed natural full pipeline; failure and future supervisor bytes are separately scoped.',
        wall_seconds=time.perf_counter()-started)
    (OUT/'BOUNDS_v2.json').write_text(json.dumps(result,indent=2)+'\n')
    receipt=dict(status='passed',source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                 wall_seconds=time.perf_counter()-started,cumulative_scalar_seconds=PRIOR_SCALAR_SECONDS+time.perf_counter()-started,
                 prior_scalar_seconds=PRIOR_SCALAR_SECONDS,
                 result_sha256=hashlib.sha256((OUT/'BOUNDS_v2.json').read_bytes()).hexdigest(),
                 target_imports=0,learner_numeric_tests=0)
    assert receipt['cumulative_scalar_seconds']<30
    (RUN/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ['calls','full_state_occurrences','auxiliary_references','logical_references','distinct_objects_upper','pack_bytes_upper','admission_log_bytes_upper','retained_bytes_upper','successful_peak_and_prechecks_bytes_upper','max_nonterminal_residual_bytes']},indent=2))
except BaseException as exc:
    receipt=dict(status='failed_preserved',source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                 wall_seconds=time.perf_counter()-started,cumulative_scalar_seconds=PRIOR_SCALAR_SECONDS+time.perf_counter()-started,
                 prior_scalar_seconds=PRIOR_SCALAR_SECONDS,error_type=type(exc).__name__,error=str(exc),
                 traceback=traceback.format_exc(),target_imports=0,learner_numeric_tests=0)
    (RUN/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    raise
