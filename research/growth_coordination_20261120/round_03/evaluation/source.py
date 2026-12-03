"""Rebuild the locked Jersey City hourly series from the operator's monthly ZIPs.

Raw archives stay in a local cache. Only hourly system totals, source hashes
and aggregation diagnostics are written to the study folder.
"""
import argparse
from collections import Counter
import csv
from datetime import datetime, timedelta, timezone
import gzip
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZipFile
from zoneinfo import ZoneInfo


HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
BUCKET = "https://s3.amazonaws.com/tripdata/"
TIMEZONE = ZoneInfo("America/New_York")
HOUR = timedelta(hours=1)
MONTHS = [f"{year}{month:02d}" for year in (2019, 2020) for month in range(1, 13)]


def file_hash(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def fetch_archive(cache, entry):
    path = cache / entry["name"]
    if not path.exists():
        with tempfile.TemporaryDirectory(dir=cache) as temp:
            staged = Path(temp) / path.name
            subprocess.run(["curl", "-L", "--fail", "--silent", "--show-error", "--retry", "2",
                            "--connect-timeout", "20", "--max-time", "120", "--output", str(staged),
                            BUCKET + path.name], check=True)
            check_archive(staged, entry)
            staged.replace(path)
    check_archive(path, entry)
    return path


def check_archive(path, entry):
    if path.stat().st_size != int(entry["bytes"]):
        raise ValueError(f"Unexpected byte size for {path}")
    # The official index gives single-part ETags for these specific ZIPs.
    with path.open("rb") as f:
        digest = hashlib.file_digest(f, "md5").hexdigest()
    if digest != entry["etag"]:
        raise ValueError(f"File does not match listed ETag: {path}")


def rows_by_start_hour(path, month, spillovers, counterparts, overlap_schemas):
    counts = Counter()
    start_times = Counter()
    rows = set()
    csv_members = []
    with ZipFile(path) as z:
        for name in z.namelist():
            p = Path(name)
            if (p.suffix.lower() != ".csv" or "__macosx" in (part.lower() for part in p.parts)
                    or p.name.startswith(".")):
                continue
            with z.open(name) as member, io.TextIOWrapper(member, encoding="utf-8-sig", newline="") as fp:
                reader = csv.reader(fp, strict=True)
                header = next(reader, None)
                if not header or len(set(header)) != len(header):
                    raise ValueError(f"Invalid header in {path.name} / {name}")
                schema = [col.lower().replace(" ", "") for col in header]
                if schema.count("starttime") != 1:
                    raise ValueError(f"Missing or ambiguous legacy start time in {path.name} / {name}")
                start = schema.index("starttime")
                # Comparing all named fields is insensitive to a header reordering across files.
                order = sorted(range(len(header)), key=header.__getitem__)
                if month in ("202009", "202010"):
                    overlap_schemas.add(tuple(sorted(header)))
                count = 0
                file_month = int(month)
                for row in reader:
                    if len(row) != len(header):
                        raise ValueError(f"Wrong number of fields in {name}, record {reader.line_num}")
                    stamp = datetime.fromisoformat(row[start])
                    true_month = stamp.year * 100 + stamp.month
                    if stamp.tzinfo is not None:
                        raise ValueError(f"Unexpected timezone-aware trip start in {name}")
                    key = tuple(row[j] for j in order)
                    count += 1
                    if true_month != file_month:
                        if (file_month, true_month) != (202009, 202010):
                            raise ValueError(f"Unexpected archive spillover in {name}")
                        spillovers[key] += 1
                        continue
                    if file_month == 202010 and key in spillovers:
                        counterparts[key] += 1
                    counts[stamp.replace(minute=0, second=0, microsecond=0)] += 1
                    start_times[stamp] += 1
                    rows.add(key)
                csv_members.append({"name": name, "rows": count, "fields": header})
    if not csv_members:
        raise ValueError(f"No trip CSV in {path.name}")
    if len({tuple(sorted(item["fields"])) for item in csv_members}) != 1:
        raise ValueError(f"Inconsistent schemas across CSV members of {path.name}")
    raw_records = sum(item["rows"] for item in csv_members)
    return counts, {"csv_members": csv_members, "records": raw_records, "in_month_records": counts.total(),
                    "verified_spillover_copies": raw_records-counts.total(),
                    "distinct_start_timestamps": len(start_times),
                    "distinct_start_timestamps_with_multiple_rows": sum(n > 1 for n in start_times.values()),
                    "records_beyond_first_at_same_start_timestamp": counts.total() - len(start_times),
                    "exact_duplicate_records_beyond_first": counts.total() - len(rows)}


def utc_instants(wall_hour):
    """Return both possible UTC instants in a fold, or none in a gap."""
    candidates = {wall_hour.replace(tzinfo=TIMEZONE, fold=fold).astimezone(timezone.utc)
                  for fold in (0, 1)}
    return [instant for instant in candidates
            if instant.astimezone(TIMEZONE).replace(tzinfo=None) == wall_hour]


def make_calendar(counts):
    wall = datetime(2019, 1, 1)
    end = datetime(2021, 1, 1)
    previous_utc = previous_count = None
    output = []
    coverage = {month: dict(wall_hour_labels=0, physical_hours=0, retained_hours=0,
                            zero_trip_hours=0, missing_previous_count=0, retained_starts=0,
                            ambiguous_physical_hours_omitted=0, nonexistent_labels_omitted=0,
                            starts_in_ambiguous_hours=0, starts_in_nonexistent_hours=0)
                for month in MONTHS}
    omissions = []
    while wall < end:
        stat = coverage[wall.strftime("%Y%m")]
        starts = counts[wall]
        instants = utc_instants(wall)
        stat["wall_hour_labels"] += 1
        stat["physical_hours"] += len(instants)
        if len(instants) == 1:
            instant, = instants
            lag = previous_count if previous_utc == instant - HOUR else None
            output.append((instant.astimezone(TIMEZONE).isoformat(), starts, lag))
            stat["retained_hours"] += 1
            stat["zero_trip_hours"] += int(starts == 0)
            stat["missing_previous_count"] += int(lag is None)
            stat["retained_starts"] += starts
            previous_utc, previous_count = instant, starts
        else:
            kind = "ambiguous" if instants else "nonexistent"
            stat[f"starts_in_{kind}_hours"] += starts
            if instants:
                stat["ambiguous_physical_hours_omitted"] += len(instants)
            else:
                stat["nonexistent_labels_omitted"] += 1
            omissions.append({"local_hour_label": wall.isoformat(), "kind": kind,
                              "physical_hours": len(instants), "published_starts": starts})
        wall += HOUR
    return output, coverage, omissions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path,
                        default=Path("/tmp/growth-jersey-city-2019-2020"))
    parser.add_argument("--out", type=Path, default=DATA)
    args = parser.parse_args()
    lock = json.loads((HERE / "protocol_lock.json").read_text())
    amendment_lock = json.loads((HERE / "source_amendment_lock.json").read_text())
    protocol = HERE / "PROTOCOL.md"
    amendment = HERE / "SOURCE_AMENDMENT.md"
    index = DATA / "archive_index.csv"
    for path, registration in ((protocol, lock), (index, lock), (amendment, amendment_lock)):
        key = str(path.relative_to(HERE.parents[3]))
        if file_hash(path) != registration["sha256"][key]:
            raise ValueError(f"Input differs from its protocol-lock digest: {key}")
    protocol_hash = file_hash(protocol)
    with index.open(newline="") as fp:
        entries = list(csv.DictReader(fp))
    expected = [f"JC-{month}-citibike-tripdata.csv.zip" for month in MONTHS]
    if [item["name"] for item in entries] != expected:
        raise ValueError("Archive index must cover the 24 locked months in order")
    args.cache.mkdir(parents=True, exist_ok=True)
    args.out.mkdir(parents=True, exist_ok=True)
    counts = Counter()
    spillovers, counterparts = Counter(), Counter()
    overlap_schemas = set()
    archives = {}
    for month, entry in zip(MONTHS, entries):
        path = fetch_archive(args.cache, entry)
        hourly, audit = rows_by_start_hour(path, month, spillovers, counterparts, overlap_schemas)
        counts.update(hourly)
        archives[month] = {"name": path.name, "url": BUCKET + path.name, "bytes": path.stat().st_size,
                           "sha256": file_hash(path), "etag": entry["etag"], **audit}
    if (len(spillovers) != 13451 or spillovers.total() != 13451 or
            spillovers != counterparts or len(overlap_schemas) != 1):
        raise ValueError("Published calendar-month copies do not match the locked overlap amendment")
    rows, coverage, omitted = make_calendar(counts)
    for month, stats in coverage.items():
        assigned = (stats["retained_starts"] + stats["starts_in_ambiguous_hours"]
                    + stats["starts_in_nonexistent_hours"])
        if assigned + archives[month]["verified_spillover_copies"] != archives[month]["records"]:
            raise ValueError(f"Input and aggregated starts disagree for {month}")
    totals = {field: sum(record[field] for record in coverage.values())
              for field in next(iter(coverage.values()))}
    totals["archive_rows"] = sum(item["records"] for item in archives.values())
    for key in ("in_month_records", "verified_spillover_copies", "exact_duplicate_records_beyond_first", "distinct_start_timestamps",
                "distinct_start_timestamps_with_multiple_rows", "records_beyond_first_at_same_start_timestamp"):
        totals[key] = sum(item[key] for item in archives.values())
    with tempfile.TemporaryDirectory(dir=args.out) as tmp:
        stage = Path(tmp)
        csv_out = stage / "hourly_counts.csv.gz"
        with csv_out.open("wb") as raw, gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as gz:
            with io.TextIOWrapper(gz, encoding="utf-8", newline="") as text:
                writer = csv.writer(text, lineterminator="\n")
                writer.writerow(("timestamp", "count", "previous_count"))
                writer.writerows(rows)
        manifest = {
            "source": "Citi Bike Jersey City monthly trip histories",
            "documentation": "https://citibikenyc.com/system-data",
            "data_policy": "https://citibikenyc.com/data-sharing-policy",
            "archive_index_url": BUCKET + "index.html",
            "archive_index_listing": BUCKET + "?list-type=2&prefix=JC-20",
            "archive_index_sha256": file_hash(index), "protocol_sha256": protocol_hash,
            "source_amendment_sha256": file_hash(amendment),
            "timestamp_convention": "Local archive wall time interpreted in America/New_York",
            "aggregation": "One start per native-month trip row, including exact repeated rows; no station filter.",
            "record_audit_scope": "Duplicate-row and repeated-timestamp counts refer to native-month records. "
                                  "The September archive's redundant October records are counted as verified spillover copies.",
            "zero_convention": "No published start in a covered, unambiguous clock hour is a zero.",
            "clock_changes": omitted, "archives": archives, "coverage_by_month": coverage, "totals": totals,
            "hourly_counts_sha256": file_hash(csv_out),
        }
        manifest_out = stage / "source_manifest.json"
        manifest_out.write_text(json.dumps(manifest, indent=2) + "\n")
        csv_out.replace(args.out / csv_out.name)
        manifest_out.replace(args.out / manifest_out.name)
    print(json.dumps(totals, indent=2))


if __name__ == "__main__":
    main()
