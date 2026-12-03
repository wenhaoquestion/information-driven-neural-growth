"""Acquire one completed JC release, audit native-month starts and pin valid versions."""
import argparse
import csv
from collections import Counter
from datetime import datetime, timedelta, timezone
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.parse import quote, urlencode
import xml.etree.ElementTree as ET
from zipfile import BadZipFile, ZipFile
from zoneinfo import ZoneInfo

from store import TrialStore


HERE = Path(__file__).resolve().parent
BUCKET = "https://s3.amazonaws.com/tripdata/"
NY = ZoneInfo("America/New_York")
UTC = timezone.utc
HOUR = timedelta(hours=1)


def now():
    return datetime.now(UTC).isoformat()


def sha(path, algorithm="sha256"):
    with path.open("rb") as fp:
        return hashlib.file_digest(fp, algorithm).hexdigest()


def month_bounds(month):
    if not re.fullmatch(r"\d{4}-(?:0[1-9]|1[0-2])", month):
        raise ValueError("Expected an ISO calendar month YYYY-MM")
    start = datetime.strptime(month, "%Y-%m").replace(tzinfo=NY)
    end = (start.replace(day=28) + timedelta(days=4)).replace(day=1)
    return start, end


def eligible_hours(month):
    start, end = month_bounds(month)
    t, stop = start.astimezone(UTC), end.astimezone(UTC)
    while t < stop:
        local = t.astimezone(NY)
        if local.replace(fold=0).utcoffset() == local.replace(fold=1).utcoffset():
            yield local
        t += HOUR


def curl(url, *options):
    command = ["curl", "-L", "--fail", "--silent", "--show-error", "--retry", "2",
               "--connect-timeout", "20", "--max-time", "120", *options, url]
    return subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True).stdout


def list_month(month):
    prefix = f"JC-{month.replace('-', '')}-"
    url = BUCKET + "?" + urlencode({"list-type": "2", "prefix": prefix, "max-keys": 32})
    root = ET.fromstring(curl(url))
    ns = "{http://s3.amazonaws.com/doc/2006-03-01/}"
    if root.findtext(ns + "Prefix") != prefix or root.findtext(ns + "IsTruncated") != "false":
        raise ValueError("Incomplete or wrong-prefix operator listing")
    entries = []
    for item in root.findall(ns + "Contents"):
        key = item.findtext(ns + "Key")
        if not key.startswith(prefix) or "/" in key:
            raise ValueError("Unexpected object in exact-month listing")
        if key.lower().endswith(".zip"):
            entries.append({"name": key, "bytes": int(item.findtext(ns + "Size")),
                            "etag": item.findtext(ns + "ETag").strip('"'),
                            "last_modified": item.findtext(ns + "LastModified")})
    if len(entries) > 1:
        raise ValueError("Ambiguous publication: multiple JC ZIPs for this month")
    return entries[0] if entries else None


def training_entries():
    lock = json.loads((HERE / "protocol_lock.json").read_text())["sha256"]
    inventory = HERE / "training_inventory.csv"
    for path in (HERE / "PROTOCOL.md", inventory):
        if sha(path) != lock[str(path.relative_to(HERE.parents[1]))]:
            raise ValueError("Prospective protocol or authorized training inventory differs from the lock")
    with inventory.open(newline="") as file:
        result = {}
        for entry in csv.DictReader(file):
            compact = entry.pop("month")
            entry["bytes"] = int(entry["bytes"])
            result[compact[:4] + "-" + compact[4:]] = entry
    return result


def link_new(staged, destination):
    """Publish complete bytes once; parallel identical publication is harmless."""
    try:
        os.link(staged, destination)
    except FileExistsError:
        if sha(staged) != sha(destination):
            raise ValueError(f"Immutable file collision: {destination.name}")


def fetch_raw(entry, cache, temp):
    url = BUCKET + quote(entry["name"])
    downloaded, headers = temp / "source.zip", temp / "headers.txt"
    curl(url, "--dump-header", str(headers), "--output", str(downloaded))
    received = now()
    digest = sha(downloaded)
    objects = cache / "objects"
    objects.mkdir(parents=True, exist_ok=True)
    target = objects / (digest + ".zip")
    link_new(downloaded, target)
    # Record receipt time on the first completed acquisition of these exact raw
    # bytes, even when their subsequent ZIP/schema validation fails.
    acquired = objects / (digest + ".json")
    staged = temp / "acquired.json"
    staged.write_text(json.dumps({"raw_sha256": digest, "raw_received_utc": received, "url": url},
                                 sort_keys=True) + "\n")
    try:
        os.link(staged, acquired)
    except FileExistsError:
        pass
    first = json.loads(acquired.read_text())
    if first["raw_sha256"] != digest:
        raise ValueError("Raw acquisition receipt hash mismatch")
    etags = re.findall(r'^etag:\s*"([^"]+)"\s*$', headers.read_text(), flags=re.MULTILINE | re.IGNORECASE)
    return target, digest, first["raw_received_utc"], etags[-1] if etags else None


def native_hours(month, raw):
    wall_counts, repeated_times, out_of_month = Counter(), Counter(), Counter()
    members, seen_ids = [], {}
    duplicate = 0
    expected_schema = None
    with ZipFile(raw) as bundle:
        for name in bundle.namelist():
            member = Path(name)
            if (member.suffix.lower() != ".csv" or member.name.startswith(".")
                    or "__macosx" in (p.lower() for p in member.parts)):
                continue
            with bundle.open(name) as fp, io.TextIOWrapper(fp, encoding="utf-8-sig", newline="") as text:
                reader = csv.reader(text, strict=True)
                header = next(reader, [])
                if (len(set(header)) != len(header) or "started_at" not in header
                        or "ride_id" not in header):
                    raise ValueError("Missing unique modern started_at/ride_id columns")
                schema = tuple(sorted(header))
                if expected_schema is not None and expected_schema != schema:
                    raise ValueError("Inconsistent column sets across CSV members")
                expected_schema = schema
                order = [header.index(col) for col in schema]
                start, ride_col = header.index("started_at"), header.index("ride_id")
                raw_rows = 0
                for row in reader:
                    raw_rows += 1
                    if len(row) != len(header):
                        raise ValueError("Wrong number of fields in trip row")
                    try:
                        stamp = datetime.fromisoformat(row[start])
                    except ValueError:
                        raise ValueError("Malformed trip start") from None
                    if stamp.tzinfo is not None or len(row[start]) < 16:
                        raise ValueError("A complete naive local timestamp is required")
                    date_month = f"{stamp.year:04d}-{stamp.month:02d}"
                    if date_month != month:
                        out_of_month[date_month] += 1
                        continue
                    ride = row[ride_col]
                    if not ride.strip():
                        raise ValueError("Missing native-month ride ID")
                    key = tuple(row[j] for j in order)
                    prior = seen_ids.get(ride)
                    if prior is not None:
                        if prior != key:
                            raise ValueError("Conflicting native-month records share a ride ID")
                        duplicate += 1
                        continue
                    seen_ids[ride] = key
                    repeated_times[stamp] += 1
                    wall_counts[stamp.replace(minute=0, second=0, microsecond=0)] += 1
                members.append({"name": name, "rows": raw_rows, "fields": header})
    if not members:
        raise ValueError("Monthly ZIP has no data CSV")
    rows = [(hour, wall_counts[hour.replace(tzinfo=None)]) for hour in eligible_hours(month)]
    included = {t.replace(tzinfo=None) for t, _ in rows}
    start, end = month_bounds(month)
    wall, stop = start.replace(tzinfo=None), end.replace(tzinfo=None)
    dst_omissions = []
    while wall < stop:
        if wall not in included:
            valid = {wall.replace(tzinfo=NY, fold=f).astimezone(UTC) for f in (0, 1)}
            physical = sum(t.astimezone(NY).replace(tzinfo=None) == wall for t in valid)
            dst_omissions.append({"wall_hour": wall.isoformat(), "physical_hours": physical,
                                  "excluded_starts": wall_counts[wall]})
        wall += HOUR
    assigned = sum(n for _, n in rows)
    total_rows = sum(item["rows"] for item in members)
    excluded = sum(item["excluded_starts"] for item in dst_omissions)
    if total_rows != assigned + excluded + duplicate + out_of_month.total():
        raise ValueError("Source records and assigned starts do not reconcile")
    meta = {"csv_members": members, "raw_rows": total_rows, "unique_native_ids": len(seen_ids),
            "identical_native_id_copies": duplicate, "out_of_month_rows_by_event_month": dict(out_of_month),
            "distinct_native_times_with_multiple_rides": sum(n > 1 for n in repeated_times.values()),
            "clock_omissions": dst_omissions, "eligible_hours": len(rows),
            "zero_hours": sum(n == 0 for _, n in rows), "retained_starts": assigned}
    return rows, meta


def write_counts(path, rows):
    with path.open("wb") as stream, gzip.GzipFile(fileobj=stream, filename="", mode="wb", mtime=0) as gz, \
         io.TextIOWrapper(gz, encoding="utf-8", newline="") as text:
        w = csv.writer(text, lineterminator="\n")
        w.writerow(("timestamp", "count"))
        w.writerows((dt.isoformat(), count) for dt, count in rows)


def available(store, observation):
    meta = observation["metadata"]
    month, raw = observation["month"], observation["source_sha256"]
    path = store.root / meta["aggregate_relative"]
    if sha(path) != meta["aggregate_sha256"]:
        raise ValueError("Pinned monthly aggregate failed SHA-256 validation")
    with gzip.open(path, "rt", newline="", encoding="utf-8") as fp:
        r = csv.DictReader(fp)
        if r.fieldnames != ["timestamp", "count"]:
            raise ValueError("Invalid aggregate header")
        rows = []
        for record, expected in zip(r, eligible_hours(month), strict=True):
            n = int(record["count"])
            if record["timestamp"] != expected.isoformat() or n < 0:
                raise ValueError("Invalid aggregate calendar or count")
            rows.append((expected, n))
    receipt = store.observation_path(month, raw)
    return {"status": "available", "month": month, "observed_utc": observation["first_seen_utc"],
            "raw_sha256": raw, "aggregate_sha256": meta["aggregate_sha256"],
            "aggregate_path": str(path.resolve()), "receipt_path": str(receipt.resolve()),
            "rows": rows, "metadata": meta}


def identity_path(db, month, entry):
    digest = hashlib.sha256(json.dumps(entry, sort_keys=True).encode()).hexdigest()
    return db.root / "sources" / month / "listing_identities" / (digest + ".json")


def record_identity(db, month, entry, raw_hash):
    # New publication metadata can refer to bytes already observed earlier.
    # Keep that association independently of the immutable first observation.
    path = identity_path(db, month, entry)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as temp:
        file = Path(temp) / "identity.json"
        file.write_text(json.dumps({"listing": entry, "raw_sha256": raw_hash}, sort_keys=True) + "\n")
        link_new(file, path)


def previously_validated(db, month, entry, first):
    path = identity_path(db, month, entry)
    if path.is_file():
        identity = json.loads(path.read_text())
        if identity["listing"] != entry:
            raise ValueError("Known listing identity checksum mismatch")
        observation = db.read_observation(month, identity["raw_sha256"])
        if observation is None:
            raise ValueError("Known listing identity has no validated raw version")
        return observation
    if first is not None:
        m = first["metadata"]
        evidence = {"name": m["filename"], "etag": m["etag"], "last_modified": m["publisher_modified_utc"],
                    "bytes": m["raw_bytes"]}
        if evidence == entry:
            return first
    return None


def obtain_month(month, cache_root, store, *, refresh=False):
    """Return one verified first-version month, or (with refresh) the observed version."""
    db = store if isinstance(store, TrialStore) else TrialStore(Path(store))
    cache = Path(cache_root)
    _, end = month_bounds(month)
    attempted = now()
    raw_hash, acquired = None, None
    entry = None
    status = "error"
    try:
        registered = training_entries()
        if datetime.now(UTC) < end.astimezone(UTC):
            raise ValueError("Source month has not closed in New York")
        existing = db.read_first_observation(month)
        if not refresh and existing is not None:
            return available(db, existing)
        entry = list_month(month)
        if entry is None:
            status = "absent"
            raise ValueError("No eligible JC ZIP in exact-month operator listing")
        if existing is None and month in registered and entry != registered[month]:
            raise ValueError("First acquisition differs from the prospectively locked training inventory")
        known = previously_validated(db, month, entry, existing)
        if known is not None:
            return available(db, known)
        cache.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=cache) as temporary:
            raw, raw_hash, acquired, response_etag = fetch_raw(entry, cache, Path(temporary))
            if raw.stat().st_size != entry["bytes"] or response_etag != entry["etag"]:
                raise ValueError("Downloaded object size or response ETag differs from listing")
            if re.fullmatch(r"[a-fA-F0-9]{32}", entry["etag"]) and sha(raw, "md5") != entry["etag"].lower():
                raise ValueError("Download differs from listed single-part ETag")
            existing = db.read_observation(month, raw_hash)
            if existing is not None:
                record_identity(db, month, entry, raw_hash)
                return available(db, existing)
            rows, meta = native_hours(month, raw)
        version = db.root / "sources" / month / "versions" / raw_hash
        version.mkdir(parents=True, exist_ok=True)
        path = version / "hourly_counts.csv.gz"
        with tempfile.TemporaryDirectory(dir=version) as tmp:
            aggregate = Path(tmp) / "counts.gz"
            write_counts(aggregate, rows)
            link_new(aggregate, path)
        metadata = {**meta, "url": BUCKET + quote(entry["name"]), "filename": entry["name"],
                    "raw_bytes": entry["bytes"], "etag": entry["etag"], "publisher_modified_utc": entry["last_modified"],
                    "raw_received_utc": acquired, "aggregate_sha256": sha(path),
                    "aggregate_relative": str(path.relative_to(db.root)), "source_code_sha256": sha(Path(__file__))}
        observation = db.observe(month, raw_hash, metadata)
        record_identity(db, month, entry, raw_hash)
        return available(db, observation)
    except (OSError, BadZipFile, csv.Error, ValueError, ET.ParseError, RuntimeError,
            subprocess.CalledProcessError) as err:
        message = str(err)
        if isinstance(err, subprocess.CalledProcessError):
            message = f"curl failed ({err.returncode}): {err.stderr.decode(errors='replace').strip()}"
        detail = {"kind_source": "monthly_source_check", "status": status, "month": month, "reason": message,
                  "attempted_utc": attempted, "raw_received_utc": acquired, "raw_sha256": raw_hash, "listing": entry}
        uid = hashlib.sha256(json.dumps(detail, sort_keys=True).encode()).hexdigest()
        check_id = "source-" + uid
        db.check(detail, check_id=check_id)
        check_path = db.root / "checks" / (hashlib.sha256(check_id.encode()).hexdigest() + ".json")
        return {"status": status, "month": month, "observed_utc": attempted, "raw_sha256": raw_hash,
                "aggregate_sha256": None, "aggregate_path": None, "receipt_path": str(check_path.resolve()),
                "rows": [], "reason": message}


def main():
    parser = argparse.ArgumentParser(description="Prepare exactly the 24 registered commissioning months.")
    parser.add_argument("--store", type=Path, default=HERE / "state")
    parser.add_argument("--cache", type=Path, default=Path("/tmp/growth-jc-shadow-source"))
    args = parser.parse_args()
    entries = training_entries()
    if len(entries) != 24 or min(entries) != "2024-11" or max(entries) != "2026-10":
        raise ValueError("Unexpected initial training calendar")
    db = TrialStore(args.store)
    prepared = []
    for month in entries:
        result = obtain_month(month, args.cache, db)
        if result["status"] != "available":
            raise RuntimeError(f"{month} {result['status']}: {result['reason']}")
        prepared.append({"month": month, "raw_sha256": result["raw_sha256"],
                         "aggregate_sha256": result["aggregate_sha256"], "hours": len(result["rows"]),
                         "observed_utc": result["observed_utc"],
                         "receipt": str(Path(result["receipt_path"]).relative_to(db.root.resolve()))})
        print(month, len(result["rows"]), result["raw_sha256"][:12], flush=True)
    manifest = {"protocol_lock_sha256": sha(HERE / "protocol_lock.json"), "months": prepared,
                "hours": sum(v["hours"] for v in prepared)}
    with tempfile.TemporaryDirectory(dir=db.root) as temp:
        staged = Path(temp) / "manifest.json"
        staged.write_text(json.dumps(manifest, indent=2) + "\n")
        link_new(staged, db.root / "initial_training_manifest.json")


if __name__ == "__main__":
    main()
