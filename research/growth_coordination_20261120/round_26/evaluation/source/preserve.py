"""Archive one completed City HTTP attempt, including incompatible responses."""
import argparse
from datetime import datetime, timezone
import gzip
from pathlib import Path

from issue_grid import HERE, OUT, ROOT, LOCK, fresh, old, sha, encoded, publish, registered

JOINT = '3889cb09210c3b500450f70eeec3f2ce9963b2643694d5bf460d1047a78bbc5c'


def preserve(temp, http, elapsed, fallback, transient_final):
    reg = registered()
    assert sha((HERE.parent/'protocol_lock.json').read_bytes()) == JOINT
    if (OUT/'source_receipt.json').exists():
        raise FileExistsError('Source receipt already closed')
    status = 'unavailable'
    path = temp/'body.csv'
    raw = path.read_bytes() if path.exists() else b''
    header_path = temp/'headers.txt'
    headers = header_path.read_bytes() if header_path.exists() else b''
    attempt = 1 + len(list(OUT.glob('attempt_*.json')))
    assert 1 <= attempt <= 3 and fallback == (attempt==3)
    uri = reg['fallback_uri' if fallback else 'primary_uri']
    rec = dict(attempt=attempt, source_lock_sha256=LOCK, evaluation_protocol_lock_sha256=JOINT,
               registered_fields=fresh.fields, query_url=uri, fallback_used=fallback,
               response_http=http, elapsed_seconds=elapsed, request_start_utc=(temp/'start.txt').read_text().strip(),
               response_file_mtime_utc=datetime.fromtimestamp(path.stat().st_mtime,timezone.utc).isoformat() if path.exists() else None,
               preserved_utc=datetime.now(timezone.utc).isoformat(), response_header_sha256=sha(headers),
               raw_response_sha256=sha(raw), raw_response_bytes=len(raw))
    pack = gzip.compress(raw,mtime=0)
    successful = 200<=http<300
    destination = OUT/('broadway_2019_2020.csv.gz' if successful else f'attempt_{attempt}_body.gz')
    hdr = OUT/('http_headers.txt' if successful else f'attempt_{attempt}_headers.txt')
    publish(destination,pack)
    publish(hdr,headers)
    rec.update(gzip_bytes=len(pack),gzip_sha256=sha(pack),archive=str(destination.relative_to(ROOT)),
               headers=str(hdr.relative_to(ROOT)),authorization='Owner released the registered bounded request after the joint and source SHA checks.')
    if successful:
        try:
            _,_,inventory = old.index(fresh,raw)
            rec.update(source_records=inventory['raw_records'],source_transport=inventory)
            status='available'
        except (ValueError,AssertionError,UnicodeError) as exc:
            rec['incompatible_response']=f'{type(exc).__name__}: {exc}'
    rec['status'] = status
    publish(OUT/f'attempt_{attempt}.json',encoded(rec))
    if successful or transient_final or http not in (0,408,425,429,500,502,503,504):
        publish(OUT/'source_receipt.json',encoded(rec))
    return rec


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('capture_directory',type=Path)
    parser.add_argument('http_status',type=int)
    parser.add_argument('elapsed',type=float)
    parser.add_argument('--fallback',action='store_true')
    parser.add_argument('--transient-final',action='store_true')
    a = parser.parse_args()
    rec=preserve(a.capture_directory,a.http_status,a.elapsed,a.fallback,a.transient_final)
    print(rec['status'],rec.get('source_records'),rec['raw_response_sha256'],rec['gzip_sha256'])
