"""Independent retrospective byte/scalar checks; imports stdlib only.

Reads the single retained FIT01. No project imports, RNG, learner invocation,
new training trajectory, subprocess, admission, or target-state mutation.
"""
from pathlib import Path
import hashlib
import json
import math
import os
import stat
import struct

B = Path(__file__).resolve().parent.parent
W = B / 'check_runs/R04_E11_FIT01'
O = B / 'outer_runs/R04_E11_FIT01'
C = B / 'check_runs/R04_E11_FIT01_OVERHEAD'
sha = lambda raw: hashlib.sha256(raw).hexdigest()
canon = lambda x: json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode()
jcanon = lambda x: json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
read = lambda p: json.loads(Path(p).read_bytes())
report = read(W / 'REPORT.json')
result = report['result']
J = Path(result['journal_root'])
T = J.parent
plan = read(B / 'FIT_PLAN.json')
admission = read(B / 'admissions/R04-E11-FIT01.json')
freeze = read(B / 'SOURCE_FREEZE.json')
for p, h in admission['source_files'].items():
    assert sha(Path(p).read_bytes()) == h, p
assert sha(Path(admission['runtime']['path']).read_bytes()) == admission['runtime']['sha256']
assert all(admission['source_files'][p] == h for p, h in freeze['sources'].items())

inventory = []
censuses = {}
for label, root in (('worker', W), ('inner_overhead', C), ('outer', O)):
    files, dirs = [], []
    for p in sorted(root.rglob('*')):
        s = p.lstat()
        assert not p.is_symlink()
        if stat.S_ISDIR(s.st_mode):
            dirs.append(p.relative_to(root).as_posix())
        else:
            assert stat.S_ISREG(s.st_mode) and s.st_nlink == 1
            raw = p.read_bytes()
            assert len(raw) == s.st_size
            inventory.append(dict(path=str(p), bytes=len(raw), sha256=sha(raw)))
            files.append(dict(path=p.relative_to(root).as_posix(), bytes=len(raw)))
    census = dict(files=files, directories=dirs, bytes=sum(x['bytes'] for x in files))
    censuses[label] = dict(bytes=census['bytes'], files=len(files), directories=len(dirs),
                           inventory_sha256=sha(jcanon(census)+b'\n'))
assert censuses['worker']['bytes'] < 33554432
assert censuses['inner_overhead']['bytes'] < 1048576 and censuses['outer']['bytes'] < 65536
assert sum(x['bytes'] for x in inventory if str(W / 'attempt') + '/' in x['path']) < 16777216
idx = read(T / 'RAW_INVENTORY_INDEX.json')
raw_rows = [row for p in idx['shard_paths'] for row in read(p)]
actual_journal = {p.relative_to(J).as_posix(): p for p in J.rglob('*') if p.is_file()}
assert set(actual_journal) == {x['path'] for x in raw_rows}
for x in raw_rows:
    raw = actual_journal[x['path']].read_bytes()
    assert len(raw) == x['bytes'] and sha(raw) == x['sha256']
assert len(raw_rows) == idx['file_count'] and sum(x['bytes'] for x in raw_rows) == idx['bytes'] < 12582912
assert sha(canon({x['path']: x['sha256'] for x in raw_rows})) == idx['inventory_sha256']
assert sum(x['bytes'] for x in result['artifacts']) == result['auxiliary_bytes'] == 343158
for x in result['artifacts']:
    assert Path(x['path']).parent == T and x['bytes'] <= 262144
    raw = Path(x['path']).read_bytes()
    assert sha(raw) == x['sha256'] and len(raw) == x['bytes']

# Every typed object: full append chain, exact header, raw digest and finite values.
pool = J / 'objects'
pack = (pool / 'objects.pack').read_bytes()
lines = (pool / 'admissions.jsonl').read_bytes().splitlines(keepends=True)
assert len(lines) % 2 == 0
chain = sha((pool / 'FORMAT.json').read_bytes())
objects = {}
offset = 0
for i in range(0, len(lines), 2):
    opened, closed = map(json.loads, lines[i:i + 2])
    assert lines[i] == canon(opened) + b'\n' and lines[i+1] == canon(closed) + b'\n'
    assert opened['event'] == 'open' and closed['event'] == 'close'
    assert opened['seq'] == closed['seq'] == i // 2 + 1
    assert opened['previous_record_sha256'] == chain
    assert closed['open_record_sha256'] == closed['previous_record_sha256'] == sha(lines[i])
    assert opened['id'] == closed['id'] and opened['id'] not in objects
    h = opened['header']; hb = canon(h)
    assert h['order'] == 'C' and h['dtype'] in ('<f8', '<i8', '|b1')
    assert h['nbytes'] == math.prod(h['shape']) * (1 if h['dtype'] == '|b1' else 8)
    assert opened['offset'] == offset
    raw = pack[offset:offset + h['nbytes']]
    assert sha(b'R04-E04-TYPED-ARRAY-v2\0' + struct.pack('>Q', len(hb)) + hb + raw) == opened['id']
    if h['dtype'] == '|b1':
        assert set(raw) <= {0, 1}
        values = list(raw)
    else:
        values = list(struct.unpack('<' + ('d' if h['dtype'] == '<f8' else 'q') * math.prod(h['shape']), raw))
        assert all(math.isfinite(x) for x in values)
    objects[opened['id']] = dict(header=h, raw=raw, values=values)
    offset += h['nbytes']; chain = sha(lines[i+1])
assert offset == len(pack) and len(objects) == 1983

def values(ref):
    ob = objects[ref['id']]
    assert set(ref) == {'id', 'dtype', 'shape', 'nbytes'}
    assert all(ref[k] == ob['header'][k] for k in ('dtype', 'shape', 'nbytes'))
    return ob['values']

refs_seen = 0
def decode(node):
    global refs_seen
    kind = node['t']
    if kind == 'dict':
        pairs = node['v']; assert len({p[0] for p in pairs}) == len(pairs)
        return {k: decode(v) for k, v in pairs}
    if kind in ('list', 'tuple'): return [decode(v) for v in node['v']]
    if kind == 'atom':
        v = node['v']; assert not isinstance(v, float) or math.isfinite(v)
        return v
    assert kind in ('array', 'scalar')
    values(node['ref']); refs_seen += 1
    return node['ref']

cohort = read(J / 'cohort.json'); identity = cohort['identity']
assert identity == idx['identity'] and identity['sources'] == freeze['sources']
assert identity['root'] == str(J) and identity['cap'] == 1619013 and identity['deadline_seconds'] == 240
assert cohort['deadline_epoch'] - cohort['created_epoch'] == 240
cohort_hash = sha((J / 'cohort.json').read_bytes())
plan_hash = sha((J / 'plan.json').read_bytes())
registry = read(J / 'registry.json')['entries']
completion = read(J / 'completion.json')
calls = []; committed = 0; previous = cohort_hash
for seq, directory in enumerate(sorted((J / 'calls').iterdir()), 1):
    assert {p.name for p in directory.iterdir()} == {'before.json', 'output.json', 'intent.json', 'receipt.json'}
    intent = read(directory / 'intent.json'); core = intent['core']; receipt = read(directory / 'receipt.json')
    assert intent['phase'] == 'closed' and core['sequence'] == receipt['sequence'] == seq
    assert sha(jcanon(core)) == intent['core_sha256'] == receipt['core_sha256']
    assert sha(jcanon(core['request'])) == core['request_sha256']
    assert core['previous_closed_intent_sha256'] == previous
    assert core['cohort_sha256'] == cohort_hash and core['plan_sha256'] == plan_hash
    assert core['sources_sha256'] == sha(jcanon(identity['sources']))
    assert core['config_sha256'] == sha(jcanon(identity['config']))
    assert sha((directory / 'receipt.json').read_bytes()) == intent['receipt_sha256'] == completion['receipts'][core['name']]
    assert sha((directory / 'before.json').read_bytes()) == core['before']['json']
    assert sha((directory / 'output.json').read_bytes()) == receipt['output']['json']
    assert core['committed_before'] == receipt['completed_before'] == committed
    expected = plan['call_grammar'][seq-1]
    expected_name='fit/candidate/17/complete' if 'instrumentation' in expected else 'fit/candidate/17/%05d/%s' % (seq,expected['category'])
    assert core['name']==receipt['name']==expected_name and core['stage']=='fit/candidate/17'
    for k, v in expected.items():
        if k == 'cost': assert core['reserved'] == receipt['actual_charge'] == intent['completed_lower_bound'] == v
        else: assert core['request'][k] == v
    committed += receipt['actual_charge']; assert receipt['completed_after'] == committed
    assert registry[seq-1] == dict(sequence=seq, name=core['name'], core_sha256=intent['core_sha256'])
    before, output = read(directory / 'before.json'), read(directory / 'output.json')
    assert before['version'] == output['version'] == 2
    calls.append(dict(core=core, before=decode(before['tree']), output=decode(output['tree']), receipt=receipt))
    previous = sha((directory / 'intent.json').read_bytes())
assert len(calls) == len(registry) == 274 and committed == completion['total'] == 1619013
assert completion['last_closed_intent_sha256'] == previous
assert completion['registry_sha256'] == sha((J / 'registry.json').read_bytes())
assert completion['stage_registry_sha256'] == sha((J / 'stage_registry.json').read_bytes())
stage = next((J / 'stages').iterdir()); si = read(stage / 'intent.json'); sr = read(stage / 'receipt.json')
assert len(list((J/'stages').iterdir()))==1 and len(read(J/'stage_registry.json')['entries'])==1
assert si['phase'] == 'closed' and si['core_sha256'] == sha(jcanon(si['core'])) == sr['core_sha256']
assert si['receipt_sha256'] == sha((stage / 'receipt.json').read_bytes())
assert sr['call_names'] == [x['core']['name'] for x in calls]
assert sr['terminal_call'] == completion['required_calls'][0] == calls[-1]['core']['name']
assert sr['actual_charge'] == sr['completed_after'] == 1619013 and sr['completed_before'] == 0

fit = read(T / 'BRIDGE_FIT.json'); terminal = read(T / 'BRIDGE_TERMINAL.json'); returned = read(T / 'RETURNED_RESULT.json')
assert calls[-1]['output']['value'] == terminal and calls[-1]['before'] == calls[-1]['output']['state'] == {}
keys = ('w', 'b', 'v', 'c'); shapes = {'w':[2,8], 'b':[8], 'v':[8,6], 'c':[6]}
def state(s, step):
    assert set(s) == {'p', 'm', 'v', 'age', 'ids', 'born', 'step', 'next_id'}
    assert s['step'] == step and s['next_id'] == 8
    assert values(s['ids']) == list(range(8)) and values(s['born']) == [0]*8
    assert s['ids']['dtype'] == s['born']['dtype'] == '<i8'
    for g in ('p', 'm', 'v', 'age'):
        assert set(s[g]) == set(keys)
        for k in keys:
            ref = s[g][k]; v = values(ref)
            assert ref['shape'] == shapes[k] and ref['dtype'] == ('<i8' if g == 'age' else '<f8')
            if g == 'age': assert v == [step]*len(v)
            if g == 'v': assert all(x >= 0 for x in v)
    return {g:{k:values(s[g][k]) for k in keys} for g in ('p', 'm', 'v', 'age')}

def state_digest(s):
    h=hashlib.sha256()
    for group in ('p','m','v','age'):
        for key in keys:
            ref=s[group][key]
            h.update(group.encode()+key.encode()+str(tuple(ref['shape'])).encode()+('int64' if group=='age' else 'float64').encode())
            h.update(objects[ref['id']]['raw'])
    for key in ('ids','born'):h.update(key.encode()+objects[s[key]['id']]['raw'])
    h.update(str((s['next_id'],s['step'])).encode())
    return h.hexdigest()

def flatten(x):
    return [v for row in x for v in flatten(row)] if isinstance(x, list) else [x]
fixture = read(T / 'FIXTURE_ROWS.json'); fh = hashlib.sha256()
for partition in ('fit', 'gate', 'development'):
    ph = hashlib.sha256()
    for a in fixture['partition_rows'][partition]:
        data = flatten(a['rows']); raw = struct.pack('<' + ('d' if a['dtype_str'] == '<f8' else 'q')*len(data), *data)
        assert sha(raw) == a['c_order_sha256']
        header = str(tuple(a['shape'])).encode() + a['dtype'].encode()
        ph.update(header+raw); fh.update(header+raw)
    assert ph.hexdigest() == fixture['row_order_sha256'][partition]
assert fh.hexdigest() == fixture['specification']['sha256'] == plan['fixture_sha256']
X = fixture['partition_rows']['fit'][0]['rows']; Y = fixture['partition_rows']['fit'][1]['rows']
max_error = 0.0; float_relations = 0
def near(a, b):
    global max_error, float_relations
    assert math.isfinite(a) and math.isfinite(b)
    err = abs(a-b); max_error = max(max_error, err); float_relations += 1
    assert err <= 1e-14 + 1e-13*abs(b), (a,b,err)

def forward(p, x, y):
    hidden = [math.tanh(sum(x[z]*p['w'][z*8+h] for z in range(2)) + p['b'][h]) for h in range(8)]
    logits = [sum(hidden[h]*p['v'][h*6+c] for h in range(8)) + p['c'][c] for c in range(6)]
    m = max(logits); exp = [math.exp(z-m) for z in logits]; den = sum(exp)
    return hidden, [z/den for z in exp], math.log(den)-(logits[y]-m), int(max(range(6),key=lambda c:logits[c]) == y)

ctx = dict(current=None, best=None, alternatives=[]); stream = None; steps = 0; cp_values = []; decisions = []
for row in calls[:-1]:
    q = row['core']['request']; category = q['category']; before = row['before']; out = row['output']; value = out['value']
    assert before == ctx
    if category == 'initialization_input_validation':
        ctx = dict(current=value, best=None, alternatives=[]); assert value == fit['initial_state']; state(value,0)
        for g in ('m','v','age'):
            assert all(all(z == 0 for z in values(a)) for a in value[g].values())
    elif category == 'epoch_stream':
        assert q['epoch'] == steps and len(value) == 1
        stream = values(value[0]); assert sorted(stream) == [0,1,2,3]
        assert fit['streams'][steps] == dict(epoch=steps,indices=value[0])
    elif category.startswith('train_'):
        assert q['epoch'] == steps
        old = state(before['current'],steps); new = state(out['state']['current'],steps+1)
        grads = {k:[0.0]*len(old['p'][k]) for k in keys}
        for i in stream:
            h, prob, _, _ = forward(old['p'],X[i],Y[i]); residual = [(prob[c] - int(c==Y[i]))/4 for c in range(6)]
            dh = [sum(residual[c]*old['p']['v'][z*6+c] for c in range(6))*(1-h[z]*h[z]) for z in range(8)]
            for c in range(6): grads['c'][c] += residual[c]
            for z in range(8):
                grads['b'][z] += dh[z]
                for d in range(2): grads['w'][d*8+z] += X[i][d]*dh[z]
                for c in range(6): grads['v'][z*6+c] += h[z]*residual[c]
        norm = math.sqrt(sum(sum(z*z for z in grads[k]) for k in keys)); scale = min(1.0,5/max(norm,1e-300))
        for k in keys:
            for i,g in enumerate(grads[k]):
                g *= scale; m = .9*old['m'][k][i]+.1*g; v = .999*old['v'][k][i]+(.001*g)*g; age=steps+1
                p = old['p'][k][i]-(.003*(m/(1-.9**age)))/(math.sqrt(v/(1-.999**age))+1e-8)
                for expected,actual in [(m,new['m'][k][i]),(v,new['v'][k][i]),(p,new['p'][k][i])]: near(expected,actual)
        ctx = dict(ctx,current=out['state']['current']); steps += 1
    elif category == 'checkpoint':
        cp = fit['checkpoints'][len(cp_values)]; rec = value['record']
        assert cp['epoch'] == q['epoch'] == steps and cp['state'] == value['checkpoint'] == ctx['current']
        assert cp['gate_losses'] == value['gate_losses'] and cp['gate_correct'] == value['gate_correct']
        losses = values(cp['gate_losses']); correct = values(cp['gate_correct']); avg = sum(losses)/2
        assert rec['ce'] == avg and rec['accuracy'] == sum(correct)/2 and rec == terminal['history'][len(cp_values)]
        assert rec['state_sha256']==state_digest(cp['state'])
        best = not cp_values or avg < min(cp_values); assert rec['new_best'] == best
        if best: ctx = dict(ctx,best=cp['state'])
        cp_values.append(avg)
    elif category == 'opportunity_decision': decisions.append((q['end_epoch'],value,row['receipt']['completed_after']))
    elif category == 'restore_and_development':
        assert value['selected_state'] == ctx['best'] == fit['selected_state'] == terminal['selected_state']
        assert value['development'] == terminal['development']
    else: raise AssertionError(category)
    assert out['state'] == ctx
assert steps == 120 and ctx['current'] == fit['terminal_state'] and [x['epoch'] for x in fit['checkpoints']] == list(range(0,121,5))
selected = min(range(25), key=lambda i:cp_values[i]); selected_epoch = selected*5
assert selected_epoch == 110 == fit['selected_epoch'] == returned['selected_epoch']
assert sum(x==min(cp_values) for x in cp_values) == 1

for part, cp in [('gate',c) for c in fit['checkpoints']] + [('development',dict(state=fit['selected_state'],gate_losses=fit['development']['losses'],gate_correct=fit['development']['correct'],epoch=110))]:
    x,y = [a['rows'] for a in fixture['partition_rows'][part]]
    s = state(cp['state'],cp['epoch'])
    for i,(xi,yi) in enumerate(zip(x,y)):
        _,_,loss,correct=forward(s['p'],xi,yi)
        near(loss,values(cp['gate_losses'])[i]); assert correct == values(cp['gate_correct'])[i]
    if part == 'development':
        assert returned['development']['ce'] == sum(values(cp['gate_losses']))/2
        assert returned['development']['accuracy'] == sum(values(cp['gate_correct']))/2

for g in ('p','m','v','age'):
    for k in keys:
        r=returned['selected_state'][g][k]; ref=fit['selected_state'][g][k]
        assert r['dtype_str']==ref['dtype'] and r['shape']==ref['shape'] and flatten(r['rows'])==values(ref)
        assert r['c_order_sha256']==sha(objects[ref['id']]['raw'])
for k in ('ids','born'):
    r=returned['selected_state'][k];ref=fit['selected_state'][k]
    assert r['dtype_str']==ref['dtype'] and r['shape']==ref['shape'] and r['rows']==values(ref)
    assert r['c_order_sha256']==sha(objects[ref['id']]['raw'])
assert returned['selected_state']['step']==110 and returned['selected_state']['next_id']==8 and returned['terminal_step']==120
assert returned['history']==terminal['history'] and returned['events']==terminal['events'] and returned['work']==1619013
assert fit['selected_state'] != fit['terminal_state']
assert terminal['selected_state_sha256']==state_digest(fit['selected_state'])
for key in ('losses','correct'):
    r=returned['development'][key];ref=fit['development'][key]
    assert r['dtype_str']==ref['dtype'] and r['shape']==ref['shape'] and r['rows']==values(ref)
    assert r['c_order_sha256']==sha(objects[ref['id']]['raw'])

# Independent integer transcription of frozen refusal reservation formulas.
scan=lambda z:2*z+1; scans=lambda z,k:2*z+k; P=lambda h:9*h+6
A=lambda h:scans(6*P(h)+2*h,26)+8*h+256
D=lambda r:scan(2*r)+2*scan(r)+32
F=lambda h,r:r*(21*h+30)
FC=lambda h,r:scans(r*(2*h+26),8)
def epoch(h):
    m=4
    return A(h)+D(m)+4*scan(1)+16+3*F(h,m)+30*P(h)+4*m+2*scan(m)+16+FC(h,m)+scans(m*(12+4*h)+P(h),10)+scans(P(h)+7,11)+scans(22*P(h),88)+A(h)
def copy(h,hp):
    base=(32*P(h)+16*h+16+32*P(hp)+16*hp+16)//2+A(h)
    return base if hp==h else base+A(hp)+12*(h-hp)+2*h+32
def evaluate(h,r,acc):
    return F(h,r)+27*r+r+1+(7*r+2 if acc else 0)+A(h)+D(r)+FC(h,r)+scans(16*r,6)+scan(1)*(2 if acc else 1)
checkpoint=lambda h:evaluate(h,2,True)+copy(h,h)+2
output=lambda h:copy(h,h)+evaluate(h,2,True)
def tail(h,end,largest):return (120-end)*(epoch(h)+85)+((120-end)//5)*checkpoint(h)+output(largest)+sum(e>end for e in (20,40,60,80,100,120))*(512+6*48)
refusals=[]
for i,((end,choice,spent),rec) in enumerate(zip(decisions,terminal['events'])):
    grow=i%2==0;hp=12 if grow else 7;legal=not grow
    assert choice==dict(kind='grow' if grow else 'delete',amount=4 if grow else 1,hp=hp,legal=legal)
    norm=2*8*6+6*8+8+A(8)+scan(8*6)+2*scan(8)
    extra=0 if grow else 2*epoch(7)+copy(8,8)+copy(8,7)+norm+evaluate(8,2,False)+evaluate(7,2,False)+24+200+A(8)+A(7)
    width=max(8,hp);reservation=2*(epoch(8)+85)+extra+checkpoint(width)+tail(width,end,width)
    future=sum(e>end for e in (20,40,60,80,100,120))*(512+6*48)
    assert rec==dict(end_epoch=end,event_clock=end//5,kind=choice['kind'],width_before=8,proposed_width=hp,admitted=False,predecision_spent=spent,reservation=reservation,total_cap=3373020,extra_cap=0,action='continue',width_after=8)
    assert not (legal and spent+reservation<=3373020 and (i+1)*560+extra+future<=0)
    refusals.append(dict(end=end,legal=legal,reservation=reservation,predecision_spent=spent,reason='geometry' if grow else 'zero_extra_cap'))

audit=read(T/'FIT_AUDIT.json');assert audit==result['audit'] and audit['independent_gradient_adam_checks']==120 and audit['independent_forward_checks']==26
negative=read(T/'NEGATIVE_GATES.json');assert negative['scientific_validator_called'] is False and negative['scientific_validator_verdict'] is None
assert negative['actual_rejections']==dict(missing_complete_cohort='bound values differ',tiny_main_shape='v2 full-schema draft requires frozen main shape')
outer_receipt=read(O/'RECEIPT.json'); capture=read(O/'TOOL_CAPTURE.json')
assert capture['chunks'][-1]['exit_code']==0
summary=json.loads(capture['chunks'][-1]['output'])
assert summary['receipt_sha256']==sha((O/'RECEIPT.json').read_bytes())
assert summary['complete'] is True and summary['direct_child_reaped'] is True and summary['session_clear'] is True
assert summary['total_seconds']==(summary['postwrite_ns']-summary['start_ns'])/1e9<=300
assert summary['external_overhead_seconds']==summary['total_seconds']-summary['inner_seconds']<=15
assert outer_receipt['start_ns']==summary['start_ns'] and outer_receipt['receipt_prewrite_ns']<=summary['postwrite_ns']
assert outer_receipt['coordinator_exit']==0 and outer_receipt['direct_child_reaped'] is True and outer_receipt['session_clear_before_reap'] is True
assert outer_receipt['failure'] is None and outer_receipt['console_truncated'] is False and outer_receipt['signals']==[]
assert summary['outer_file_bytes']+len((O/'TOOL_CAPTURE.json').read_bytes())==censuses['outer']['bytes']
assert len((O/'TOOL_CAPTURE.json').read_bytes())<=16384
ct=read(C/'COORDINATOR_TERMINAL.json'); ob=read(C/'OBSERVER.json')
assert ct['worker_final_census']==ob['worker_final_census']==censuses['worker']
assert ct['final_overhead_census']==censuses['inner_overhead']
assert ct['engineering_observation_complete'] is True and ct['owned_group_clear'] is True
assert ct['controller_exit']==ct['guardian_exit']==0 and ct['failure'] is None
assert ob['controller_completed'] is True and ob['child_exit']==0 and ob['worker_reaped'] is True and ob['failure'] is None
assert ct['observed_command_seconds']==summary['inner_seconds']==(ct['observed_command_end_ns']-ct['started_monotonic_ns'])/1e9<=285
assert summary['start_ns']<=ct['started_monotonic_ns']<=ob['observed_before_final_write_ns']<=ct['observed_command_end_ns']<=summary['postwrite_ns']
assert ob['observed_before_final_write_ns']-ob['started_monotonic_ns']<255e9
admission_hash=sha((B/'admissions/R04-E11-FIT01.json').read_bytes())
assert all(x['admission_sha256']==admission_hash for x in (outer_receipt,ct,ob))
cpid,gpid,apid,wpid,npid=ct['coordinator_pid'],ct['anchor_pid'],ct['controller_pid'],ob['worker_pid'],report['numeric_child_exit']['child_pid']
assert ct['observed_group_pids']==sorted([gpid,apid,wpid,npid])
assert len({cpid,gpid,apid,wpid,npid})==5 and outer_receipt['coordinator_pid']==cpid
for label, record, pid, ppid, pgid, extra in [('C',ct['startup_metadata'],cpid,None,cpid,[]),('A',ob['startup_metadata'],apid,cpid,gpid,[]),('W',read(W/'STARTUP.json'),wpid,apid,gpid,['E08_OWNED_PGID']),('N',result['startup_metadata'],npid,wpid,gpid,['E08_OWNED_PGID','ADAPTER_AGGREGATE_ROOT','ADAPTER_ATTEMPT_FD'])]:
    assert record['pid']==pid and record['pgid']==pgid and record['sid']==cpid
    if ppid is not None:assert record['ppid']==ppid
    assert record['environment_exact'] is True and record['isolated'] is True and record['no_site'] is True and record['no_bytecode'] is True
    assert record['runtime']==admission['runtime']['path'] and record['version']==admission['runtime']['version']
    assert record['keys']==sorted(list(admission['environment'])+extra)
    for k,v in admission['environment'].items():assert record['fixed_values'][k]==v
    if extra:assert record['fixed_values']['E08_OWNED_PGID']==str(gpid)
assert result['startup_metadata']['fixed_values']['ADAPTER_ATTEMPT_FD']=='3'
session=W/'attempt/session';claim=read(session/'claim.json');start=read(session/'start.json');marker=read(session/'child_started.json');child=read(session/'child_report.json');exit_record=read(session/'exit.json')
assert claim['spec']['sources']==freeze['sources'] and claim['spec']['command']==admission['numeric_argv']
assert claim['spec_sha256']==sha(canon(claim['spec']))==start['spec_sha256']
assert claim['reserved_by_pid']==wpid and claim['spec']['attempt_id']=='R04-E11-FIT01'
for x in (start,marker,child,exit_record):assert x['claim_sha256']==sha((session/'claim.json').read_bytes())
for x in (marker,child,exit_record):
    assert x['start_sha256']==sha((session/'start.json').read_bytes()) and x['parent_pid']==wpid and x['child_pid']==npid
    assert x['mock_process_fixture'] is False
assert child['child_started_sha256']==sha((session/'child_started.json').read_bytes())
assert report['child_report_sha256']==sha((session/'child_report.json').read_bytes()) and child['result']==result
assert exit_record==report['numeric_child_exit'] and exit_record['exit_code']==0 and exit_record['reaped'] is True and exit_record['unresolved_process'] is False
assert child['success'] is True and child['scientific_poison'] is False and len(child['trials'])==1
trial=child['trials'][0];assert trial['fixture'] is True and trial['poisoned'] is False and trial['failure'] is None and trial['root']==str(J)
trial_dir=next((session/'trials').iterdir());binding=read(trial_dir/'journal.json');trial_meta=read(trial_dir/'trial.json')
assert trial_meta['root']==str(T) and binding['identity']['root']==str(J)
assert binding['identity_sha256']==sha(canon(binding['identity']))==trial['identity_sha256']
assert not list(session.rglob('*poison*')) and not list(J.rglob('*failure*'))
assert result['timing']['fit_and_seal_seconds']<240
assert all(x.get('scientific_acceptance') is False for x in (report,result,ct,ob,outer_receipt))
control=read(admission['control_path']);assert control['mode']=='active' and any(w.get('role')=='experiments' and w.get('task_id')=='R04-E11-FULLFIT-REFUSAL-SMOKE01' and w.get('thread_id')=='01a162e0-7b20-7833-96d1-9d90d0579895' for w in control['workers'])
assert not any(os.path.lexists(p) for p in admission['stop_paths'])
process=dict(total_seconds=summary['total_seconds'],inner_seconds=summary['inner_seconds'],external_overhead_seconds=summary['external_overhead_seconds'],C=cpid,G=gpid,A=apid,W=wpid,N=npid,actual_C_A_W_N_environment_records=True,G_environment_evidence='source guard plus READY only; no separate G metadata record',all_direct_owners_reaped=True,owned_group_and_session_clear=True,one_consumed_slot=True)
details=dict(schema='E11-stdlib-retrospective-audit-v1',journal_files=len(raw_rows),journal_bytes=idx['bytes'],pool_objects=len(objects),pool_pack_bytes=len(pack),typed_snapshot_references_verified=refs_seen,calls=len(calls),snapshots=len(calls)*2,proxy=committed,epochs=steps,parameter_updates=120*78,scalar_gradient_adam_float_relations=120*78*3,scalar_forward_audits=26,scalar_float_comparisons=float_relations,max_absolute_scalar_error=max_error,tolerance=dict(rtol=1e-13,atol=1e-14),selected_epoch=selected_epoch,terminal_step=120,minimum_tie_count=1,actual_tie_case_covered=False,gate_minimum=min(cp_values),development_ce=returned['development']['ce'],development_accuracy=returned['development']['accuracy'],full_returned_state_exact=True,refusals=refusals,censuses=censuses,negative_gates=negative,learner_invocations=0,numpy_or_project_imports=0)
details['process']=process
(B/'review/FIT_RAW_INVENTORY.json').write_bytes(json.dumps(dict(schema='E11-independent-raw-inventory-v1',files=inventory,total_bytes=sum(x['bytes'] for x in inventory)),sort_keys=True,indent=2).encode()+b'\n')
(B/'review/FIT_SCALAR_AUDIT.json').write_bytes(json.dumps(details,sort_keys=True,indent=2).encode()+b'\n')
print(json.dumps(details,sort_keys=True))
