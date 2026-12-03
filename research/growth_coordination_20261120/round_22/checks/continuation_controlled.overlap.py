"""Deduplicate each law/clock's matched I/P/T continuations across the two paths."""

import gzip
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
path = HERE / "continuation_controlled.reviews.jsonl.gz"
with path.open("rb") as raw:
    digest = hashlib.file_digest(raw, "sha256").hexdigest()
assert (
    digest
    == json.loads((HERE / "continuation_controlled.json").read_bytes())[
        "details_sha256"
    ]
)
entries = defaultdict(lambda: defaultdict(dict))
with gzip.open(path, "rt") as stream:
    for line in stream:
        r = json.loads(line)
        if not r["panels"]:
            continue
        k = (r["seed"], r["origin"], r["decisive_origin"], tuple(r["tree_ids"]))
        roles = ["IPT".index(r[t]) for t in ("unguarded", "guarded")]
        u, g = roles
        cells = r["panels"]
        obs = math.fsum(sum(p["loss"][u][:2]) - sum(p["loss"][g][:2]) for p in cells)
        exp = math.fsum(p["loss"][u][2] - p["loss"][g][2] for p in cells)
        group = entries[r["law"], r["delay"]][r["history"]]
        assert k not in group
        group[k] = (
            u != g,
            obs,
            exp,
            r["fit_history_sha256"],
            tuple(p["forecast_triad_sha256"] for p in cells),
        )
output = {}
for (law, delay), p in entries.items():
    u, g = p["unguarded"], p["guarded"]
    common = u.keys() & g.keys()
    assert all(u[k] == g[k] for k in common)
    data = {}
    for name, mapping, keys in [
        ("shared", u, common),
        ("unguarded_only", u, u.keys() - common),
        ("guarded_only", g, g.keys() - common),
    ]:
        data[name] = dict(
            reviews=len(keys),
            changed=sum(mapping[k][0] for k in keys),
            observed=math.fsum(mapping[k][1] for k in keys),
            expected=math.fsum(mapping[k][2] for k in keys),
        )
    output[f"{law}_{delay}"] = data
(HERE / "continuation_controlled.overlap.json").write_text(
    json.dumps(dict(input_sha256=digest, by_law_clock=output), indent=2) + "\n"
)
