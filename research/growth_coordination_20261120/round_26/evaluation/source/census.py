"""Publish source coverage and an immutable implementation manifest before field issuance."""
import csv
from datetime import datetime, timezone
import gzip
import json
from pathlib import Path

from issue_grid import HERE, OUT, ROOT, LOCK, encoded, publish, sha


def content(path):
    return json.loads(path.read_bytes())


def main():
    ver=content(HERE/'source_verification.json')
    assert ver['verified']
    for name,digest in ver['tape_sha256'].items():
        assert sha((OUT/name).read_bytes())==digest
    coverage=json.loads(gzip.decompress((OUT/'coverage.json.gz').read_bytes()))
    periods=coverage['periods']
    years=periods['years']; months=periods['months']; phases=periods['phases']
    with (OUT/'day_mask.csv').open() as f:
        masks={r['date']:int(r['A_held_out']) for r in csv.DictReader(f)}
    with gzip.open(OUT/'direction_runs.csv.gz','rt') as f:
        runs=list(csv.DictReader(f))
    receipt=content(OUT/'source_receipt.json')
    transfers=content(HERE/'transfers.json')
    timestamp=content(HERE/'census.json')['published_utc'] if (HERE/'census.json').exists() else datetime.now(timezone.utc).isoformat()
    catalog=sorted(phases['warm'])
    site=dict(resource='j4vh-b42a',raw_response_sha256=ver['raw_target_sha256'],response_http=receipt['response_http'],
              warm_raw_sha256=ver['raw_warm_sha256'],status=receipt['status'],target_days=len(masks),audit_days=sum(masks.values()),
              columns=catalog,period_values={key:{period:[values[col] for col in catalog] for period,values in coll.items()}
                                            for key,coll in periods.items()},transport=coverage['transport_target'],
              files_sha256=ver['tape_sha256'])
    combined=dict(published_utc=timestamp,stage='Verified source census before numerical publication of the new 2019–20 field forecasts.',
                  sites={'broadway':site},transfer_manifest_sha256=ver['transfer_manifest_sha256'],historical_transfer_ids=sorted(transfers),
                  source_lock_sha256=LOCK,joint_protocol_sha256=ver['joint_protocol_sha256'],
                  source_verification_sha256=sha((HERE/'source_verification.json').read_bytes()))
    publish(HERE/'census.json',(json.dumps(combined,sort_keys=True,separators=(',',':'))+'\n').encode())
    digest=sha((HERE/'census.json').read_bytes())
    publish(HERE/'census.sha256',(digest+'  census.json\n').encode())
    lines=['# Broadway 2019–20 source census',
      f"Of 17,540 intended scored hours, the City archive contains both directions at 12,453 and neither at 5,087. The registered holdout contains 4,175 hours across 174 dates. Of these, 2,976 have accepted northbound readings, including 66 busy and 2,910 quiet. The remaining 1,199 hours retain unknown labels. Seven complete scored months have no measured northbound audit outcome. Model evaluation keeps their intended hours and reports null measured rates. [Complete numerical census](census.json) · [Independent checks](source_verification.json) · [Registration](PROTOCOL.md)",
      '## Coverage by year',
      '| Year | Intended | Valid A / B | Busy A / B | Recorded zero A / B | Released A / B | Held dates | Held quiet / busy / missing |\n|---|---:|---:|---:|---:|---:|---:|---:|']
    for year,v in years.items():
        def pair(key):
            return f"{v['A_'+key]:,} / {v['B_'+key]:,}"
        n=sum(flag for d,flag in masks.items() if d.startswith(year))
        lines[-1]+='\n| '+' | '.join([year,f"{v['intended']:,}",pair('valid'),pair('busy'),pair('zero'),pair('exposed'),str(n),
                      ' / '.join(f"{v['audit_'+k]:,}" for k in ('quiet','busy','missing'))])+' |'
    lines+=['A is the City northbound field nb and B is its southbound field sb. A recorded hour is busy for a direction at 25 accepted passages. All 17,516 intended 2017–18 warm assessment rows match the frozen R25 raw edition, including the missing hour at 09:00 PST on January 3, 2017. R26 warm feedback provides both available directions. There is no overlap between that archive and the new query; later revisions to the earlier dates were not surveyed. [Edition hashes and transfer references](transfers.json) · [New and original raw checks](source_verification.json)',
      '## Scored months',
      '| Month | Intended | Measured both | Audit intended | Audit busy | Audit quiet | Audit missing |\n|---|---:|---:|---:|---:|---:|---:|']
    for month,v in months.items():
        if month >= '2019-01':
            lines[-1]+='\n| '+' | '.join([month,*[str(v[k]) for k in ('intended','both_valid','audit_hours','audit_busy','audit_quiet','audit_missing')]])+' |'
    lines+=['The absent months are February and July 2019 and July through November 2020. All 5,087 missing target hours have reason absent for both directions. The remaining 12,453 eligible pairs each satisfy the combined-count check. The learner receives 9,477 scored northbound labels, of which 220 are busy, and zero scored southbound labels. Audit dates, including dates in missing months, were fixed by the R26 hash on local civil dates. [Every date mask](broadway/day_mask.csv) · [Per-day field and reason counts](broadway/coverage.json.gz)',
      'The returned edition spans January 1, 2019 at 00:00 through December 31, 2020 at 23:00. It includes 12,456 native rows. The eligible wall-hour grid removes DST gaps and both copies of a repeated local hour. For both 2017–18 and 2019–20, two nonexistent spring hours and two ambiguous autumn hours are excluded. The independent checker enumerated every UTC instant, validated all 70,112 direction targets and reconstructed both tapes. [Row-level assessment](broadway/assessment.csv.gz) · [Release-only tape](broadway/feedback.csv.gz)',
      'The archive reports no rows throughout July–November 2020. That interval contains 3,671 eligible hours; the intervening autumn clock change splits it into contiguous physical sequences of 2,953 and 718 eligible hours. The longest recorded-zero stretches in the scored years started December 1, 2020 at 00:00 PST and lasted 425 hours northbound and 255 hours southbound. The published field definitions describe hardware failure and subsequent quarterly tube counts. The archive does not distinguish inactivity, counters reading zero and hardware problems within a run of reported zeros. Registered zero readings remain observed quiet. [All zero and missing runs](broadway/direction_runs.csv.gz) · [Preserved City catalogue](../../../round_25/evaluation/source/broadway/catalog_metadata.json)',
      '## Transport and retained editions',
      f"The first bounded City request returned HTTP {receipt['response_http']} in {receipt['elapsed_seconds']:.6f} seconds. The response contains {receipt['raw_response_bytes']:,} bytes, preserved in {receipt['gzip_bytes']:,} gzip bytes. The City HTTP headers list November 12, 2021 23:48:48 GMT as last modified. This is a later historical edition. [Preserved CSV response](broadway/broadway_2019_2020.csv.gz) · [Original HTTP headers](broadway/http_headers.txt) · [Acquisition receipt](broadway/source_receipt.json)",
      'The retrospective 2017–18 Broadway and 2015–16 Fremont cohorts refer to their original R25 files in place. They preserve 4,150 and 4,775 measured withheld A cases, respectively. Each retains its original issue, schedule, field mapping, date-mask key and clocks. Both retained original raw responses and every transfer artifact in the manifest passed SHA-256 verification. [Immutable transfer paths and hashes](transfers.json) · [R25 source and coverage](../../../round_25/evaluation/source/CENSUS.md)']
    publish(HERE/'CENSUS.md',('\n\n'.join(lines)+'\n').encode())
    files=[p for p in HERE.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='implementation_lock.json']
    files.append(HERE.parent/'protocol_lock.json')
    lock=dict(published_utc=timestamp,stage='Verified public input custody and coverage before numerical field issuance.',
              census_sha256=digest,registration_sha256=LOCK,joint_protocol_sha256=ver['joint_protocol_sha256'],
              sha256={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in sorted(files)},
              original_input_sha256=content(HERE/'source_lock.json')['sha256'])
    publish(HERE/'implementation_lock.json',encoded(lock))
    print(sha((HERE/'implementation_lock.json').read_bytes()),digest)


if __name__=='__main__':
    main()
