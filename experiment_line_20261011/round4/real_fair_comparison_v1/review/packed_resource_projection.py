"""Independent E14 packed-codec scalar upper bounds; no model/data/project import."""
import json
R=lambda h:1392*h+192

def rank_bytes(h,e):
    if h<=4:return 0
    # Cached start eligible, hidden, logits, baseline; cancellation bound/gaps;
    # cached/fallback losses; fallback baseline and20field physical-state stack.
    return 8*e+8*3102*(h+6+1)+8*3102*6+8*max(0,e-1)+8*e*3102+8*3102+8*e*3102+e*R(h-1)+16*e

def screened(include_rank):
    dp={8:(R(8),[])}
    for event in range(1,25):
        nd={}
        for h,(v,path) in dp.items():
            # All units eligible after event1 is a conservative relaxation.
            e=0 if event==1 else h
            gs=sorted({min(k,5,48-h) for k in (4,8)}-{0})
            ds=sorted({min(k,e,h-4) for k in (1,4)}-{0})
            bs=[h]+[h+k for k in gs]+[h-k for k in ds]
            for q in bs[1:]:
                widths=[h]*3+bs+[h,q]
                #25stacked after-states AND separate endpoint arrays, no false dedup.
                amount=26*sum(R(w) for w in widths)+sum(R(w) for w in bs[1:])+len(widths)*25624
                if include_rank:amount+=rank_bytes(h,e)
                for nxt in (h,q):
                    if nxt not in nd or v+amount>nd[nxt][0]:nd[nxt]=(v+amount,path+[[h,q,nxt]])
        dp=nd
    v,p=max(dp.values());return {'bytes':v,'relaxed_maximizing_path':p}

def candidate():
    dp={8:(R(8),[])}
    for slot in range(6):
        nd={}
        for h,(v,path) in dp.items():
            hp=h+4 if slot%2==0 else h-1
            widths=[h]*18+[h,h,hp,hp]
            amount=26*sum(R(w) for w in widths)+R(hp)+len(widths)*25624
            for nxt in (h,hp):
                if nxt not in nd or v+amount>nd[nxt][0]:nd[nxt]=(v+amount,path+[[h,hp,nxt]])
        dp=nd
    v,p=max(dp.values());return {'bytes':v,'all_admitted_relaxed_maximizing_path':p}

def result():
    objects={'screened':23*238+18*(1+238+94)+3000+43*24+11*24+194,
             'candidate':23*132+18*139+3000+33+3+64,
             'scratch':23*120+18*121+3000+52}
    return {'screened_packed_after_and_endpoints':screened(False),
            'screened_packed_and_all_possible_rank_fallback':screened(True),
            'candidate_packed_after_and_endpoints':candidate(),
            'scratch20_packed_after_and_endpoints_bytes':R(20)+120*(26*R(20)+25624),
            'three_unique_stream_pools_bytes':3*120*3102*8,
            'successful_object_upper_before_failure':objects,
            'admission_bytes_if640_per_object':{k:v*640 for k,v in objects.items()},
            'largest_tensor_bytes':25*36*48*8,
            'epoch_field_array_count':23,'rank_shards_upper':43,
            'scope':'Component upper bounds, not complete peak/storage/RSS/wall admission. Proposals, metrics, metadata, source copies, export, temporary and failed artifacts need separate final partition.'}
if __name__=='__main__':print(json.dumps(result(),indent=2,sort_keys=True))
