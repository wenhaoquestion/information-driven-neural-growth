"""Independent UTC-clock, nullable-label and bracket reconstruction from both raw Spokane CSVs."""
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


HERE=Path(__file__).resolve().parent
PREVIOUS=HERE.parents[2]/"round_13/evaluation/source"
ZONE=ZoneInfo("America/Los_Angeles")
HOUR=timedelta(hours=1)
RAW_HASHES=("3f61336f4e95dacf7433623393b28724c9a7c85876d53c405e08900131fdf725",
            "b4f8317ec7dd6df1e5865626d09b573f0f5e589c4d39327f6d7a9aacf9681d41")


def sha(data):return hashlib.sha256(data).hexdigest()


def valid_int(token):
    try:
        v=Decimal(token)
        if v.is_finite() and v>=0 and int(v)==v:return int(v)
    except (ValueError,OverflowError,InvalidOperation):
        pass
    return None


def independent_records():
    values={}
    for idx,(folder,first,last) in enumerate(((PREVIOUS,2017,2025),(HERE,2025,2026))):
        rc=json.loads((folder/"source_receipt.json").read_bytes())
        blob=gzip.decompress((folder/rc["preserved_file"]).read_bytes())
        assert sha(blob)==rc["raw_response_sha256"]==RAW_HASHES[idx]
        rows=csv.DictReader(io.StringIO(blob.decode("utf-8-sig"),newline=""))
        assert rows.fieldnames==["date","spokane_st_bridge_total","east","west"]
        grouped=defaultdict(list)
        for r in rows:
            t=datetime.fromisoformat(r["date"])
            assert first<=t.year<last and t.tzinfo is None and None not in r and None not in r.values()
            grouped[t.replace(minute=0,second=0,microsecond=0)].append((t,r))
        for wall,items in grouped.items():
            if any(t!=wall for t,_ in items):
                values[wall]=(None,(0,1),"unsupported_resolution",None,None,None)
                continue
            distinct={tuple(r[f] for f in rows.fieldnames[1:]) for _,r in items}
            if len(distinct)>1:
                values[wall]=(None,(0,1),"conflict",None,None,None)
                continue
            v,e,w=map(valid_int,distinct.pop())
            if v is None:
                values[wall]=(None,(0,1),"invalid_total",None,None,None)
            elif e is not None and w is not None and v!=e+w:
                lo,hi=sorted((v,e+w))
                allowed=((1,) if lo>=50 else (0,) if hi<50 else (0,1))
                values[wall]=(None,allowed,"side_mismatch",v,e,w)
            else:
                y=int(v>=50)
                values[wall]=(y,(y,),"accepted",v,e,w)
    return values


def verify():
    spec=importlib.util.spec_from_file_location("primary_spokane_grid",HERE/"issue_grid.py")
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    official,coverage=module.reconstruct()
    assert coverage==json.loads((HERE/"coverage.json").read_bytes())
    iterator=iter(official)
    expected=independent_records()
    physical=defaultdict(list)
    t=datetime(2017,1,1,8,tzinfo=timezone.utc)
    while t<datetime(2026,1,1,8,tzinfo=timezone.utc):
        local=t.astimezone(ZONE)
        physical[local.replace(tzinfo=None)].append(local)
        t+=HOUR
    hashes={(phase,kind):hashlib.sha256() for kind in ("sample","bracket") for phase in ("all","warm","deployment")}
    by_month=defaultdict(Counter)
    checked=0
    ledgerpath=HERE/"brackets_2025.csv.gz"
    ledger=iter(csv.DictReader(io.StringIO(gzip.decompress(ledgerpath.read_bytes()).decode(),newline="")))
    naive=datetime(2017,1,1)
    while naive<datetime(2026,1,1):
        c=by_month[naive.strftime("%Y-%m")]
        c["wall_hours"]+=1
        naive_next=naive+HOUR
        found=physical[naive]
        if len(found)!=1:
            c["nonexistent" if not found else "ambiguous"]+=1
            naive=naive_next
            continue
        local=found[0]
        iso=local.isoformat()
        phase="deployment" if naive.year==2025 else "warm"
        y,allowed,reason,tot,east,west=expected.get(naive,(None,(0,1),"absent",None,None,None))
        h,m=naive.hour,naive.month
        dow=min(max(naive.weekday()-4,0),2)
        bits=(1,)*h+(0,)*(23-h)+(1,)*(m-1)+(0,)*(12-m)+tuple(int(dow==i) for i in range(3))
        stamp,feat,actual,choices,why,t,ss=next(iterator)
        assert (stamp.isoformat(),feat,actual,choices,why)==(iso,bits,y,allowed,reason)
        assert (t,ss)==((tot,east+west) if reason=="side_mismatch" else (None,None))
        c["intended"]+=1
        if y is None:
            c["unsettled"]+=1;c[reason]+=1
            c[{(0,):"bracket_fixed_negative_excluded",(1,):"bracket_fixed_positive_excluded",(0,1):"bracket_free_excluded"}[allowed]]+=1
            if reason=="side_mismatch":c[{(0,):"mismatch_both_below",(1,):"mismatch_both_at_least_threshold",(0,1):"mismatch_straddles"}[allowed]]+=1
        else:
            c.update(settled=1,positive=y,total_zero=int(tot==0),east_zero=int(east==0),west_zero=int(west==0),
                     east_unavailable=int(east is None),west_unavailable=int(west is None),
                     east_zero_west_positive=int(east==0 and (west or 0)>0),west_zero_east_positive=int(west==0 and (east or 0)>0))
        if phase=="deployment":
            r=next(ledger)
            assert r["timestamp"]==iso and r["official_y"]==("" if y is None else str(y)) and r["reason"]==why
            assert r["allowed_y"]=="|".join(map(str,allowed))
            assert r["reported_total_if_mismatch"]==("" if t is None else str(t))
            assert r["direction_sum_if_mismatch"]==("" if ss is None else str(ss))
        for k,fields in (("sample",[iso,bits,y]),("bracket",[iso,y,allowed,reason])):
            data=(json.dumps(fields,separators=(",",":"))+"\n").encode()
            hashes[phase,k].update(data);hashes["all",k].update(data)
        checked+=1
        naive=naive_next
    assert next(iterator,None) is None and next(ledger,None) is None
    for m,counts in by_month.items():assert counts==Counter(coverage["months"][m])
    for phase in ("warm","deployment"):
        assert sum((v for m,v in by_month.items() if (m[:4]=="2025")== (phase=="deployment")),Counter())==Counter(coverage["phases"][phase])
    for k in ("sample","bracket"):
        assert hashes["all",k].hexdigest()==coverage[k+"_sha256"]
        assert {p:hashes[p,k].hexdigest() for p in ("warm","deployment")}==coverage["phase_"+k+"_sha256"]
    assert hashes["warm","sample"].hexdigest()==json.loads((PREVIOUS/"coverage.json").read_bytes())["sample_sha256"]
    return dict(status="passed",method="Separate two-edition UTC-grid reconstruction and direction-bracket classification. Every nullable label and allowed set checked.",
                total_intended_checked=checked,all_months=len(by_month),target_bracket_receipts_checked=coverage["phases"]["deployment"]["intended"],
                source_raw_sha256=RAW_HASHES,warm_sample_sha256=hashes["warm","sample"].hexdigest(),sample_sha256=hashes["all","sample"].hexdigest(),
                bracket_sha256=hashes["all","bracket"].hexdigest(),phase_bracket_sha256=coverage["phase_bracket_sha256"],
                coverage_sha256=sha((HERE/"coverage.json").read_bytes()),bracket_file_sha256=sha(ledgerpath.read_bytes()),verify_code_sha256=sha(Path(__file__).read_bytes()))


if __name__=="__main__":
    print(json.dumps(verify(),indent=2))
