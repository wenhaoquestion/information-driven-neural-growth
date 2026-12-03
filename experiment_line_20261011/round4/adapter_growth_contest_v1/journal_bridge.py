"""Actual v2 Journal -> strict v2 normalized evidence DRAFT, never admission.

Future execution requires separately admitted NumPy 2.3.5. No model module is
imported. This module checks raw reductions, transport, physical state lineage,
call/cost grammar, and all retained endpoint/selection/work summaries. Numerical
forward/optimizer/proposal/ranking truth remains an external operation audit.
"""
import copy
import hashlib
import math
import struct
import numpy as np
from frozen_costs import Costs
from config_guard import checked_algorithm
from journal_reader import Rejected, need, keys, integer, canonical, equal, sha, DOMAIN


def width(s):
    return s['ids']['shape'][0]


class Raw:
    def __init__(self, pool, shape):
        self.pool=pool; self.shape=shape; self.virtual={}; self.derivations=[]
        self.transport_bytes=0;self.member_read_bytes=0;self.member_copy_bytes_upper=0;self.member_reads=0;self.max_member_bytes=0
        need(np.__version__=='2.3.5','source-matched NumPy required')

    def read(self, ref):
        self.member_reads+=1;self.member_read_bytes+=ref['nbytes'];self.max_member_bytes=max(self.max_member_bytes,ref['nbytes'])
        if ref['id'] in self.virtual:return self.virtual[ref['id']]
        self.member_copy_bytes_upper+=ref['nbytes'] # bytes slicing, conservative if Python reuses full span
        return self.pool.read_member(ref['id'])

    def array(self, ref):
        keys(ref,('id','dtype','shape','nbytes'))
        need(ref['dtype'] in ('<f8','<i8','|b1'),'witness dtype')
        raw=self.read(ref)
        need(len(raw)==ref['nbytes'],'witness bytes')
        a=np.frombuffer(raw,dtype=ref['dtype']).reshape(ref['shape'])
        need(bool(np.isfinite(a).all()),'nonfinite witness')
        return a

    def metric(self, value, n, correctness=False):
        keys(value,('losses','ce','accuracy','correct') if correctness else ('losses','ce'))
        a=self.array(value['losses']); need(value['losses']['dtype']=='<f8' and a.shape==(n,) and bool((a>=0).all()),'loss vector')
        ce=float(a.mean()); equal(value['ce'],ce)
        if correctness:
            b=self.array(value['correct']); need(value['correct']['dtype'] in ('|b1','<i8') and b.shape==(n,) and bool(((b==0)|(b==1)).all()),'correctness')
            # Native bool is required for current emitter; legacy int64 is
            # explicitly supported by the normalized reducer, not fabricated.
            if value['correct']['dtype']=='|b1': need(set(self.read(value['correct'])) <= {0,1},'noncanonical bool bytes')
            equal(value['accuracy'],float(b.mean()))
        return ce

    def state(self,s):
        keys(s,('p','m','v','age','ids','born','step','next_id'))
        h=integer(width(s),1,48); d=self.shape['d']; c=self.shape['c']
        integer(s['step']); integer(s['next_id'])
        geometry=dict(w=(d,h),b=(h,),v=(h,c),c=(c,))
        for group in ('p','m','v','age'):
            keys(s[group],geometry)
            for k,shape in geometry.items():
                a=self.array(s[group][k]); need(a.shape==shape and s[group][k]['dtype']==('<i8' if group=='age' else '<f8'),'state shape/dtype')
                if group=='age': need(bool(((a>=0)&(a<=s['step'])).all()),'age bound')
                if group=='v': need(bool((a>=0).all()),'negative second moment')
        ids=self.array(s['ids']); born=self.array(s['born'])
        need(s['ids']['dtype']==s['born']['dtype']=='<i8' and ids.shape==born.shape==(h,),'identity arrays')
        need(len(set(map(int,ids)))==h and bool((ids>=0).all()) and s['next_id']>int(ids.max()),'physical IDs')
        need(bool(((born>=0)&(born<=24)).all()),'birth metadata')
        return ids,born

    def state_digest(self,s):
        self.state(s); h=hashlib.sha256()
        for group in ('p','m','v','age'):
            for k in ('w','b','v','c'):
                a=self.array(s[group][k])
                h.update(group.encode()+k.encode()+str(a.shape).encode()+str(a.dtype).encode());h.update(self.read(s[group][k]))
        for k in ('ids','born'): h.update(k.encode()+self.read(s[k]))
        h.update(str((s['next_id'],s['step'])).encode());return h.hexdigest()

    def train(self,before,after):
        self.state(before);self.state(after)
        equal({k:before[k] for k in ('ids','born','next_id')},{k:after[k] for k in ('ids','born','next_id')})
        delta=math.ceil(self.shape['n']/128)
        need(after['step']==before['step']+delta,'complete absolute epoch step')
        for k in ('w','b','v','c'): need(bool((self.array(after['age'][k])==self.array(before['age'][k])+delta).all()),'age increment')

    def edit(self,before,after,kind,event,delete_ids=None):
        ids,born=self.state(before); ids2,born2=self.state(after)
        h=len(ids);hp=len(ids2); need(before['step']==after['step'],'edit step')
        if kind=='continue': equal(before,after);return
        if kind=='grow':
            k=hp-h;need(k>0 and after['next_id']==before['next_id']+k,'growth width/id')
            need(list(ids2)==list(ids)+list(range(before['next_id'],after['next_id'])) and list(born2)==list(born)+[event]*k,'growth identity')
            keep=list(range(h))
        else:
            need(kind=='delete' and hp<h and after['next_id']==before['next_id'],'delete width/next_id')
            keep=[j for j,x in enumerate(ids) if x in ids2]
            need(list(ids2)==list(ids[keep]) and list(born2)==list(born[keep]),'deletion order/birth')
            if delete_ids is not None: need(set(map(int,ids))-set(map(int,ids2))==set(delete_ids),'wrong deleted IDs')
        for group in ('p','m','v','age'):
            for k in ('w','b','v','c'):
                a=self.array(before[group][k]);b=self.array(after[group][k])
                if k=='c': need(np.array_equal(a,b),'output bias changed');continue
                axis=1 if k=='w' else 0
                if kind=='delete': need(np.array_equal(np.take(a,keep,axis=axis),b),'optimizer slice changed')
                else:
                    need(np.array_equal(np.take(b,keep,axis=axis),a),'growth retained slice')
                    if not(group=='p' and k=='v'): need(bool((np.take(b,range(h,hp),axis=axis)==0).all()),'nonzero new coordinate')

    def stream(self,chunks,seed,epoch,call_name):
        need(type(chunks) is list and chunks,'stream chunks')
        n=self.shape['n']; need(len(chunks)==math.ceil(n/128),'batch count')
        for j,r in enumerate(chunks):
            need(r['dtype']=='<i8' and r['shape']==[min(128,n-128*j)],'batch slice geometry')
        raw=b''.join(self.read(r) for r in chunks)
        # E13 reads the actual reserved stream; never regenerate its RNG output.
        # Absolute epoch/seed are bound by the call grammar and pinned producer.
        observed=np.frombuffer(raw,dtype='<i8')
        need(observed.shape==(n,) and sorted(map(int,observed))==list(range(n)),'actual complete permutation stream')
        header=dict(dtype='<i8',shape=[n],order='C',nbytes=len(raw)); hb=canonical(header)
        identifier=sha(DOMAIN+struct.pack('>Q',len(hb))+hb+raw)
        self.virtual[identifier]=raw;self.transport_bytes+=len(raw)
        ref={k:v for k,v in header.items() if k!='order'}|{'id':identifier}
        self.derivations.append(dict(call=call_name,epoch=epoch,chunks=chunks,derived=ref,copy_bytes=len(raw),hashed_bytes=len(DOMAIN)+8+len(hb)+len(raw)))
        return dict(epoch=epoch,indices=ref)


class Cursor:
    def __init__(self,stage,ctx): self.stage=stage;self.ctx=ctx;self.pos=0;self.used=[]
    def take(self,request,charge,*,changed=None,terminal=False):
        need(self.pos<len(self.stage['calls']),'missing call')
        row=self.stage['calls'][self.pos];self.pos+=1
        equal(row['core']['request'],request);equal(row['before'],self.ctx)
        need(row['receipt']['actual_charge']==charge,'actual cost mismatch')
        # Dynamic ranking reserves fallback as well; caller checks that separately.
        need(row['core']['reserved']>=charge,'underreservation')
        if changed is None: equal(row['output']['state'],self.ctx)
        else:
            expected=changed(copy.deepcopy(self.ctx),row['output']['value'],row['output']['state'])
            equal(row['output']['state'],expected);self.ctx=expected
        self.used.append(row);return row['output']['value']
    def done(self): need(self.pos==len(self.stage['calls']),'extra/unconsumed call')


class Bridge:
    def __init__(self,journal,shape,row_order_sha256,*,mode='full'):
        need(mode in ('full','engineering_fragment'),'explicit bridge mode')
        self.mode=mode
        self.algorithm=checked_algorithm(journal) if mode=='full' else None
        keys(shape,('d','c','n','g','v'))
        for v in shape.values(): integer(v,1)
        need(shape['c']==6 and shape['g']>=2,'frozen classifier geometry')
        keys(row_order_sha256,('fit','gate','development'))
        from journal_reader import hex64
        for h in row_order_sha256.values():hex64(h)
        self.j=journal;self.shape=shape;self.rows=row_order_sha256;self.raw=Raw(journal['pool'],shape)
        fixture=journal['identity']['config'].get('fixture')
        need(type(fixture)is dict and all(fixture.get(k)==v for k,v in shape.items()),'shape differs from durable fixture')
        self.cost=Costs(**shape);self.witness_bindings=[];self.raw_calls=[]

    def binding(self,row,state,partition,refs):
        request=row['core']['request']
        need(request.get('partition')==partition and request.get('row_order')=='fixture_native_order','missing/legacy partition witness')
        self.witness_bindings.append(dict(call=row['name'],receipt_sha256=row['receipt_sha256'],state_sha256=sha(canonical(state)),partition=partition,row_order_sha256=self.rows[partition],members=refs))

    def fit(self,stage,arm,seed):
        need(self.mode=='full','fragment mode cannot validate fit')
        checked_algorithm(self.j)
        c=self.cost;rw=self.raw;ctx={'current':None,'best':None,'alternatives':[]};cur=Cursor(stage,ctx)
        need(stage['name']==f'fit/{arm}/{seed}','fit stage name')
        request=stage['request'];keys(request,('arm','seed','initial_width','extra_cap','fixture'))
        equal([request['arm'],request['seed']],[arm,seed]);h0=request['initial_width'];integer(h0,4,48)
        if arm!='scratch':need(h0==8,'initial width')
        need(request['fixture']==self.j['identity']['config']['fixture'],'fixture identity')
        expected_extra=15*c.fixed(16)//100
        # Synthetic refusal fixtures may have a lower declared extra cap. This is
        # retained explicitly and prevents automatic scientific bundle assembly.
        integer(request['extra_cap']);need(request['extra_cap']<=expected_extra,'extra cap')
        calls=[];history=[];events=[];streams=[];best_ce=math.inf;best_epoch=None;largest=h0;extra=0;proposed=None
        def take(cat,charge,kw=None,change=None):
            req={'category':cat,'arm':arm,'seed':seed}|(kw or {})
            v=cur.take(req,charge,changed=change)
            row=cur.used[-1];expected_name=f'{stage["name"]}/{len(calls)+1:05d}/{cat}'
            need(row['name']==expected_name,'call ordinal/category name')
            if cat!='cached_ranking_and_possible_fallback':need(row['core']['reserved']==charge,'reservation differs from fixed charge')
            calls.append(dict(category=cat,cost=charge));return v
        def initialize(ctx,v,out):
            ids,born=rw.state(v);need(width(v)==h0 and v['step']==0 and v['next_id']==h0,'initial state')
            need(list(ids)==list(range(h0)) and bool((born==0).all()),'initial identity')
            for group in ('m','v','age'):
                for a in v[group].values():need(bool((rw.array(a)==0).all()),'initial optimizer')
            for k in ('b','c'):need(bool((rw.array(v['p'][k])==0).all()),'initial bias')
            ctx['current']=v;return ctx
        initial=take('initialization_input_validation',c.init(h0),change=initialize)
        cps=[]
        def checkpoint(epoch):
            nonlocal best_ce,best_epoch,largest
            s=cur.ctx['current'];h=width(s)
            def update(ctx,v,out):
                nonlocal best_ce,best_epoch
                keys(v,('record','checkpoint','gate_losses','gate_correct'));equal(v['checkpoint'],s)
                rec=v['record'];keys(rec,('epoch','ce','accuracy','width','step','state_sha256','new_best'))
                rw.metric(dict(losses=v['gate_losses'],correct=v['gate_correct'],ce=rec['ce'],accuracy=rec['accuracy']),self.shape['g'],True)
                improved=rec['ce']<best_ce
                equal(rec,dict(epoch=epoch,ce=rec['ce'],accuracy=rec['accuracy'],width=h,step=s['step'],state_sha256=rw.state_digest(s),new_best=improved))
                if improved:best_ce,best_epoch=rec['ce'],epoch;ctx['best']=v['checkpoint']
                return ctx
            v=take('checkpoint',c.checkpoint(h),dict(epoch=epoch,width=h,partition='gate',row_order='fixture_native_order'),update)
            cps.append(dict(epoch=epoch,state=s,gate_losses=v['gate_losses'],gate_correct=v['gate_correct']));history.append(v['record']);largest=max(largest,h)
            self.binding(cur.used[-1],s,'gate',[v['gate_losses'],v['gate_correct']])
        def stream(epoch):
            value=take('epoch_stream',c.stream(),dict(epoch=epoch))
            s=rw.stream(value,seed,epoch,cur.used[-1]['name']);streams.append(s)
        def train(kind,epoch,slot=None):
            old=cur.ctx['current'] if slot is None else cur.ctx['alternatives'][slot];h=width(old)
            def changed(ctx,v,out):
                need(type(v) is list and len(v)==2 and v[0]==math.ceil(self.shape['n']/128),'train update summary');integer(v[0],1);integer(v[1],0,v[0])
                new=out['current'] if slot is None else out['alternatives'][slot];rw.train(old,new)
                if slot is None:ctx['current']=new
                else:ctx['alternatives'][slot]=new
                return ctx
            take('train_'+kind,c.epoch(h),dict(epoch=epoch,learning_rate=.003,width=h),changed)
            return cur.ctx['current'] if slot is None else cur.ctx['alternatives'][slot]
        def copy_state(kind,hp,event,deleted=None):
            before=cur.ctx['current'];h=width(before)
            def changed(ctx,v,out):
                rw.edit(before,v,kind,event,deleted)
                if kind=='grow':
                    need(proposed is not None and np.array_equal(rw.array(v['p']['v'])[h:],rw.array(proposed)[:hp-h]),'growth outgoing rows differ from proposal')
                ctx['alternatives'].append(v);return ctx
            cat={'grow':'growth_copy','delete':'deletion_copy','continue':'continuation_copy'}[kind]
            return take(cat,c.copy_state(h,hp),dict(source_width=h,target_width=hp),changed)
        def gate(state,purpose):
            h=width(state);v=take(purpose,c.gate(h),dict(width=h,partition='gate',row_order='fixture_native_order'))
            rw.metric(v,self.shape['g']);self.binding(cur.used[-1],state,'gate',[v['losses']]);return v
        def row(kind,state,order,metric):return dict(kind=kind,state=state,width=width(state),order=order,**metric)
        def selector(rows,screened):
            base=rw.array(rows[0]['losses']);eligible=[]
            for r in rows:
                gain=base-rw.array(r['losses']);mean=float(gain.mean());se=float(gain.std(ddof=1)/np.sqrt(len(gain)))
                ok=r['kind']=='continue' or (mean>.002+.5*se if r['kind']=='grow' else -mean<=.002)
                r.update(mean_gain=mean,empirical_se=se,eligible=bool(ok),score=r['ce']+.001*r['width'])
                if ok:eligible.append(r)
            return min(eligible,key=lambda r:(r['score'],r['width'],r['order']))
        checkpoint(0);epoch=0
        while epoch<120:
            end=epoch+2;special=(arm=='candidate' and end in (20,40,60,80,100,120) or arm=='screened' and end%5==0)
            if not special:stream(epoch);train('ordinary',epoch);epoch+=1
            else:
                before=cur.ctx['current'];h=width(before);event=end//5;ids,born=rw.state(before)
                eligible_ids=[int(i) for i,b in zip(ids,born) if event-int(b)>=2]
                branches=[];records=[];fallback=False;ranked=[];rank_meta=None
                if arm=='candidate':
                    kind='grow' if (end//20)%2==1 else 'delete';k=min(4,5,48-h);hp=h+k if kind=='grow' else h-1
                    legal=(k>0 and k<=min(self.shape['d'],self.shape['c'])) if kind=='grow' else h>4 and bool(eligible_ids)
                    choice=take('opportunity_decision',c.decision(h),dict(end_epoch=end));equal(choice,dict(kind=kind,amount=k if kind=='grow' else 1,hp=hp,legal=legal));extra+=c.decision(h)
                    spent=sum(x['cost'] for x in calls);addition=c.contest_extra(h,hp,kind) if legal else 0;w=max(h,hp)
                    full=2*(c.epoch(h)+c.stream())+addition+c.checkpoint(w)+c.candidate_tail(w,end,max(largest,w))
                    cap=115*c.fixed(16)//100;future=sum(x>end for x in (20,40,60,80,100,120))*c.decision(48)
                    admitted=legal and spent+full<=cap and extra+addition+future<=request['extra_cap']
                    summary=dict(end_epoch=end,event_clock=event,kind=kind,width_before=h,proposed_width=hp,admitted=admitted,predecision_spent=spent,reservation=full,total_cap=cap,extra_cap=request['extra_cap'])
                    e=dict(end_epoch=end,before_state=before,admitted=admitted,eligible_count=len(eligible_ids),branches=branches,selected_order=0)
                    if not admitted:
                        for ep in (end-2,end-1):stream(ep);train('ordinary_after_refusal',ep)
                        summary.update(action='continue',width_after=h)
                    else:
                        if kind=='grow':
                            proposal=take('residual_svd_qr_proposal',c.proposal(h,k),dict(event=event));proposed=self.proposal(proposal,k,event,before);deleted=None
                        else:
                            norms=take('all_row_deletion_norms',c.norm(h));a=rw.array(before['p']['v']);equal(rw.array(norms).tolist(),(a*a).sum(axis=1).tolist())
                            j=min((j for j,i in enumerate(ids) if i in eligible_ids),key=lambda j:(rw.array(norms)[j],int(ids[j])));deleted=[int(ids[j])]
                        challenger=copy_state(kind,hp,event,deleted);continuation=copy_state('continue',h,event)
                        branches.extend([dict(kind='continue',initial_state=continuation),dict(kind=kind,initial_state=challenger)])
                        for ep in (end-2,end-1):stream(ep)
                        for order,slot in ((0,1),(1,0)):
                            b=branches[order]
                            for ep in (end-2,end-1):state=train(b['kind'],ep,slot)
                            b['final_state']=state
                        for order,b in enumerate(branches):
                            metric=gate(b['final_state'],'candidate_final_gate');b['losses']=metric['losses'];records.append(row(b['kind'],b['final_state'],order,metric))
                        expected=selector(records,False);selected=take('paired_selection',c.selection_pair(h,hp));equal(selected,expected)
                        e['selected_order']=selected['order'];summary.update(action=selected['kind'],width_after=selected['width'],paired_mean_gain=records[1]['mean_gain'],paired_se=records[1]['empirical_se'])
                        cur.ctx['current']=selected['state'];cur.ctx['alternatives']=[];extra+=addition
                else:
                    grows=sorted({min(k,5,48-h) for k in (4,8)}-{0});plan=take('screened_decision',c.decision(h),dict(event=event));equal(plan,dict(amounts=grows,eligible=len(eligible_ids)))
                    branches.append(dict(kind='continue',initial_state=copy_state('continue',h,event)))
                    if grows:
                        proposal=take('residual_svd_qr_proposal',c.proposal(h,max(grows)),dict(event=event));proposed=self.proposal(proposal,max(grows),event,before)
                    for k in grows:branches.append(dict(kind='grow',initial_state=copy_state('grow',h+k,event)))
                    if h>4:
                        next_row=cur.stage['calls'][cur.pos];rank_value=next_row['output']['value'];need(type(rank_value) is list and len(rank_value)==3,'rank output')
                        rank_meta=rank_value[2];need(type(rank_meta) is dict and type(rank_meta.get('fallback')) is bool,'rank metadata')
                        fallback=rank_meta['fallback'];rank=take('cached_ranking_and_possible_fallback',c.rank_cached(h,len(eligible_ids))+(c.rank_fallback(h,len(eligible_ids)) if fallback else 0),dict(eligible=len(eligible_ids)))
                        need(cur.used[-1]['core']['reserved']==c.rank_cached(h,len(eligible_ids))+c.rank_fallback(h,len(eligible_ids)),'rank reservation')
                        ranked=self.ranking(rank,before,event,eligible_ids)
                        for k in sorted({min(k,len(ranked),h-4) for k in (1,4)}-{0}):branches.append(dict(kind='delete',initial_state=copy_state('delete',h-k,event,ranked[:k])))
                    for ep in (end-2,end-1):stream(ep)
                    for order,b in enumerate(branches):
                        state=train(b['kind'],end-2,order);b.update(midpoint_state=state,midpoint_losses=None,final_state=None,losses=None)
                        metric={} if order==0 else gate(state,'structural_midpoint_gate')
                        if order:b['midpoint_losses']=metric['losses']
                        records.append(row(b['kind'],state,order,metric))
                    for r in records[1:]:r['score']=r['ce']+.001*r['width']
                    chosen=min(records[1:],key=lambda r:(r['score'],r['width'],r['order'])) if len(records)>1 else None
                    survivors=[records[0]]+([] if chosen is None else [chosen])
                    observed=take('screening_sort',c.screen_sort(len(records)-1));equal(observed,survivors)
                    orders=[r['order'] for r in survivors]
                    for r in survivors:
                        state=train(r['kind'],end-1,r['order']);r['state']=state;r.update(gate(state,'candidate_final_gate'))
                        branches[r['order']].update(final_state=state,losses=r['losses'])
                    expected=selector(survivors,True);selected=take('screened_full_selector',c.selection_screened([r['width'] for r in survivors]));equal(selected,expected)
                    cur.ctx['current']=selected['state'];cur.ctx['alternatives']=[]
                    summary=dict(end_epoch=end,event_clock=event,width_before=h,width_after=selected['width'],action=selected['kind'],screened_keep=1,survivor_orders=orders,rank=rank_meta,structural_midpoint_count=len(records)-1)
                    e=dict(end_epoch=end,before_state=before,eligible_count=len(eligible_ids),ranked_ids=ranked,fallback=fallback,branches=branches,survivor_order=None if chosen is None else chosen['order'],selected_order=selected['order'])
                events.append((e,summary));epoch=end
            if epoch%5==0:checkpoint(epoch)
        terminal_state=cur.ctx['current'];selected=cur.ctx['best'];h=width(selected)
        out=take('restore_and_development',c.output(h),dict(selected_epoch=best_epoch,partition='development',row_order='fixture_native_order'))
        keys(out,('selected_state','development'));equal(out['selected_state'],selected);rw.metric(out['development'],self.shape['v'],True)
        self.binding(cur.used[-1],selected,'development',[out['development']['losses'],out['development']['correct']])
        operations=[];work=0
        for r in cur.used:
            work+=r['receipt']['actual_charge'];operations.append(dict(name=r['name'],category=r['core']['request']['category'],reserved=r['core']['reserved'],committed_total=work))
        payload=dict(status='complete_failure_free',arm=arm,seed=seed,selected_state=selected,selected_epoch=best_epoch,terminal_epoch=120,terminal_step=terminal_state['step'],history=history,events=[x[1] for x in events],operations=operations,work=work,development=out['development'],fixture=request['fixture'],selected_state_sha256=rw.state_digest(selected))
        cur.ctx={};value=cur.take({'instrumentation':'fit_terminal_receipt'},0);equal(value,payload)
        need(cur.used[-1]['name']==stage['name']+'/complete' and cur.used[-1]['core']['reserved']==0,'fit terminal name/reservation');cur.done()
        self.raw_calls.extend(cur.used)
        return dict(arm=arm,seed=seed,initial_state=initial,terminal_state=terminal_state,terminal_epoch=120,checkpoints=cps,selected_epoch=best_epoch,selected_state=selected,development={k:out['development'][k] for k in ('losses','correct')},events=[x[0] for x in events],calls=[],streams=streams),payload

    def proposal(self,value,k,event,before):
        need(type(value)is list and len(value)==2,'proposal container')
        outgoing,meta=value;keys(meta,('singular_values','scale','matrix_sha256','randomized','qr_executed','event','observed_factors'))
        obs=meta['observed_factors'];keys(obs,('residual','product','svd_input','svd_u','singular_values','svd_vh','qr_input','qr_q','qr_r','row_norms','mean_norm'))
        n,c,d=self.shape['n'],self.shape['c'],self.shape['d'];rank=min(c,d)
        shapes=dict(residual=[n,c],product=[c,d],svd_input=[c,d],svd_u=[c,rank],singular_values=[rank],svd_vh=[rank,d],qr_input=[c,k],qr_q=[c,k],qr_r=[k,k],row_norms=[width(before)])
        for name,shape in shapes.items():
            need(obs[name]['dtype']=='<f8' and obs[name]['shape']==shape,'actual factor observation geometry/'+name);self.raw.array(obs[name])
        need(type(obs['mean_norm'])is float and math.isfinite(obs['mean_norm']),'actual mean norm observation')
        need(outgoing['dtype']=='<f8' and outgoing['shape']==[k,self.shape['c']],'proposal geometry');self.raw.array(outgoing)
        need(type(meta['singular_values'])is list and all(type(x)is float and math.isfinite(x) and x>=0 for x in meta['singular_values']),'proposal singular values')
        need(type(meta['scale'])is float and .05<=meta['scale']<=2.,'proposal scale')
        equal(meta['scale'],float(np.clip(np.linalg.norm(self.raw.array(before['p']['v']),axis=1).mean(),.05,2.)))
        from journal_reader import hex64
        hex64(meta['matrix_sha256']);equal([meta['randomized'],meta['qr_executed'],meta['event']],[False,True,event])
        return outgoing

    def ranking(self,value,before,event,eligible):
        ranked,base,meta=value;need(type(ranked)is list,'rank rows')
        ids,_=self.raw.state(before)
        for r in ranked:
            need(type(r)is list and len(r)==3 and type(r[0])is float and math.isfinite(r[0]),'rank score tuple')
            integer(r[1],0,len(ids)-1);integer(r[2]);need(int(ids[r[1]])==r[2],'rank physical index/ID')
        need(ranked==sorted(ranked),'rank score/index/ID sorting')
        ordered=[r[2] for r in ranked];need(len(ordered)==len(eligible) and set(ordered)==set(eligible),'rank eligible inventory')
        keys(meta,('event','width','eligible','path','fallback','tolerance','minimum_adjacent_gap','unit_chunk_size'))
        equal([meta['event'],meta['width'],meta['eligible'],meta['unit_chunk_size']],[event,len(ids),len(eligible),1])
        need(type(meta['fallback'])is bool and meta['path']==('tie_fallback' if meta['fallback'] else 'cached'),'rank path')
        need(type(meta['tolerance'])is float and math.isfinite(meta['tolerance']) and meta['tolerance']>=1e-12,'rank tolerance')
        if not meta['fallback']:
            gap=min((ranked[j+1][0]-ranked[j][0] for j in range(len(ranked)-1)),default=None)
            equal(meta['minimum_adjacent_gap'],gap)
            need(gap is None or gap>2*meta['tolerance'],'mandatory ranking fallback omitted')
        else:need(len(eligible)>=2 and type(meta['minimum_adjacent_gap'])is float and math.isfinite(meta['minimum_adjacent_gap']) and 0<=meta['minimum_adjacent_gap']<=2*meta['tolerance'],'invalid fallback trigger gap')
        a=self.raw.array(base);need(base['dtype']=='<f8' and a.shape==(self.shape['n'],) and bool((a>=0).all()),'rank baseline losses')
        return ordered

    def utility(self,stage,fit,terminal,feasibility):
        rw=self.raw;c=self.cost;selected=fit['selected_state'];h=width(selected);seed=fit['seed'];arm=fit['arm'];ids,born=rw.state(selected)
        equal(stage['name'],f'utility/{arm}/{seed}');equal(stage['request'],dict(fit=f'fit/{arm}/{seed}',unit_ids=list(map(int,ids)),full_reservation=c.utility(h)))
        cur=Cursor(stage,dict(selected=selected,continuation=None,deleted=None,endpoints=[]));streams=[];units=[]
        def call(label,charge,change=None):
            req=dict(operation=label,seed=seed)
            if label=='continuation_development' or label.endswith('/immediate') or label.endswith('/recovered'):req.update(partition='development',row_order='fixture_native_order')
            v=cur.take(req,charge,changed=change);need(cur.used[-1]['name']==stage['name']+'/'+label and cur.used[-1]['core']['reserved']==charge,'utility name/reservation');return v
        for e in (120,121):streams.append(rw.stream(call('stream/'+str(e),c.stream()),seed,e,cur.used[-1]['name']))
        def copy_cont(ctx,v,out):rw.edit(selected,v,'continue',24);ctx['continuation']=v;return ctx
        initial=call('continuation_copy',c.copy_state(h,h),copy_cont)
        def recovery(key,label):
            states=[]
            for e in (120,121):
                old=cur.ctx[key]
                def train(ctx,v,out):
                    need(type(v) is list and len(v)==2 and v[0]==math.ceil(self.shape['n']/128),'recovery summary');integer(v[0],1);integer(v[1],0,v[0]);rw.train(old,out[key]);ctx[key]=out[key];return ctx
                call(label+'/epoch/'+str(e),c.epoch(width(old)),train);states.append(cur.ctx[key])
            return states
        states=recovery('continuation','continuation')
        common=call('continuation_development',c.evaluate(h,self.shape['v'],False));rw.metric(common,self.shape['v']);self.binding(cur.used[-1],states[-1],'development',[common['losses']])
        cont=dict(initial_state=initial,states=states,losses=common['losses'])
        summaries=[]
        for j in range(h):
            def remove(ctx,v,out):rw.edit(selected,v,'delete',24,[int(ids[j])]);ctx['deleted']=v;return ctx
            initial=call(f'unit/{j}/remove',c.copy_state(h,h-1),remove)
            immediate=call(f'unit/{j}/immediate',c.evaluate(h-1,self.shape['v'],False));rw.metric(immediate,self.shape['v']);self.binding(cur.used[-1],initial,'development',[immediate['losses']])
            states=recovery('deleted',f'unit/{j}/recovery')
            recovered=call(f'unit/{j}/recovered',c.evaluate(h-1,self.shape['v'],False));rw.metric(recovered,self.shape['v']);self.binding(cur.used[-1],states[-1],'development',[recovered['losses']])
            cur.ctx['endpoints'].append(dict(immediate=immediate['ce'],recovered=recovered['ce']))
            summaries.append(dict(id=int(ids[j]),born=int(born[j]),immediate_delta=immediate['ce']-terminal['development']['ce'],recovered_delta=recovered['ce']-common['ce']))
            units.append(dict(id=int(ids[j]),born=int(born[j]),initial_state=initial,states=states,immediate_losses=immediate['losses'],recovered_losses=recovered['losses']))
        equal(call('endpoint_bookkeeping',c.utility_bookkeeping(h)),summaries)
        work=sum(r['receipt']['actual_charge'] for r in cur.used)
        record=dict(fit=f'fit/{arm}/{seed}',units=summaries,absolute_recovery_epochs=[120,121],feasibility_passed=feasibility,work=work,complete_unit_count=h,reserved_upper=c.utility(h))
        equal(cur.take({'instrumentation':'utility_terminal_receipt'},0),record);need(cur.used[-1]['name']==stage['name']+'/complete' and cur.used[-1]['core']['reserved']==0,'utility terminal')
        cur.done();need(work==c.utility(h),'complete utility formula');self.raw_calls.extend(cur.used)
        return dict(arm=arm,seed=seed,selected_state=selected,streams=streams,continuation=cont,units=units,calls=[])

    def reconstruct(self):
        need(self.mode=='full','fragment mode cannot reconstruct full fit')
        self.algorithm=checked_algorithm(self.j)
        config=self.j['identity']['config'];need(type(config.get('seeds')) is list and config['seeds'],'seeds')
        seeds=config['seeds'];need(len(set(seeds))==len(seeds),'duplicate seed')
        for seed in seeds:integer(seed)
        expected=[f'fit/{arm}/{seed}' for seed in seeds for arm in ('candidate','screened','scratch')]+['cohort']+[f'utility/{arm}/{seed}' for seed in seeds for arm in ('candidate','scratch')]
        equal([s['name'] for s in self.j['stages']],expected)
        fits=[];terminals=[];i=0
        for seed in seeds:
            for arm in ('candidate','screened','scratch'):
                f,t=self.fit(self.j['stages'][i],arm,seed);i+=1
                if arm=='scratch':need(width(f['initial_state'])==width(fits[-2]['selected_state']),'scratch matched selected width')
                fits.append(f);terminals.append(t)
        stage=self.j['stages'][i];i+=1;names=[f'fit/{f["arm"]}/{f["seed"]}' for f in fits]
        equal(stage['request'],dict(fit_names=names));cur=Cursor(stage,{})
        v=cur.take({'instrumentation':'cohort_terminal_receipt'},0);keys(v,('fit_names','status','feasibility_passed','synthetic_only'))
        equal(v['fit_names'],names);need(v['status']=='complete_failure_free' and type(v['feasibility_passed']) is bool and v['synthetic_only'] is True,'cohort summary')
        need(cur.used[-1]['name']=='cohort/fitting_complete' and cur.used[-1]['core']['reserved']==0,'cohort terminal');cur.done();self.raw_calls.extend(cur.used)
        utilities=[]
        for f,t in zip(fits,terminals):
            if f['arm']=='screened':continue
            utilities.append(self.utility(self.j['stages'][i],f,t,v['feasibility_passed']));i+=1
        need(len(self.raw_calls)==len(self.j['calls']) and sum(c['receipt']['actual_charge'] for c in self.raw_calls)==self.j['total'],'unconsumed calls/cost')
        # Full normalized scientific call grammar is emitted ONLY for its fixed
        # shape. Engineering fragments/cohorts keep the actual receipt facts.
        from scientific_validator import SHAPE, derive_fit_calls, derive_utility_calls
        if self.shape==SHAPE:
            for f in fits:f['calls']=derive_fit_calls(f)
            for u in utilities:u['calls']=derive_utility_calls(u)
        return dict(kind='engineering-bridge-draft',fits=fits,utilities=utilities,shape=self.shape,seeds=seeds,
                    actual_total=self.j['total'],metric_provenance=self.witness_bindings,
                    derived_stream_members=self.raw.derivations,bridge_copy_bytes=self.raw.transport_bytes,
                    transport_accounting=dict(file_bytes_read=self.j['file_bytes'],member_reads=self.raw.member_reads,member_bytes_read=self.raw.member_read_bytes,member_copy_bytes_upper=self.raw.member_copy_bytes_upper,max_single_member_bytes=self.raw.max_member_bytes,derived_stream_retained_bytes=sum(map(len,self.raw.virtual.values())),numpy_and_python_peak_RSS_measured=False),
                    file_inventory=self.j['file_inventory'],prior_attempts_required=True,
                    authority=False,scientific_acceptance=False,validated_trial_roots=[],
                    external_premises=['numerical forward/gradient/Adam/proposal/ranking fidelity','independent seed/data/partition authenticity','complete prior-attempt inventory','continuous external start-to-reap supervision and certificate'])


def reconstruct(journal,shape,row_order_sha256):
    """Documented failure interface; no successful partial metrics on error."""
    try:return Bridge(journal,shape,row_order_sha256).reconstruct()
    except (KeyError,TypeError,ValueError,IndexError,OverflowError,AttributeError,RecursionError) as e:
        if isinstance(e,Rejected):raise
        raise Rejected('malformed/unsupported bridge evidence: '+type(e).__name__) from e


def normalized_engineering_draft(journal,shape,row_order_sha256,prior_attempts,external_observation):
    """Connect actual durable facts to every v2 field without scientific upgrade.

    The observation and complete prior inventory must be independently supplied;
    this function does not derive process success from Journal completion. The
    current generated-synthetic engine can ONLY produce kind='engineering'.
    validate_evidence must reject this kind even if a caller supplies true flags.
    A future scientific emitter and separate source-bound admission are required.
    """
    try:
        import scientific_validator as sv
        algorithm=checked_algorithm(journal)
        need(shape==sv.SHAPE,'v2 full-schema draft requires frozen main shape')
        need(type(prior_attempts)is list and type(external_observation)is dict,'external boundary containers')
        bridge=Bridge(journal,shape,row_order_sha256);draft=bridge.reconstruct()
        identity=journal['identity'];config=identity['config'];root=identity['root']
        need(external_observation.get('root_id')==root,'external observation root')
        bundle=dict(schema=sv.SCHEMA,kind='engineering',root_id=root,source_sha256=sv.digest(identity['sources']),data_sha256=config['fixture']['sha256'],protocol_sha256=sv.PROTOCOL,costs_sha256=sv.COSTS_SHA256,config_sha256=sv.digest(algorithm),shape=shape,seeds=config['seeds'],execution=copy.deepcopy(external_observation),fits=draft['fits'],utilities=draft['utilities'],cohort_receipt=dict(category='cohort_complete',cost=0,fit_count=len(draft['fits']),utility_count=len(draft['utilities'])),prior_attempts=copy.deepcopy(prior_attempts),partition_row_order_sha256=row_order_sha256,metric_bindings=[])
        bundle['metric_bindings']=sv.derive_metric_bindings(bundle)
        draft['normalized_kind']='engineering';draft['scientific_promotion_permitted']=False
        return bundle,draft,bridge.raw.read
    except (KeyError,TypeError,ValueError,IndexError,OverflowError,AttributeError,RecursionError) as e:
        if isinstance(e,Rejected):raise
        raise Rejected('malformed normalized draft: '+type(e).__name__) from e
