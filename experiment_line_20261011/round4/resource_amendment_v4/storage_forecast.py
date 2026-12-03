"""Storage-only forecast. No model imports, training, or test payload access."""
import os
for name in ('OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[name] = '1'
import sys
sys.dont_write_bytecode = True
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import io
import json
import math
import time
import zipfile
import zlib
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PROJECT = ROOT.parents[1]
MIB = 2**20
GIB = 2**30
CONTROL = PROJECT/'research/continuous_20261012'


def guard():
    assert not (CONTROL/'STOP.json').exists()
    c = json.loads((CONTROL/'CONTROL.json').read_text())
    assert c['mode'] == 'active' and c['round'] == 'round04'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def bytes_in(directory):
    return sum(p.stat().st_size for p in directory.rglob('*') if p.is_file())


def deflated_npy_bytes(array):
    buffer = io.BytesIO()
    np.lib.format.write_array(buffer,np.asarray(array),allow_pickle=False)
    compressor = zlib.compressobj(level=6,wbits=-15)
    return len(compressor.compress(buffer.getvalue())+compressor.flush())


def stream_bytes(seed):
    # Exact inherited integer permutations; no features, labels or model state.
    return sum(deflated_npy_bytes(np.random.default_rng(np.random.SeedSequence([seed,2,e])).permutation(3102))
               for e in range(120))


def state_shapes(h):
    return ((36,h),(h,),(h,6),(6,))


def fixed_state_bound(h,epoch):
    # Three groups of arbitrary finite float64 parameters/moments; use their
    # raw size plus 512/member for npy, deflate expansion and ZIP framing.
    float_bytes = 24*(43*h+6)+12*512
    # Fixed-arm coordinate ages are a common scalar after each full epoch.
    ages = [np.full(shape,epoch*25,dtype=np.int64) for shape in state_shapes(h)]
    integer_arrays = ages+[np.arange(h,dtype=np.int64),np.zeros(h,dtype=np.int64),
                           np.array(h,dtype=np.int64),np.array(epoch*25,dtype=np.int64)]
    return float_bytes+sum(deflated_npy_bytes(a)+256 for a in integer_arrays)


def main():
    guard()
    started = time.perf_counter()
    stages = {}
    dynamic = {}
    seeds = [20114100,20114101]+list(range(20114200,20114208))
    stream_payloads = {str(seed):stream_bytes(seed) for seed in seeds}
    stream_bound = max(stream_payloads.values())+120*256+1024
    assert math.ceil(3102/128) == 25
    for arm in ('cached','screened','grow_only'):
        folder = ROOT/'results'/('tune_'+arm)
        completion = folder/'completion.json'
        assert completion.exists(),f'incomplete source stage {arm}'
        records = sorted(folder.glob(f'{arm}*_s*.json'))
        assert len(records) == 12
        record_sizes = [p.stat().st_size for p in records]
        checkpoints = sorted(folder.glob('*_checkpoints.npz'))
        state_files = [p for p in folder.glob('*.npz') if not p.name.endswith('_checkpoints.npz')]
        counts = []
        for record in records:
            # Extract schema/counts only. Predictive losses/metrics are ignored.
            result = json.loads(record.read_text())['result']
            counts.append(dict(final_candidates=sum(len(event['candidates']) for event in result['events']),
                midpoint_candidates=sum(len(event['screen']['midpoint']) if event['screen'] else 0 for event in result['events']),
                largest_checkpoint_width=max(h['width'] for h in result['history'])))
        actual = bytes_in(folder)
        dynamic[arm] = dict(completion_sha256=sha(completion),trials=12,stage_bytes=actual,
            record_bytes_sum=sum(record_sizes),record_bytes_min=min(record_sizes),record_bytes_max=max(record_sizes),
            summary_bytes=(folder/'summary.json').stat().st_size,
            checkpoint_bytes_sum=sum(p.stat().st_size for p in checkpoints),
            checkpoint_bytes_max=max(p.stat().st_size for p in checkpoints),
            state_bytes_sum=sum(p.stat().st_size for p in state_files),
            schema_counts=counts)
        stages['tune_'+arm] = dict(trials=12,bytes=actual,basis='completed actual bytes')
    # Completed streams verify the independent compression calculation.
    stream_crosschecks = []
    for seed in seeds[:2]:
        archive = next((ROOT/'results/tune_cached').glob(f'*_s{seed}_checkpoints.npz'))
        with zipfile.ZipFile(archive) as z:
            infos = [info for info in z.infolist() if info.filename.startswith('stream_')]
            assert len(infos) == 120
            observed = sum(info.compress_size for info in infos)
        assert observed == stream_payloads[str(seed)]
        stream_crosschecks.append(dict(seed=seed,compressed_payload=observed,exact_match=True))

    # Conservative JSON envelope, not an outcome-dependent trial adjustment.
    fixed_record_allowance = 900*1024
    summary_multiplier = 1.125  # summary introduces another indentation level
    per_trial_metadata = 16*1024
    stage_metadata = MIB
    fixed_bounds = {}
    for h in range(4,49):
        checkpoint = stream_bound+sum(fixed_state_bound(h,e) for e in range(0,121,5))+1024
        state = max(fixed_state_bound(h,e) for e in range(0,121,5))+1024
        fixed_bounds[h] = dict(checkpoints=checkpoint,state=state,
            json_and_duplicate_summary=math.ceil(fixed_record_allowance*(1+summary_multiplier)),
            metadata=per_trial_metadata,
            total=checkpoint+state+math.ceil(fixed_record_allowance*(1+summary_multiplier))+per_trial_metadata)
    grid = [8,12,16,24,32]
    stages['tune_fixed'] = dict(trials=60,bytes=sum(12*fixed_bounds[h]['total'] for h in grid)+stage_metadata,
        basis='12 trials at each of 5 frozen grid widths; raw-float state bound and exact seed-stream compression')
    worst_fixed = max(v['total'] for v in fixed_bounds.values())
    stages['tune_conditional'] = dict(trials=96,bytes=96*worst_fixed+stage_metadata,
        basis='at most 8 new selected widths, each 3 rates x 2 schedules x 2 seeds; all costed at h48 even though widths must be distinct')
    stages['pilot_fixed'] = dict(trials=32,bytes=32*worst_fixed+stage_metadata,
        basis='4 aliases x 8 seeds, no deduplication saving assumed, all h48')

    # Dynamic ages need not be uniform; retain all 4 groups at raw byte size.
    max_raw_state = 32*(43*48+6)+16*48+16
    dynamic_checkpoint_bound = stream_bound+25*(max_raw_state+20*512)+1024
    dynamic_state_bound = max_raw_state+20*512+1024
    dynamic_pilot = {}
    for arm,observed in dynamic.items():
        record = math.ceil(1.20*observed['record_bytes_max'])
        one = math.ceil(record*(1+summary_multiplier))+dynamic_checkpoint_bound+dynamic_state_bound+per_trial_metadata
        dynamic_pilot[arm] = dict(trials=8,record_envelope=record,per_trial=one,bytes=8*one,
            basis='120% of largest observed record, 112.5% duplicate summary, h48 raw-state checkpoints, exact stream compression')
    stages['pilot_dynamic'] = dict(trials=24,bytes=sum(v['bytes'] for v in dynamic_pilot.values())+stage_metadata,
        basis='8 cached + 8 screened + 8 grow-only; full candidate vector cardinality already observed in completed tuning')

    stages['selections_and_lock'] = dict(trials=0,bytes=4*MIB,basis='selection lists, signatures and final hash lock envelope')
    # 2000 is public sat.doc metadata, not a count from the test payload.
    max_test_models = 24+32
    predicted_test_payload = (max_test_models*2000*7+2000)*8
    stages['evaluation'] = dict(trials=0,bytes=16*MIB,basis=f'public metadata 2000 rows x at most {max_test_models} models x (6 probabilities + 1 CE) float64; raw arrays {predicted_test_payload} bytes plus metadata')
    stages['analysis_and_audit'] = dict(trials=0,bytes=32*MIB,basis='summary/seed metrics/CSV/plots plus independent checks; no checkpoint duplication')
    stages['additional_archive_and_failure_reserve'] = dict(trials=0,bytes=64*MIB,
        basis='new amendment snapshots, review records and a failed partial artifact allowance; no automatic retries or added cohorts')

    # Exclude all results from baseline because complete planned stages are
    # budgeted above. Includes old diagnostics, provenance and prior snapshots.
    baseline = sum(p.stat().st_size for p in ROOT.rglob('*') if p.is_file()
                   and 'results' not in p.relative_to(ROOT).parts
                   and not p.name.startswith('storage_forecast.'))
    total = baseline+sum(v['bytes'] for v in stages.values())
    # Ongoing fixed work is observed only for envelope validation, not counted
    # a second time in the cumulative forecast.
    fixed_now = ROOT/'results/tune_fixed'
    ongoing_fixed_records = list(fixed_now.glob('fixed*_s*.json')) if fixed_now.exists() else []
    max_fixed_now = max((p.stat().st_size for p in ongoing_fixed_records),default=0)
    assert max_fixed_now <= fixed_record_allowance, 'fixed JSON envelope already violated'
    raw_upper = max_raw_state+20*512+1024
    sensitivity = {str(factor):baseline+sum(v['bytes'] for key,v in stages.items() if key!='pilot_dynamic')+
        stage_metadata+sum(8*(math.ceil(math.ceil(factor*observed['record_bytes_max'])*(1+summary_multiplier))+
                            dynamic_checkpoint_bound+raw_upper+per_trial_metadata) for observed in dynamic.values())
        for factor in (1.20,1.25,1.35)}
    guard()
    result = dict(created_at_utc=datetime.now(timezone.utc).isoformat(),status='forecast_complete',
        script_sha256=sha(__file__),read_only_scientific_inputs=True,model_training_calls=0,test_payload_opens=0,
        protocol_sha256=sha(ROOT/'PROTOCOL.md'),study_source_sha256=sha(ROOT/'code/study.py'),
        current_nonresults_baseline_bytes=baseline,completed_dynamic=dynamic,
        fixed_trials_observed_at_capture=len(ongoing_fixed_records),largest_fixed_record_observed_bytes=max_fixed_now,
        exact_seed_stream_payloads=stream_payloads,stream_archive_bound=stream_bound,stream_crosschecks=stream_crosschecks,
        fixed_bounds_by_width={str(h):v for h,v in fixed_bounds.items()},
        dynamic_state_bounds=dict(max_raw_state_bytes=max_raw_state,checkpoint_archive=dynamic_checkpoint_bound,selected_archive=dynamic_state_bound),
        dynamic_pilot=dynamic_pilot,stages=stages,maximum_planned_training_trials=248,
        cumulative_forecast_bytes=total,cumulative_forecast_gib=total/GIB,
        proposed_ceiling_bytes=2*GIB,headroom_bytes=2*GIB-total,
        maximum_projected_stage_bytes=max(v['bytes'] for v in stages.values()),
        all_projected_stages_below_one_gib=all(v['bytes']<GIB for v in stages.values()),
        projected_total_below_two_gib=total<2*GIB,
        dynamic_json_envelope_sensitivity_bytes=sensitivity,seconds=time.perf_counter()-started,
        assumptions=['Float state bounds use raw payloads plus conservative per-member framing; fixed coordinate ages use known homogeneous age arrays.',
            '900 KiB fixed JSON cap and 120% dynamic JSON maxima are conservative forecast envelopes, not formal bounds on every possible serialized float/string.',
            'Stage summaries are fully duplicated at 112.5% of each record size; neither vector omission nor summary removal is assumed.',
            '96 conditional tuning trials and 32 fixed pilot trials are maxima from the unchanged cohort, with no assumed width overlap/deduplication saving.',
            'Prediction payload size uses the documented 2000 test rows only. Test bytes were not opened or counted.',
            'The 64 MiB reserve is finite and does not authorize retries. Unexpected failures or later independent audit copies can exceed it.',
            'Forecast feasibility is not authorization or a storage guarantee. Enforce actual cumulative and per-stage guards before trial/summary writes; stop and review if bounds are threatened.',
            'The fixed stage was active during capture; its observed files validate the envelope and are replaced by a whole-stage forecast, never double counted.'])
    (HERE/'storage_forecast.json').write_text(json.dumps(result,indent=2,allow_nan=False))
    lines=['# R04 unchanged-cohort storage forecast','',
        f"Conservative planning estimate: **{total/MIB:.1f} MiB ({total/GIB:.3f} GiB)** cumulative, leaving **{(2*GIB-total)/MIB:.1f} MiB** below the proposed 2 GiB ceiling. Every projected individual stage is below 1 GiB; the largest is {max(v['bytes'] for v in stages.values())/MIB:.1f} MiB. This supports feasibility under the declared envelopes, not an unconditional upper-bound proof or permission to exceed current controls.",
        '',f"Snapshot time: {result['created_at_utc']}. The forecast reads completed training-side artifact sizes/metadata and ZIP central-directory sizes. It imports no learner, runs no training, and never opens the test payload. The ongoing fixed stage had {len(ongoing_fixed_records)} completed trial records when captured.",
        '', '| Stage / reserve | Maximum trials | Forecast MiB | Basis |','|---|---:|---:|---|']
    for name,row in stages.items():
        lines.append(f"| {name} | {row['trials']} | {row['bytes']/MIB:.1f} | {row['basis']} |")
    lines += [f'| Existing non-result files | — | {baseline/MIB:.1f} | Historical diagnostics, provenance, reviews and source snapshots; results excluded to avoid double counting |',
        '', 'The unchanged full plan contains at most 248 training trials: 36 dynamic tuning, 60 fixed-grid tuning, 24 dynamic evaluation-seed fits, at most 96 conditional-width tuning, and at most 32 unique fixed evaluation-seed fits. Eight discovered widths are allowed to be new and distinct; every conditional/fixed-pilot state is conservatively costed at width 48. No scientific trial, horizon, seed or comparison was added.',
        '', 'The candidate counts in completed tuning already reach the full schema maximum: cached 118 final candidates per run; screened 118 first-epoch candidates plus 48 survivors; grow-only up to 72 final candidates. Forecast dynamic JSON records receive 20% headroom over the largest observed record, plus a full duplicate summary at 112.5%. Candidate vectors are retained. Width-dependent state storage uses the raw four-group width-48 bound, avoiding any assumed floating-point compression saving.',
        '', f"Fixed records receive 900 KiB each (largest observed {max_fixed_now/1024:.1f} KiB), plus duplicate summaries. Checkpoints use float shape bounds and known uniform fixed-arm Adam age arrays. All 120 batch permutations are compressed independently for each of the ten frozen tuning/evaluation seeds; their payload calculations exactly match existing archives for both tuning seeds. These are integer index computations, not training.",
        '', f"Evaluation allocates 16 MiB; at most 56 distinct models on the publicly documented 2000-row test require {predicted_test_payload/MIB:.2f} MiB raw per-example probability/loss arrays. The 32 MiB analysis allowance includes plots and independent checks. A separate 64 MiB reserve covers added snapshots/review records and limited partial-failure evidence. No new duplicate copy of all training artifacts is assumed.",
        '', 'Dynamic JSON envelope sensitivity (all other conservative assumptions retained):']
    lines += [f"- {float(factor):.0%} of current largest records: {value/GIB:.3f} GiB; {(2*GIB-value)/MIB:.1f} MiB headroom." for factor,value in sensitivity.items()]
    lines += ['', 'Limits: JSON allowances are planning envelopes, not mathematical bounds on serialization. Additional large independent archive copies, unbounded failed retries, or a larger test payload than source metadata can exceed them. Keep actual 1 GiB per-stage and 2 GiB cumulative preflight/summary-write guards, preserve all evidence, and stop for review if a guard binds. This resource-only forecast does not change scientific decisions, authorize test access, or require a source change. The accompanying JSON records byte-level inputs, formulas, checks and source hashes.','']
    (HERE/'storage_forecast.md').write_text('\n'.join(lines))
    print(json.dumps({key:result[key] for key in ('cumulative_forecast_gib','headroom_bytes','maximum_projected_stage_bytes','projected_total_below_two_gib','seconds')}))


if __name__ == '__main__':
    main()
