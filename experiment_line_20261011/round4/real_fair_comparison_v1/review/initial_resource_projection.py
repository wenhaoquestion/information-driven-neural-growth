"""E14 SOURCE-ONLY literal planning. No project/NumPy/data/model imports.
Every numeric branch is an upper-bound resource path, not a learner outcome.
"""
import json, math
R=lambda h:1392*h+192

def screened(metric):
    dp={8:(R(8) if metric in ('raw','raw_rank') else (1 if metric=='states' else 0),[])}
    for event in range(1,25):
        nd={}
        for h,(value,path) in dp.items():
            grows=sorted({min(k,5,48-h) for k in (4,8)}-{0})
            # After event1 permit every unit eligible: conservative relaxation.
            deletes=[] if event==1 else sorted({min(k,h,h-4) for k in (1,4)}-{0})
            branches=[h]+[h+k for k in grows]+[h-k for k in deletes]
            for q in branches[1:]:
                widths=[h]*3+branches+[h,q]
                raw=25*sum(R(x) for x in widths)+sum(R(x) for x in branches[1:])
                # Illustrative proposed rank witnesses: full fallback states,
                # hidden/logits/two baselines/cached+fallback loss vectors.
                # Assumes every h unit eligible even at event1; safely loose.
                rank=(h*R(h-1)+3102*8*(h+6+2+2*h)) if h>4 else 0
                add={'raw':raw,'states':25*len(widths)+len(branches)-1,
                     'epochs':len(widths),'raw_rank':raw+rank}[metric]
                for nxt in (h,q):
                    if nxt not in nd or value+add>nd[nxt][0]:
                        nd[nxt]=(value+add,path+[[h,q,nxt,len(widths)]])
        dp=nd
    value,path=max(dp.values())
    return {'upper':value,'relaxed_maximizing_path_h_shortlist_next_epochs':path}

def candidate(metric):
    dp={8:(R(8) if metric=='raw' else (1 if metric=='states' else 0),[])}
    for slot in range(6):
        nd={}
        for h,(value,path) in dp.items():
            hp=h+4 if slot%2==0 else h-1
            widths=[h]*18+[h,h,hp,hp]
            add={'raw':25*sum(R(x) for x in widths)+R(hp),
                 'states':25*len(widths)+1,'epochs':len(widths)}[metric]
            for nxt in (h,hp):
                if nxt not in nd or value+add>nd[nxt][0]:
                    nd[nxt]=(value+add,path+[[h,hp,nxt]])
        dp=nd
    value,path=max(dp.values())
    return {'upper':value,'all_admitted_relaxed_path_h_proposed_next':path}

def serializer():
    atom=lambda x:{'t':'atom','v':x}
    dct=lambda v:{'t':'dict','v':[[k,v[k]] for k in sorted(v)]}
    lst=lambda v:{'t':'list','v':v}
    ref=lambda shape,dtype='<f8':{'t':'array','ref':{'id':'f'*64,'dtype':dtype,'shape':shape,'nbytes':8*math.prod(shape)}}
    shapes={'w':[36,48],'b':[48],'v':[48,6],'c':[6]}
    state=dct({**{g:dct({k:ref(v,'<i8' if g=='age' else '<f8') for k,v in shapes.items()}) for g in ('p','m','v','age')},'ids':ref([48],'<i8'),'born':ref([48],'<i8'),'step':atom(3000),'next_id':atom(200)})
    ctx=dct({'current':state,'best':state,'alternatives':lst([state]*5)})
    observations=lst([dct({'after':state,'batch':atom(24),'updates':atom(25),'clipped':atom(25)})]*25)
    after=dct({'value':dct({'summary':{'t':'tuple','v':[atom(25),atom(25)]},'observed_batches':observations}),'state':ctx})
    size=lambda x:len(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode())
    marker='f'*64
    opened={'version':2,'event':'open','seq':200000,'id':marker,'offset':1073741824,'header':{'dtype':'<f8','shape':[3102,48],'order':'C','nbytes':3102*48*8},'previous_record_sha256':marker}
    closed={'version':2,'event':'close','seq':200000,'id':marker,'open_record_sha256':marker,'previous_record_sha256':marker}
    return {'state_reference_bytes':size(state),'context_7states_bytes':size(ctx),'proposed_25batch_output_bytes':size({'version':2,'tree':after}),'admission_pair_maxfield_projection_bytes':size(opened)+size(closed)+2,'scope':'Literal proposed schema projection, not final source-quota acceptance'}

def results():
    s={k:screened(k) for k in ('raw','states','epochs','raw_rank')}
    c={k:candidate(k) for k in ('raw','states','epochs')}
    assert (s['raw']['upper'],s['states']['upper'],s['epochs']['upper'])==(323806752,6045,238)
    assert (c['raw']['upper'],c['states']['upper'],c['epochs']['upper'])==(65712336,3307,132)
    return {'screened':s,'candidate':c,'scratch20':{'raw_state_bytes':3001*R(20),'states':3001,'epochs':120},'serializer':serializer()}

if __name__=='__main__':
    print(json.dumps(results(),indent=2,sort_keys=True))
