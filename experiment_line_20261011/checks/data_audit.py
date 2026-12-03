"""Independent data-integrity check; reports no fitted or predictive test metric.

Run from project root: .venv/bin/python experiment_line_20261011/checks/data_audit.py
The test payload is read solely to verify the official fixed split and format.
"""
from __future__ import annotations

import hashlib
import io
import json
import zipfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def main():
    path = ROOT / "data" / "optdigits.zip"
    result = {"archive_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    arrays = {}
    with zipfile.ZipFile(path) as archive:
        for filename, expected in (("optdigits.tra", 3823), ("optdigits.tes", 1797)):
            payload = archive.read(filename)
            values = np.loadtxt(io.BytesIO(payload), delimiter=",")
            assert values.shape == (expected, 65)
            assert np.isfinite(values).all()
            assert np.equal(values, np.floor(values)).all()
            assert ((values[:, :64] >= 0) & (values[:, :64] <= 16)).all()
            assert ((values[:, 64] >= 0) & (values[:, 64] <= 9)).all()
            arrays[filename] = values
            result[filename] = {
                "shape": list(values.shape),
                "sha256": hashlib.sha256(payload).hexdigest(),
                "class_counts": np.bincount(values[:, 64].astype(int), minlength=10).tolist(),
                "valid_finite_integer_features_and_labels": True,
            }
    tr = {row.tobytes() for row in arrays["optdigits.tra"][:, :64]}
    te = {row.tobytes() for row in arrays["optdigits.tes"][:, :64]}
    result["exact_feature_overlap_across_official_splits"] = len(tr & te)
    # Duplicate digit images are a data fact, not automatically leakage by a learner.
    result["test_metrics_computed"] = False
    output = Path(__file__).with_name("data_audit.json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
