"""Independent retrospective byte/scalar checks; imports stdlib only.

Reads the single retained CONTEST01. No project imports, RNG, learner invocation,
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
W = B / 'check_runs/R04_E12_CONTEST01'
O = B / 'outer_runs/R04_E12_CONTEST01'
C = B / 'check_runs/R04_E12_CONTEST01_OVERHEAD'
sha = lambda raw: hashlib.sha256(raw).hexdigest()
canon = lambda x: json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode()
jcanon = lambda x: json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
read = lambda p: json.loads(Path(p).read_bytes())
report = read(W / 'REPORT.json')
result = report['result']
J = Path(result['journal_root'])
T = J.parent
plan = read(B / 'CONTEST_PLAN.json')
admission = read(B / 'admissions/R04-E12-CONTEST01.json')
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
assert sum(x['bytes'] for x in result['artifacts']) == result['auxiliary_bytes'] <= 2*1024**2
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
assert offset == len(pack) and len(objects) <= 2527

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
assert identity == idx['identity'] and identity['sources'] == freeze['journal_sources']
assert identity['root'] == str(J) and identity['cap'] == 1735782 and identity['deadline_seconds'] == 240
assert identity['storage_limit']==12582912 and identity['max_calls']==320 and identity['max_stages']==4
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
    assert intent['completed_lower_bound'] == receipt['actual_charge'] <= core['reserved']
    committed += receipt['actual_charge']; assert receipt['completed_after'] == committed
    assert registry[seq-1] == dict(sequence=seq, name=core['name'], core_sha256=intent['core_sha256'])
    before, output = read(directory / 'before.json'), read(directory / 'output.json')
    assert before['version'] == output['version'] == 2
    calls.append(dict(core=core, before=decode(before['tree']), output=decode(output['tree']), receipt=receipt))
    previous = sha((directory / 'intent.json').read_bytes())
assert len(calls) == len(registry) == 298 and committed == completion['total'] == result['proxy']
assert completion['last_closed_intent_sha256'] == previous
assert completion['registry_sha256'] == sha((J / 'registry.json').read_bytes())
assert completion['stage_registry_sha256'] == sha((J / 'stage_registry.json').read_bytes())
stage = next((J / 'stages').iterdir()); si = read(stage / 'intent.json'); sr = read(stage / 'receipt.json')
assert len(list((J/'stages').iterdir()))==1 and len(read(J/'stage_registry.json')['entries'])==1
assert si['phase'] == 'closed' and si['core_sha256'] == sha(jcanon(si['core'])) == sr['core_sha256']
assert si['receipt_sha256'] == sha((stage / 'receipt.json').read_bytes())
assert sr['call_names'] == [x['core']['name'] for x in calls]
assert sr['terminal_call'] == completion['required_calls'][0] == calls[-1]['core']['name']
assert sr['actual_charge'] == sr['completed_after'] == committed and sr['completed_before'] == 0
assert sr['terminal_receipt_sha256']==completion['receipts'][calls[-1]['core']['name']]

fit = read(T/'BRIDGE_CONTEST.json'); terminal=read(T/'BRIDGE_TERMINAL.json'); returned=read(T/'RETURNED_RESULT.json')
assert calls[-1]['output']['value']==terminal and calls[-1]['before']==calls[-1]['output']['state']=={}
keys=('w','b','v','c')
def state(s, step=None):
    assert set(s)=={'p','m','v','age','ids','born','step','next_id'}
    if step is not None: assert s['step']==step
    assert type(s['step']) is int and 0<=s['step']<=120 and s['next_id']==8
    ids=values(s['ids']);h=len(ids);assert 5<=h<=8 and ids==sorted(set(ids)) and set(ids)<=set(range(8))
    assert values(s['born'])==[0]*h and s['ids']['dtype']==s['born']['dtype']=='<i8'
    assert s['ids']['shape']==s['born']['shape']==[h]
    shapes={'w':[2,h],'b':[h],'v':[h,6],'c':[6]}
    for g in ('p','m','v','age'):
        assert set(s[g])==set(keys)
        for k in keys:
            ref=s[g][k];v=values(ref);assert ref['shape']==shapes[k] and ref['dtype']==('<i8' if g=='age' else '<f8')
            if g=='age':assert v==[s['step']]*len(v)
            if g=='v':assert all(x>=0 for x in v)
    return {g:{k:values(s[g][k]) for k in keys} for g in ('p','m','v','age')}
def state_digest(s):
    h=hashlib.sha256()
    for g in ('p','m','v','age'):
        for k in keys:
            r=s[g][k];h.update(g.encode()+k.encode()+str(tuple(r['shape'])).encode()+('int64' if g=='age' else 'float64').encode());h.update(objects[r['id']]['raw'])
    for k in ('ids','born'):h.update(k.encode()+objects[s[k]['id']]['raw'])
    h.update(str((s['next_id'],s['step'])).encode());return h.hexdigest()
def flatten(x):return [v for row in x for v in flatten(row)] if isinstance(x,list) else [x]
fixture=read(T/'FIXTURE_ROWS.json');fh=hashlib.sha256()
for partition in ('fit','gate','development'):
    ph=hashlib.sha256()
    for a in fixture['partition_rows'][partition]:
        data=flatten(a['rows']);raw=struct.pack('<'+('d' if a['dtype_str']=='<f8' else 'q')*len(data),*data)
        assert sha(raw)==a['c_order_sha256'];header=str(tuple(a['shape'])).encode()+a['dtype'].encode();ph.update(header+raw);fh.update(header+raw)
    assert ph.hexdigest()==fixture['row_order_sha256'][partition]
assert fh.hexdigest()==fixture['specification']['sha256']==plan['fixture_sha256']
# The already accepted E11 raw witness binds identical seed17 initialization and
# the120 absolute epoch stream identities. No RNG or learner is called here.
old=B.with_name('adapter_fullfit_smoke_v1');old_review=read(old/'review/FIT_EVIDENCE_REVIEW.json');old_inventory=old/'review/FIT_RAW_INVENTORY.json'
assert sha(old_inventory.read_bytes())==old_review['bindings'][str(old_inventory)]
old_fit_row=next(x for x in read(old_inventory)['files'] if x['path'].endswith('/BRIDGE_FIT.json'))
assert sha(Path(old_fit_row['path']).read_bytes())==old_fit_row['sha256']
old_fit=read(old_fit_row['path']);assert fit['initial_state']==old_fit['initial_state'] and fit['streams']==old_fit['streams']
X=fixture['partition_rows']['fit'][0]['rows'];Y=fixture['partition_rows']['fit'][1]['rows']
max_error=0.;float_relations=0;gradient_relations=0;forward_checks=0;parameters=0;clip_count=0
def near(a,b):
    global max_error,float_relations
    assert math.isfinite(a) and math.isfinite(b);err=abs(a-b);max_error=max(max_error,err);float_relations+=1
    assert err<=1e-14+1e-13*abs(b),(a,b,err)
def forward(p,x,y):
    width=len(p['b']);hidden=[math.tanh(sum(x[z]*p['w'][z*width+h] for z in range(2))+p['b'][h]) for h in range(width)]
    logits=[sum(hidden[h]*p['v'][h*6+c] for h in range(width))+p['c'][c] for c in range(6)]
    m=max(logits);exp=[math.exp(z-m) for z in logits];den=sum(exp)
    return hidden,[z/den for z in exp],math.log(den)-(logits[y]-m),int(max(range(6),key=lambda c:logits[c])==y)
def metric(s,lossref,correctref=None,part='gate'):
    global forward_checks
    p=state(s)['p'];xs,ys=[a['rows'] for a in fixture['partition_rows'][part]]
    assert lossref['dtype']=='<f8' and lossref['shape']==[2]
    for i,(x,y) in enumerate(zip(xs,ys)):
        _,_,loss,correct=forward(p,x,y);near(loss,values(lossref)[i])
        if correctref is not None:assert correct==values(correctref)[i]
    forward_checks+=1;return sum(values(lossref))/2
def update(oldref,newref,stream):
    global gradient_relations,parameters,clip_count
    old=state(oldref);new=state(newref,oldref['step']+1);width=len(values(oldref['ids']))
    assert oldref['ids']==newref['ids'] and oldref['born']==newref['born'] and oldref['next_id']==newref['next_id']
    grads={k:[0.]*len(old['p'][k]) for k in keys}
    for i in stream:
        hidden,prob,_,_=forward(old['p'],X[i],Y[i]);residual=[(prob[c]-int(c==Y[i]))/4 for c in range(6)]
        dh=[sum(residual[c]*old['p']['v'][z*6+c] for c in range(6))*(1-hidden[z]*hidden[z]) for z in range(width)]
        for c in range(6):grads['c'][c]+=residual[c]
        for z in range(width):
            grads['b'][z]+=dh[z]
            for d in range(2):grads['w'][d*width+z]+=X[i][d]*dh[z]
            for c in range(6):grads['v'][z*6+c]+=hidden[z]*residual[c]
    norm=math.sqrt(sum(sum(z*z for z in grads[k]) for k in keys));scale=min(1.,5/max(norm,1e-300));clip_count+=int(scale<1)
    for k in keys:
        for i,g in enumerate(grads[k]):
            g*=scale;m=.9*old['m'][k][i]+.1*g;v=.999*old['v'][k][i]+(.001*g)*g;age=old['age'][k][i]+1
            val=old['p'][k][i]-(.003*(m/(1-.9**age)))/(math.sqrt(v/(1-.999**age))+1e-8)
            for expected,actual in [(m,new['m'][k][i]),(v,new['v'][k][i]),(val,new['p'][k][i])]:near(expected,actual);gradient_relations+=1
    n=sum(len(v) for v in old['p'].values());assert n==9*width+6;parameters+=n
    return int(scale<1)
E=lambda h:1242*h+2116;I=lambda h:192*h+587;D=lambda h:512+6*h;CP=lambda h:594*h+1290;OUT=lambda h:594*h+1288;EX=lambda h:4188*h+5419
COPY=lambda h,hp:424*h+562 if hp==h else 546*h+688
NORM=lambda h:154*h+365;GATE=lambda h:170*h+707;SELECT=lambda h,hp:120*(h+hp)+932
ctx=dict(current=None,best=None,alternatives=[]);streams={};cp_values=[];decisions=[];updates=[];deletions=[];clones=[];selections=[];event_end=None;extra=0;pending=[];chosen=None;event=None;actual_events=[]
for row in calls[:-1]:
    q=row['core']['request'];cat=q['category'];before=row['before'];out=row['output'];value=out['value'];assert before==ctx
    width=0 if before['current'] is None else len(values(before['current']['ids']))
    expected_q=dict(category=cat,arm='candidate',seed=17)
    if cat=='initialization_input_validation':
        cost=I(8);assert value==fit['initial_state'];s=state(value,0);assert values(value['ids'])==list(range(8))
        for g in ('m','v','age'):assert all(all(z==0 for z in v) for v in s[g].values())
        assert all(z==0 for k in ('b','c') for z in s['p'][k]);ctx=dict(current=value,best=None,alternatives=[])
    elif cat=='epoch_stream':
        cost=85;ep=q['epoch'];expected_q['epoch']=ep;assert ep not in streams and len(value)==1
        assert value[0]['dtype']=='<i8' and value[0]['shape']==[4];streams[ep]=values(value[0]);assert sorted(streams[ep])==[0,1,2,3]
        assert fit['streams'][ep]==dict(epoch=ep,indices=value[0])
    elif cat.startswith('train_'):
        branch=cat[len('train_'):];ep=q['epoch'];assert ep in streams
        if branch.startswith('ordinary'):
            oldref=ctx['current'];newref=out['state']['current'];ctx=dict(ctx,current=newref)
        else:
            assert branch in ('continue','delete') and len(ctx['alternatives'])==2
            slot=1 if branch=='continue' else 0;oldref=ctx['alternatives'][slot];newref=out['state']['alternatives'][slot]
            alts=list(ctx['alternatives']);alts[slot]=newref;ctx=dict(ctx,alternatives=alts)
        assert oldref['step']==ep;h=len(values(oldref['ids']));cost=E(h);expected_q.update(epoch=ep,learning_rate=.003,width=h)
        clipped=update(oldref,newref,streams[ep]);assert value==[1,clipped];updates.append(dict(epoch=ep,branch=branch,width=h))
    elif cat=='checkpoint':
        ep=q['epoch'];cost=CP(width);expected_q.update(epoch=ep,width=width,partition='gate',row_order='fixture_native_order')
        cp=fit['checkpoints'][len(cp_values)];rec=value['record'];assert cp['epoch']==ep==ctx['current']['step'] and cp['state']==value['checkpoint']==ctx['current']
        assert cp['gate_losses']==value['gate_losses'] and cp['gate_correct']==value['gate_correct'];avg=metric(cp['state'],cp['gate_losses'],cp['gate_correct'])
        assert rec['ce']==avg and rec['accuracy']==sum(values(cp['gate_correct']))/2 and rec==terminal['history'][len(cp_values)]
        best=not cp_values or avg<min(cp_values);assert rec==dict(epoch=ep,ce=avg,accuracy=rec['accuracy'],width=width,step=ep,state_sha256=state_digest(cp['state']),new_best=best)
        if best:ctx=dict(ctx,best=cp['state'])
        cp_values.append(avg)
    elif cat=='opportunity_decision':
        event_end=q['end_epoch'];expected_q['end_epoch']=event_end;cost=D(width);extra+=cost;grow=event_end in (20,60,100);hp=width+4 if grow else width-1
        assert value==dict(kind='grow' if grow else 'delete',amount=4 if grow else 1,hp=hp,legal=not grow)
        w=max(width,hp);addition=0 if grow else EX(width);future=sum(t>event_end for t in (20,40,60,80,100,120))*D(48)
        tail=(120-event_end)*(E(w)+85)+(120-event_end)//5*CP(w)+OUT(max(8,w))+future
        reserve=2*(E(width)+85)+addition+CP(w)+tail;spent=row['receipt']['completed_after'];admitted=not grow and spent+reserve<=3373020 and extra+addition+future<=439959
        assert admitted==(not grow)
        event=dict(end_epoch=event_end,event_clock=event_end//5,kind=value['kind'],width_before=width,proposed_width=hp,admitted=admitted,predecision_spent=spent,reservation=reserve,total_cap=3373020,extra_cap=439959)
        if grow:event.update(action='continue',width_after=width);actual_events.append(event)
        be=fit['events'][len(decisions)];assert be['before_state']==before['current'] and be['end_epoch']==event_end and be['admitted']==admitted and be['eligible_count']==width
        if grow:assert be['branches']==[] and be['selected_order']==0
        decisions.append(dict(end=event_end,width_before=width,proposed_width=hp,legal=not grow,admitted=admitted,predecision_spent=spent,reservation=reserve,extra_with_future=extra+addition+future))
        pending=[];chosen=None
    elif cat=='all_row_deletion_norms':
        cost=NORM(width);s=state(ctx['current']);observed=values(value);assert len(observed)==width
        expected=[sum(x*x for x in s['p']['v'][i*6:(i+1)*6]) for i in range(width)]
        for a,v in zip(expected,observed):near(a,v)
        eligible=[i for i,born in enumerate(values(ctx['current']['born'])) if event_end//5-born>=2]
        chosen=min(eligible,key=lambda i:(observed[i],values(ctx['current']['ids'])[i]));norm_ties=sum(observed[i]==observed[chosen] for i in eligible)
    elif cat in ('deletion_copy','continuation_copy'):
        delete=cat=='deletion_copy';hp=width-1 if delete else width;cost=COPY(width,hp);expected_q.update(source_width=width,target_width=hp);state(value,ctx['current']['step'])
        if not delete:assert value==ctx['current'];clones.append(event_end)
        else:
            assert chosen is not None;keep=[i for i in range(width) if i!=chosen]
            for g in ('p','m','v','age'):
                for k in keys:
                    src=values(ctx['current'][g][k]);want=src if k=='c' else [src[d*width+i] for d in range(2) for i in keep] if k=='w' else [src[i*6+c] for i in keep for c in range(6)] if k=='v' else [src[i] for i in keep]
                    assert values(value[g][k])==want
            for k in ('ids','born'):assert values(value[k])==[values(ctx['current'][k])[i] for i in keep]
            assert value['step']==ctx['current']['step'] and value['next_id']==ctx['current']['next_id']
            deletions.append(dict(end=event_end,deleted_stable_id=values(ctx['current']['ids'])[chosen],physical_index=chosen,before_width=width,after_width=hp,step=value['step'],norm_minimum_tie_count=norm_ties))
        ctx=dict(ctx,alternatives=ctx['alternatives']+[value]);be=fit['events'][len(decisions)-1];assert be['branches'][1 if delete else 0]['initial_state']==value
    elif cat=='candidate_final_gate':
        ix=len(pending);assert ix<2;s=ctx['alternatives'][1-ix];h=len(values(s['ids']));cost=GATE(h);expected_q.update(width=h,partition='gate',row_order='fixture_native_order')
        assert s['step']==event_end and set(value)=={'ce','losses'};avg=metric(s,value['losses']);assert value['ce']==avg
        pending.append(dict(kind='continue' if ix==0 else 'delete',state=s,width=h,order=ix,losses=value['losses'],ce=avg))
        be=fit['events'][len(decisions)-1]['branches'][ix];assert be['final_state']==s and be['losses']==value['losses']
    elif cat=='paired_selection':
        cost=SELECT(width,width-1);assert len(pending)==2;base,challenger=pending
        gains=[a-b for a,b in zip(values(base['losses']),values(challenger['losses']))];mean=sum(gains)/2;se=math.sqrt(sum((v-mean)**2 for v in gains))/math.sqrt(2);eligible=-mean<=.002
        base.update(mean_gain=0.,empirical_se=0.,eligible=True,score=base['ce']+.001*base['width']);challenger.update(mean_gain=mean,empirical_se=se,eligible=eligible,score=challenger['ce']+.001*challenger['width'])
        winner=min([base]+([challenger] if eligible else []),key=lambda x:(x['score'],x['width'],x['order']))
        assert set(value)==set(winner)
        for k in value:
            if k in ('mean_gain','empirical_se','score'):near(value[k],winner[k])
            else:assert value[k]==winner[k]
        assert out['state']==ctx;ctx=dict(ctx,current=value['state'],alternatives=[])
        event.update(action=winner['kind'],width_after=winner['width'],paired_mean_gain=mean,paired_se=se);actual_events.append(event);extra+=EX(width)
        assert fit['events'][len(decisions)-1]['selected_order']==winner['order']
        selections.append(dict(end=event_end,selected_kind=winner['kind'],selected_order=winner['order'],after_width=winner['width'],continuation_ce=base['ce'],challenger_ce=challenger['ce'],paired_mean_gain=mean,empirical_se=se,eligible=eligible,continuation_score=base['score'],challenger_score=challenger['score'],exact_score_tie=base['score']==challenger['score'],alternatives_cleared=True))
    elif cat=='restore_and_development':
        h=len(values(ctx['best']['ids']));cost=OUT(h);expected_q.update(selected_epoch=ctx['best']['step'],partition='development',row_order='fixture_native_order')
        assert value['selected_state']==ctx['best']==fit['selected_state']==terminal['selected_state'];assert value['development']==terminal['development'];assert fit['development']=={k:value['development'][k] for k in ('losses','correct')}
        avg=metric(ctx['best'],value['development']['losses'],value['development']['correct'],'development');assert value['development']['ce']==avg and value['development']['accuracy']==sum(values(value['development']['correct']))/2
    else:raise AssertionError(cat)
    assert q==expected_q and row['core']['reserved']==row['receipt']['actual_charge']==cost
    if cat!='paired_selection':assert out['state']==ctx
assert calls[-1]['core']['reserved']==calls[-1]['receipt']['actual_charge']==0
assert len(updates)==126 and parameters==sum(9*x['width']+6 for x in updates) and gradient_relations==3*parameters and forward_checks==32
assert sorted(streams)==list(range(120)) and [x['epoch'] for x in fit['checkpoints']]==list(range(0,121,5))
assert [u['epoch'] for u in updates if u['branch'].startswith('ordinary')]==[i for i in range(120) if i not in (38,39,78,79,118,119)]
for end in (40,80,120):assert [(u['branch'],u['epoch']) for u in updates if u['branch'] in ('continue','delete') and u['epoch'] in (end-2,end-1)]==[('continue',end-2),('continue',end-1),('delete',end-2),('delete',end-1)]
assert ctx['current']==fit['terminal_state'] and ctx['current']['step']==120 and len(actual_events)==len(terminal['events'])==6
for expected,actual in zip(actual_events,terminal['events']):
    assert set(expected)==set(actual)
    for k in expected:
        if k in ('paired_mean_gain','paired_se'):near(expected[k],actual[k])
        else:assert expected[k]==actual[k]
selected=min(range(25),key=lambda i:cp_values[i]);selected_epoch=selected*5;tie_count=sum(x==min(cp_values) for x in cp_values)
assert fit['selected_state']==fit['checkpoints'][selected]['state'] and selected_epoch==fit['selected_epoch']==returned['selected_epoch']
assert returned['history']==terminal['history'] and returned['events']==terminal['events'] and returned['work']==committed and returned['terminal_step']==120
assert terminal['selected_state_sha256']==state_digest(fit['selected_state'])
for g in ('p','m','v','age'):
    for k in keys:
        a=returned['selected_state'][g][k];ref=fit['selected_state'][g][k];assert a['dtype_str']==ref['dtype'] and a['shape']==ref['shape'] and flatten(a['rows'])==values(ref) and a['c_order_sha256']==sha(objects[ref['id']]['raw'])
for k in ('ids','born'):
    a=returned['selected_state'][k];ref=fit['selected_state'][k];assert a['dtype_str']==ref['dtype'] and a['shape']==ref['shape'] and a['rows']==values(ref) and a['c_order_sha256']==sha(objects[ref['id']]['raw'])
assert returned['selected_state']['step']==selected_epoch and returned['selected_state']['next_id']==8
for k in ('losses','correct'):
    a=returned['development'][k];ref=fit['development'][k];assert a['dtype_str']==ref['dtype'] and a['shape']==ref['shape'] and a['rows']==values(ref) and a['c_order_sha256']==sha(objects[ref['id']]['raw'])
assert returned['development']['ce']==sum(values(fit['development']['losses']))/2 and returned['development']['accuracy']==sum(values(fit['development']['correct']))/2
actions=[x['selected_kind'] for x in selections];path=next(x for x in plan['width_paths'] if x['actions']==actions);selected_width=len(values(fit['selected_state']['ids']))
variant=next(x for x in path['selected_width_variants'] if x['selected_width']==selected_width)
assert variant['proxy']==committed and path['pre_output_proxy']+OUT(selected_width)==committed and path['parameter_updates']==parameters and path['extra_used']==extra
algorithm_extra_used=extra
assert terminal['operations']==[dict(name=x['core']['name'],category=x['core']['request']['category'],reserved=x['core']['reserved'],committed_total=x['receipt']['completed_after']) for x in calls[:-1]]
assert terminal['arm']==returned['arm']==fit['arm']=='candidate' and terminal['seed']==returned['seed']==fit['seed']==17
assert terminal['status']=='complete_failure_free' and terminal['terminal_epoch']==fit['terminal_epoch']==120
metadata_sizes={'regular':[],'branch':[],'terminal':[]}
for directory,row in zip(sorted((J/'calls').iterdir()),calls):
    cat=row['core']['request'].get('category');ep=row['core']['request'].get('epoch')
    group='terminal' if cat is None else 'branch' if cat in ('all_row_deletion_norms','deletion_copy','continuation_copy','train_continue','train_delete','candidate_final_gate','paired_selection') or cat=='epoch_stream' and ep in (38,39,78,79,118,119) else 'regular'
    metadata_sizes[group].append(sum(q.stat().st_size for q in directory.iterdir()))
assert {k:len(v) for k,v in metadata_sizes.items()}==dict(regular=261,branch=36,terminal=1)
assert all(max(metadata_sizes[k])<=cap for k,cap in [('regular',28672),('branch',40960),('terminal',262144)])
for projected,actual in zip(path['admission_projections'],decisions):
    assert all(projected[k]==v for k,v in actual.items() if k not in ('end','predecision_spent'))
    assert projected['end_epoch']==actual['end'] and projected['spent_after_decision']==actual['predecision_spent']
audit=read(T/'CONTEST_AUDIT.json');assert audit==result['audit']
assert audit['paired_selections']==selections and audit['physical_deletions']==[{k:v for k,v in x.items() if k!='norm_minimum_tie_count'} for x in deletions]
assert audit['continuation_clones']==clones==[40,80,120] and audit['update_width_sequence']==[x['width'] for x in updates]
assert audit['independent_gradient_adam_checks']==126 and audit['independent_forward_checks']==32 and audit['parameter_updates']==parameters
assert audit['width_path']==actions and audit['selected_width']==selected_width and audit['selected_epoch']==selected_epoch and audit['minimum_tie_count']==tie_count
assert result['proxy']==report['proxy']==committed and result['parameter_updates']==report['parameter_updates']==parameters and result['selected_deletion_edits']==actions.count('delete')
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
admission_hash=sha((B/'admissions/R04-E12-CONTEST01.json').read_bytes())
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
outer_claim=read(O/'CLAIM.json');coordinator_claim=read(C/'CLAIM.json')
assert outer_claim['consumed'] is True and outer_claim['never_retry'] is True and outer_claim['started_ns']==summary['start_ns']
assert outer_claim['attempt_id']==coordinator_claim['attempt_id']=='R04-E12-CONTEST01'
assert outer_claim['admission_sha256']==coordinator_claim['admission_sha256']==admission_hash
assert ct['startup_metadata']['ppid']==outer_claim['outer_pid']
assert coordinator_claim['coordinator_pid']==cpid and coordinator_claim['consumed'] is True and coordinator_claim['uncertain_attempt_must_never_resume'] is True
assert coordinator_claim['output_root']==str(W) and coordinator_claim['overhead_root']==str(C) and coordinator_claim['claim_path']==str(C/'CLAIM.json')
assert ct['claim_consumed'] is ob['claim_consumed'] is True and ct['cleanup_deadline_ns']<=ct['started_monotonic_ns']+285e9
session=W/'attempt/session';claim=read(session/'claim.json');start=read(session/'start.json');marker=read(session/'child_started.json');child=read(session/'child_report.json');exit_record=read(session/'exit.json')
assert claim['spec']['sources']==freeze['journal_sources'] and claim['spec']['command']==admission['numeric_argv']
assert claim['spec']['plan_path']==str(B/'CONTEST_PLAN.json') and claim['spec']['plan_sha256']==sha((B/'CONTEST_PLAN.json').read_bytes())
assert claim['spec']['source_freeze_path']==str(B/'SOURCE_FREEZE.json') and claim['spec']['source_freeze_sha256']==sha((B/'SOURCE_FREEZE.json').read_bytes())
assert claim['spec']['resource_limits']==dict(seconds=255,aggregate_bytes=16777216,threads=1)
assert claim['spec']['aggregate_root']==str(W/'attempt') and claim['spec']['output_root']==str(W/'attempt/outputs')
assert claim['spec_sha256']==sha(canon(claim['spec']))==start['spec_sha256']
assert claim['reserved_by_pid']==wpid and claim['spec']['attempt_id']=='R04-E12-CONTEST01'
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
control=read(admission['control_path']);assert control['mode']=='active' and any(w.get('role')=='experiments' and w.get('task_id')=='R04-E12-DEFAULT-DELETION-CONTEST01' and w.get('thread_id')=='01a162e0-7b20-7833-96d1-9d90d0579895' for w in control['workers'])
assert not any(os.path.lexists(p) for p in admission['stop_paths'])
process=dict(total_seconds=summary['total_seconds'],inner_seconds=summary['inner_seconds'],external_overhead_seconds=summary['external_overhead_seconds'],C=cpid,G=gpid,A=apid,W=wpid,N=npid,actual_C_A_W_N_environment_records=True,G_environment_evidence='source guard plus READY only; no separate G metadata record',all_direct_owners_reaped=True,owned_group_and_session_clear=True,one_consumed_slot=True)
details=dict(schema='E12-stdlib-retrospective-audit-v1',journal_files=len(raw_rows),journal_bytes=idx['bytes'],pool_objects=len(objects),pool_pack_bytes=len(pack),typed_snapshot_references_verified=refs_seen,calls=len(calls),snapshots=2*len(calls),proxy=committed,actual_training_epochs=len(updates),main_trajectory_epochs=120,unique_streams=len(streams),parameter_updates=parameters,scalar_gradient_adam_float_relations=gradient_relations,scalar_forward_audits=forward_checks,scalar_float_comparisons=float_relations,max_absolute_scalar_error=max_error,tolerance=dict(rtol=1e-13,atol=1e-14),clipped_updates=clip_count,selected_epoch=selected_epoch,selected_width=selected_width,terminal_width=len(values(fit['terminal_state']['ids'])),terminal_step=120,minimum_tie_count=tie_count,actual_tie_case_covered=tie_count>1,actual_score_tie_covered=any(x['exact_score_tie'] for x in selections),gate_minimum=min(cp_values),development_ce=returned['development']['ce'],development_accuracy=returned['development']['accuracy'],full_returned_state_exact=True,selected_state_distinct_from_terminal=fit['selected_state']!=fit['terminal_state'],decisions=decisions,physical_deletions=deletions,continuation_clones=clones,paired_selections=selections,width_path=actions,selected_deletion_edits=actions.count('delete'),extra_used=algorithm_extra_used,censuses=censuses,call_metadata_max_bytes={k:max(v) for k,v in metadata_sizes.items()},negative_gates=negative,learner_invocations=0,numpy_or_project_imports=0,initial_and_stream_reference='same pinned already accepted E11 raw fixture/initialization/absolute streams; no RNG invoked',process=process)
(B/'review/CONTEST_RAW_INVENTORY.json').write_bytes(json.dumps(dict(schema='E12-independent-raw-inventory-v1',files=inventory,total_bytes=sum(x['bytes'] for x in inventory)),sort_keys=True,indent=2).encode()+b'\n')
(B/'review/CONTEST_SCALAR_AUDIT.json').write_bytes(json.dumps(details,sort_keys=True,indent=2).encode()+b'\n')
print(json.dumps(details,sort_keys=True))
