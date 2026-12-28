"""Rebuild the released synthetic subset, or verify its immutable Hub copy."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path

SOURCE = (Path(__file__).resolve().parents[1] / "research/growth_coordination_20261120"
          / "round_27/prototype/allocator_fixture.json")
SOURCE_SHA = "a0e7843f23648246a2acc04d5a0cf5d1c8f5ae67ddea6403b8c874b7c538520d"
REPO = "wenhaoquestion/information-driven-neural-growth-data"
REVISION = "d5d173352c79a3d6f7afdd58759e57ef469a4c8a"
FILENAME = "data/round27-stress-v1.jsonl"
DIGEST = "2338ac94881f54ab5249d0a9334ba9c490948ef69f06587843989c7d4047e1ed"


def rebuild():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != SOURCE_SHA:
        raise ValueError("unexpected source fixture")
    rows = []
    for panel in json.loads(raw)["stress"]:
        columns = zip(panel["q"], panel["g"], panel["truth"], strict=True)
        for hour, (bank, grower, rate) in enumerate(columns):
            row = dict(panel=panel["id"], hour=hour, bank=bank, grower=grower,
                       generating_rate=rate)
            rows.append(json.dumps(row, separators=(",", ":"), sort_keys=True))
    return ("\n".join(rows) + "\n").encode("ascii")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("check", "export", "download"))
    mode = parser.parse_args().mode
    data = rebuild()
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError("unexpected export digest")
    if mode != "check":
        home = Path(os.environ["GROWTH_HOME"]).resolve(strict=True)
        if mode == "download":
            # Import only after selecting the scratch cache. Use existing Hub auth.
            os.environ["HF_HOME"] = str(home / "cache/huggingface")
            from huggingface_hub import hf_hub_download
            path = hf_hub_download(REPO, FILENAME, repo_type="dataset", revision=REVISION,
                                   cache_dir=home / "cache/huggingface/hub", token=True)
            if Path(path).read_bytes() != data:
                raise ValueError("Hub bytes differ from Git reconstruction")
        else:
            path = home / FILENAME
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as output:
                output.write(data)
    print(mode, FILENAME, len(data.splitlines()), "rows", len(data), "bytes", DIGEST)


if __name__ == "__main__":
    main()
