"""Independent physical-time and sensor-channel census of the amended Spokane edition."""
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
import gzip
import hashlib
import importlib.util
import io
import json
from pathlib import Path
from zoneinfo import ZoneInfo


HERE = Path(__file__).resolve().parent
ZONE = ZoneInfo("America/Los_Angeles")
HOUR = timedelta(hours=1)
FIELDS = ("date", "spokane_st_bridge_total", "east", "west")
FLAGS = ("total_zero", "side1_zero", "side2_zero", "side1_unavailable", "side2_unavailable",
         "side1_zero_other_positive", "side2_zero_other_positive")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def integer(token):
    try:
        n = Decimal(token)
        return int(n) if n.is_finite() and n >= 0 and n == int(n) else None
    except (ValueError, OverflowError, InvalidOperation):
        return None


def census():
    rc = json.loads((HERE/"source_receipt.json").read_bytes())
    raw = gzip.decompress((HERE/rc["preserved_file"]).read_bytes())
    assert sha(raw) == rc["raw_response_sha256"] == "3f61336f4e95dacf7433623393b28724c9a7c85876d53c405e08900131fdf725"
    data = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    assert tuple(next(data)) == FIELDS
    records = defaultdict(list)
    for s, t, e, w in data:
        dt = datetime.fromisoformat(s)
        assert dt.tzinfo is None and 2017 <= dt.year < 2025
        records[dt.replace(minute=0, second=0, microsecond=0)].append((dt.minute,dt.second,dt.microsecond,t,e,w))
    values = {}
    failures = {}
    for wall, batch in records.items():
        if any(any(row[:3]) for row in batch):
            failures[wall] = "unsupported_resolution"
            continue
        distinct = set(row[3:] for row in batch)
        if len(distinct) != 1:
            failures[wall] = "conflict"
            continue
        t,e,w = map(integer, distinct.pop())
        if t is None:
            failures[wall] = "invalid_total"
        elif e is not None and w is not None and e+w!=t:
            failures[wall] = "side_mismatch"
        else:
            values[wall] = (t,e,w)
    return values, failures


def verify():
    spec = importlib.util.spec_from_file_location("spokane_primary_grid", HERE/"issue_grid.py")
    primary = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(primary)
    rows, coverage, primary_runs = primary.reconstruct()
    assert coverage == json.loads((HERE/"coverage.json").read_text())
    rows = iter(rows)
    calendar=iter(primary.iter_calendar())
    physical = defaultdict(list)
    tick = datetime(2017,1,1,8,tzinfo=timezone.utc)
    while tick < datetime(2025,1,1,8,tzinfo=timezone.utc):
        local = tick.astimezone(ZONE)
        physical[local.replace(tzinfo=None)].append(local)
        tick += HOUR
    values, failures = census()
    monthly, flagged = defaultdict(Counter), defaultdict(list)
    projections = {k:hashlib.sha256() for k in ("warm","deployment","all")}
    missing = []
    checkpoints = {}
    wall = datetime(2017,1,1)
    while wall < datetime(2025,1,1):
        c = monthly[wall.strftime("%Y-%m")]
        phase = "warm" if wall.year<2023 else "deployment"
        c["wall_hours"] += 1
        instants = physical[wall]
        if len(instants)!=1:
            c["nonexistent" if not instants else "ambiguous"]+=1
            wall += HOUR
            continue
        local=instants[0]
        iso = local.isoformat()
        c["intended"]+=1
        y=None
        if wall not in values:
            issue=failures.get(wall,"absent")
            c["unsettled"]+=1
            c[issue]+=1
            missing.append({"target":iso,"reason":issue})
        else:
            t,e,w=values[wall]
            y=int(t>=50)
            c["positive"]+=y
            c["settled"]+=1
            flags=(t==0,e==0,w==0,e is None,w is None,e==0 and (w or 0)>0,w==0 and (e or 0)>0)
            for k,v in zip(FLAGS,flags,strict=True):
                c[k]+=v
                if v:
                    flagged[phase,k].append(datetime.fromisoformat(iso))
        h,m=wall.hour,wall.month
        group=min(max(wall.weekday()-4,0),2)
        bits=(1,)*h+(0,)*(23-h)+(1,)*(m-1)+(0,)*(12-m)+tuple(int(group==j) for j in range(3))
        a,b,v=next(rows)
        at,bt=next(calendar)
        assert a.isoformat()==iso==at.isoformat() and bits==b==bt and y==v
        joined=(json.dumps([iso,bits,y],separators=(",",":"))+"\n").encode()
        projections["all"].update(joined)
        projections[phase].update(joined)
        if phase not in checkpoints:
            checkpoints[phase]={"first":iso}
        checkpoints[phase]["last"]=iso
        wall+=HOUR
    assert next(rows,None) is None and next(calendar,None) is None
    assert missing==coverage["unsettled_hours"]
    for m,c in monthly.items():
        assert c==Counter(coverage["months"][m])
    for year,expected in coverage["years"].items():
        assert sum((v for m,v in monthly.items() if m.startswith(year)),Counter())==Counter(expected)
    for phase,expected in coverage["phases"].items():
        assert sum((v for m,v in monthly.items() if (int(m[:4])<2023)==(phase=="warm")),Counter())==Counter(expected)
        assert projections[phase].hexdigest()==coverage["phase_sample_sha256"][phase]
    assert projections["all"].hexdigest()==coverage["sample_sha256"]
    reconstructed=[]
    for (phase,metric),stamps in flagged.items():
        groups=[]
        for stamp in stamps:
            if not groups or stamp-groups[-1][-1]!=HOUR:
                groups.append([])
            groups[-1].append(stamp)
        for segment in groups:
            reconstructed.append(dict(phase=phase,condition=metric,start=segment[0].isoformat(),end=segment[-1].isoformat(),hours=len(segment)))
    reconstructed.sort(key=lambda row:(row["start"],row["condition"]))
    with gzip.open(HERE/"channel_runs.csv.gz","rt",newline="") as f:
        ledger=[dict(r,hours=int(r["hours"])) for r in csv.DictReader(f)]
    assert reconstructed==ledger==primary_runs
    return dict(status="passed", scope="Amended source only. Original receipt remains unavailable.",
                method="Independent UTC timeline, separate four-field parser/thermometer encoding, all nullable target rows and maximal contiguous directional/total runs.",
                sample_sha256=projections["all"].hexdigest(),phase_sample_sha256=coverage["phase_sample_sha256"],
                intended=sum(c["intended"] for c in monthly.values()),settled=sum(c["settled"] for c in monthly.values()),
                all_months=len(monthly),missing_rows_checked=len(missing),runs_checked=len(ledger),first_last=checkpoints,
                raw_sha256=coverage["raw_sha256"],coverage_sha256=sha((HERE/"coverage.json").read_bytes()),
                channel_runs_sha256=sha((HERE/"channel_runs.csv.gz").read_bytes()),verify_code_sha256=sha(Path(__file__).read_bytes()))


if __name__=="__main__":
    print(json.dumps(verify(),indent=2))
