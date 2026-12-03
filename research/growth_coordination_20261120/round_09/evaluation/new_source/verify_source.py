"""Reconstruct the Seattle samples by walking absolute UTC hours and independent predicates."""
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta, timezone
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo

import source


HERE=Path(__file__).resolve().parent
Z=ZoneInfo("America/Los_Angeles")
H=timedelta(hours=1)
LIMITS=(25,50,100,150,200,300,450)


def integer(s):
    # This source edition uses unsigned decimal integers. An unexpected
    # representation warrants explicit audit of the registered numeric rule.
    if not s:
        return None
    if re.fullmatch(r"[0-9]+",s) is None:
        raise ValueError(f"unexpected integer text in the registered edition: {s!r}")
    return int(s)


def audit():
    cov=json.loads((HERE/"coverage.json").read_bytes())
    data=gzip.decompress((HERE/"fremont_2017_2020.csv.gz").read_bytes())
    assert hashlib.sha256(data).hexdigest()==cov["raw_csv_sha256"]
    source_rows=defaultdict(set)
    for row in csv.DictReader(io.StringIO(data.decode())):
        wall=datetime.strptime(row["date"],"%Y-%m-%dT%H:%M:%S.%f")
        source_rows[wall].add((integer(row["fremont_bridge"]),integer(row["fremont_bridge_nb"]),integer(row["fremont_bridge_sb"])))
    # Enumerating true elapsed UTC hours makes every fall fold appear twice
    # and the nonexistent spring hour appear zero times without testing fold=1.
    t=datetime(2017,1,1,tzinfo=Z).astimezone(timezone.utc)
    end=datetime(2021,1,1,tzinfo=Z).astimezone(timezone.utc)
    instants=[]
    multiplicity=Counter()
    while t<end:
        local=t.astimezone(Z)
        wall=local.replace(tzinfo=None)
        instants.append((t,local,wall))
        multiplicity[wall]+=1
        t+=H
    official=iter(source.iter_stream())
    prior={}
    digest=hashlib.sha256()
    totals=Counter()
    months=defaultdict(Counter)
    for t,local,wall in instants:
        entries=source_rows.get(wall,set())
        if multiplicity[wall]!=1 or len(entries)!=1:
            continue
        count,a,b=next(iter(entries))
        if count is None or (a is not None and b is not None and a+b!=count):
            continue
        lag=prior.get(t-H)
        prior[t]=count
        work=local.weekday()<5
        bits=tuple(map(int,[h<=local.hour for h in range(1,24)]
                       +[m<=local.month for m in range(2,13)]
                       +[work,local.weekday()==5,local.weekday()==6]
                       +[lag is not None and lag>=n for n in LIMITS]+[lag is None]))
        bucket=8 if lag is None else sum(lag>=v for v in LIMITS)
        dclass=0 if work else local.weekday()-4
        h,m=local.hour,local.month
        tags=((0,),(1,h),(2,m),(3,dclass),(4,bucket),(5,h,int(work)),(6,h,bucket),(7,m,bucket))
        y=int(count>=100)
        deploy=local.year>=2019
        actual=next(official)
        assert (actual[0].isoformat(),*actual[1:])==(local.isoformat(),bits,tags,y,deploy)
        digest.update((json.dumps([local.isoformat(),count,lag,bits,tags,y,int(deploy)],separators=(",",":"))+"\n").encode())
        totals["retained"]+=1
        if deploy:
            totals["deployment"]+=1
        s=months[local.strftime("%Y-%m")]
        s["n"]+=1;s["positive"]+=y;s["missing_lag"]+=lag is None
    assert next(official,None) is None
    assert cov["sample_sha256"]==digest.hexdigest()
    assert totals["deployment"]==cov["phases"]["deployment"]["retained"]
    assert totals["retained"]==cov["phases"]["deployment"]["retained"]+cov["phases"]["warm"]["retained"]
    return {"status":"passed","scope":"Independent UTC-hour enumeration, first-party combined/side counts, lag, physical offset and all bits/tags/labels/cuts compared row-for-row.",
            "checked_rows":totals["retained"],"checked_warm":totals["retained"]-totals["deployment"],
            "checked_deployment":totals["deployment"],"source_sha256":cov["raw_csv_sha256"],
            "sample_sha256":digest.hexdigest(),"script_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "month":dict(months)}


if __name__=="__main__":
    print(json.dumps(audit(),indent=2))
