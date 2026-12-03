"""Commit a registered curl response after joint release. Never fetches or refreshes an edition."""
import argparse
import gzip
import json
from datetime import datetime, timezone
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from issue_grid import HERE, PROJECT, THOMAS, LOCK, SITES, sha, verify_contract, index, publish, encoded


def commit(directory, joint, uri, start):
    reg = verify_contract()
    assert sha((HERE.parent/"protocol_lock.json").read_bytes())==joint
    folder = HERE/"fremont"
    assert not (folder/"source_receipt.json").exists()
    assert uri in (reg["primary_uri"],reg["fallback_uri"])
    body = (directory/"first.csv").read_bytes()
    headers = (directory/"headers.txt").read_bytes()
    data = (directory/"transport.txt").read_text().strip().split()
    assert 200<=int(data[0])<300
    records = index(SITES["fremont"],body)[2]["raw_records"]
    packed = gzip.compress(body,mtime=0)
    dest = folder/"fremont_2013_2016.csv.gz"
    publish(dest,packed)
    publish(folder/"http_headers.txt",headers)
    end=datetime.now(timezone.utc).isoformat()
    receipt = dict(status="available",query_url=uri,request_start_utc=start,
                response_file_mtime_utc=datetime.fromtimestamp((directory/"first.csv").stat().st_mtime,timezone.utc).isoformat(),
                preserved_utc=end,response_http=int(data[0]),elapsed_seconds=float(data[1]),
                response_header_sha256=sha(headers),archive=str(dest.relative_to(PROJECT)),raw_response_bytes=len(body),
                raw_response_sha256=sha(body),gzip_bytes=len(packed),gzip_sha256=sha(packed),source_records=records,
                source_lock_sha256=LOCK,evaluation_protocol_lock_sha256=joint,
                authorization="Original count acquisition released by lead after verification of combined source and evaluation seal.",
                fallback_used=uri==reg["fallback_uri"])
    publish(folder/"source_receipt.json",encoded(receipt))
    previous=json.loads((THOMAS/"source_receipt.json").read_bytes())
    original=THOMAS/previous["preserved_file"]
    assert sha(original.read_bytes())==reg["thomas_gzip_sha256"]
    reused={k:previous[k] for k in ("status","query_url","response_http","server_headers","source_records","raw_response_bytes","raw_response_sha256","gzip_bytes","gzip_sha256","response_file_mtime_utc")}
    reused.update(archive=str(original.relative_to(PROJECT)),source_lock_sha256=LOCK,evaluation_protocol_lock_sha256=joint,
                  original_receipt=str((THOMAS/"source_receipt.json").relative_to(PROJECT)),retrieval_this_round=False,preserved_utc=end)
    publish(HERE/"thomas/source_receipt.json",encoded(reused))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("directory","joint","uri","start"):p.add_argument(k)
    a=p.parse_args()
    commit(Path(a.directory),a.joint,a.uri,a.start)
