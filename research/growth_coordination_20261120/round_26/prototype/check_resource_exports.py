"""Reconcile protected standalone and phase costs to the original clocks and immutable work arrays."""
import csv
import gzip
import hashlib
import json
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;OUT=HERE/'results';R25=HERE.parents[1]/'round_25/prototype/results'
def sha(path):
    with path.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def rows(path):
    with (gzip.open(path,'rt') if path.suffix=='.gz' else path.open()) as fp:yield from csv.DictReader(fp)
def key(row):return row['law'],int(row['delay']),int(row['seed']),row['policy']
def main():
    original={key(row):row for row in rows(R25/'seed_resources.csv')}
    out={key(row):row for row in rows(OUT/'resource_costs.csv.gz')}
    phases={(*key(row),row['phase']):row for row in rows(OUT/'resource_phases.csv.gz')}
    manifest=json.loads((OUT/'issuance.json').read_bytes());clock=json.loads((OUT/'issue_runtime.json').read_bytes())
    assert sha(OUT/'issuance.json')==clock['issuance_sha256']
    native={(r['law'],r['delay'],r['seed']):r for r in clock['streams']}
    windows=dict(whole=(0,216),warm=(0,24),scored=(24,216),stable=(24,56),early_changed=(56,72),post_early=(72,216),late=(120,216))
    ncounter=0
    for stem,row in manifest['stems'].items():
        with np.load(OUT/row['file']) as z:work=z['work']
        for si,seed in enumerate(manifest['seeds']):
            src=row['law'],row['delay'],seed;growth=original[*src,'domain_direct'];bank=original[*src,'bank']
            origbank=int(bank['standalone_call_ns']);origgrowth=int(growth['own_call_ns'])
            assert origbank+origgrowth==int(growth['standalone_call_ns'])
            for mode,m in enumerate(manifest['arms']):
                rk=(*src,m);r=out[rk];tb=native[src]['policies'][m];wall=np.asarray(tb['issue_time_ns']);cpu=np.asarray(tb['cpu_time_ns'])
                for k,v in dict(original_bank_ns=origbank,original_proposal_increment_ns=origgrowth,original_standalone_ns=origbank+origgrowth,
                    transform_ns=wall.sum(),transform_cpu_ns=cpu.sum(),combined_standalone_ns=origbank+origgrowth+wall.sum(),
                    original_peak_component_state_bytes=int(growth['standalone_sum_of_buffer_peaks_bytes'])).items():assert int(r[k])==v,(rk,k)
                for srcname in r:
                    if srcname.startswith('native_'):assert int(r[srcname])==int(growth[srcname.removeprefix('native_')])
                for i,col in enumerate(manifest['work_fields']):
                    vv=work[si,mode,:,i]
                    peak=('peak' in col or col in ('returned_array_bytes','shared_input_array_bytes','exact_input_group_estimate_bytes','post_issue_state_bytes'))
                    assert int(r['transform_'+col])==int(max(vv) if peak else sum(vv)),(rk,col);ncounter+=1
                for nm,(lo,hi) in windows.items():
                    phase=phases[*rk,nm]
                    assert int(phase['issues'])==hi-lo and int(phase['wall_ns'])==sum(wall[lo:hi]) and int(phase['cpu_ns'])==sum(cpu[lo:hi])
    assert len(out)==384 and len(phases)==2688
    paths=(OUT/'resource_costs.csv.gz',OUT/'resource_phases.csv.gz',OUT/'issuance.json',OUT/'issue_runtime.json',R25/'seed_resources.csv')
    receipt=dict(status='PASS',standalone_cost_rows=len(out),transform_counters=ncounter,phase_call_times=len(phases),sha256={p.name:sha(p) for p in paths},
        auditor=sha(Path(__file__)),scope='Reconciled original measured bank and proposal costs, every standalone incremental arm, all seven issue windows, and per-call counter totals or allocation peaks across 96 original streams.')
    (HERE/'resource_export_verification.json').write_text(json.dumps(receipt,indent=2)+'\n');print(len(out),len(phases),ncounter)
if __name__=='__main__':main()
