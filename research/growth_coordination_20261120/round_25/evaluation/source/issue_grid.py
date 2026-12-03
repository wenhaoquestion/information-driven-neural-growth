"""Original Broadway count edition and verified source outputs for both field sites."""
import csv
from datetime import datetime,timezone
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
R23=HERE.parents[2]/"round_23/evaluation/source"
R24=HERE.parents[2]/"round_24/evaluation/source"
LOCK="9f399fcbcf090f6058b7cd74ba8cfe913e4ad3b96e7f4ab381c60cbd168fa867"
sys.path.insert(0,str(R23))
from registry import Site
spec=importlib.util.spec_from_file_location("previous_hour_grid",R23/"issue_grid.py")
old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
sha,encoded,publish=old.sha,old.encoded,old.publish
SITE=Site("broadway","j4vh-b42a",("date","broadway_cycle_track_north_of_e_union_st_total","nb","sb"),
          datetime(2015,1,1),datetime(2017,1,1),datetime(2019,1,1),"invalid_channel")


def registered():
    body=(HERE/"source_lock.json").read_bytes();assert sha(body)==LOCK
    reg=json.loads(body)
    for k,v in reg["sha256"].items():assert sha((ROOT/k).read_bytes())==v,k
    return reg


def preserved():
    registered()
    r=json.loads((HERE/"broadway/source_receipt.json").read_bytes())
    assert r["source_lock_sha256"]==LOCK and r["evaluation_protocol_lock_sha256"]==sha((HERE.parent/"protocol_lock.json").read_bytes())
    if r['status']=='unavailable':return None,r
    pack=(ROOT/r["archive"]).read_bytes();raw=gzip.decompress(pack)
    assert sha(pack)==r["gzip_sha256"] and sha(raw)==r["raw_response_sha256"] and len(raw)==r["raw_response_bytes"]
    return raw,r


def day_flag(day):
    digest=hashlib.sha256(("R25-A|j4vh-b42a|"+day).encode()).digest()
    return digest.hex(),digest[0],int(digest[0]<64)


def capture(folder,uri,joint):
    reg=registered();assert sha((HERE.parent/"protocol_lock.json").read_bytes())==joint
    assert uri in (reg["primary_uri"],reg["fallback_uri"])
    raw=(folder/"body.csv").read_bytes();status,elapsed=(folder/"transport.txt").read_text().split()
    assert 200<=int(status)<300 and not (HERE/"broadway/source_receipt.json").exists()
    headers=(folder/"headers.txt").read_bytes();_,_,tr=old.index(SITE,raw)
    dest=HERE/"broadway/broadway_2015_2018.csv.gz";pack=gzip.compress(raw,mtime=0)
    publish(dest,pack);publish(HERE/"broadway/http_headers.txt",headers)
    rec=dict(status="available",query_url=uri,registered_fields=SITE.fields,source_lock_sha256=LOCK,evaluation_protocol_lock_sha256=joint,
       request_start_utc=(folder/"start.txt").read_text(),response_file_mtime_utc=datetime.fromtimestamp((folder/"body.csv").stat().st_mtime,timezone.utc).isoformat(),
       preserved_utc=datetime.now(timezone.utc).isoformat(),response_http=int(status),elapsed_seconds=float(elapsed),
       response_header_sha256=sha(headers),archive=str(dest.relative_to(ROOT)),raw_response_bytes=len(raw),raw_response_sha256=sha(raw),
       gzip_bytes=len(pack),gzip_sha256=sha(pack),source_records=tr["raw_records"],fallback_used=uri==reg["fallback_uri"])
    publish(HERE/"broadway/source_receipt.json",encoded(rec))


def build_broadway():
    from collections import defaultdict
    from datetime import timedelta
    raw,receipt=preserved()
    native,mixed,transport=({},set(),{}) if raw is None else old.index(SITE,raw)
    if raw is not None:assert transport["raw_records"]==receipt["source_records"]
    rows,feedback,masks=[],[],{}
    periods={k:defaultdict(old.counters) for k in ("days","months","years","phases")}
    starts,runs={},[]
    for wall,stamp,issue in old.previous.clock._wall_grid(2015,2019):
        if issue:continue
        t=stamp.isoformat();date=t[:10];phase="warm" if wall<SITE.cut else "target"
        held=False
        if phase=="target":
            if date not in masks:masks[date]=day_flag(date)
            held=bool(masks[date][2])
        c=periods['days'][date];c['intended']+=1;c['audit_hours']+=held
        n,why=(None,"source_unavailable") if raw is None else old.previous.prior.settle(native.get(wall),wall in mixed)
        if n is not None:c["incomplete_numeric" if None in n else ("complete_mismatch" if why else "complete_agree")]+=1
        raw_counts=(None,None) if why else n[1:]
        bit=tuple(None if v is None else int(v>=25) for v in raw_counts)
        reasons=tuple(why or ("invalid_channel" if v is None else "accepted") for v in raw_counts)
        seen=(None if held else bit[0],bit[1] if phase=="warm" else None)
        rows.append((t,*bit,*reasons,*raw_counts));feedback.append((t,*seen))
        c[["both_missing","B_only","A_only","both_valid"][2*int(bit[0] is not None)+int(bit[1] is not None)]]+=1
        if held:
            c["audit_missing" if bit[0] is None else ("audit_busy" if bit[0] else "audit_quiet")]+=1
            c["audit_valid"]+=int(bit[0] is not None)
        for j,k in enumerate("AB"):
            v=bit[j]
            if v is None:c[k+"_missing"]+=1;c[k+"_reason_"+reasons[j]]+=1
            else:
                c[k+"_valid"]+=1;c[k+("_busy" if v else "_quiet")]+=1;c[k+"_zero"]+=raw_counts[j]==0
                c[k+"_exposed"]+=seen[j] is not None;c[k+"_exposed_busy"]+=seen[j]==1;c[k+"_withheld_valid"]+=seen[j] is None
            for kind,ok in (("missing",v is None),("observed_zero",raw_counts[j]==0)):
                key=(phase,SITE.fields[2+j],kind);last=starts.get(key)
                if last and (not ok or stamp-last[1]!=timedelta(hours=1)):
                    runs.append((*key,last[0].isoformat(),last[1].isoformat(),last[2]));del starts[key]
                if ok:
                    if key in starts:starts[key][1]=stamp;starts[key][2]+=1
                    else:starts[key]=[stamp,stamp,1]
    for key,last in starts.items():runs.append((*key,last[0].isoformat(),last[1].isoformat(),last[2]))
    for d,c in periods['days'].items():
        for k,v in (('months',d[:7]),('years',d[:4]),('phases','warm' if d<'2017-01-01' else 'target')):periods[k][v].update(c)
    assert len(masks)==730 and len(rows)==35056 and periods['phases']['target']['intended']==17516 and periods['phases']['warm']['intended']==17540
    out=HERE/'broadway';h=("timestamp","nb","sb")
    publish(out/'feedback.csv.gz',old.csv_bytes(h,feedback,True))
    publish(out/'assessment.csv.gz',old.csv_bytes((*h,"A_reason","B_reason","A_count","B_count"),rows,True))
    publish(out/'day_mask.csv',old.csv_bytes(("date","sha256","first_byte","A_held_out"),((d,*v) for d,v in masks.items())))
    runs.sort(key=lambda r:(r[3],r[1],r[2]));publish(out/'direction_runs.csv.gz',old.csv_bytes(old.RUN_KEYS,runs,True))
    coverage=dict(site=SITE.name,resource=SITE.resource,fields=SITE.fields,status=receipt['status'],transport=transport,
             audit_days=sum(v[2] for v in masks.values()),target_days=len(masks),periods=periods)
    publish(out/'coverage.json.gz',gzip.compress(encoded(coverage),mtime=0))


def copy_fremont():
    registered()
    src=R23/'fremont';out=HERE/'fremont'
    orig=json.loads((src/'source_receipt.json').read_bytes())
    for n in ('feedback.csv.gz','assessment.csv.gz','day_mask.csv','coverage.json.gz','direction_runs.csv.gz'):
        publish(out/n,(src/n).read_bytes())
    r24={c:str((R24/'fremont'/(c+'.npz')).relative_to(ROOT)) for c in ('delayed','prompt')}
    publish(out/'source_receipt.json',encoded(dict(**orig,original_source_receipt=str((src/'source_receipt.json').relative_to(ROOT)),
            original_source_receipt_sha256=sha((src/'source_receipt.json').read_bytes()),new_http_request=False,r25_source_lock_sha256=LOCK,
            r25_evaluation_protocol_lock_sha256=sha((HERE.parent/'protocol_lock.json').read_bytes()),original_learner_inputs=r24,
            original_input_hashes={k:sha((ROOT/v).read_bytes()) for k,v in r24.items()})))


if __name__=='__main__':
    copy_fremont();build_broadway()
