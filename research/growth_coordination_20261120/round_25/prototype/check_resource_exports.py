"""Independently reconcile every exported phase counter and shared bank charge to original snapshots."""
from collections import Counter
import csv
import gzip
import hashlib
from itertools import groupby
import json
from pathlib import Path
import time
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
OUT=HERE/'results'
RESIDUAL={'global','staged','direct','fixed_stump','fixed_pair','band','domain_pair','domain_direct','domain_staged'}
SPAN=('before_warm','before_first_scored','after_first_scored','before_change','before_post_early','before_late','before_terminal','final')
STAGES=('warm_by_issue_time','first_scored_issue','stable_remainder','early_changed','post_early_to_late','late','terminal')
PARTS=('work','warm','cut_work','scored')
ELEMENTARY=('construct_ns','warm_issue_ns','scored_issue_ns','warm_release_ns','scored_release_ns','terminal_release_ns')
def sha(path):
    with path.open('rb') as handle:return hashlib.file_digest(handle,'sha256').hexdigest()
def rowkey(r):return (r['law'],int(r['delay']),int(r['seed']),r['policy'])
def main():
    start=time.monotonic();counts=Counter();seen=set();runtime=json.loads((OUT/'runtime.json').read_text())
    times={(r['law'],r['delay'],r['seed']):r['policies'] for r in runtime['streams']}
    manifest=json.loads((OUT/'controlled.json').read_text());storage=json.loads((OUT/'storage.json').read_text());phase_groups={}
    with (OUT/'seed_resources.csv').open() as src:resources={rowkey(r):r for r in csv.DictReader(src)}
    # Index small per-policy groups by their source identities, then compare one successive origin at a time.
    files={}
    with gzip.open(OUT/'phase_costs.csv.gz','rt') as ph:
        for key,rows in groupby(csv.DictReader(ph),rowkey):
            law,d,seed,mode=key
            if (law,d) not in files:files[law,d]=gzip.open(OUT/f'{law}_d{d}.jsonl.gz','rt')
            if (law,d,seed) not in phase_groups:
                phase_groups.clear();case=json.loads(next(files[law,d]));assert (law,d,seed)==(case['law'],case['delay'],case['seed'])
                phase_groups[law,d,seed]=case
            case=phase_groups[law,d,seed];entry=case['policies'][mode];expected={};final=entry['work'];snap={**entry['work_snapshots'],'final':final}
            for j,stage in enumerate(STAGES):
                l,r=snap[SPAN[j]],snap[SPAN[j+1]]
                for part in PARTS:
                    if part not in r:continue
                    for counter,val in r[part].items():
                        delta=val-l[part].get(counter,0);assert delta>=0
                        if delta:expected[stage,part,counter]=delta
            actual={}
            for row in rows:
                tag=(row['by_issue_time'],row['original_model_phase'],row['counter']);assert tag not in actual
                actual[tag]=int(row['units']);counts['phase_counter_rows']+=1
            assert actual==expected,(key,set(actual)^set(expected));assert key not in seen;seen.add(key)
            totals=Counter()
            for part in PARTS:totals.update(final.get(part,{}))
            rsrc=resources[key];tm=times[law,d,seed];own=sum(tm[mode][k] for k in ELEMENTARY)
            for k,v in tm[mode].items():
                if k!='milestone_times' and k in rsrc:assert int(rsrc[k])==v
            bank=sum(tm['bank'][k] for k in ELEMENTARY);extra=bank if mode in RESIDUAL else 0
            assert tuple(int(rsrc[k]) for k in ('own_call_ns','bank_charge_ns','standalone_call_ns'))==(own,extra,own+extra)
            peak=final.get('peak_state_array_bytes',final.get('peak_numeric_payload_bytes',0))
            bank_peak=case['policies']['bank']['work']['peak_state_array_bytes']
            assert int(rsrc['own_peak_state_bytes'])==peak and int(rsrc['standalone_sum_of_buffer_peaks_bytes'])==final.get('peak_state_with_certificate_bytes',peak)+(bank_peak if mode in RESIDUAL else 0)
            keys=set(rsrc)&set(totals)
            for k in keys:assert int(rsrc[k])==totals[k],(key,k)
            counts['exported_native_counter_cells']+=len(keys)
            if mode in RESIDUAL or mode=='bank':
                assert int(rsrc['bank_expert_forecast_equivalents'])==192*64*1331
                assert int(rsrc['bank_expert_training_equivalents'])==(case['released_a']+24*64)*1331
            counts['policy_cost_rows']+=1
    for buf in files.values():
        assert next(buf,None) is None;buf.close()
    assert seen==set(resources) and len(resources)==96*17
    total_case=total_event=0
    for meta in storage['archives']:
        key=f"{meta['law']}_d{meta['delay']}";entry=manifest['conditions'][key]
        npz=OUT/entry['archive'];ev=OUT/entry['events'];assert meta['case_bytes']==npz.stat().st_size and meta['event_bytes']==ev.stat().st_size
        total_case+=meta['case_bytes'];total_event+=meta['event_bytes'];ledger={}
        with ZipFile(npz) as archive:
            for rec in archive.infolist():
                nm=rec.filename.split('_',2)[2][:-4]
                values=ledger.setdefault(nm,Counter());values.update(members=1,npy_bytes=rec.file_size,compressed_bytes=rec.compress_size)
        assert ledger==meta['npy_members'];counts['storage_member_types']+=len(ledger)
    assert storage['case_bytes']==total_case and storage['event_bytes']==total_event
    paths=('runtime.json','phase_costs.csv.gz','seed_resources.csv','storage.json','controlled.json','detached_audit_work.csv.gz')
    report=dict(status='PASS',counts=counts,seconds=time.monotonic()-start,sha256={p:sha(OUT/p) for p in paths},
        verifier_sha256=sha(Path(__file__)),scope='All original per-phase positive counter deltas, timestamps as recorded, disjoint call totals, one shared bank increment per standalone residual, bank scoring/forecast equivalents, numeric buffer sums and all archive byte counts.')
    (HERE/'resource_export_verification.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report['counts'])
if __name__=='__main__':main()
