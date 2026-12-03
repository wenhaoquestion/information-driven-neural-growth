"""Reconstruct the registered UCI Air Quality CO stream from the unmodified ZIP."""

import argparse
from collections import Counter
import csv
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
import gzip
import hashlib
import io
import json
from pathlib import Path
import sys
from zipfile import ZipFile
from zoneinfo import ZoneInfo


HERE = Path(__file__).resolve().parent
APP = HERE.parents[2] / "continuation_20261120/application"
sys.path.insert(0, str(APP))
from benchmark import location_tags
from features import feature_bits


URL = "https://archive.ics.uci.edu/static/public/360/air+quality.zip"
CATALOG = "https://archive.ics.uci.edu/dataset/360/air%2Bquality"
ARCHIVE = Path("/tmp/growth-r06-air-quality/air-quality.zip")
BUNDLE = HERE / "data/italian_co.csv.gz"
PROVENANCE = HERE / "fresh_provenance.json"
CUT = datetime(2004, 9, 1)
HOUR = timedelta(hours=1)
ROME = ZoneInfo("Europe/Rome")
UTC = timezone.utc


def sha(data):
    return hashlib.sha256(data).hexdigest()


def _clock(wall):
    """Return a unique physical instant, or name the gap/fold at this wall hour."""
    instants = set()
    for fold in (0, 1):
        instant = wall.replace(tzinfo=ROME, fold=fold).astimezone(UTC)
        if instant.astimezone(ROME).replace(tzinfo=None) == wall:
            instants.add(instant)
    if len(instants) == 1:
        return "unique", instants.pop()
    return ("ambiguous" if instants else "nonexistent"), None


def _co(token):
    if not token.strip():
        return None
    try:
        value = Decimal(token.strip().replace(",", "."))
    except InvalidOperation as exc:
        raise ValueError("malformed CO(GT) concentration") from exc
    if not value.is_finite():
        raise ValueError("nonfinite CO(GT) concentration")
    if value == -200:
        return None
    if value < 0:
        raise ValueError("unexpected negative CO(GT) concentration")
    return value


def _dated_readings(data):
    text = data.decode("utf-8-sig")
    delimiter = ";" if ";" in text.splitlines()[0] else ","
    reader = csv.reader(io.StringIO(text, newline=""), delimiter=delimiter)
    header = [s.strip() for s in next(reader)]
    names = ("Date", "Time", "CO(GT)")
    if not all(header.count(k) == 1 for k in names):
        raise ValueError("archive does not contain unique Date, Time and CO(GT) fields")
    date_col, time_col, value_col = map(header.index, names)
    readings = {}
    quality = Counter()
    for row in reader:
        if not any(field.strip() for field in row):
            quality["structural_blank_records"] += 1
            continue
        if len(row) != len(header):
            raise ValueError(f"CSV row {reader.line_num} has an unexpected number of fields")
        wall = datetime.strptime(row[date_col].strip() + " " + row[time_col].strip(),
                                 "%d/%m/%Y %H.%M.%S")
        if wall.minute or wall.second:
            raise ValueError(f"non-hourly timestamp at CSV row {reader.line_num}")
        co = _co(row[value_col])
        quality["dated_records"] += 1
        if wall in readings:
            quality["duplicate_wall_hour_records"] += 1
            quality["duplicates_with_conflicting_co"] += co != readings[wall]
        else:
            readings[wall] = co
    if not readings:
        raise ValueError("source contains no date/time records")
    return readings, quality


def _read_archive(archive):
    data = archive.read_bytes()
    with ZipFile(io.BytesIO(data)) as bundle:
        matches = [name for name in bundle.namelist() if Path(name).name == "AirQualityUCI.csv"
                   and "__MACOSX" not in Path(name).parts]
        if len(matches) != 1:
            raise ValueError("expected exactly one AirQualityUCI.csv")
        member = matches[0]
        csv_data = bundle.read(member)
    fingerprints = {"archive_sha256": sha(data), "csv_member": member, "csv_sha256": sha(csv_data)}
    readings, parse = _dated_readings(csv_data)
    source = {"dataset": "Air Quality", "creator": "Saverio Vito", "doi": "10.24432/C59K5F",
              "catalog": CATALOG, "source_url": URL, **fingerprints, "archive_bytes": len(data),
              "csv_bytes": len(csv_data), "source_counts": {k: parse[k] for k in
              ("dated_records", "structural_blank_records", "duplicate_wall_hour_records",
               "duplicates_with_conflicting_co")}}
    return readings, source


BUNDLE_FIELDS = ("wall_timestamp", "source_present", "rome_clock_class", "co_mg_m3", "lag_co_mg_m3")


def _build(readings):
    first, last = min(readings), max(readings)
    fields = ("wall_hours_in_span", "absent_timestamps", "ambiguous_in_span", "nonexistent_in_span",
              "excluded_ambiguous_present", "excluded_nonexistent_present", "missing_co_on_unique_hour",
              "scored_or_warmed", "missing_lag_among_examples", "positive")
    phases = {p: dict.fromkeys(fields, 0) for p in ("warmup", "deployment")}
    rows = []
    ledger = io.StringIO(newline="")
    writer = csv.writer(ledger, lineterminator="\n")
    writer.writerow(BUNDLE_FIELDS)
    wall = first
    previous_instant = previous_co = None
    while wall <= last:
        phase = phases["deployment" if wall >= CUT else "warmup"]
        phase["wall_hours_in_span"] += 1
        kind, instant = _clock(wall)
        present = wall in readings
        co = readings.get(wall)
        prior = None
        if not present:
            phase["absent_timestamps"] += 1
        if kind != "unique":
            phase[kind + "_in_span"] += 1
            phase["excluded_" + kind + "_present"] += int(present)
        elif co is None:
            phase["missing_co_on_unique_hour"] += int(present)
        else:
            lag = None
            if previous_co is not None and previous_instant is not None and instant-previous_instant == HOUR:
                prior = previous_co
                lag = int(100 * prior)
            weekday = wall.weekday() < 5
            y = int(co >= Decimal("2.0"))
            rows.append((wall, feature_bits(wall, weekday, lag), location_tags(wall, weekday, lag),
                         y, wall >= CUT))
            phase["scored_or_warmed"] += 1
            phase["missing_lag_among_examples"] += int(lag is None)
            phase["positive"] += y
        writer.writerow((wall.isoformat(), int(present), kind, co, prior))
        previous_instant, previous_co = instant, co
        wall += HOUR
    for name, phase in phases.items():
        if not phase["scored_or_warmed"]:
            raise ValueError(f"empty {name} segment")
        categorized = sum(phase[k] for k in ("absent_timestamps", "excluded_ambiguous_present",
                                              "excluded_nonexistent_present", "missing_co_on_unique_hour",
                                              "scored_or_warmed"))
        assert categorized == phase["wall_hours_in_span"]
    summary = {"first_dated_wall_hour": first.isoformat(), "last_dated_wall_hour": last.isoformat(),
               "cut": CUT.isoformat(), "unique_dated_wall_hours": len(readings), "coverage": phases}
    return rows, summary, ledger.getvalue().encode("utf-8")


def _from_bundle():
    provenance = json.loads(PROVENANCE.read_text())
    compressed = BUNDLE.read_bytes()
    if sha(compressed) != provenance["derived_gzip_sha256"]:
        raise ValueError("preserved data bundle checksum mismatch")
    plain = gzip.decompress(compressed)
    if sha(plain) != provenance["derived_csv_sha256"]:
        raise ValueError("preserved data CSV checksum mismatch")
    readings = {}
    reader = csv.DictReader(io.StringIO(plain.decode("utf-8"), newline=""))
    if tuple(reader.fieldnames or ()) != BUNDLE_FIELDS:
        raise ValueError("unexpected preserved data columns")
    for row in reader:
        if row["source_present"] == "1":
            readings[datetime.fromisoformat(row["wall_timestamp"])] = _co(row["co_mg_m3"])
    rows, summary, reconstructed = _build(readings)
    if plain != reconstructed or any(provenance[k] != value for k, value in summary.items()):
        raise ValueError("preserved source hours, lags or coverage did not reproduce")
    return rows, provenance


def _load_raw(archive):
    readings, source = _read_archive(archive)
    rows, summary, plain = _build(readings)
    result = {**source, **summary, "derived_csv_sha256": sha(plain), "derived_bundle": "data/italian_co.csv.gz"}
    if PROVENANCE.is_file():
        pinned = json.loads(PROVENANCE.read_text())
        if any(pinned.get(key) != value for key, value in result.items()):
            raise ValueError("archive, reconstructed data or coverage differs from preserved provenance")
        result["derived_gzip_sha256"] = pinned["derived_gzip_sha256"]
    return rows, result, plain


def load_stream(archive=None):
    """Read an explicit ZIP, or the default ZIP/verified durable bundle. Return (rows, provenance)."""
    if archive is None and not ARCHIVE.is_file():
        return _from_bundle()
    rows, report, _ = _load_raw(ARCHIVE if archive is None else Path(archive))
    return rows, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=ARCHIVE)
    parser.add_argument("--write-provenance", action="store_true")
    args = parser.parse_args()
    if args.write_provenance:
        _, report, plain = _load_raw(args.archive)
        packed = io.BytesIO()
        with gzip.GzipFile(fileobj=packed, mode="wb", filename="", mtime=0) as f:
            f.write(plain)
        if BUNDLE.exists():
            compressed = BUNDLE.read_bytes()
            if gzip.decompress(compressed) != plain:
                raise ValueError("durable data differs from reconstructed data")
        else:
            BUNDLE.parent.mkdir(parents=True, exist_ok=True)
            compressed = packed.getvalue()
            BUNDLE.write_bytes(compressed)
        report["derived_gzip_sha256"] = sha(compressed)
        rendered = json.dumps(report, indent=2, allow_nan=False) + "\n"
        if PROVENANCE.exists() and PROVENANCE.read_text() != rendered:
            raise ValueError("source coverage differs from original provenance")
        if not PROVENANCE.exists():
            PROVENANCE.write_text(rendered)
        _from_bundle()
    else:
        _, report = load_stream(args.archive if args.archive.is_file() else None)
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
