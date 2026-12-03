"""Independent deterministic arithmetic, not a simulator or target-module test.

Only stdlib. All inputs below are transcribed source/protocol constants; no
NumPy, project imports, RNG, model execution, datasets or trial payloads.
Run: python3 count_model.py > COUNT_RESULTS.json
"""
import json
import time

started = time.perf_counter()
n, g, v, seeds, epochs, batch = 3102, 662, 671, 4, 120, 128
batches = (n + batch - 1) // batch

def candidate_calls(admitted):
    return 268 + 6 + 8 * admitted

def screened_increment(growth, deletion, rank):
    m = growth + deletion
    survivors = 1 + int(m > 0)
    return 3 + int(growth > 0) + rank + 3*m + 2*survivors

candidate = candidate_calls(6)
screened = 268 + 24 * screened_increment(2, 2, 1)
scratch = 268
candidate_width_upper = 8 + 3*4
H_upper = 2 * seeds * candidate_width_upper
utilities = 8*8 + 5*H_upper
calls = seeds*(candidate + screened + scratch) + utilities + 1
train_epochs = seeds*(120+2*6 + 120+24*(4+2-1) + 120) + 16+2*H_upper
stream_occurrences = seeds*3*epochs + seeds*2*2
semantic_streams = seeds*(epochs+2)
gate_evaluations = 12*25 + 4*2*6 + 4*24*4 + 4*24*2
dev_evaluations = 12 + 8 + 2*H_upper
delta_unique = 300*9*g + 12*v
delta_encoded = 300*9*g + 24*v
delta_requests = gate_evaluations*54 + dev_evaluations*61
delta_outputs = 300*304 + 24*147
delta_log = 300*621 + 300*620 + 12*620
guards = calls + 122
array_state = lambda h: 32*((36+6+1)*h+6) + 16*h
state = lambda h: array_state(h) + 16

# Counterfactual codec bytes for a precise prospective wire contract. Hex values
# have fixed length; actual digest contents do not affect canonical JSON sizes.
def canon(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()
def atom(x):
    return {'t': 'atom', 'v': x}
def arr(length):
    return {'t': 'array', 'ref': {'id': '0'*64, 'dtype': '<i8', 'shape': [length], 'nbytes': 8*length}}
old_tree = {'t':'list', 'v':[arr(min(batch,n-j*batch)) for j in range(batches)]}
new_tree = {'t':'dict','v':[[k,value] for k,value in sorted({
    'codec':atom('R04-EPOCH-I64-v1'), 'batch_size':atom(128), 'indices':arr(n)
}.items())]}

result = {
 'scope':'source-derived conditional successful-cohort arithmetic; no runtime/feasibility measurement',
 'assumptions':{'n':n,'g':g,'v':v,'seeds':seeds,'epochs':epochs,'batch':batch},
 'exact_fixed_counts':{'fits':12,'utility_models':8,'stages':21,'checkpoints':300,
   'batches_per_epoch':batches,'tail_batch_rows':n%batch,
   'stream_occurrences':stream_occurrences,'semantic_seed_epoch_keys':semantic_streams,
   'chunk_reference_occurrences':stream_occurrences*batches,
   'stream_payload_encoded_bytes':stream_occurrences*8*n},
 'conditional_upper_bounds':{'candidate_calls_per_fit':candidate,'screened_calls_per_fit':screened,
   'scratch_calls_per_fit_exact':scratch,'candidate_selected_width':candidate_width_upper,
   'all_utility_units_H':H_upper,'utility_calls':utilities,'fit_calls':seeds*(candidate+screened+scratch),
   'all_calls_including_cohort':calls,'training_epoch_calls':train_epochs,
   'completed_training_minibatches':train_epochs*batches,'gate_metric_calls':gate_evaluations,
   'development_metric_calls':dev_evaluations,'normal_live_strict_pool_guards':guards,
   'chunk_objects_after_known_same_key_dedup':semantic_streams*batches,
   'unique_stream_payload_bytes':semantic_streams*8*n,
   'semantic_full_state_copy_operations':300+12+2*4*6+4*24*5+8+H_upper,
   'before_output_envelopes':2*calls,'full_state_appearances_loose':16*calls,
   'full_state_raw_encode_bytes_loose':16*calls*array_state(48),
   'full_state_ref_slots_loose':16*calls*18},
 'exact_functions_at_upper_N':{'call_only_snapshot_verify_invocations':calls*(calls+1),
   'calls_slack_below_6400':6400-calls,'stages_slack_below_32':32-21},
 'illustrative_cap_products_not_measurements':{
   '6400_times_96MiB_bytes':6400*96*1024**2,
   '6435_times_96MiB_bytes':guards*96*1024**2,
   '6435_times_96MiB_GiB':guards*96/1024,
   '6400_pass_E07_added_raw_product':6400*delta_unique,
   '6435_pass_E07_added_raw_product':guards*delta_unique},
 'state_raw_bytes':{'h20_arrays':array_state(20),'h48_arrays':array_state(48),
   'h20_including_two_int64_scalar_proxy':state(20),'h48_including_two_int64_scalar_proxy':state(48)},
 'E07_delta_conditional_upper':{'unique_array_bytes':delta_unique,'encoded_array_bytes':delta_encoded,
   'unique_typed_objects':612,'logical_ref_occurrences':624,'output_json_bytes':delta_outputs,
   'request_retained_bytes':delta_requests,'admission_log_bytes':delta_log,
   'combined_retained_bytes':delta_unique+delta_requests+delta_outputs+delta_log,
   'request_bytes_written_three_times':3*delta_requests,
   'checkpoint_raw_plus_tobytes_peak':2*9*g,'eight_loaded_development_correct_arrays':8*v},
 'proposed_epoch_codec':{'semantic_epoch_object_upper':semantic_streams,
   'stream_reference_occurrences':stream_occurrences,
   'reference_slots_removed':stream_occurrences*(batches-1),
   'stream_payload_upper_unchanged':semantic_streams*8*n,
   'additional_concatenate_copy_bytes':stream_occurrences*8*n,
   'stream_payload_encoding_bytes_unchanged':stream_occurrences*8*n,
   'old_value_tree_json_bytes':len(canon(old_tree)),'new_value_tree_json_bytes':len(canon(new_tree)),
   'output_json_bytes_saved':stream_occurrences*(len(canon(old_tree))-len(canon(new_tree))),
   'old_stream_object_upper_minus_new_upper':semantic_streams*(batches-1),
   'no_claim_of_actual_total_object_or_pack_reduction':True},
}
result['helper_elapsed_seconds'] = time.perf_counter() - started
print(json.dumps(result, indent=2, sort_keys=True))
