"""Prospective, read-only scientific evidence reconstruction.

This module does not mint grants, certify processes, load a Journal, or run a
model. Admission is a trusted *external auditor input*, never bundle metadata.
The normalized bridge requires raw checkpoint losses and correctness witnesses
that the frozen synthetic engine does not emit. Its current roots cannot pass.
Numerical execution/proposal/ranking correctness remains a separate source-bound
operation-trace audit obligation, explicitly required in admission below.
"""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import struct

import numpy as np

from frozen_costs import Costs

SCHEMA = 'scientific-evidence-v2'
SEEDS = tuple(range(20114300, 20114304))
ARMS = ('candidate', 'screened', 'scratch')
ENDS = (20, 40, 60, 80, 100, 120)
T975_DF3 = 3.182446305284263
PROTOCOL = '869bcd6cb4f8f22217dbfefd9a322d3c8424cccbadf12fab5b85a340903f536e'
COSTS_SHA256 = '9d9937ad65040445759157437625d884444642223420253ca3df269ecae342b3'
CONFIG = dict(epochs=120, batch=128, lr=.003, schedule='constant', clip=5.,
              min_width=4, max_width=48, initial_width=8, probation=2,
              growth_margin=.002, se_multiplier=.5, deletion_tolerance=.002,
              width_penalty=.001, screened_keep=1)
SHAPE = dict(d=36, c=6, n=3102, g=662, v=671)
DOMAIN = b'R04-E04-TYPED-ARRAY-v2\0'


class Rejected(ValueError):
    """Evidence stays audit-only; no accepted metrics escape this exception."""


def require(condition, message):
    if not condition:
        raise Rejected(message)


def canonical(value):
    try:
        return json.dumps(value, sort_keys=True, separators=(',', ':'),
                          allow_nan=False).encode('utf-8')
    except (TypeError, ValueError, OverflowError) as exc:
        raise Rejected('noncanonical/nonfinite JSON metadata') from exc


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def same(left, right):
    """JSON equality that does not equate True, 1, and 1.0."""
    return canonical(left) == canonical(right)


def hex_digest(value):
    return type(value) is str and len(value)==64 and all(c in '0123456789abcdef' for c in value)


def integer(value, minimum=0):
    require(type(value) is int and minimum <= value <= 2**63 - 1,
            'invalid integer or Boolean masquerading as integer')
    return value


def _record(value, required, label, optional=()):
    """Exact JSON-object guard; unsupported scalar summaries are rejected."""
    require(type(value) is dict, label+' must be a JSON object')
    require(all(type(k) is str for k in value), label+' has a non-string key')
    required=set(required);allowed=required|set(optional)
    require(required <= set(value) <= allowed,
            label+' has missing or unsupported fields')
    return value


def _list(value, label):
    require(type(value) is list, label+' must be a JSON array')
    return value


def _text(value,label):
    require(type(value) is str and bool(value),label+' must be a nonempty string')


def _ref_schema(value,label):
    _record(value,('id','dtype','shape','nbytes'),label)
    _text(value['id'],label+'.id');_text(value['dtype'],label+'.dtype')
    for dimension in _list(value['shape'],label+'.shape'): integer(dimension)
    integer(value['nbytes'])


def _state_schema(value,label):
    _record(value,('p','m','v','age','ids','born','step','next_id'),label)
    for group in ('p','m','v','age'):
        _record(value[group],('w','b','v','c'),label+'.'+group)
        for key in ('w','b','v','c'): _ref_schema(value[group][key],label+'.'+group+'.'+key)
    for key in ('ids','born'): _ref_schema(value[key],label+'.'+key)
    integer(value['step']);integer(value['next_id'])


def _stream_schema(value,label):
    _record(value,('epoch','indices'),label);integer(value['epoch'])
    _ref_schema(value['indices'],label+'.indices')


def _calls_schema(values,label):
    fields={
        'initialization_input_validation':('width',),
        'epoch_stream':('epoch','stream_id'), 'checkpoint':('epoch','width'),
        'opportunity_decision':('end_epoch','width'),
        'residual_svd_qr_proposal':('width','amount'), 'all_row_deletion_norms':('width',),
        'growth_copy':('source_width','target_width'),
        'deletion_copy':('source_width','target_width'),
        'continuation_copy':('source_width','target_width'),
        'candidate_final_gate':('width',), 'paired_selection':('widths',),
        'screened_decision':('end_epoch','width'),
        'cached_ranking_and_possible_fallback':('width','eligible','fallback'),
        'structural_midpoint_gate':('width',), 'screening_sort':('alternatives',),
        'screened_full_selector':('widths',),
        'restore_and_development':('width','selected_epoch'), 'complete':(),
        'stream':('epoch','stream_id'), 'continuation_development':('width',),
        'remove':('index','source_width','target_width'),
        'immediate':('index','width'), 'recovered':('index','width'),
        'endpoint_bookkeeping':('width',),
    }
    for index,call in enumerate(_list(values,label)):
        here=label+'['+str(index)+']'
        require(type(call) is dict,here+' must be a JSON object')
        category=call.get('category');_text(category,here+'.category')
        if (category.startswith('train_') or category=='continuation_epoch' or
                category.startswith('unit_') and category.endswith('_recovery_epoch')):
            expected=('epoch','width','learning_rate','stream_id')
        else:
            require(category in fields,here+' has an unsupported operation category')
            expected=fields[category]
        _record(call,('category','cost')+expected,here)
        integer(call['cost'])
        for key in expected:
            if key=='stream_id': _text(call[key],here+'.'+key)
            elif key=='fallback': require(type(call[key]) is bool,here+'.fallback must be Boolean')
            elif key=='learning_rate':
                require(type(call[key]) is float and math.isfinite(call[key]),here+'.learning_rate must be a finite float')
            elif key=='widths':
                for width in _list(call[key],here+'.widths'): integer(width,1)
            else: integer(call[key])


def _event_schema(event,arm,label):
    fields=('end_epoch','before_state','branches','selected_order','eligible_count')
    fields += ('admitted',) if arm=='candidate' else ('ranked_ids','fallback','survivor_order')
    _record(event,fields,label);integer(event['end_epoch']);integer(event['selected_order']);integer(event['eligible_count'])
    _state_schema(event['before_state'],label+'.before_state')
    if arm=='candidate': require(type(event['admitted']) is bool,label+'.admitted must be Boolean')
    else:
        require(type(event['fallback']) is bool,label+'.fallback must be Boolean')
        for identity in _list(event['ranked_ids'],label+'.ranked_ids'): integer(identity)
        if event['survivor_order'] is not None: integer(event['survivor_order'])
    for index,branch in enumerate(_list(event['branches'],label+'.branches')):
        here=label+'.branches['+str(index)+']'
        fields=('kind','initial_state','final_state','losses')
        if arm=='screened': fields+=('midpoint_state','midpoint_losses')
        _record(branch,fields,here);_text(branch['kind'],here+'.kind')
        _state_schema(branch['initial_state'],here+'.initial_state')
        if branch['final_state'] is not None: _state_schema(branch['final_state'],here+'.final_state')
        if branch['losses'] is not None: _ref_schema(branch['losses'],here+'.losses')
        if arm=='candidate':
            require(branch['final_state'] is not None and branch['losses'] is not None,
                    here+' candidate final witnesses cannot be null')
        else:
            _state_schema(branch['midpoint_state'],here+'.midpoint_state')
            if branch['midpoint_losses'] is not None: _ref_schema(branch['midpoint_losses'],here+'.midpoint_losses')


def _observation_schema(value,label):
    _record(value,('root_id','exit_code','reaped','poisoned','open_calls','failed_calls','complete'),label)
    _text(value['root_id'],label+'.root_id')
    require(type(value['exit_code']) is int,label+'.exit_code must be an integer')
    for key in ('reaped','poisoned','complete'): require(type(value[key]) is bool,label+'.'+key+' must be Boolean')
    for key in ('open_calls','failed_calls'):
        for item in _list(value[key],label+'.'+key): _text(item,label+'.'+key+' item')


def validate_normalized_schema(bundle,admission):
    """Reject malformed containers and every unsupported normalized field.

    Original Journal scalar summaries must first be reconciled by the read-only
    bridge. They are deliberately absent here; adding ce/accuracy/work/delta or
    other summary fields at any normalized level is a rejection, not an ignored
    projection. This function performs structural checks only, not acceptance.
    """
    bindings=('root_id','source_sha256','data_sha256','protocol_sha256','costs_sha256','config_sha256')
    _record(bundle,('schema','kind')+bindings+('shape','seeds','execution','fits','utilities',
        'cohort_receipt','prior_attempts','partition_row_order_sha256','metric_bindings'),'bundle')
    for key in ('schema','kind')+bindings: _text(bundle[key],'bundle.'+key)
    _record(bundle['shape'],('d','c','n','g','v'),'bundle.shape')
    for size in bundle['shape'].values(): integer(size,1)
    for seed in _list(bundle['seeds'],'bundle.seeds'): integer(seed)
    _observation_schema(bundle['execution'],'bundle.execution')
    _record(bundle['partition_row_order_sha256'],('fit','gate','development'),'bundle.partition_row_order_sha256')
    for value in bundle['partition_row_order_sha256'].values(): _text(value,'partition row hash')
    for index,fit in enumerate(_list(bundle['fits'],'bundle.fits')):
        label='bundle.fits['+str(index)+']'
        _record(fit,('arm','seed','initial_state','terminal_state','terminal_epoch','checkpoints',
            'selected_epoch','selected_state','development','events','calls','streams'),label)
        require(type(fit['arm']) is str and fit['arm'] in ARMS,label+'.arm is unsupported');integer(fit['seed'])
        for key in ('initial_state','terminal_state','selected_state'): _state_schema(fit[key],label+'.'+key)
        integer(fit['terminal_epoch']);integer(fit['selected_epoch'])
        for j,cp in enumerate(_list(fit['checkpoints'],label+'.checkpoints')):
            here=label+'.checkpoints['+str(j)+']'
            _record(cp,('epoch','state','gate_losses','gate_correct'),here);integer(cp['epoch'])
            _state_schema(cp['state'],here+'.state')
            for key in ('gate_losses','gate_correct'): _ref_schema(cp[key],here+'.'+key)
        _record(fit['development'],('losses','correct'),label+'.development')
        for key in ('losses','correct'): _ref_schema(fit['development'][key],label+'.development.'+key)
        for j,event in enumerate(_list(fit['events'],label+'.events')):
            require(fit['arm']!='scratch',label+' scratch may not have structural events')
            _event_schema(event,fit['arm'],label+'.events['+str(j)+']')
        for j,stream in enumerate(_list(fit['streams'],label+'.streams')): _stream_schema(stream,label+'.streams['+str(j)+']')
        _calls_schema(fit['calls'],label+'.calls')
    for index,utility in enumerate(_list(bundle['utilities'],'bundle.utilities')):
        label='bundle.utilities['+str(index)+']'
        _record(utility,('arm','seed','selected_state','streams','continuation','units','calls'),label)
        require(type(utility['arm']) is str and utility['arm'] in ('candidate','scratch'),label+'.arm is unsupported')
        integer(utility['seed']);_state_schema(utility['selected_state'],label+'.selected_state')
        for j,stream in enumerate(_list(utility['streams'],label+'.streams')): _stream_schema(stream,label+'.streams['+str(j)+']')
        cont=_record(utility['continuation'],('initial_state','states','losses'),label+'.continuation')
        _state_schema(cont['initial_state'],label+'.continuation.initial_state')
        for j,state in enumerate(_list(cont['states'],label+'.continuation.states')): _state_schema(state,label+'.continuation.states['+str(j)+']')
        _ref_schema(cont['losses'],label+'.continuation.losses')
        for j,unit in enumerate(_list(utility['units'],label+'.units')):
            here=label+'.units['+str(j)+']'
            _record(unit,('id','born','initial_state','states','immediate_losses','recovered_losses'),here)
            integer(unit['id']);integer(unit['born']);_state_schema(unit['initial_state'],here+'.initial_state')
            for k,state in enumerate(_list(unit['states'],here+'.states')): _state_schema(state,here+'.states['+str(k)+']')
            for key in ('immediate_losses','recovered_losses'): _ref_schema(unit[key],here+'.'+key)
        _calls_schema(utility['calls'],label+'.calls')
    _record(bundle['cohort_receipt'],('category','cost','fit_count','utility_count'),'bundle.cohort_receipt')
    _text(bundle['cohort_receipt']['category'],'cohort receipt category')
    for key in ('cost','fit_count','utility_count'): integer(bundle['cohort_receipt'][key])
    for index,attempt in enumerate(_list(bundle['prior_attempts'],'bundle.prior_attempts')):
        label='bundle.prior_attempts['+str(index)+']';_record(attempt,('attempt_id','receipts'),label)
        _text(attempt['attempt_id'],label+'.attempt_id')
        for j,receipt in enumerate(_list(attempt['receipts'],label+'.receipts')):
            here=label+'.receipts['+str(j)+']';_record(receipt,('receipt_id','completed_proxy','reserved_proxy','status'),here)
            for key in ('receipt_id','status'): _text(receipt[key],here+'.'+key)
            integer(receipt['completed_proxy']);integer(receipt['reserved_proxy'])
    for index,item in enumerate(_list(bundle['metric_bindings'],'bundle.metric_bindings')):
        label='bundle.metric_bindings['+str(index)+']'
        _record(item,('path','member','state_sha256','partition','row_order_sha256','kind'),label)
        for key,value in item.items(): _text(value,label+'.'+key)
    _record(admission,bindings+('purpose','trusted_external_audit','source_bound_operation_trace_audit',
        'bundle_sha256','numpy_version','partition_row_order_sha256','postexit_observation',
        'receipt_inventory_sha256','prior_attempt_inventory_sha256','metric_inventory_sha256',
        'member_inventory','max_raw_bytes'),'admission',('software_fixture_only','external_authority'))
    for key in bindings+('purpose','bundle_sha256','numpy_version','receipt_inventory_sha256',
            'prior_attempt_inventory_sha256','metric_inventory_sha256'): _text(admission[key],'admission.'+key)
    for key in ('trusted_external_audit','source_bound_operation_trace_audit','software_fixture_only','external_authority'):
        if key in admission: require(type(admission[key]) is bool,'admission.'+key+' must be Boolean')
    _observation_schema(admission['postexit_observation'],'admission.postexit_observation')
    _record(admission['partition_row_order_sha256'],('fit','gate','development'),'admission.partition_row_order_sha256')
    for value in admission['partition_row_order_sha256'].values(): _text(value,'admission partition row hash')
    inventory=admission['member_inventory']
    require(type(inventory) is dict,'admission.member_inventory must be a JSON object')
    for identity,reference in inventory.items():
        _text(identity,'admitted member identity');_ref_schema(reference,'admitted member '+identity)
        require(identity==reference['id'],'admitted member key/reference mismatch')
    integer(admission['max_raw_bytes'],1)


def paired_interval(values):
    require(type(values) in (list, tuple) and len(values) == 4,
            'paired inference requires exactly four seed differences')
    require(all(type(x) in (int, float) and math.isfinite(x) for x in values),
            'nonfinite paired difference')
    try:
        mean = math.fsum(values) / 4
        variance = math.fsum((x - mean)**2 for x in values) / 3
        half = T975_DF3 * math.sqrt(variance) / 2
    except (OverflowError,ValueError) as exc:
        raise Rejected('nonfinite paired interval arithmetic') from exc
    require(all(math.isfinite(x) for x in (mean,variance,half,mean-half,mean+half)),
            'nonfinite paired interval arithmetic')
    return dict(n=4, df=3, mean=mean, lower=mean-half, upper=mean+half,
                confidence=.95, method='paired two-sided Student-t')


def decision_flags(d, q, candidate_cost, scratch_cost, screened_cost,
                   candidate_parameters, screened_parameters, both_edits):
    """Pure fixed-protocol decision algebra; integer cross-products for costs."""
    for x in (candidate_cost, scratch_cost, screened_cost):
        integer(x, 1)
    for interval in (d,q):
        require(all(type(interval.get(key)) in (int,float) and math.isfinite(interval[key])
                    for key in ('lower','upper')),'invalid interval endpoints')
        require(interval['lower']<=interval['upper'],'reversed interval endpoints')
    integer(candidate_parameters,1);integer(screened_parameters,1);integer(both_edits)
    require(both_edits<=4,'edit-use count is not a four-seed denominator')
    ordinary = 20 * candidate_cost <= 23 * scratch_cost
    scratch_cost_ok = 20 * scratch_cost <= 17 * candidate_cost
    feasibility_parts = dict(quality=d['upper'] <= .005,
        candidate_scratch_cost=ordinary,
        allocated_size=candidate_parameters <= screened_parameters,
        both_edit_trajectories=both_edits >= 2,
        candidate_screened_cost=candidate_cost < screened_cost)
    feasible = all(feasibility_parts.values())
    return dict(feasibility=feasible, feasibility_components=feasibility_parts,
        useful_dynamic_route=q['lower'] > .005 and ordinary,
        scratch_margin_noninferiority_cost_route=q['upper'] <= .005 and scratch_cost_ok,
        candidate_rollout_closed=not feasible,
        candidate_over_scratch=candidate_cost / scratch_cost,
        scratch_over_candidate=scratch_cost / candidate_cost,
        candidate_over_screened=candidate_cost / screened_cost)


class Reader:
    def __init__(self, read_member, inventory, byte_limit):
        self.read_member = read_member
        self.inventory = inventory
        self.byte_limit = integer(byte_limit, 1)
        self.bytes = 0
        self.cache = {}

    def array(self, ref, dtype, shape):
        require(type(ref) is dict and set(ref) == {'id', 'dtype', 'shape', 'nbytes'},
                'invalid typed member reference')
        require(ref['dtype'] == dtype and ref['shape'] == list(shape),
                'raw member shape/dtype mismatch')
        require(dtype in ('<f8', '<i8', '|b1'), 'unsupported scientific dtype')
        for dim in ref['shape']:
            integer(dim)
        size = math.prod(shape) * (1 if dtype=='|b1' else 8)
        require(type(ref['nbytes']) is int and ref['nbytes'] == size,
                'raw member byte count mismatch')
        identity = ref['id']
        require(type(identity) is str and len(identity) == 64 and
                all(c in '0123456789abcdef' for c in identity), 'invalid member identity')
        require(same(self.inventory.get(identity), ref), 'member not in independent admitted inventory')
        if identity not in self.cache:
            raw = self.read_member(ref)
            require(type(raw) is bytes and len(raw) == size, 'missing/truncated raw member')
            self.bytes += size
            require(self.bytes <= self.byte_limit, 'admitted raw byte bound exceeded')
            header = canonical(dict(dtype=dtype, shape=list(shape), order='C', nbytes=size))
            observed = hashlib.sha256(DOMAIN + struct.pack('>Q', len(header)) + header + raw).hexdigest()
            require(observed == identity, 'fresh raw member identity mismatch')
            if dtype=='|b1':
                require(all(x in (0,1) for x in raw),'noncanonical raw Boolean correctness byte')
                values=tuple(bool(x) for x in raw)
            else:
                values = tuple(x[0] for x in struct.iter_unpack('<d' if dtype == '<f8' else '<q', raw))
            if dtype == '<f8':
                require(all(math.isfinite(x) for x in values), 'nonfinite raw scientific array')
            self.cache[identity] = values
        return self.cache[identity]

    def losses(self, ref, rows):
        values = self.array(ref, '<f8', (rows,))
        require(all(x >= 0 for x in values), 'negative cross-entropy loss')
        result = float(np.asarray(values, dtype=np.float64).mean())
        require(math.isfinite(result),'nonfinite cross-entropy reduction')
        return result

    def accuracy(self, ref, rows):
        require(type(ref) is dict and ref.get('dtype') in ('|b1','<i8'),
                'correctness witness must be canonical Boolean or int64')
        values = self.array(ref, ref['dtype'], (rows,))
        require(all(x in (0, 1) for x in values), 'correctness witness is not binary')
        return float(np.asarray(values, dtype=np.int64).mean())

    def state(self, state):
        require(type(state) is dict and set(state) == {'p', 'm', 'v', 'age', 'ids', 'born', 'step', 'next_id'},
                'full optimizer/state members required')
        require(type(state['ids']) is dict and type(state['ids'].get('shape')) is list and
                len(state['ids']['shape']) == 1, 'invalid physical ID shape')
        h = integer(state['ids']['shape'][0], 1)
        require(h <= 48, 'width exceeds frozen maximum')
        step = integer(state['step']); next_id = integer(state['next_id'])
        geometry = dict(w=(36, h), b=(h,), v=(h, 6), c=(6,))
        for group in ('p', 'm', 'v', 'age'):
            require(type(state[group]) is dict and set(state[group]) == set(geometry),
                    'missing optimizer coordinate member')
            for key, shape in geometry.items():
                values = self.array(state[group][key], '<i8' if group == 'age' else '<f8', shape)
                if group == 'age':
                    require(all(0 <= x <= step for x in values), 'invalid optimizer coordinate age')
                elif group == 'v':
                    require(all(x >= 0 for x in values), 'negative Adam second moment')
        ids = self.array(state['ids'], '<i8', (h,))
        born = self.array(state['born'], '<i8', (h,))
        require(len(set(ids)) == h and all(x >= 0 for x in ids) and next_id > max(ids),
                'invalid persistent physical IDs')
        require(all(0 <= x <= 24 for x in born), 'invalid physical birth clock')
        return h, ids, born

    def stream(self, stream, epoch, seed):
        require(set(stream) == {'epoch', 'indices'} and type(stream['epoch']) is int and stream['epoch'] == epoch,
                'absolute stream epoch mismatch')
        values = self.array(stream['indices'], '<i8', (3102,))
        require(set(values) == set(range(3102)), 'stream is not a full fit-row permutation')
        expected = np.random.default_rng(np.random.SeedSequence([seed, 2, epoch])).permutation(3102)
        require(values == tuple(int(x) for x in expected), 'absolute seed/epoch stream differs from frozen generator')
        return stream['indices']['id']

    def transition(self, before, after, epochs=1):
        h, ids, born = self.state(before)
        hp, ids2, born2 = self.state(after)
        require((h, ids, born, before['next_id']) == (hp, ids2, born2, after['next_id']),
                'training changed physical identity/geometry')
        delta = epochs * 25  # ceil(3102/128), including the final 30-row minibatch.
        require(after['step'] == before['step'] + delta, 'wrong complete training epoch count')
        for key, shape in dict(w=(36,h), b=(h,), v=(h,6), c=(6,)).items():
            old = self.array(before['age'][key], '<i8', shape)
            new = self.array(after['age'][key], '<i8', shape)
            require(all(b == a + delta for a,b in zip(old,new)), 'optimizer ages did not follow epochs')

    def edit(self, before, after, kind, event):
        h, ids, born = self.state(before)
        hp, ids2, born2 = self.state(after)
        require(after['step'] == before['step'], 'copy/edit changed global step')
        if kind == 'continue':
            require(same(before,after), 'continuation must copy the complete selected state')
            return
        if kind == 'delete':
            require(hp < h and after['next_id'] == before['next_id'], 'invalid deletion geometry/next ID')
            keep = [i for i,x in enumerate(ids) if x in ids2]
            require(tuple(ids[i] for i in keep) == ids2 and tuple(born[i] for i in keep) == born2,
                    'deletion changed or reordered survivor identities')
        elif kind == 'grow':
            k = hp-h
            require(k > 0 and ids2 == ids + tuple(range(before['next_id'], before['next_id']+k)) and
                    born2 == born + (event,)*k and after['next_id'] == before['next_id']+k,
                    'growth identity/birth lineage mismatch')
            keep = list(range(h))
        else:
            raise Rejected('unknown structural branch')
        for group in ('p','m','v','age'):
            dtype = '<i8' if group == 'age' else '<f8'
            for key in ('w','b','v','c'):
                oldshape = dict(w=(36,h),b=(h,),v=(h,6),c=(6,))[key]
                newshape = dict(w=(36,hp),b=(hp,),v=(hp,6),c=(6,))[key]
                old = self.array(before[group][key],dtype,oldshape)
                new = self.array(after[group][key],dtype,newshape)
                if key == 'c':
                    require(old == new, 'edit changed output-bias optimizer state')
                elif kind == 'delete':
                    wanted = (tuple(old[r*h+i] for r in range(36) for i in keep) if key == 'w'
                              else tuple(old[i*6+c] for i in keep for c in range(6)) if key == 'v'
                              else tuple(old[i] for i in keep))
                    require(new == wanted, 'physical deletion failed to preserve full optimizer slices')
                else:
                    retained = (tuple(new[r*hp+i] for r in range(36) for i in range(h)) if key == 'w'
                                else new[:h*6] if key == 'v' else new[:h])
                    require(retained == old, 'growth changed retained optimizer coordinates')
                    extra = (tuple(new[r*hp+i] for r in range(36) for i in range(h,hp)) if key == 'w'
                             else new[h*6:] if key == 'v' else new[h:])
                    if not (group == 'p' and key == 'v'):
                        require(all(x == 0 for x in extra), 'new optimizer/incoming coordinates must start at zero')


def _op(category, cost, **metadata):
    return dict(category=category, cost=cost, **metadata)


def _width(state):
    return state['ids']['shape'][0]


def derive_fit_calls(fit):
    """Source-derived call grammar; events carry raw branch witnesses, not costs."""
    cost = Costs(); calls = []; h = _width(fit['initial_state']); largest = h
    def add(category, charge, **kw):
        calls.append(_op(category, charge, **kw))
    def stream(epoch):
        add('epoch_stream',cost.stream(),epoch=epoch,
            stream_id=fit['streams'][epoch]['indices']['id'])
    def train(branch, epoch, width):
        add('train_'+branch,cost.epoch(width),epoch=epoch,width=width,
            learning_rate=.003,stream_id=fit['streams'][epoch]['indices']['id'])
    def checkpoint(epoch):
        add('checkpoint',cost.checkpoint(h),epoch=epoch,width=h)
    add('initialization_input_validation',cost.init(h),width=h)
    checkpoint(0); events = {e['end_epoch']:e for e in fit['events']}
    epoch = 0; extra_used = 0
    while epoch < 120:
        end = epoch+2
        special = (fit['arm'] == 'candidate' and end in ENDS or
                   fit['arm'] == 'screened' and end % 5 == 0)
        if not special:
            stream(epoch); train('ordinary',epoch,h); epoch += 1
        else:
            e = events[end]
            require(_width(e['before_state']) == h, 'event width differs from prior selected path')
            if fit['arm'] == 'candidate':
                add('opportunity_decision',cost.decision(h),end_epoch=end,width=h)
                extra_used += cost.decision(h)
                kind = 'grow' if ENDS.index(end)%2 == 0 else 'delete'
                hp = h + min(4,5,48-h) if kind == 'grow' else h-1
                # Eligibility and legal/admission arithmetic are checked by _fit.
                if not e['admitted']:
                    for ep in (end-2,end-1):
                        stream(ep); train('ordinary_after_refusal',ep,h)
                else:
                    add('residual_svd_qr_proposal' if kind == 'grow' else 'all_row_deletion_norms',
                        cost.proposal(h,hp-h) if kind == 'grow' else cost.norm(h),width=h,
                        **({'amount':hp-h} if kind == 'grow' else {}))
                    add('growth_copy' if kind == 'grow' else 'deletion_copy',cost.copy_state(h,hp),source_width=h,target_width=hp)
                    add('continuation_copy',cost.copy_state(h,h),source_width=h,target_width=h)
                    for ep in (end-2,end-1): stream(ep)
                    for branch,width in [('continue',h),(kind,hp)]:
                        for ep in (end-2,end-1): train(branch,ep,width)
                    for width in (h,hp): add('candidate_final_gate',cost.gate(width),width=width)
                    add('paired_selection',cost.selection_pair(h,hp),widths=[h,hp])
                    extra_used += cost.contest_extra(h,hp,kind)
                    h = _width(e['branches'][e['selected_order']]['final_state'])
            else:
                add('screened_decision',cost.decision(h),end_epoch=end,width=h)
                add('continuation_copy',cost.copy_state(h,h),source_width=h,target_width=h)
                grows = sorted({min(k,5,48-h) for k in (4,8)}-{0})
                if grows:
                    add('residual_svd_qr_proposal',cost.proposal(h,max(grows)),width=h,amount=max(grows))
                    for k in grows: add('growth_copy',cost.copy_state(h,h+k),source_width=h,target_width=h+k)
                eligible = e['eligible_count']
                if h > 4:
                    add('cached_ranking_and_possible_fallback',cost.rank_cached(h,eligible)+(cost.rank_fallback(h,eligible) if e['fallback'] else 0),width=h,eligible=eligible,fallback=e['fallback'])
                    for k in sorted({min(k,eligible,h-4) for k in (1,4)}-{0}):
                        add('deletion_copy',cost.copy_state(h,h-k),source_width=h,target_width=h-k)
                for ep in (end-2,end-1): stream(ep)
                for order,b in enumerate(e['branches']):
                    width = _width(b['initial_state']);train(b['kind'],end-2,width)
                    if order: add('structural_midpoint_gate',cost.gate(width),width=width)
                add('screening_sort',cost.screen_sort(len(e['branches'])-1),alternatives=len(e['branches'])-1)
                survivors = [0] + ([] if e['survivor_order'] is None else [e['survivor_order']])
                widths = []
                for order in survivors:
                    b=e['branches'][order];width=_width(b['initial_state']);widths.append(width)
                    train(b['kind'],end-1,width);add('candidate_final_gate',cost.gate(width),width=width)
                add('screened_full_selector',cost.selection_screened(widths),widths=widths)
                h = _width(e['branches'][e['selected_order']]['final_state'])
            epoch=end
        if epoch%5 == 0:
            checkpoint(epoch);largest=max(largest,h)
    selected_width = _width(fit['selected_state'])
    add('restore_and_development',cost.output(selected_width),width=selected_width,selected_epoch=fit['selected_epoch'])
    add('complete',0)
    return calls


def derive_utility_calls(utility):
    c=Costs();h=_width(utility['selected_state']);calls=[]
    def add(category,charge,**kw): calls.append(_op(category,charge,**kw))
    for e,s in zip((120,121),utility['streams']):
        add('stream',c.stream(),epoch=e,stream_id=s['indices']['id'])
    add('continuation_copy',c.copy_state(h,h),source_width=h,target_width=h)
    def train(label,width):
        for e,s in zip((120,121),utility['streams']):
            add(label,c.epoch(width),epoch=e,width=width,learning_rate=.003,stream_id=s['indices']['id'])
    train('continuation_epoch',h)
    add('continuation_development',c.evaluate(h,671,False),width=h)
    for j in range(h):
        add('remove',c.copy_state(h,h-1),index=j,source_width=h,target_width=h-1)
        add('immediate',c.evaluate(h-1,671,False),index=j,width=h-1)
        train('unit_'+str(j)+'_recovery_epoch',h-1)
        add('recovered',c.evaluate(h-1,671,False),index=j,width=h-1)
    add('endpoint_bookkeeping',c.utility_bookkeeping(h),width=h)
    add('complete',0)
    return calls


def _selector(reader, branches, orders, screened=False):
    base=np.asarray(reader.array(branches[0]['losses'],'<f8',(662,)),dtype=np.float64);eligible=[]
    for order in orders:
        b=branches[order];vec=np.asarray(reader.array(b['losses'],'<f8',(662,)),dtype=np.float64)
        gain=base-vec;mean=float(gain.mean());se=float(gain.std(ddof=1)/np.sqrt(len(gain)))
        require(math.isfinite(mean) and math.isfinite(se), 'nonfinite paired selector arithmetic')
        good=order==0
        if b['kind']=='grow': good=mean>.002+.5*se
        if b['kind']=='delete': good=-mean<=.002
        if good:
            eligible.append((float(vec.mean())+.001*_width(b['final_state']),_width(b['final_state']),order))
    require(bool(eligible),'missing continuation selector row')
    return min(eligible)[2]


def _fit(reader,fit):
    arm=fit['arm'];seed=fit['seed'];c=Costs()
    h0,ids0,born0=reader.state(fit['initial_state'])
    require(4<=h0<=48 and (arm=='scratch' or h0==8),'frozen initial width violated')
    require(fit['initial_state']['step']==0 and ids0==tuple(range(h0)) and born0==(0,)*h0 and
            fit['initial_state']['next_id']==h0,'fresh initialization identity violated')
    for group in ('m','v'):
        for key,shape in dict(w=(36,h0),b=(h0,),v=(h0,6),c=(6,)).items():
            require(all(x==0 for x in reader.array(fit['initial_state'][group][key],'<f8',shape)),
                    'fresh initialization retained nonzero optimizer moments')
    require(type(fit['terminal_epoch']) is int and fit['terminal_epoch']==120,'truncated fitting horizon')
    integer(fit['selected_epoch'])
    require(len(fit['streams'])==120,'missing/extra absolute fit streams')
    for e,s in enumerate(fit['streams']): reader.stream(s,e,seed)
    require(same([x['epoch'] for x in fit['checkpoints']],list(range(0,121,5))),
            'incomplete/duplicate/reordered checkpoint inventory')
    require(same(fit['checkpoints'][0]['state'],fit['initial_state']),'checkpoint zero differs from initialization')
    expected_ends=list(ENDS) if arm=='candidate' else list(range(5,121,5)) if arm=='screened' else []
    require(same([e['end_epoch'] for e in fit['events']],expected_ends),'structural opportunity inventory changed')
    eventmap={e['end_epoch']:e for e in fit['events']};current=fit['initial_state'];edits=Counter()
    for checkpoint in fit['checkpoints'][1:]:
        end=checkpoint['epoch'];e=eventmap.get(end)
        if e is None:
            reader.transition(current,checkpoint['state'],5)
        else:
            reader.transition(current,e['before_state'],3)
            h,ids,born=reader.state(e['before_state']);event=end//5
            eligible=[x for x,b in zip(ids,born) if event-b>=2]
            if arm=='candidate':
                require(type(e['admitted']) is bool,'nonboolean candidate admission')
                require(type(e['eligible_count']) is int and e['eligible_count']==len(eligible),
                        'candidate eligible count differs from physical birth metadata')
                kind='grow' if ENDS.index(end)%2==0 else 'delete'
                hp=h+min(4,5,48-h) if kind=='grow' else h-1
                legal=hp>h if kind=='grow' else h>4 and bool(eligible)
                require(not e['admitted'] or legal,'illegal candidate edit admitted')
                if not e['admitted']:
                    require(e['branches']==[] and type(e['selected_order']) is int and e['selected_order']==0,'refusal retained unexecuted branches')
                    reader.transition(e['before_state'],checkpoint['state'],2)
                    current=checkpoint['state'];continue
                require([b['kind'] for b in e['branches']]==['continue',kind] and
                        [_width(b['initial_state']) for b in e['branches']]==[h,hp],
                        'candidate is not the frozen single challenger')
                for b in e['branches']:
                    reader.edit(e['before_state'],b['initial_state'],b['kind'],event)
                    reader.transition(b['initial_state'],b['final_state'],2)
                    reader.losses(b['losses'],662)
                if kind=='delete':
                    values=np.asarray(reader.array(e['before_state']['p']['v'],'<f8',(h,6)),dtype=np.float64).reshape(h,6)
                    norms=np.sum(values*values,axis=1)
                    require(bool(np.isfinite(norms).all()),'nonfinite deletion norm arithmetic')
                    chosen=min((j for j,x in enumerate(ids) if x in eligible),key=lambda j:(norms[j],ids[j]))
                    remaining=reader.array(e['branches'][1]['initial_state']['ids'],'<i8',(h-1,))
                    require(ids[chosen] not in remaining,'candidate deleted wrong norm/tie-ranked physical unit')
                orders=[0,1]
            else:
                require(type(e['fallback']) is bool and type(e['eligible_count']) is int and e['eligible_count']==len(eligible),'screened eligible/fallback metadata mismatch')
                for physical_id in e['ranked_ids']: integer(physical_id)
                require(len(e['ranked_ids'])==len(eligible) and set(e['ranked_ids'])==set(eligible),
                        'screened ranking omitted/duplicated an eligible unit')
                grows=sorted({min(k,5,48-h) for k in (4,8)}-{0})
                deletes=sorted({min(k,len(eligible),h-4) for k in (1,4)}-{0}) if h>4 else []
                kinds=['continue']+['grow']*len(grows)+['delete']*len(deletes)
                widths=[h]+[h+k for k in grows]+[h-k for k in deletes]
                require([b['kind'] for b in e['branches']]==kinds and
                        [_width(b['initial_state']) for b in e['branches']]==widths,
                        'screened structural candidate inventory differs from frozen rule')
                scores=[]
                for order,b in enumerate(e['branches']):
                    reader.edit(e['before_state'],b['initial_state'],b['kind'],event)
                    if b['kind']=='delete':
                        kept=reader.array(b['initial_state']['ids'],'<i8',(_width(b['initial_state']),))
                        require(set(ids)-set(kept)==set(e['ranked_ids'][:h-_width(b['initial_state'])]),
                                'screened deletion differs from retained ranking')
                    reader.transition(b['initial_state'],b['midpoint_state'])
                    if order:
                        scores.append((reader.losses(b['midpoint_losses'],662)+.001*widths[order],widths[order],order))
                    else:
                        require(b['midpoint_losses'] is None,'unused continuation midpoint must not be evaluated')
                survivor=min(scores)[2] if scores else None
                require(same(e['survivor_order'],survivor),'screened midpoint survivor/tie rule changed')
                orders=[0]+([] if survivor is None else [survivor])
                for order,b in enumerate(e['branches']):
                    if order in orders:
                        reader.transition(b['midpoint_state'],b['final_state']);reader.losses(b['losses'],662)
                    else:
                        require(b['final_state'] is None and b['losses'] is None,'discarded screened branch continued')
            selected=_selector(reader,e['branches'],orders,arm=='screened')
            require(type(e['selected_order']) is int and e['selected_order']==selected,'raw paired selector disagrees with selected branch')
            chosen=e['branches'][selected]
            require(same(checkpoint['state'],chosen['final_state']),'selected event state not the checkpoint trajectory')
            if chosen['kind']!='continue': edits[chosen['kind']]+=1
        current=checkpoint['state']
    require(same(fit['terminal_state'],current) and current['step']==3000,'complete discarded fitting tail missing')
    checkpoint_metrics=[]
    for checkpoint in fit['checkpoints']:
        reader.state(checkpoint['state'])
        ce=reader.losses(checkpoint['gate_losses'],662)
        acc=reader.accuracy(checkpoint['gate_correct'],662)
        checkpoint_metrics.append((ce,checkpoint['epoch'],checkpoint['state'],acc))
    best=min(checkpoint_metrics,key=lambda x:(x[0],x[1]))
    require(fit['selected_epoch']==best[1] and same(fit['selected_state'],best[2]),
            'selected state is not the complete earliest gate minimum')
    h,ids,born=reader.state(fit['selected_state'])
    expected=derive_fit_calls(fit)
    require(same(fit['calls'],expected),'fit receipt grammar/cost/epoch/branch inventory mismatch')
    work=sum(x['cost'] for x in expected)
    if arm=='candidate':
        require(work<=c.candidate_fit_bound(),'candidate fitting cap exceeded')
        _candidate_admissions(fit,expected)
    return dict(arm=arm,seed=seed,ce=reader.losses(fit['development']['losses'],671),
        accuracy=reader.accuracy(fit['development']['correct'],671),width=h,
        parameters=c.P(h),work=work,selected_epoch=best[1],births=edits['grow'],deletions=edits['delete'],
        query_count=sum(x['category'] in ('checkpoint','candidate_final_gate','structural_midpoint_gate','restore_and_development') for x in expected))


def _candidate_admissions(fit,calls):
    c=Costs();cap=c.candidate_fit_bound();extra_cap=15*c.fixed(16)//100
    spent=extra=0;largest=_width(fit['initial_state']);events={e['end_epoch']:e for e in fit['events']}
    for call in calls:
        spent+=call['cost']
        if call['category']=='checkpoint': largest=max(largest,call['width'])
        if call['category']!='opportunity_decision': continue
        end=call['end_epoch'];e=events[end];h=_width(e['before_state']);extra+=c.decision(h)
        kind='grow' if ENDS.index(end)%2==0 else 'delete'
        hp=h+min(4,5,48-h) if kind=='grow' else h-1
        # Physical birth-clock eligibility is already reconstructed by _fit.
        legal=hp>h if kind=='grow' else h>4 and e['eligible_count']>0
        additional=c.contest_extra(h,hp,kind) if legal else 0
        w=max(h,hp);future=sum(q>end for q in ENDS)*c.decision(48)
        full=2*(c.epoch(h)+c.stream())+additional+c.checkpoint(w)+c.candidate_tail(w,end,max(largest,w))
        admitted=legal and spent+full<=cap and extra+additional+future<=extra_cap
        require(e['admitted']==admitted,'candidate reservation/admission was not the frozen rule')
        if admitted: extra+=additional


def _utility(reader,utility,fit):
    selected=fit['selected_state'];h,ids,born=reader.state(selected)
    require(same(utility['selected_state'],selected),'utility did not start from restored selected full state')
    require(len(utility['streams'])==2,'recovery must use exactly two absolute streams')
    for e,s in zip((120,121),utility['streams']): reader.stream(s,e,fit['seed'])
    continuation=utility['continuation']
    require(same(continuation['initial_state'],selected),'common continuation starts from wrong state')
    require(len(continuation['states'])==2,'common continuation has wrong recovery horizon')
    reader.transition(selected,continuation['states'][0]);reader.transition(*continuation['states'])
    base=reader.losses(continuation['losses'],671)
    original=reader.losses(fit['development']['losses'],671)
    require(same([u['id'] for u in utility['units']],list(ids)),'all-unit identity/order denominator incomplete')
    rows=[]
    for j,u in enumerate(utility['units']):
        require(type(u['born']) is int and u['born']==born[j],'unit birth metadata mismatch')
        reader.edit(selected,u['initial_state'],'delete',24)
        kept=reader.array(u['initial_state']['ids'],'<i8',(h-1,))
        require(kept==ids[:j]+ids[j+1:],'utility deleted wrong physical unit')
        require(len(u['states'])==2,'per-unit recovery must have exactly two epochs')
        reader.transition(u['initial_state'],u['states'][0]);reader.transition(*u['states'])
        immediate=reader.losses(u['immediate_losses'],671)-original
        recovered=reader.losses(u['recovered_losses'],671)-base
        rows.append(dict(id=ids[j],born=born[j],origin='initial' if born[j]==0 else 'born',
                         immediate_delta=immediate,recovered_delta=recovered))
    calls=derive_utility_calls(utility)
    require(same(utility['calls'],calls),'all-unit receipt/cost/recovery/stream inventory mismatch')
    work=sum(x['cost'] for x in calls)
    require(work==Costs().utility(h),'utility cost formula does not reconcile')
    return dict(arm=fit['arm'],seed=fit['seed'],units=rows,unit_count=h,work=work,
        fraction_immediate_above_002=sum(x['immediate_delta']>.002 for x in rows)/h,
        fraction_recovered_above_002=sum(x['recovered_delta']>.002 for x in rows)/h,
        every_retained_unit_above_002_refuted=any(x['recovered_delta']<=.002 for x in rows),
        threshold_scope='descriptive fixed-model intervention; not independent replicates')


def derive_metric_bindings(bundle):
    """Required emitter witness topology, separately sealed by the external audit.

    The bridge must bind these placements to actual journal calls and row order;
    computing this list from arbitrary records does not establish provenance.
    """
    rows=bundle['partition_row_order_sha256'];bindings=[]
    def bind(path,ref,state,partition,kind):
        bindings.append(dict(path=path,member=ref['id'],state_sha256=digest(state),
            partition=partition,row_order_sha256=rows[partition],kind=kind))
    for f in bundle['fits']:
        prefix='fit/'+f['arm']+'/'+str(f['seed'])
        for cp in f['checkpoints']:
            stem=prefix+'/checkpoint/'+str(cp['epoch'])
            bind(stem+'/losses',cp['gate_losses'],cp['state'],'gate','losses')
            bind(stem+'/correct',cp['gate_correct'],cp['state'],'gate','correct')
        bind(prefix+'/development/losses',f['development']['losses'],f['selected_state'],'development','losses')
        bind(prefix+'/development/correct',f['development']['correct'],f['selected_state'],'development','correct')
        for event in f['events']:
            for order,branch in enumerate(event['branches']):
                stem=prefix+'/event/'+str(event['end_epoch'])+'/branch/'+str(order)
                if branch.get('midpoint_losses') is not None:
                    bind(stem+'/midpoint',branch['midpoint_losses'],branch['midpoint_state'],'gate','losses')
                if branch['losses'] is not None:
                    bind(stem+'/final',branch['losses'],branch['final_state'],'gate','losses')
    for u in bundle['utilities']:
        prefix='utility/'+u['arm']+'/'+str(u['seed']);cont=u['continuation']
        bind(prefix+'/continuation',cont['losses'],cont['states'][-1],'development','losses')
        for unit in u['units']:
            stem=prefix+'/unit/'+str(unit['id'])
            bind(stem+'/immediate',unit['immediate_losses'],unit['initial_state'],'development','losses')
            bind(stem+'/recovered',unit['recovered_losses'],unit['states'][-1],'development','losses')
    return bindings


def _validate_evidence(bundle, admission, read_member):
    """Return reconstructed *validation findings*, never scientific authority.

    A future supervisor may consume these findings only after independently
    establishing Admission and successful durable external certification. The
    fixture caller cannot thereby create a grant or an accepted scientific root.
    """
    validate_normalized_schema(bundle,admission)
    require(callable(read_member),'raw member reader must be callable')
    require(bundle.get('schema')==SCHEMA and bundle.get('kind')=='scientific',
            'engineering/cache/trace roots are never scientific evidence')
    require(admission.get('purpose')=='scientific-prospective' and admission.get('trusted_external_audit') is True,
            'independent prospective scientific admission required')
    require(admission.get('source_bound_operation_trace_audit') is True,
            'independent proposal/ranking/numerical operation-trace audit missing')
    require(admission.get('bundle_sha256')==digest(bundle),'bundle differs from independently sealed evidence')
    for key in ('root_id','source_sha256','data_sha256','protocol_sha256','costs_sha256','config_sha256'):
        require(type(bundle.get(key)) is str and bundle[key]==admission.get(key), 'admission binding mismatch: '+key)
        if key!='root_id': require(hex_digest(bundle[key]),'invalid binding SHA-256: '+key)
    require(bundle['protocol_sha256']==PROTOCOL and bundle['config_sha256']==digest(CONFIG),
            'frozen protocol/config changed')
    require(bundle['costs_sha256']==COSTS_SHA256,'wrong frozen cost formula source')
    require(hashlib.sha256(Path(__file__).with_name('frozen_costs.py').read_bytes()).hexdigest()==COSTS_SHA256,
            'loaded cost source no longer matches the frozen formula source')
    require(np.__version__=='2.3.5' and admission.get('numpy_version')=='2.3.5',
            'source-matched numerical reduction/stream runtime required')
    require(same(bundle.get('shape'),SHAPE) and same(bundle.get('seeds'),list(SEEDS)),
            'development shape or ordered enrolled seeds changed')
    partitions=bundle.get('partition_row_order_sha256',{})
    require(type(partitions) is dict and set(partitions)=={'fit','gate','development'} and
            all(hex_digest(x) for x in partitions.values()) and
            same(partitions,admission.get('partition_row_order_sha256')),
            'independent data partition/row-order binding missing')
    observation=admission.get('postexit_observation',{})
    require(same(observation,dict(root_id=bundle['root_id'],exit_code=0,reaped=True,poisoned=False,
        open_calls=[],failed_calls=[],complete=True)), 'independent exit/reap/poison/completeness evidence missing')
    require(same(bundle.get('execution'),observation),'execution observation differs from independent auditor')
    expected_pairs=[(seed,arm) for seed in SEEDS for arm in ARMS]
    fits=bundle.get('fits',[])
    require(same([(f.get('seed'),f.get('arm')) for f in fits],expected_pairs),
            'exact twelve-fit seed-major cohort required; no complete-case filtering')
    expected_utilities=[(seed,arm) for seed in SEEDS for arm in ('candidate','scratch')]
    utilities=bundle.get('utilities',[])
    require(same([(u.get('seed'),u.get('arm')) for u in utilities],expected_utilities),
            'all eight utility models required even after feasibility failures')
    require(same(bundle.get('cohort_receipt'),dict(category='cohort_complete',cost=0,fit_count=12,utility_count=8)),
            'cohort terminal receipt missing')
    metric_bindings=derive_metric_bindings(bundle)
    require(same(bundle.get('metric_bindings'),metric_bindings) and
            admission.get('metric_inventory_sha256')==digest(metric_bindings),
            'loss/correctness raw member lacks independently audited call/state/partition lineage')
    repeated_witnesses={}
    for binding in metric_bindings:
        key=(binding['state_sha256'],binding['partition'],binding['row_order_sha256'],binding['kind'])
        prior=repeated_witnesses.setdefault(key,binding['member'])
        require(prior==binding['member'],
                'identical full state/partition/row-order has conflicting metric witnesses')
    receipt_inventory=[dict(seed=f['seed'],arm=f['arm'],phase='fit',calls=f['calls']) for f in fits]
    receipt_inventory += [dict(seed=u['seed'],arm=u['arm'],phase='utility',calls=u['calls']) for u in utilities]
    receipt_inventory += [bundle['cohort_receipt']]
    require(admission.get('receipt_inventory_sha256')==digest(receipt_inventory),
            'independently audited complete receipt inventory mismatch')
    history=bundle.get('prior_attempts')
    require(type(history) is list and admission.get('prior_attempt_inventory_sha256')==digest(history),
            'all attempted discovery/history boundary must be independently sealed')
    prior_completed=prior_reserved=0;prior_failures=[];seen=set();receipt_ids=set()
    for attempt in history:
        identity=attempt['attempt_id']
        require(type(identity) is str and identity not in seen and identity!=bundle['root_id'],'duplicate prior/current attempt')
        seen.add(identity)
        require(type(attempt['receipts']) is list and attempt['receipts'],'prior attempted work lacks receipts')
        for receipt in attempt['receipts']:
            receipt_id=receipt['receipt_id']
            require(type(receipt_id) is str and receipt_id and receipt_id not in receipt_ids,
                    'prior call receipt omitted or counted twice')
            receipt_ids.add(receipt_id)
            completed=integer(receipt['completed_proxy']);reserved=integer(receipt['reserved_proxy'])
            require(completed<=reserved and receipt['status'] in ('complete','failed','unknown'),
                    'invalid prior call accounting')
            prior_completed+=completed
            if receipt['status']!='complete':
                prior_reserved+=reserved-completed;prior_failures.append(dict(attempt_id=identity,**receipt))
    reader=Reader(read_member,admission['member_inventory'],admission['max_raw_bytes'])
    rows=[_fit(reader,f) for f in fits];by_pair={(f['seed'],f['arm']):f for f in fits}
    for seed in SEEDS:
        a=by_pair[seed,'candidate'];b=by_pair[seed,'scratch']
        require(_width(a['selected_state'])==_width(b['initial_state'])==_width(b['selected_state']),
                'fresh scratch does not match candidate selected allocated width')
    units=[_utility(reader,u,by_pair[u['seed'],u['arm']]) for u in utilities]
    require(set(reader.cache)==set(admission['member_inventory']),
            'unaccounted admitted raw members or missing scientific evidence references')
    by={(r['seed'],r['arm']):r for r in rows}
    d=paired_interval([by[s,'candidate']['ce']-by[s,'screened']['ce'] for s in SEEDS])
    q=paired_interval([by[s,'scratch']['ce']-by[s,'candidate']['ce'] for s in SEEDS])
    costs={arm:sum(by[s,arm]['work'] for s in SEEDS) for arm in ARMS}
    sizes={arm:sum(by[s,arm]['parameters'] for s in SEEDS) for arm in ARMS}
    both=sum(by[s,'candidate']['births']>0 and by[s,'candidate']['deletions']>0 for s in SEEDS)
    flags=decision_flags(d,q,costs['candidate'],costs['scratch'],costs['screened'],
                         sizes['candidate'],sizes['screened'],both)
    fitting=sum(costs.values());utility=sum(u['work'] for u in units)
    return dict(schema=SCHEMA,validation_passed=True,scientific_acceptance=False,
        grants_created=False,validated_trial_roots=[],root_id=bundle['root_id'],fits=rows,utilities=units,
        paired_candidate_minus_screened=d,paired_scratch_minus_candidate=q,decisions=flags,
        cost=dict(fitting_by_arm=costs,fitting_total=fitting,utility_total=utility,
            candidate_discovery_plus_scratch=costs['candidate']+costs['scratch'],
            prior_completed_proxy=prior_completed,prior_unknown_residual_reserved=prior_reserved,
            all_attempted_known_proxy=prior_completed+fitting+utility,prior_failures=prior_failures),
        raw_members=len(reader.cache),raw_bytes_hashed=reader.bytes,
        authority='findings only; requires future external certificate commit and detached release',
        limits=['source-bound independent numerical/proposal/ranking audit required',
                'no model-forward or optimizer recomputation',
                'four exposed development seeds; no generalization or joint coverage claim'])


def validate_evidence(bundle, admission, read_member):
    """Fail-closed public wrapper; malformed records never expose partial results."""
    try:
        return _validate_evidence(bundle,admission,read_member)
    except Rejected:
        raise
    except (KeyError,IndexError,TypeError,ValueError,OverflowError,OSError,struct.error,AttributeError,RecursionError) as exc:
        raise Rejected('malformed or unavailable scientific evidence: '+type(exc).__name__) from exc


EvidenceRejected = Rejected
