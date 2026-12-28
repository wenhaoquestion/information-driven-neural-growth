"""Small byte fixtures only. No study imports or real archives are required."""

import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import issuance_preflight as check


class PreflightTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.manifest = self.root / "issuance.json"
        self.cohort = [dict(law=law, delay=d) for law, d in (
            ("band", 2), ("band", 1), ("threshold", 2), ("stationary", 2))]
        self.stems = {}
        for pair in self.cohort:
            stem = "{law}_d{delay}".format(**pair)
            name = stem + "_issues.npz"
            data = stem.encode()
            (self.root / name).write_bytes(data)
            self.stems[stem] = dict(pair, file=name, sha256=hashlib.sha256(data).hexdigest())
        self.receipt = dict(status="ISSUED", seeds=list(range(92500, 92524)),
                            cohort=self.cohort, stems=self.stems)
        self.seal()

    def seal(self):
        # Pin the synthetic receipt only for this test. Production has no digest override.
        raw = json.dumps(self.receipt).encode()
        self.manifest.write_bytes(raw)
        self.enterContext(patch.object(check, "MANIFEST_SHA256", hashlib.sha256(raw).hexdigest()))

    def test_only_five_inputs_opened_read_only(self):
        real_open = Path.open
        with patch.object(Path, "open", autospec=True, side_effect=real_open) as opened:
            check.verify(self.root)
        names = ["issuance.json"] + [entry["file"] for entry in self.stems.values()]
        self.assertEqual([c.args for c in opened.call_args_list],
                         [(self.root / name, "rb") for name in names])

    def test_pin_before_parse(self):
        self.manifest.write_bytes(b"malformed")
        with self.assertRaisesRegex(ValueError, "pause checkpoint"):
            check.verify(self.root)

    def test_duplicate_json_key(self):
        raw = b'{"status":"ISSUED","status":"ISSUED"}'
        with patch.object(check, "MANIFEST_SHA256", hashlib.sha256(raw).hexdigest()):
            with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
                check.archive_plan(raw)

    def test_registration_before_archive_access(self):
        last = self.stems["stationary_d2"]
        for obj, key, bad in [
            (self.receipt, "status", "PARTIAL"),
            (self.receipt, "cohort", self.cohort[:-1]),
            (self.receipt, "seeds", [92500] * 24),
            (self.receipt, "stems", {"band_d1": self.stems["band_d1"]}),
            (last, "delay", 1),
            (last, "sha256", "0" * 63),
            (last, "sha256", self.stems["band_d1"]["sha256"]),
            (last, "file", "band_d1_issues.npz"),
            (last, "file", "../other"),
        ]:
            with self.subTest(key=key, bad=bad), patch.dict(obj, {key: bad}):
                self.seal()
                with patch.object(check, "regular_file", wraps=check.regular_file) as reader:
                    with self.assertRaises(ValueError):
                        check.verify(self.root)
                    reader.assert_called_once_with(self.manifest)

    def test_missing_archive(self):
        (self.root / "band_d1_issues.npz").unlink()
        with self.assertRaisesRegex(ValueError, "band_d1_issues"):
            check.verify(self.root)

    def test_altered_archive(self):
        (self.root / "band_d1_issues.npz").write_bytes(b"altered")
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            check.verify(self.root)

    def test_swapped_archives(self):
        a, b = (self.root / f"band_d{i}_issues.npz" for i in (1, 2))
        first, second = a.read_bytes(), b.read_bytes()
        a.write_bytes(second)
        b.write_bytes(first)
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            check.verify(self.root)

    def test_symlinked_archive(self):
        archive = self.root / "band_d1_issues.npz"
        target = archive.rename(self.root / "other")
        archive.symlink_to(target)
        with self.assertRaisesRegex(ValueError, "non-regular"):
            check.verify(self.root)
