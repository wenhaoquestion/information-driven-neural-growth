"""Local append-only public trial ledger.

TrialStore(root).issue(month, panel), .miss(month, details), .observe(month,
source_sha256, metadata), .settle(month, source_sha256, result), and
.check(details, check_id) return the sealed JSON record. Each record includes
content_sha256 over its fields excluding that digest. Alongside each JSON is
<filename>.receipt.json containing its relative path, exact file SHA-256 and
byte count. read_issue, read_miss, read_primary, read_first_observation and
read_observation return verified records or None. issue_sha256 returns the
exact file digest or None. read_settlement returns a verified version record.

Issuance panels carry caller-supplied provenance and a complete 'rows' list.
The primary settlement contains 'result', 'source_sha256' and 'issue_sha256'
(null for a recorded missed issue). Secondary settlements also link to the
primary. The first validated source version has precedence for settlement.
Caller-recorded archive arrival time can be included in observation metadata;
first_seen_utc is the time this store first accepted the validated version.

Writes are serialized with an advisory process lock. A fully synced temporary
file is hard-linked without replacement. On retry, a valid published primary
record can recreate its identical version alias and missing SHA receipt. A
disagreeing receipt or version is an error. These local hashes check integrity
and do not authenticate the host clock to an external party.
"""

from calendar import monthrange
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import re
import tempfile
from zoneinfo import ZoneInfo


NY = ZoneInfo("America/New_York")
LA = ZoneInfo("America/Los_Angeles")
UTC = timezone.utc
TARGETS = ("2026-12", "2027-01", "2027-02")
ARMS = ("ftrl", "frozen", "fixed", "hard", "global", "local")


class ConflictError(ValueError):
    """An immutable ledger slot already has a different value."""


class IntegrityError(ValueError):
    """Stored bytes, digest or record identity failed verification."""


def _canonical(obj):
    return json.dumps(obj, ensure_ascii=False, allow_nan=False, sort_keys=True,
                      separators=(",", ":")).encode("utf-8")


def json_sha256(obj):
    return hashlib.sha256(_canonical(obj)).hexdigest()


def _pretty(obj):
    return (json.dumps(obj, ensure_ascii=False, allow_nan=False, sort_keys=True, indent=2)
            + "\n").encode("utf-8")


def _digest(value):
    if not isinstance(value, str) or not re.fullmatch("[0-9a-f]{64}", value):
        raise ValueError("expected a lowercase SHA-256 hex digest")
    return value


def _month(value, target=False):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-(0[1-9]|1[012])", value):
        raise ValueError("expected YYYY-MM")
    if target and value not in TARGETS:
        raise ValueError("unregistered trial target month")
    return value


def _start(month):
    return datetime.strptime(_month(month, target=True), "%Y-%m").replace(tzinfo=NY)


def _end(month):
    start = _start(month)
    return start + timedelta(days=monthrange(start.year, start.month)[1])


def _validate_panel(month, panel):
    if not isinstance(panel, dict) or not isinstance(panel.get("rows"), list):
        raise ValueError("panel must contain a list of forecast rows")
    start = _start(month)
    n = 24*monthrange(start.year, start.month)[1]  # No registered target spans a clock change.
    if len(panel["rows"]) != n:
        raise ValueError(f"{month} must include all {n} eligible physical hours")
    for i, row in enumerate(panel["rows"]):
        stamp = datetime.fromisoformat(row["timestamp"])
        if stamp.utcoffset() is None:
            raise ValueError("forecast timestamps must specify a UTC offset")
        if stamp.isoformat() != (start + timedelta(hours=i)).isoformat():
            raise ValueError(f"forecast row {i+1} has unexpected timestamp")
        for arm in ARMS:
            p = row["p_" + arm]
            if isinstance(p, bool) or not isinstance(p, (float, int)) or not math.isfinite(p) or not 0 < p < 1:
                raise ValueError(f"invalid {arm} probability at row {i+1}")


def _record(kind, **fields):
    record = {"kind": kind, **fields}
    return {**record, "content_sha256": json_sha256(record)}


def _fsync_dir(path):
    fd = os.open(path, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _ensure_dir(path):
    if not path.is_dir():
        _ensure_dir(path.parent)
        path.mkdir(exist_ok=True)
        _fsync_dir(path.parent)


def _atomic_add(path, data, guard=None):
    _ensure_dir(path.parent)
    fd, name = tempfile.mkstemp(prefix=".pending-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fchmod(handle.fileno(), 0o444)
            os.fsync(handle.fileno())
        if guard is not None:
            guard()
        try:
            os.link(name, path)
        except FileExistsError:
            if path.read_bytes() != data:
                raise ConflictError(f"immutable artifact already exists: {path}")
        _fsync_dir(path.parent)
    finally:
        os.unlink(name)


class TrialStore:
    def __init__(self, root):
        self.root = Path(root).resolve()
        _ensure_dir(self.root)
        self._clock = lambda: datetime.now(UTC)

    @classmethod
    def for_test(cls, root, *, now):
        """Inject a clock only for an explicitly disposable OS-temporary root."""
        path = Path(root).resolve()
        allowed = (Path(tempfile.gettempdir()).resolve(), Path("/tmp").resolve())
        if not any(p in path.parents for p in allowed):
            raise ValueError("test clock requires a disposable root beneath the OS temp directory")
        if not callable(now):
            raise ValueError("now must be a callable returning an aware datetime")
        obj = cls(path)
        obj._clock = now
        return obj

    def _now(self):
        value = self._clock()
        if not isinstance(value, datetime) or value.utcoffset() is None:
            raise ValueError("trial clock must return an aware datetime")
        return value.astimezone(UTC)

    def now_utc(self):
        """Read the same aware UTC clock that governs sealing and first observations."""
        return self._now()

    @contextmanager
    def _lock(self):
        with (self.root / ".trial.lock").open("a+b") as handle:
            fcntl.flock(handle, fcntl.LOCK_EX)
            yield

    def _receipt(self, path, data):
        return {"artifact": path.relative_to(self.root).as_posix(), "bytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest()}

    def _read(self, path):
        side = path.with_name(path.name + ".receipt.json")
        if not path.exists():
            if side.exists():
                raise IntegrityError(f"missing artifact with published receipt: {path}")
            return None
        data = path.read_bytes()
        try:
            doc = json.loads(data)
        except (UnicodeError, json.JSONDecodeError) as exc:
            raise IntegrityError(f"unreadable sealed JSON: {path}") from exc
        if not isinstance(doc, dict) or "kind" not in doc:
            raise IntegrityError(f"invalid sealed record: {path}")
        content_hash = doc.pop("content_sha256", None)
        if content_hash != json_sha256(doc):
            raise IntegrityError(f"sealed content checksum mismatch: {path}")
        doc["content_sha256"] = content_hash
        if data != _pretty(doc):
            raise IntegrityError(f"unexpected serialization of sealed record: {path}")
        receipt = _pretty(self._receipt(path, data))
        if side.exists():
            if side.read_bytes() != receipt:
                raise IntegrityError(f"file checksum, byte count or receipt path mismatch: {path}")
        else:
            _atomic_add(side, receipt)
        return doc

    def _write(self, path, doc, guard=None):
        data = _pretty(doc)
        _atomic_add(path, data, guard)
        _atomic_add(path.with_name(path.name + ".receipt.json"), _pretty(self._receipt(path, data)))
        return doc

    def issue_path(self, month):
        return self.root / "issues" / (_month(month, target=True) + ".json")

    def _miss_path(self, month):
        return self.root / "misses" / (_month(month, target=True) + ".json")

    def observation_path(self, month, source_sha256):
        return self.root / "observations" / _month(month) / (_digest(source_sha256) + ".json")

    def _primary_path(self, month):
        return self.root / "settlements" / _month(month, target=True) / "primary.json"

    def _version_path(self, month, source_sha256):
        return self._primary_path(month).parent / (_digest(source_sha256) + ".json")

    def read_issue(self, month):
        with self._lock():
            return self._read(self.issue_path(month))

    def issue_sha256(self, month):
        with self._lock():
            path = self.issue_path(month)
            return hashlib.sha256(path.read_bytes()).hexdigest() if self._read(path) else None

    def read_miss(self, month):
        with self._lock():
            return self._read(self._miss_path(month))

    def _issue_clock(self, month):
        start = _start(month)
        last_month = start - timedelta(days=1)
        earliest = datetime(last_month.year, last_month.month, 20, tzinfo=LA)
        now = self._now()
        if not earliest <= now < start:
            raise ValueError("current clock is outside the registered prospective issue window")
        return now

    def issue(self, month, panel):
        _validate_panel(month, panel)
        with self._lock():
            path = self.issue_path(month)
            existing = self._read(path)
            if existing:
                if json_sha256(existing["panel"]) != json_sha256(panel):
                    raise ConflictError("another panel has already been issued for this month")
                return existing
            if self._read(self._miss_path(month)):
                raise ConflictError("a missed issuance has already been sealed for this month")
            doc = _record("issue", month=month, issued_at_utc=self._issue_clock(month).isoformat(),
                          panel=panel)
            return self._write(path, doc, guard=lambda: self._issue_clock(month))

    def miss(self, month, details):
        with self._lock():
            if self._read(self.issue_path(month)):
                raise ConflictError("cannot mark an issued panel missing")
            path = self._miss_path(month)
            existing = self._read(path)
            if existing:
                return existing
            now = self._now()
            if now < _start(month):
                raise ValueError("cannot record a missed issuance before its deadline")
            return self._write(path, _record("miss", month=month, recorded_at_utc=now.isoformat(),
                                             details=details))

    def _first_version(self, primary_path, version_path):
        """Complete the version alias if interrupted after publishing the primary record."""
        first = self._read(primary_path)
        if first:
            path = version_path(first["source_sha256"])
            version = self._read(path)
            if version is None:
                self._write(path, first)
            elif version != first:
                raise IntegrityError(f"primary/first version alias mismatch at {path}")
        return first

    def _first_observation(self, month):
        path = self.root / "observations" / _month(month) / "first.json"
        return self._first_version(path, lambda d: self.observation_path(month, d))

    def read_first_observation(self, month):
        with self._lock():
            return self._first_observation(month)

    def read_observation(self, month, source_sha256):
        with self._lock():
            self._first_observation(month)
            return self._read(self.observation_path(month, source_sha256))

    def observe(self, month, source_sha256, metadata):
        with self._lock():
            path = self.observation_path(month, source_sha256)
            first = self._first_observation(month)
            existing = self._read(path)
            if existing:
                if first is None:
                    raise IntegrityError("source version exists without first-observation record")
                return existing
            now = self._now()
            if month in TARGETS and now < _end(month):
                raise ValueError("cannot accept a target-month archive before the month ends")
            doc = _record("observation", month=month, source_sha256=source_sha256,
                          first_seen_utc=now.isoformat(), metadata=metadata)
            if first is None:
                self._write(path.parent / "first.json", doc)
            return self._write(path, doc)

    def _primary(self, month):
        return self._first_version(self._primary_path(month), lambda d: self._version_path(month, d))

    def read_primary(self, month):
        with self._lock():
            return self._primary(month)

    def read_settlement(self, month, source_sha256):
        with self._lock():
            self._primary(month)
            return self._read(self._version_path(month, source_sha256))

    def settle(self, month, source_sha256, result):
        with self._lock():
            path = self._version_path(month, source_sha256)
            first = self._first_observation(month)
            source = self._read(self.observation_path(month, source_sha256))
            if not first or not source:
                raise ValueError("settlement requires a sealed validated source version")
            primary = self._primary(month)
            existing = self._read(path)
            if existing:
                if not primary:
                    raise IntegrityError("version settlement exists without a primary")
                if json_sha256(existing["result"]) != json_sha256(result):
                    raise ConflictError("this source version already has a different settlement")
                return existing
            if not primary and first["source_sha256"] != source_sha256:
                raise ValueError("settle the first validated source version before a revision")
            now = self._now()
            if now < _end(month):
                raise ValueError("cannot settle a target month before it ends")
            ledger = self.issue_path(month)
            issue = self._read(ledger)
            missed = None if issue else self._read(self._miss_path(month))
            if not issue and not missed:
                raise ValueError("record the missed issuance before publishing its coverage")
            doc = _record("settlement", month=month, source_sha256=source_sha256,
                          source_content_sha256=source["content_sha256"],
                          first_seen_utc=source["first_seen_utc"],
                          issue_sha256=hashlib.sha256(ledger.read_bytes()).hexdigest() if issue else None,
                          miss_content_sha256=missed["content_sha256"] if missed else None,
                          settled_at_utc=now.isoformat(), is_primary=(primary is None),
                          primary_source_sha256=first["source_sha256"], result=result)
            if primary is None:
                self._write(self._primary_path(month), doc)
            return self._write(path, doc)

    def check(self, details, check_id):
        if not isinstance(check_id, str) or not check_id:
            raise ValueError("checks require a stable nonempty string identifier")
        key = hashlib.sha256(check_id.encode("utf-8")).hexdigest()
        with self._lock():
            path = self.root / "checks" / (key + ".json")
            existing = self._read(path)
            if existing:
                if json_sha256(existing["details"]) != json_sha256(details):
                    raise ConflictError("check identifier already used for a different state")
                return existing
            return self._write(path, _record("check", check_id=check_id, details=details,
                                             checked_at_utc=self._now().isoformat()))
