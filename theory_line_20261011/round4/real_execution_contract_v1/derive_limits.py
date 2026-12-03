"""Pure stdlib scalar/schema arithmetic. No project imports or data/model reads."""
import hashlib
import json
import time
from pathlib import Path

BASE=Path(__file__).resolve().parent
MIB=1024**2
R=lambda h:1392*h+192


def rank_bytes(h,e):
    if h<=4:return 0
    return (8*e+8*3102*(h+6+1)+8*3102*6+8*max(0,e-1)+
            8*e*3102+8*3102+8*e*3102+e*R(h-1)+16*e)


def envelope():
    states={8:(R(8),[])}
    for event in range(1,25):
        nxt={}
        for h,(value,path) in states.items():
            e=0 if event==1 else h
            gs=sorted({min(k,5,48-h) for k in (4,8)}-{0})
            ds=sorted({min(k,e,h-4) for k in (1,4)}-{0})
            bs=[h]+[h+k for k in gs]+[h-k for k in ds]
            for q in bs[1:]:
                ws=[h]*3+bs+[h,q]
                extra=26*sum(R(w) for w in ws)+sum(R(w) for w in bs[1:])+len(ws)*25624+rank_bytes(h,e)
                for selected in (h,q):
                    score=value+extra
                    if selected not in nxt or score>nxt[selected][0]:
                        nxt[selected]=(score,path+[[h,q,selected]])
        states=nxt
    value,path=max(states.values());return value,path


def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


def main():
    start=time.monotonic();packed,path=envelope()
    assert packed==466071368
    # Envelope of actual ndim<=3, dtype<=3char, dims<=3102, individual
    # packed arrays<=345600. Maximal digits, not a claim these shapes occur.
    head={'dtype':'<f8','shape':[3102,3102,3102],'order':'C','nbytes':345600}
    opened={'version':2,'event':'open','seq':20000,'id':'f'*64,'offset':512*MIB,
            'header':head,'previous_record_sha256':'f'*64}
    closed={'version':2,'event':'close','seq':20000,'id':'f'*64,
            'open_record_sha256':'f'*64,'previous_record_sha256':'f'*64}
    admit_pair=len(canonical(opened))+len(canonical(closed))+2
    assert admit_pair<=640
    # Proposal actual shapes from journal_bridge.proposal, max k5/h48.
    proposal=8*(3102*6+2*6*36+6*6+6+6*36+2*6*5+5*5+48+5*6)
    stream=120*3102*8
    metric=194*(662*8)+671*9
    successful_pack=packed+stream+24*proposal+metric
    # Projection retains event before/initial/midpoint/final state endpoints,
    # never all-minibatch or ranking observations. Duplicate typed IDs may
    # only reduce this deliberately all-width48 upper count.
    state_slots=24*(1+5+5+2)+25+3
    export_states=state_slots*R(48)
    export_metrics=(24*6+25)*662*8+671*9
    data=(3102+662+671)*(36+1+1)*8
    export_arrays=export_states+stream+export_metrics+data
    assert export_arrays<=28*MIB
    export_files=state_slots*18+120+(24*6+25+2)+9+1
    assert export_files<=12000
    # Full logical raw corpus for numerical relations is mandatory; bounds on
    # actual reconstruction reads must also be enforced in the real reader.
    result={
      'schema':'E15-theory-scalar-limits-v1','passed':True,
      'scope':'conditional schema arithmetic; no resource/runtime acceptance',
      'state_bytes_formula':'R(h)=1392*h+192','state48_bytes':R(48),
      'allowed_scientific_widths':[4,48],'packed_epoch_fields':23,
      'epoch48_witness_bytes':25*R(48)+25624,
      'epoch48_with_separate_endpoint_bytes':26*R(48)+25624,
      'largest_packed_array_bytes':25*36*48*8,
      'largest_rank_reconstruction_bytes':48*3102*8,
      'one_rank48_all_eligible_fallback_bytes':rank_bytes(48,48),
      'packed_rank_path_upper_bytes':packed,'relaxed_maximizing_path':path,
      'absolute_stream_bytes':stream,'proposal_per_event_bytes':proposal,
      'proposal24_bytes':24*proposal,'metric_conservative_bytes':metric,
      'successful_pack_component_upper_bytes':successful_pack,
      'pack512MiB_headroom_bytes':512*MIB-successful_pack,
      'successful_object_upper_inherited':15958,
      'prospective_object_limit':20000,
      'admission_pair_serialized_upper_bytes':admit_pair,
      'admission20000_bound_bytes':20000*admit_pair,
      'export_state_slots_upper':state_slots,'export_state_arrays_bytes':export_states,
      'export_stream_bytes':stream,'export_metric_bytes':export_metrics,
      'export_data_x_y_indices_bytes':data,'export_all_array_bytes_upper':export_arrays,
      'export_array_files_plus_manifest_upper':export_files,
      'export_largest_array_bytes':3102*36*8,
      'export32MiB_with4MiB_manifest_upper_bytes':export_arrays+4*MIB,
      'export28MiB_array_headroom_bytes':28*MIB-export_arrays,
      'failures':{'at_most_one_failed_call':'no retry/resume; an unresolved reservation poisons the attempt',
                  'failure_arrays_proposed_upper_bytes':32*MIB,'extra_object_allowance':2048,
                  'requires_actual_emitter_enforcement':True},
      'conditional_assumptions':['exact E14/E15 reviewed topology and native d36,c6,n3102,g662,v671',
          'no extra observer tensor/state collection beyond bound schemas',
          'one shared physical typed stream pool over absolute epochs0..119',
          'export content contains only endpoint projection and journal references, not minibatch/rank data',
          'no additional unbounded array references injected through bindings',
          'metadata, temporary, failed-tail and parser/RSS are separately bounded'],
      'numerical_model_project_import_rawdata_test_calls':0,
      'elapsed_scalar_seconds':time.monotonic()-start}
    (BASE/'SCALAR_LIMITS.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ['relaxed_maximizing_path','conditional_assumptions']},indent=2))


if __name__=='__main__':main()
