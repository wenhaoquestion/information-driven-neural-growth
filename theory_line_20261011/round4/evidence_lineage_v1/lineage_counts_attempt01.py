"""Bounded source-transcribed integer/JSON-length arithmetic only.
No target imports, arrays, RNG, model calls, fake Journal or trial payloads.
JSON descriptors below measure grammar lengths; no Journal artifacts are made.
"""
import json
import time

t0=time.perf_counter()
n,g,v=3102,662,671
def screen_states(growth,deletion,rank):
    m=growth+deletion; u=1+int(m>0); p=int(growth>0)
    return 41+29*m+5*m*m+(13+4*m)*u+6*p+2*(3+growth)*rank
def screen_aux_delta(growth,deletion,rank):
    m=growth+deletion; u=1+int(m>0)
    return int(growth>0)+3*rank+m+2*u
def screen_call_delta(growth,deletion,rank):
    m=growth+deletion;u=1+int(m>0)
    return 3+int(growth>0)+rank+3*m+2*u
def S(h): return 1392*h+192
def train_bytes(h): return 1376*h+192
def edit_bytes(h): return 1392*h

# Finite local enumeration is a relaxation, not an exponential history search.
local=[]
for growth in range(3):
 for deletion in range(3):
  for rank in range(2):
   if deletion and not rank: continue
   local.append(dict(g=growth,d=deletion,R=rank,S=screen_states(growth,deletion,rank),
                     aux=screen_aux_delta(growth,deletion,rank),calls=screen_call_delta(growth,deletion,rank)))
firstS=screen_states(2,0,1); eventS=max(x['S'] for x in local)
S_c=1116+75*6; S_s=1092+(firstS-16)+23*(eventS-16); S_f=1092
H=160; S_u=31*H+31*8
totalS=4*(S_c+S_s+S_f)+S_u
N_s=268+screen_call_delta(2,0,1)+23*max(x['calls'] for x in local)
N_c=322; N_f=268; N_u=64+5*H; N=4*(N_c+N_s+N_f)+N_u+1
T_c,T_s,T_f,T_u=132,238,120,16+2*H
T=4*(T_c+T_s+T_f)+T_u
J_c,J_s,J_u=24,4*(2+23*4),H
J=J_c+J_s+J_u
I=8
aux_nonstream=4*((54+4*6)+(54+screen_aux_delta(2,0,1)+23*12)+54)+8+2*H
L=1456; K=488
R_old=18*totalS+aux_nonstream+25*L
R_new=18*totalS+aux_nonstream+L

# Object union bounds count possible fresh field contents, not array allocations.
U_state_basic=11*I+16*T+14*J
U_state_age=10*I+15*T+14*J+123
gate=300+48+4*(2+23*4)+4*24*2
dev=12+8+2*H
U_aux_nonstream=gate+300+dev+12+24+96+2*96
B_init=4*(1032*8+96)+4*(1032*20+96)
B_train=4*(T_c*train_bytes(20)+T_s*train_bytes(48)+T_f*train_bytes(20)) + 8*(2*train_bytes(20)+40*train_bytes(19))
B_edit=24*edit_bytes(20)+J_s*edit_bytes(48)+H*edit_bytes(19)
B_state_basic=B_init+B_train+B_edit
B_state_age=B_state_basic-48*(I+T)+123*48
B_aux_nonstream=gate*8*g+300*g+dev*8*v+12*v+24*192+96*240+96*(8*n+8)
B_stream=K*8*n
B_pack=B_state_age+B_aux_nonstream+B_stream
aux_c=120*8*n+225*g+18*v+6*(192+24*g)
aux_s=120*8*n+225*g+18*v+(240+8*n+16+6*8*g)+23*(240+8*n+16+8*8*g)
aux_f=120*8*n+225*g+18*v
aux_u=16*8*n+(8+2*H)*8*v
E_state=4*((S_c+S_f)*S(20)+S_s*S(48))+S_u*S(20)
E_aux=4*(aux_c+aux_s+aux_f)+aux_u

def canonical(x): return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def atom(x): return len(canonical({'t':'atom','v':x}))
def seq(vals,kind='list'):
    return len(canonical({'t':kind,'v':[None]*len(vals)}))-4*len(vals)+sum(vals)
def mapping(items):
    return len(canonical({'t':'dict','v':[[k,None] for k in sorted(items)]}))-4*len(items)+sum(items.values())
def ref(shape,dtype='<f8',scalar=False):
    size=1
    for x in shape:size*=x
    return len(canonical({'t':'scalar' if scalar else 'array','ref':{'id':'0'*64,'dtype':dtype,'shape':shape,'nbytes':size*(1 if dtype=='|b1' else 8)}}))
def state_size(h):
    shapes={'w':[36,h],'b':[h],'v':[h,6],'c':[6]}
    items={group:mapping({k:ref(shape,'<i8' if group=='age' else '<f8') for k,shape in shapes.items()}) for group in ('p','m','v','age')}
    items.update(ids=ref([h],'<i8'),born=ref([h],'<i8'),step=atom(3050),next_id=atom(128))
    return mapping(items)
z20,z48=state_size(20),state_size(48)
zmin=ref([4]); Smin=12*1092+4*24+8*(31*5+31)
lower_metadata=18*Smin*zmin

# Non-state/non-array metadata bound, preserving every container/key/atom.
# A zero-size child means its state/ref bytes are accounted separately above.
F=atom(-1.7976931348623157e308); I78=atom(2**256-1); small=atom(3050)
def fields(keys,value):return {k:value for k in keys.split()}
rankmeta=mapping(fields('event width eligible unit_chunk_size',small)|{'path':atom('tie_fallback'),'fallback':atom(False),'tolerance':0,'minimum_adjacent_gap':F})
row=mapping({'kind':atom('continue'),'state':0,'width':small,'order':small,'losses':0,'ce':F,'score':F,'mean_gain':F,'empirical_se':F,'eligible':atom(False)})
checkpoint=mapping(fields('epoch width step',small)|fields('ce accuracy',F)|{'state_sha256':atom('0'*64),'new_best':atom(False)})
proposal=seq([0,mapping({'singular_values':seq([F]*6),'scale':F,'matrix_sha256':atom('0'*64),'randomized':atom(False),'qr_executed':atom(True),'event':small})],kind='tuple')
rank=seq([seq([seq([F,small,small],kind='tuple')]*48),0,rankmeta],kind='tuple')
checkvalue=mapping({'record':checkpoint,'checkpoint':0,'gate_losses':0,'gate_correct':0})
metric=mapping({'losses':0,'correct':0,'ce':F,'accuracy':F})
decision=mapping(fields('amount hp width eligible end_epoch',small)|{'kind':atom('continue'),'legal':atom(False),'amounts':seq([small]*2)})
fitctx=mapping({'current':atom(None),'best':atom(None),'alternatives':seq([0]*5)})
wrapper=len(canonical({'version':2,'tree':None}))-4
def pair_misc(ctx,value):return 2*wrapper+ctx+mapping({'state':ctx,'value':value})
ordinary_misc=pair_misc(fitctx,max(proposal,rank,checkvalue,metric,decision,seq([row,row]),row,seq([small,small],kind='tuple'),seq([0]*25),250))
# Names/category lengths are safely bounded from fixed ASCII source labels.
operation=mapping({'name':atom('x'*80),'category':atom('x'*48),'reserved':I78,'committed_total':I78})
event=mapping(fields('end_epoch event_clock width_before proposed_width width_after structural_midpoint_count screened_keep',small)|fields('predecision_spent reservation total_cap extra_cap',I78)|fields('paired_mean_gain paired_se',F)|{'kind':atom('continue'),'action':atom('continue'),'admitted':atom(False),'survivor_orders':seq([small]*2),'rank':rankmeta})
fixture=mapping(fields('generator_seed',I78)|fields('d c n g v',small)|{'provenance':atom('generated_synthetic_only'),'sha256':atom('0'*64)})
terminal=mapping({'status':atom('complete_failure_free'),'arm':atom('candidate'),'seed':atom(20114303),'selected_state':0,'selected_epoch':small,'terminal_epoch':small,'terminal_step':small,'history':seq([checkpoint]*25),'events':seq([event]*24),'operations':seq([operation]*(N_s-1)),'work':I78,'development':metric,'fixture':fixture,'selected_state_sha256':atom('0'*64)})
terminal_misc=2*wrapper+mapping({})+mapping({'state':mapping({}),'value':terminal})
endpoint=mapping(fields('immediate recovered',F))
uctx=mapping({'selected':0,'continuation':atom(None),'deleted':atom(None),'endpoints':seq([endpoint]*20)})
unit=mapping(fields('id born',small)|fields('immediate_delta recovered_delta',F))
uvalue=mapping({'fit':atom('x'*32),'units':seq([unit]*20),'absolute_recovery_epochs':seq([small]*2),'feasibility_passed':atom(False),'work':I78,'complete_unit_count':small,'reserved_upper':I78})
utility_misc=pair_misc(uctx,max(uvalue,seq([unit]*20),metric,seq([small,small],kind='tuple'),250))
cohort_misc=2*wrapper+mapping({})+mapping({'state':mapping({}),'value':mapping({'fit_names':seq([atom('x'*32)]*12),'status':atom('complete_failure_free'),'feasibility_passed':atom(False),'synthetic_only':atom(True)})})
aux_ref_max=max(ref([n]),ref([5,6]),ref([g],'|b1'),ref([],scalar=True))
N_fit=4*(N_c+N_s+N_f)
misc_all=(N_fit-12)*ordinary_misc+12*terminal_misc+N_u*utility_misc+cohort_misc
snap_new=4*((S_c+S_f)*z20+S_s*z48)+S_u*z20+(aux_nonstream+L)*aux_ref_max+misc_all
snap_old=4*((S_c+S_f)*z20+S_s*z48)+S_u*z20+(aux_nonstream+25*L)*aux_ref_max+misc_all

# Open+close typed admissions: overbound seq/offset by signed-int64 lengths.
h={'dtype':'<f8','shape':[3102,48],'order':'C','nbytes':3102*48*8}
opened={'version':2,'event':'open','seq':2**63-1,'id':'0'*64,'offset':2**63-1,'header':h,'previous_record_sha256':'0'*64}
closed={'version':2,'event':'close','seq':2**63-1,'id':'0'*64,'open_record_sha256':'0'*64,'previous_record_sha256':'0'*64}
log_per_object=len(canonical(opened))+len(canonical(closed))+2
U_new=U_state_age+U_aux_nonstream+K;U_old=U_state_age+U_aux_nonstream+25*K
result={
 'scope':'integer/grammar upper envelopes; no state arrays or fake Journal emitted',
 'local_relaxation_cases':local,
 'exact_formulas':{'screen_event_first_states':firstS,'screen_event_max_states':eventS,'candidate_states_upper':S_c,'screened_states_upper':S_s,'scratch_states_exact':S_f,'utility_states_upper':S_u,'state_appearances_upper':totalS,'aux_nonstream_references_upper':aux_nonstream},
 'successful_upper':{'calls':N,'screened_calls_per_fit':N_s,'training_epochs':T,'training_minibatches':25*T,'gate_metric_calls':gate,'development_metric_calls':dev,'strict_guards':N+122,'structural_edits':J,'semantic_copies':1000,'references_old':R_old,'references_epoch':R_new,'reference_cap':1048576,'reference_slack_epoch':1048576-R_new},
 'physical_union_upper':{'distinct_initialization_keys':I,'state_objects_basic':U_state_basic,'state_objects_age_c_refined':U_state_age,'aux_nonstream_objects':U_aux_nonstream,'all_objects_old':U_old,'all_objects_epoch':U_new,'state_raw_bytes_basic':B_state_basic,'state_raw_bytes_age_c_refined':B_state_age,'aux_nonstream_raw_bytes':B_aux_nonstream,'stream_raw_bytes':B_stream,'all_pack_bytes':B_pack,'admission_bytes_per_object_upper':log_per_object,'admission_log_old_upper':U_old*log_per_object,'admission_log_epoch_upper':U_new*log_per_object},
 'encode_work_upper':{'state_raw_bytes':E_state,'aux_raw_bytes':E_aux,'all_raw_bytes':E_state+E_aux,'extra_epoch_concat_bytes':L*8*n},
 'reader_obstruction':{'state_appearances_lower':Smin,'state_refs_lower':18*Smin,'minimum_state_ref_node_bytes':zmin,'snapshot_metadata_lower_bytes':lower_metadata,'default_reader_bytes':32*1024**2,'unavoidable_excess_bytes':lower_metadata-32*1024**2,'applies_to_both_codecs':True},
 'snapshot_metadata_upper':{'state_node_h20':z20,'state_node_h48':z48,'aux_ref_node_max':aux_ref_max,'ordinary_fit_misc_per_call':ordinary_misc,'fit_terminal_misc':terminal_misc,'utility_misc_per_call':utility_misc,'cohort_misc':cohort_misc,'all_misc':misc_all,'old_bytes':snap_old,'epoch_bytes':snap_new,'max_single_output_conservative':max(16*z48+25*aux_ref_max+ordinary_misc,z20+26*aux_ref_max+terminal_misc,6*z20+25*aux_ref_max+utility_misc)},
 'conditional_metadata_totals':{'receipt_counter_precondition':'<=64 counter keys per map; integer counters <=256 bits; each successful call request <=1024 ASCII bytes; fixed E07 source/config labels; no arbitrary plan/log enlargement',
   'call_intent_upper_each':4096,'call_receipt_upper_each':32768,
   'global_and_stage_file_quota_envelope':(2*21+4)*512*1024+3*8*1024**2,
   'whole_epoch_success_file_upper':snap_new+B_pack+U_new*log_per_object+N*(4096+32768)+(2*21+4)*512*1024+3*8*1024**2},
 'limits':'No assertion that independent maxima coexist numerically or meet scientific proxy reservations. Object/byte bounds do not imply unique realized contents or process RSS. Failure reserve and driver metadata must be separately reconciled.',
}
result['helper_elapsed_seconds']=time.perf_counter()-t0
print(json.dumps(result,indent=2,sort_keys=True))
