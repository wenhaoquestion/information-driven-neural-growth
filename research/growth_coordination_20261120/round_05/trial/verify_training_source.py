"""Independently reaggregate the 24 prospectively authorized raw training versions."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import tempfile
from zipfile import ZipFile

import pandas as pd

from store import TrialStore


HERE = Path(__file__).resolve().parent


def digest(path):
    with path.open("rb") as fp:
        return hashlib.file_digest(fp, "sha256").hexdigest()


def reaggregate(month, observation, db, cache):
    meta = observation["metadata"]
    raw = cache / "objects" / (observation["source_sha256"] + ".zip")
    tab = db.root / meta["aggregate_relative"]
    assert digest(raw) == observation["source_sha256"] and digest(tab) == meta["aggregate_sha256"]
    assert raw.stat().st_size == meta["raw_bytes"]
    with ZipFile(raw) as z:
        csv_names = [name for name in z.namelist() if Path(name).suffix.lower() == ".csv"
                     and not Path(name).name.startswith(".")
                     and "__macosx" not in (s.lower() for s in Path(name).parts)]
        assert len(csv_names) == len(meta["csv_members"]) and csv_names
        portions = []
        for name in csv_names:
            with z.open(name) as fp:
                portions.append(pd.read_csv(fp, engine="c", dtype=str, na_filter=False, encoding="utf-8-sig"))
        frames = pd.concat(portions, ignore_index=True)
    assert len(frames) == meta["raw_rows"]
    stamps = pd.to_datetime(frames["started_at"], format="mixed", errors="raise")
    assert stamps.dt.tz is None
    start_month = stamps.dt.to_period("M").astype(str)
    native = frames.loc[start_month == month]
    spill = start_month.loc[start_month != month].value_counts().to_dict()
    assert spill == meta["out_of_month_rows_by_event_month"]
    assert native["ride_id"].str.strip().ne("").all()
    distinct = native.drop_duplicates()
    assert not distinct["ride_id"].duplicated().any()
    assert len(native) - len(distinct) == meta["identical_native_id_copies"]
    assert len(distinct) == meta["unique_native_ids"]
    times = stamps.loc[distinct.index]
    assert int((times.value_counts() > 1).sum()) == meta["distinct_native_times_with_multiple_rides"]
    volumes = times.dt.floor("h").value_counts()

    # Build actual physical hours first; both instances of a duplicated wall
    # label fall out on the keep=False filter. A missing spring hour never exists.
    period = pd.Period(month, freq="M")
    start = period.start_time.tz_localize("America/New_York")
    end = (period + 1).start_time.tz_localize("America/New_York")
    physical = pd.date_range(start, end, freq="h", inclusive="left")
    calendar = physical[~physical.tz_localize(None).duplicated(keep=False)]
    correct = volumes.reindex(calendar.tz_localize(None), fill_value=0).astype(int)
    saved = pd.read_csv(tab, dtype={"timestamp": str, "count": int})
    assert list(saved.columns) == ["timestamp", "count"]
    assert list(saved.timestamp) == [t.isoformat() for t in calendar]
    assert list(saved["count"]) == list(correct)
    assert int(correct.sum()) == meta["retained_starts"] and len(correct) == meta["eligible_hours"]
    assert int((correct == 0).sum()) == meta["zero_hours"]
    wall = pd.date_range(period.start_time, (period + 1).start_time, freq="h", inclusive="left")
    omitted = wall.difference(calendar.tz_localize(None))
    assert len(omitted) == len(meta["clock_omissions"])
    for item, timestamp in zip(meta["clock_omissions"], omitted):
        assert pd.Timestamp(item["wall_hour"]) == timestamp
        assert item["physical_hours"] == (physical.tz_localize(None) == timestamp).sum()
        assert item["excluded_starts"] == int(volumes.get(timestamp, 0))
    return {"month": month, "raw_sha256": digest(raw), "aggregate_sha256": digest(tab),
            "source_rows": len(frames), "eligible_hours": len(calendar), "retained_starts": int(correct.sum())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--store", type=Path, default=HERE / "state")
    parser.add_argument("--cache", type=Path, default=Path("/tmp/growth-jc-shadow-source"))
    args = parser.parse_args()
    db = TrialStore(args.store)
    manifest_path = db.root / "initial_training_manifest.json"
    manifest = json.loads(manifest_path.read_text())
    months = [str(t) for t in pd.period_range("2024-11", "2026-10", freq="M")]
    assert [item["month"] for item in manifest["months"]] == months
    checks = []
    for month, stored in zip(months, manifest["months"]):
        first = db.read_first_observation(month)
        assert first and first["source_sha256"] == stored["raw_sha256"]
        check = reaggregate(month, first, db, args.cache)
        assert check["eligible_hours"] == stored["hours"] and check["aggregate_sha256"] == stored["aggregate_sha256"]
        checks.append(check)
    evidence = {"verified": True, "method": "pandas C CSV parser; full-record deduplication and ride-ID uniqueness; "
                "timestamp grouping; physical calendar with both repeated wall-hour instances removed",
                "pandas_version": pd.__version__, "verifier_sha256": digest(Path(__file__)),
                "initial_training_manifest_sha256": digest(manifest_path), "months": checks,
                "raw_rows": sum(c["source_rows"] for c in checks), "hours": sum(c["eligible_hours"] for c in checks),
                "retained_starts": sum(c["retained_starts"] for c in checks)}
    assert evidence["hours"] == manifest["hours"]
    path = db.root / "initial_raw_verification.json"
    with tempfile.TemporaryDirectory(dir=db.root) as temp:
        file = Path(temp) / "verification.json"
        file.write_text(json.dumps({**evidence, "verified_utc": datetime.now(timezone.utc).isoformat()}, indent=2) + "\n")
        try:
            os.link(file, path)
        except FileExistsError:
            old = json.loads(path.read_text())
            old.pop("verified_utc")
            if evidence != old:
                raise ValueError("Existing raw verification receipt refers to different evidence")
    print(json.dumps({k: evidence[k] for k in ("verified", "raw_rows", "hours", "retained_starts")}))


if __name__ == "__main__":
    main()
