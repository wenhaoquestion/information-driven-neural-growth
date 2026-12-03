"""Build a four-year JC archive-defined hourly series, using the audited warm-up."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
import gzip
import importlib.util
import io
import json
from pathlib import Path
import tempfile
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
PRIOR = HERE.parents[1] / "round_03/evaluation"
spec = importlib.util.spec_from_file_location("jc_source_2019_2020", PRIOR / "source.py")
common = importlib.util.module_from_spec(spec)
spec.loader.exec_module(common)
MONTHS = [f"{y}{m:02d}" for y in (2021, 2022) for m in range(1, 13)]
CSV_HEADER = ("timestamp", "count", "previous_count")


def checked_inputs():
    lock = json.loads((HERE / "protocol_lock.json").read_text())["sha256"]
    for path in (HERE / "PROTOCOL.md", DATA / "archive_index.csv", PRIOR / "data/hourly_counts.csv.gz",
                 PRIOR / "data/source_manifest.json"):
        key = str(path.relative_to(HERE.parents[3]))
        if common.file_hash(path) != lock[key]:
            raise ValueError(f"Input differs from its registered hash: {key}")
    with (DATA / "archive_index.csv").open(newline="") as fp:
        inventory = list(csv.DictReader(fp))
    if [row["name"][3:9] for row in inventory] != MONTHS:
        raise ValueError("Expected the 24 monthly JC archives in chronological order")
    return inventory


def members(bundle):
    names = [n for n in bundle.namelist() if Path(n).suffix.lower() == ".csv"
             and not Path(n).name.startswith(".")
             and "__macosx" not in {part.lower() for part in Path(n).parts}]
    if not names:
        raise ValueError("No trip CSV in archive")
    return names


def header_indices(header):
    if not header:
        raise ValueError("Missing trip CSV header")
    names = [name.lower().replace(" ", "").strip() for name in header]
    if len(names) != len(set(names)):
        raise ValueError("Duplicate trip CSV column names")
    if "starttime" in names and "started_at" not in names and "ride_id" not in names:
        return "legacy", names.index("starttime"), None
    if "started_at" in names and "ride_id" in names and "starttime" not in names:
        return "ride_id", names.index("started_at"), names.index("ride_id")
    raise ValueError("No unique recognized legacy or ride-ID layout")


def csv_rows(path, member):
    """Yield the actual header followed by its records, validating widths."""
    with ZipFile(path) as bundle, bundle.open(member) as stream, \
         io.TextIOWrapper(stream, encoding="utf-8-sig", newline="") as text:
        reader = csv.reader(text, strict=True)
        header = next(reader, [])
        yield header
        for row in reader:
            if len(row) != len(header):
                raise ValueError(f"Malformed trip CSV in {path.name}")
            yield row


def month_key(stamp):
    return stamp.year * 100 + stamp.month


def extend_calendar(counts, warmup):
    """Extend the audited calendar across the commissioning hour in physical time."""
    previous_utc = datetime.fromisoformat(warmup[-1][0]).astimezone(timezone.utc)
    previous_count = int(warmup[-1][1])
    wall, end = datetime(2021, 1, 1), datetime(2023, 1, 1)
    coverage = {m: Counter() for m in MONTHS}
    rows, omissions = [], []
    fields = ("wall_hour_labels", "physical_hours", "retained_hours", "zero_trip_hours",
              "missing_previous_count", "retained_starts", "starts_in_ambiguous_hours",
              "starts_in_nonexistent_hours", "ambiguous_physical_hours_omitted", "nonexistent_labels_omitted")
    while wall < end:
        stat = coverage[str(month_key(wall))]
        instants, count = common.utc_instants(wall), counts[wall]
        stat["wall_hour_labels"] += 1
        stat["physical_hours"] += len(instants)
        if len(instants) == 1:
            instant, = instants
            lag = previous_count if instant - common.HOUR == previous_utc else None
            rows.append((instant.astimezone(common.TIMEZONE).isoformat(), count, lag))
            stat["retained_hours"] += 1
            stat["zero_trip_hours"] += int(count == 0)
            stat["missing_previous_count"] += int(lag is None)
            stat["retained_starts"] += count
            previous_utc, previous_count = instant, count
        else:
            kind = "ambiguous" if instants else "nonexistent"
            stat[f"starts_in_{kind}_hours"] += count
            if instants:
                stat["ambiguous_physical_hours_omitted"] += len(instants)
            else:
                stat["nonexistent_labels_omitted"] += 1
            omissions.append({"local_hour_label": wall.isoformat(), "kind": kind,
                              "physical_hours": len(instants), "published_starts": count})
        wall += common.HOUR
    result = {m: {field: stat[field] for field in fields} for m, stat in coverage.items()}
    return rows, result, omissions


def load_warmup():
    path = PRIOR / "data/hourly_counts.csv.gz"
    with gzip.open(path, "rt", encoding="utf-8", newline="") as fp:
        records = csv.reader(fp)
        if tuple(next(records)) != CSV_HEADER:
            raise ValueError("Unexpected inherited hourly data layout")
        rows = list(records)
    if len(rows) != 17540 or rows[-1][0] != "2020-12-31T23:00:00-05:00":
        raise ValueError("Unexpected 2019–2020 warm-up coverage")
    return rows


def read_archive(path, month, seen_ids, review_ids, review_months, legacy_spills):
    counts, stamps, stats = Counter(), Counter(), Counter()
    members_meta, layouts, native_ids, native_legacy = [], set(), set(), set()
    with ZipFile(path) as bundle:
        names = members(bundle)
    for name in names:
        reader = csv_rows(path, name)
        header = next(reader)
        layout, start, id_col = header_indices(header)
        layouts.add(layout)
        ordered = sorted(range(len(header)), key=header.__getitem__)
        canonical_header = tuple(header[j] for j in ordered)
        record_count = 0
        for row in reader:
            record_count += 1
            stamp = datetime.fromisoformat(row[start])
            if stamp.tzinfo is not None:
                raise ValueError(f"Unexpected timezone-aware start in {path.name}")
            target = month_key(stamp)
            if layout == "ride_id":
                ride = row[id_col]
                if not ride.strip():
                    raise ValueError(f"Blank ride ID in {path.name}")
                first = seen_ids.setdefault(ride, month)
                if first != month or ride in native_ids or target != month:
                    review_ids.add(ride)
                    review_months.update((first, month))
                if target != month:
                    stats["out_of_month_records"] += 1
                    continue
                if ride in native_ids:
                    stats["native_duplicate_id_copies"] += 1
                    continue
                native_ids.add(ride)
            else:
                key = (canonical_header, tuple(row[j] for j in ordered))
                if target != month:
                    legacy_spills[(month, target)][key] += 1
                    stats["out_of_month_records"] += 1
                    continue
                if key in native_legacy:
                    stats["exact_duplicate_native_legacy_rows"] += 1
                native_legacy.add(key)
            counts[stamp.replace(minute=0, second=0, microsecond=0)] += 1
            stamps[stamp] += 1
        members_meta.append({"name": name, "rows": record_count, "fields": header})
    if len(layouts) != 1:
        raise ValueError(f"Multiple time/ID schemas within {path.name}")
    return counts, {
        "schema": layouts.pop(), "csv_members": members_meta, "records": sum(m["rows"] for m in members_meta),
        "distinct_native_start_timestamps": len(stamps),
        "distinct_native_timestamps_with_multiple_rides": sum(n > 1 for n in stamps.values()),
        "native_records_counted": counts.total(),
        **{k: stats[k] for k in ("out_of_month_records", "native_duplicate_id_copies", "exact_duplicate_native_legacy_rows")},
    }


def reconcile(paths, archives, review_ids, review_months, legacy_spills):
    """Rescan unusual records, comparing complete named-field tuples and multiplicities."""
    first_record = {}
    locations = defaultdict(Counter)
    actual_starts = {}
    legacy_matches = defaultdict(Counter)
    for (origin, destination), needed in legacy_spills.items():
        if destination not in archives or archives[destination]["schema"] != "legacy":
            raise ValueError(f"Legacy spillover lacks a matching native legacy archive: {origin} to {destination}")
        review_months.add(destination)
    for month in sorted(review_months):
        path = paths[month]
        for member in archives[month]["csv_members"]:
            reader = csv_rows(path, member["name"])
            header = next(reader)
            layout, start, id_col = header_indices(header)
            order = sorted(range(len(header)), key=header.__getitem__)
            canonical_header = tuple(header[j] for j in order)
            for row in reader:
                if layout == "legacy":
                    key = (canonical_header, tuple(row[j] for j in order))
                    for pair, needed in legacy_spills.items():
                        if pair[1] == month and key in needed:
                            legacy_matches[pair][key] += 1
                    continue
                ride = row[id_col]
                if ride not in review_ids:
                    continue
                key = (canonical_header, tuple(row[j] for j in order))
                if first_record.setdefault(ride, key) != key:
                    raise ValueError(f"Conflicting full-field records share a ride ID in source month {month}")
                actual_starts[ride] = datetime.fromisoformat(row[start])
                locations[ride][month] += 1
    for pair, wanted in legacy_spills.items():
        if legacy_matches[pair] != wanted:
            raise ValueError(f"Legacy cross-file multiplicities differ: {pair}")
    if locations.keys() != review_ids:
        raise ValueError("Missing a flagged modern ID during cross-file audit")
    extra = Counter()
    per_month = {month: Counter() for month in archives}
    for (origin, destination), wanted in legacy_spills.items():
        per_month[origin]["matched_spillover_copies"] += wanted.total()
    for ride, files in locations.items():
        stamp = actual_starts[ride]
        native = month_key(stamp)
        if native not in archives:
            for origin, copies in files.items():
                per_month[origin]["out_of_study_range_rows"] += copies
            continue
        if archives[native]["schema"] != "ride_id":
            raise ValueError(f"Cross-format modern spillover into {native}")
        if native in files:
            for origin, copies in files.items():
                if origin == native:
                    continue
                if copies != files[native]:
                    raise ValueError(f"Cross-file multiplicities differ for {origin} to {native}")
                per_month[origin]["matched_spillover_copies"] += copies
        else:
            extra[stamp.replace(minute=0, second=0, microsecond=0)] += 1
            per_month[native]["assigned_from_other_files"] += 1
            for origin, copies in files.items():
                per_month[origin]["unmatched_in_range_spillover_rows"] += copies
    for month, stats in per_month.items():
        archives[month].update({key: stats[key] for key in (
            "matched_spillover_copies", "unmatched_in_range_spillover_rows",
            "assigned_from_other_files", "out_of_study_range_rows")})
    return extra


def write_counts(path, warmup, fresh):
    with path.open("wb") as raw, gzip.GzipFile(fileobj=raw, filename="", mode="wb", mtime=0) as zipped, \
         io.TextIOWrapper(zipped, encoding="utf-8", newline="") as fp:
        writer = csv.writer(fp, lineterminator="\n")
        writer.writerow(CSV_HEADER)
        writer.writerows(warmup)
        writer.writerows(fresh)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path("/tmp/growth-jersey-city-2021-2022"))
    parser.add_argument("--out", type=Path, default=DATA)
    args = parser.parse_args()
    inventory = checked_inputs()
    warmup = load_warmup()
    args.cache.mkdir(parents=True, exist_ok=True)
    args.out.mkdir(parents=True, exist_ok=True)
    seen_ids, review_ids, review_months, legacy_spills = {}, set(), set(), defaultdict(Counter)
    native_counts, archives, paths = Counter(), {}, {}
    for entry in inventory:
        month = int(entry["name"][3:9])
        path = common.fetch_archive(args.cache, entry)
        counts, audit = read_archive(path, month, seen_ids, review_ids, review_months, legacy_spills)
        native_counts.update(counts)
        paths[month] = path
        archives[month] = {"name": path.name, "url": common.BUCKET + path.name, "bytes": path.stat().st_size,
                           "etag": entry["etag"], "sha256": common.file_hash(path), **audit}
    distinct_ids = len(seen_ids)
    del seen_ids
    extra = reconcile(paths, archives, review_ids, review_months, legacy_spills)
    fresh, coverage, omissions = extend_calendar(native_counts + extra, warmup)
    for month, archive in archives.items():
        stat = coverage[str(month)]
        native = archive["native_records_counted"]
        duplicates = archive["native_duplicate_id_copies"]
        spill = archive["out_of_month_records"]
        if native + duplicates + spill != archive["records"]:
            raise ValueError(f"Native and spillover raw counts disagree in {month}")
        if spill != (archive["matched_spillover_copies"] + archive["unmatched_in_range_spillover_rows"]
                     + archive["out_of_study_range_rows"]):
            raise ValueError(f"Unaccounted spillover records in {month}")
        counted = stat["retained_starts"] + stat["starts_in_ambiguous_hours"] + stat["starts_in_nonexistent_hours"]
        if native + archive["assigned_from_other_files"] != counted:
            raise ValueError(f"Event counts and calendar disagree in {month}")
    sums = ("records", "native_records_counted", "out_of_month_records", "native_duplicate_id_copies",
            "exact_duplicate_native_legacy_rows", "matched_spillover_copies", "assigned_from_other_files",
            "unmatched_in_range_spillover_rows", "out_of_study_range_rows",
            "distinct_native_timestamps_with_multiple_rides")
    total = {key: sum(v[key] for v in archives.values()) for key in sums}
    total.update({key: sum(m[key] for m in coverage.values()) for key in next(iter(coverage.values()))})
    total["distinct_modern_ride_ids"] = distinct_ids
    with tempfile.TemporaryDirectory(dir=args.out) as temp:
        stage = Path(temp)
        output = stage / "hourly_counts.csv.gz"
        write_counts(output, warmup, fresh)
        sensitivity = {}
        if extra:
            alternate, _, _ = extend_calendar(native_counts, warmup)
            alternate_path = stage / "native_only_hourly_counts.csv.gz"
            write_counts(alternate_path, warmup, alternate)
            sensitivity[alternate_path.name] = common.file_hash(alternate_path)
        manifest = {
            "source": "JC-prefixed official Citi Bike trip archives, including the unified Hoboken service area",
            "documentation": "https://citibikenyc.com/system-data", "data_policy": "https://citibikenyc.com/data-sharing-policy",
            "official_index": common.BUCKET + "index.html", "archive_index_sha256": common.file_hash(DATA / "archive_index.csv"),
            "protocol_sha256": common.file_hash(HERE / "PROTOCOL.md"), "inherited_warmup_hours": len(warmup),
            "inherited_hourly_counts_sha256": common.file_hash(PRIOR / "data/hourly_counts.csv.gz"),
            "inherited_source_manifest_sha256": common.file_hash(PRIOR / "data/source_manifest.json"),
            "archives": archives, "coverage_by_month": coverage, "clock_changes": omissions,
            "new_panel_totals": total, "sensitivity_files": sensitivity, "hourly_counts_sha256": common.file_hash(output),
        }
        manifest_path = stage / "source_manifest.json"
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
        for p in [output, *(stage / name for name in sensitivity), manifest_path]:
            p.replace(args.out / p.name)
    print(json.dumps(total, indent=2))


if __name__ == "__main__":
    main()
