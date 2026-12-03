"""Validate and preserve the first completed registered response after joint release."""
import argparse
from datetime import datetime,timezone
import gzip
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import issue_grid as g


def preserve(args):
    joint=(g.HERE.parent/"protocol_lock.json").read_bytes();lock=(g.HERE/"source_lock.json").read_bytes();reg=json.loads(lock)
    assert g.sha(joint)==args.joint and g.sha(lock) in joint.decode()
    for filename,h in reg["sha256"].items():assert g.sha((g.PROJECT/filename).read_bytes())==h,filename
    raw=args.body.read_bytes();hdr=args.headers.read_bytes()
    h={k.lower():v.strip() for line in hdr.decode("iso-8859-1").splitlines() if ": " in line for k,v in [line.split(": ",1)]}
    if not 200<=args.status<300:raise ValueError(f"failed HTTP {args.status}; preserve response as failure")
    _,_,stats=g.index(raw);z=gzip.compress(raw,mtime=0);name="chief_sealth_2014_2020.csv.gz"
    g.store(name,z);g.store("http_headers.txt",hdr)
    g.store_json("source_receipt.json",dict(status="available",evaluation_protocol_lock_sha256=args.joint,source_lock_sha256=g.sha(lock),
        query_url=reg["fallback_uri" if args.fallback else "primary_uri"],fallback_used=args.fallback,request_started_utc=args.started,authorization="Lead explicitly released the exact registered City query after joint source/evaluation seal.",
        response_file_utc=datetime.fromtimestamp(args.body.stat().st_mtime,timezone.utc).isoformat(),preserved_utc=datetime.now(timezone.utc).isoformat(),
        response_http=args.status,elapsed_seconds=args.elapsed,server_headers={k:h[k] for k in ("date","etag","last-modified","content-type") if k in h},
        original_headers_sha256=g.sha(hdr),raw_response_sha256=g.sha(raw),raw_response_bytes=len(raw),source_records=stats["raw_rows"],
        preserved_file=name,gzip_bytes=len(z),gzip_sha256=g.sha(z)))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--joint",required=True);p.add_argument("--body",type=Path,required=True)
    p.add_argument("--headers",type=Path,required=True);p.add_argument("--started",required=True);p.add_argument("--status",type=int,required=True)
    p.add_argument("--elapsed",type=float,required=True);p.add_argument("--fallback",action="store_true");preserve(p.parse_args())
