"""Publish the dated coverage-only census after verification, before numerical models run."""
import csv
import gzip
import json
from datetime import datetime,timezone
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from issue_grid import HERE, SITES, PROJECT, LOCK, sha, publish, encoded

def main():
    folders={s:HERE/s for s in SITES}
    data={s:json.loads(gzip.decompress((f/"coverage.json.gz").read_bytes())) for s,f in folders.items()}
    verification=json.loads((HERE/"source_verification.json").read_bytes())
    now=datetime.now(timezone.utc).isoformat()
    if (HERE/"census.json").exists():now=json.loads((HERE/"census.json").read_bytes())["published_utc"]
    census=dict(published_utc=now,stage="Coverage only, prior to original operational field predictions and scoring",sites={},
                source_lock_sha256=LOCK,protocol_sha256=sha((HERE.parent/"protocol_lock.json").read_bytes()),verification_sha256=sha((HERE/"source_verification.json").read_bytes()))
    for site,c in data.items():
        keys=sorted(c["periods"]["phases"]["warm"])
        rec=json.loads((folders[site]/"source_receipt.json").read_bytes())
        census["sites"][site]=dict(resource=c["resource"],ordered_native_fields=c["fields"],source_status=c["status"],raw_sha256=rec["raw_response_sha256"],original_http=rec["response_http"],
            audit_days=c["audit_days"],target_dates=c["target_days"],files_sha256=verification[site]["files_sha256"],transport=c["transport"],
            columns=keys,period_values={k:{p:[d[col] for col in keys] for p,d in records.items()} for k,records in c["periods"].items()})
    publish(HERE/"census.json",(json.dumps(census,separators=(",",":"),sort_keys=True)+"\n").encode())
    publish(HERE/"census.sha256",(sha((HERE/"census.json").read_bytes())+"  census.json\n").encode())
    lines=["# Source coverage before forecasting","",f"Published {now}. Fremont has 4,775 valid held-out A readings across 199 dates; Thomas has 4,125 across 172 dates. Every intended audit hour has an accepted A reading at both sites. Each window contains 17,516 warm and 17,540 scored unambiguous local hours. [Registered protocol](PROTOCOL.md) · [Census for every date and month](census.json) · [Census SHA-256](census.sha256) · [Independent verification](source_verification.json)","",
    "| Site | Year | Intended | A valid | A busy | A zero | B valid | B busy | B zero | A exposed | B exposed | Audit dates | Held A quiet | Held A busy |",
    "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for s,c in data.items():
        with (folders[s]/"day_mask.csv").open() as h:days=list(csv.DictReader(h))
        for year,r in c["periods"]["years"].items():
            values=[r[k] for k in ("intended","A_valid","A_busy","A_zero","B_valid","B_busy","B_zero","A_exposed","B_exposed")]
            values += [sum(d["date"][:4]==year and d["A_held_out"]=="1" for d in days),r["audit_quiet"],r["audit_busy"]]
            lines.append("| "+" | ".join([s.capitalize(),year,*[f"{x:,}" for x in values]])+" |")
    lines += ["","## Fremont Bridge","",
    "A is `fremont_bridge_sb` and B is `fremont_bridge_nb`. The City’s dataset description and column descriptions assign the sidewalks differently. We retain field IDs because the loops count pathway passages in either travel direction. The registered 2013–16 response returned HTTP 200 on the first request in 5.399 seconds, with 35,064 native rows and 1,435,005 decoded bytes. The server reported October 14, 2026 as the last modification. [City definitions](https://data.seattle.gov/d/65db-xm6k) · [Saved metadata](fremont/catalog_metadata.json) · [Receipt](fremont/source_receipt.json) · [HTTP headers](fremont/http_headers.txt)","",
    "The direct channels were simultaneously missing for two warm hours on June 14, 2013 (09:00–10:00 PDT) and three scored hours on April 21, 2015 (11:00–13:00 PDT). Both episodes contain invalid individual channel fields. All other eligible hours have both direct readings. The three missing scored hours fall outside the audit dates. A exceeds or equals 25 in 2,574 audit hours; 2,201 are quiet. The release tape contains 12,762 valid scored A and zero scored B values. Recorded zeros occurred in 860 scored A and 641 scored B hours, with longest consecutive runs of seven and six hours respectively. [Source-hour coverage](fremont/coverage.json.gz) · [All runs](fremont/direction_runs.csv.gz) · [Audit dates](fremont/day_mask.csv)","",
    "## Thomas Street transfer","",
    "A is `pedestrian_northbound` and B is `pedestrian_southbound`. The original HTTP 200 edition from round seventeen contains 35,064 native records and 1,660,697 decoded bytes. This transfer used that pinned local archive. The publisher reported October 28, 2026 as the last modification. [City dataset](https://data.seattle.gov/d/t8i6-tipf) · [Original receipt](../../../round_17/evaluation/source/source_receipt.json) · [Reuse receipt](thomas/source_receipt.json)","",
    "Both pedestrian channels have invalid fields throughout the first 1,787 eligible warm hours, from January 1 through March 16, 2022 at 11:00 PDT. The two fields also have simultaneous 542-hour runs of recorded zeros from April 21 through May 14, 2023. We retain the published zeros. The count record alone cannot establish whether a zero reflects no passages or a sensor issue. Every scored hour has both direct readings. The 4,125 held A readings include 1,593 busy and 2,532 quiet hours. The release tape contains 13,415 valid scored A and zero scored B values. A and B record 2,551 and 2,013 scored zeros respectively. [Source-hour coverage](thomas/coverage.json.gz) · [All runs](thomas/direction_runs.csv.gz) · [Audit dates](thomas/day_mask.csv)","",
    "## Verification and access","",
    "Both editions reported one distinct timestamp for every wall hour. Every complete numeric row on the eligible grid passed its combined-total check. Neither edition had single-sided accepted hours, conflicting native rows, duplicate native counts or mixed-resolution hours. Each site’s four-year window skips four nonexistent local wall hours and four ambiguous local hours. The independent verifier walked in UTC, resolved every count from the raw bytes, checked every learner and assessment cell, daily mask and coverage subtotal, and reconstructed 1,883 Fremont and 3,665 Thomas contiguous missing or recorded-zero runs. The entire Thomas label-and-reason sequence also matched its round-seventeen digest. [Verifier](verify_source.py) · [Original Thomas measurements](../../../round_17/evaluation/source/coverage.json)","",
    "The JSON census supplies its ordered metric columns with a numeric row for every local date, month, year and phase. Both learner tapes contain timestamps and the two binary fields. The assessment files append accepted counts and reasons. Administrative withholding uses a resource-specific SHA-256 day mask in scoring and leaves original observations intact. A busy label requires at least 25 accepted passages. [Fremont feedback](fremont/feedback.csv.gz) · [Fremont assessment](fremont/assessment.csv.gz) · [Thomas feedback](thomas/feedback.csv.gz) · [Thomas assessment](thomas/assessment.csv.gz)"]
    publish(HERE/"CENSUS.md",("\n".join(lines)+"\n").encode())
    files=[f for f in HERE.rglob("*") if f.is_file() and f.name!="implementation_lock.json" and "__pycache__" not in f.parts]
    files.extend([HERE.parent/"protocol_lock.json"])
    lock=dict(sealed_utc=now,stage="Original source, independent replay and coverage-only census complete before either field model is run",
              source_lock_sha256=LOCK,census_sha256=sha((HERE/"census.json").read_bytes()),
              sha256={str(f.relative_to(PROJECT)):sha(f.read_bytes()) for f in sorted(files)})
    publish(HERE/"implementation_lock.json",encoded(lock))
    print(sha((HERE/"implementation_lock.json").read_bytes()),lock["census_sha256"])

if __name__=="__main__":main()
