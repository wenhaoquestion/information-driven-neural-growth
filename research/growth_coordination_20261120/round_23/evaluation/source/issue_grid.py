"""Reconstruct the two signed assessment grids, release-only tapes and coverage census."""
import csv
import gzip
import hashlib
import importlib.util
import io
import json
from collections import Counter, defaultdict
from datetime import timedelta
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from registry import HERE, PROJECT, THOMAS, SITES

spec = importlib.util.spec_from_file_location("registered_thomas_rules", THOMAS / "issue_grid.py")
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
sha = previous.sha
LOCK = "2389561fd34bc8b7e97a03158c30210b7246bad5dfdcce149a7eeda7fb77c6a2"
RUN_KEYS = ("phase","field","status","start","end","hours")


def publish(path, data):
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError(f"existing artifact differs: {path}")
    else:
        with path.open("xb") as target:
            target.write(data)


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


def csv_bytes(header, rows, zipped=False):
    buf = io.StringIO(newline="")
    writer = csv.writer(buf,lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    data = buf.getvalue().encode()
    return gzip.compress(data,mtime=0) if zipped else data


def verify_contract():
    lock = (HERE/"source_lock.json").read_bytes()
    assert sha(lock) == LOCK
    for path, digest in json.loads(lock)["sha256"].items():
        assert sha((PROJECT/path).read_bytes()) == digest, path
    return json.loads(lock)


def index(site, raw):
    from datetime import datetime
    rows, mixed, stamps = defaultdict(list), set(), set()
    reader = csv.reader(io.StringIO(raw.decode("utf-8-sig"),newline=""))
    assert tuple(next(reader, ())) == site.fields
    n = 0
    for row in reader:
        assert len(row) == len(site.fields)
        token = row[0]
        dt = datetime.fromisoformat(token)
        assert dt.tzinfo is None and site.start <= dt < site.end
        hour = dt.replace(minute=0,second=0,microsecond=0)
        if dt != hour or ("." in token and token.split(".",1)[1].strip("0")):
            mixed.add(hour)
        else:
            rows[hour].append(tuple(row[1:]))
        n += 1
        stamps.add(token)
    assert n < 100000
    groups = [v for k,v in rows.items() if k not in mixed]
    return rows, mixed, dict(raw_records=n,distinct_timestamp_tokens=len(stamps),distinct_wall_hours=len(set(rows)|mixed),
                unsupported_wall_hours=len(mixed),native_repeated_wall_hours=sum(len(v)>1 for v in groups),
                exact_duplicate_native_rows=sum(len(v)-len(set(v)) for v in groups),
                conflicting_native_wall_hours=sum(len(set(v))>1 for v in groups))


def edition(site):
    verify_contract()
    receipt = json.loads((HERE/site.name/"source_receipt.json").read_bytes())
    if receipt["status"] == "unavailable":
        return None, receipt
    packed = (PROJECT/receipt["archive"]).read_bytes()
    raw = gzip.decompress(packed)
    assert sha(packed)==receipt["gzip_sha256"] and sha(raw)==receipt["raw_response_sha256"]
    assert len(raw)==receipt["raw_response_bytes"]
    return raw, receipt


def flags(day, resource):
    digest = hashlib.sha256(f"R23-A|{resource}|{day}".encode()).digest()
    return digest.hex(), digest[0], int(digest[0]<64)


def counters():
    keys = ["intended","both_valid","A_only","B_only","both_missing","audit_hours","audit_valid","audit_busy","audit_quiet",
            "audit_missing","incomplete_numeric","complete_agree","complete_mismatch"]
    for d in ("A","B"):
        keys += [f"{d}_{x}" for x in ("valid","missing","busy","quiet","zero","exposed","exposed_busy","withheld_valid")]
        keys += [f"{d}_reason_{x}" for x in ("absent","conflict","combined_mismatch","unsupported_resolution",
                                              "invalid_channel","invalid_pedestrian_direction","source_unavailable")]
    return Counter(dict.fromkeys(keys,0))


def build(site):
    raw,receipt = edition(site)
    native,mixed,transport = ({},set(),{}) if raw is None else index(site,raw)
    if raw is not None:
        assert transport["raw_records"]==receipt["source_records"]
    rows,feedback,masks = [],[],{}
    periods = {k:defaultdict(counters) for k in ("days","months","years","phases")}
    live,runs = {},[]
    for wall,stamp,problem in previous.clock._wall_grid(site.start.year,site.end.year):
        if problem:
            continue
        t = stamp.isoformat()
        phase = "warm" if wall<site.cut else "target"
        day = t[:10]
        held = False
        if phase=="target":
            if day not in masks:
                masks[day] = flags(day,site.resource)
            held = bool(masks[day][2])
        totals = periods["days"][day]
        totals["intended"] += 1
        totals["audit_hours"] += held
        counts,why = (None,"source_unavailable") if raw is None else previous.prior.settle(native.get(wall),wall in mixed)
        if counts is not None:
            totals["incomplete_numeric" if None in counts else ("complete_mismatch" if why else "complete_agree")] += 1
        accepted = (None,None) if why else counts[1:3]
        y = tuple(None if v is None else int(v>=25) for v in accepted)
        reasons = tuple(why or (site.invalid if v is None else "accepted") for v in accepted)
        exposed = (y[0] if not held else None, y[1] if phase=="warm" else None)
        rows.append((t,*y,*reasons,*accepted))
        feedback.append((t,*exposed))
        status = {(True,True):"both_valid",(True,False):"A_only",(False,True):"B_only",(False,False):"both_missing"}
        totals[status[tuple(v is not None for v in y)]] += 1
        for i,d in enumerate(("A","B")):
            v = y[i]
            if v is None:
                totals[d+"_missing"] += 1
                totals[d+"_reason_"+reasons[i]] += 1
            else:
                totals[d+"_valid"] += 1
                totals[d+("_busy" if v else "_quiet")] += 1
                totals[d+"_zero"] += int(accepted[i]==0)
                totals[d+"_exposed"] += int(exposed[i] is not None)
                totals[d+"_exposed_busy"] += int(exposed[i]==1)
                totals[d+"_withheld_valid"] += int(exposed[i] is None)
            for kind, present in (("missing",v is None),("observed_zero",accepted[i]==0)):
                key=(phase,site.fields[2+i],kind)
                last=live.get(key)
                if last and (not present or stamp-last[1]!=timedelta(hours=1)):
                    runs.append((*key,last[0].isoformat(),last[1].isoformat(),last[2]))
                    del live[key]
                if present:
                    if key in live:
                        live[key][1]=stamp
                        live[key][2]+=1
                    else:
                        live[key]=[stamp,stamp,1]
        if held:
            totals["audit_missing" if y[0] is None else ("audit_busy" if y[0] else "audit_quiet")] += 1
            totals["audit_valid"] += int(y[0] is not None)
    for key,last in live.items():
        runs.append((*key,last[0].isoformat(),last[1].isoformat(),last[2]))
    for day,c in periods["days"].items():
        for group,label in (("months",day[:7]),("years",day[:4]),("phases","warm" if day<site.cut.date().isoformat() else "target")):
            periods[group][label].update(c)
    assert len(rows)==35056 and len(masks)==731
    head=("timestamp",*site.fields[2:4])
    out=HERE/site.name
    publish(out/"feedback.csv.gz",csv_bytes(head,feedback,True))
    publish(out/"assessment.csv.gz",csv_bytes((*head,"A_reason","B_reason","A_count","B_count"),rows,True))
    publish(out/"day_mask.csv",csv_bytes(("date","sha256","first_byte","A_held_out"),((d,*v) for d,v in masks.items())))
    runs.sort(key=lambda r:(r[3],r[1],r[2]))
    publish(out/"direction_runs.csv.gz",csv_bytes(RUN_KEYS,runs,True))
    coverage = dict(site=site.name,resource=site.resource,fields=site.fields,status=receipt["status"],transport=transport,
                    audit_days=sum(row[2] for row in masks.values()),target_days=len(masks),periods=periods)
    publish(out/"coverage.json.gz",gzip.compress(encoded(coverage),mtime=0))
    return coverage


if __name__=="__main__":
    for s in SITES.values():
        c=build(s)
        print(s.name,c["audit_days"],c["periods"]["phases"]["target"]["audit_valid"])
