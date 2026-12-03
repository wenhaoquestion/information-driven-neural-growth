"""Audit the CSV-derived CO and lag fields against UCI's independent Excel serialization."""
import argparse
import csv
from datetime import datetime, timedelta
from decimal import Decimal
import gzip
import hashlib
import io
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile
from zoneinfo import ZoneInfo


HERE = Path(__file__).resolve().parent
NS = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
ROME = ZoneInfo("Europe/Rome")
HOUR = timedelta(hours=1)


def audit(archive):
    provenance = json.loads((HERE.parent / "fresh_provenance.json").read_text())
    data = archive.read_bytes()
    assert hashlib.sha256(data).hexdigest() == provenance["archive_sha256"]
    with ZipFile(io.BytesIO(data)) as outer:
        workbook = outer.read("AirQualityUCI.xlsx")
    with ZipFile(io.BytesIO(workbook)) as b:
        sheet = ET.fromstring(b.read("xl/worksheets/sheet1.xml"))
        strings = [v.findtext("s:t", namespaces=NS)
                   for v in ET.fromstring(b.read("xl/sharedStrings.xml"))]
    co = {}
    for row in sheet.findall("s:sheetData/s:row", NS):
        idx = row.attrib["r"]
        cells = {c.attrib["r"]: c.findtext("s:v", namespaces=NS) for c in row}
        a, b, c = (cells.get(col + idx) for col in ("A", "B", "C"))
        if idx == "1":
            assert [strings[int(n)] for n in (a, b, c)] == ["Date", "Time", "CO(GT)"]
            continue
        if a is not None:
            wall = datetime(1899, 12, 30) + timedelta(days=int(a), hours=round(24*float(b)))
            assert wall not in co
            co[wall] = None if c is None or Decimal(c) == -200 else Decimal(c)
    error = Decimal(0)
    nonmissing = eligible = deployment = positives = missing_lags = 0
    seen = set()
    unique = {wall for wall in co if (wall.replace(tzinfo=ROME, fold=0).utcoffset() ==
                                      wall.replace(tzinfo=ROME, fold=1).utcoffset())}
    with gzip.open(HERE / "italian_co.csv.gz", "rt", newline="") as f:
        for row in csv.DictReader(f):
            wall = datetime.fromisoformat(row["wall_timestamp"])
            assert (row["source_present"] == "1") == (wall in co)
            if wall in co:
                seen.add(wall)
            v = co.get(wall)
            assert bool(row["co_mg_m3"]) == (v is not None)
            if v is not None:
                nonmissing += 1
                error = max(error, abs(v - Decimal(row["co_mg_m3"])))
            usable = wall in unique and v is not None
            prior = wall - HOUR
            has_lag = (usable and prior in unique and co[prior] is not None and
                       prior.replace(tzinfo=ROME).utcoffset() == wall.replace(tzinfo=ROME).utcoffset())
            assert has_lag == bool(row["lag_co_mg_m3"])
            if has_lag:
                error = max(error, abs(co[prior] - Decimal(row["lag_co_mg_m3"])))
            if usable:
                eligible += 1
                if wall >= datetime(2004, 9, 1):
                    deployment += 1
                    # CSV stores CO to one decimal. Excel stores binary floating values.
                    positives += v.quantize(Decimal(".1")) >= 2
                    missing_lags += not has_lag
    assert set(co) == seen and error < Decimal("1e-12")
    saved = provenance["coverage"]["deployment"]
    assert (deployment, positives, missing_lags) == (
        saved["scored_or_warmed"], saved["positive"], saved["missing_lag_among_examples"])
    return {"xlsx_sha256": hashlib.sha256(workbook).hexdigest(), "matching_timestamps": len(seen),
            "matching_nonmissing_co_fields": nonmissing, "max_absolute_co_or_lag_difference": str(error),
            "eligible_examples": eligible, "deployment_examples": deployment,
            "deployment_positive": positives, "deployment_missing_lag": missing_lags}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    print(json.dumps(audit(parser.parse_args().archive), indent=2))
