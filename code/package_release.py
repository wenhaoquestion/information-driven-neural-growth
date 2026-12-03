"""Package portable research artifacts; exclude environments and downloaded papers."""
from pathlib import Path
import hashlib
import json
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    files = [ROOT / name for name in (
        "README.md", "中文说明.md", "RESEARCH_TASK_EN.md",
        "RESEARCH_INPUTS_EN.md", "requirements.txt",
        "sources/README.md", "sources/manifest.json",
        "output/pdf/irreversible_representation_growth.pdf",
    )]
    for directory in ("code", "results", "figures", "research"):
        files.extend(p for p in (ROOT / directory).rglob("*")
                     if p.is_file() and "__pycache__" not in p.parts)
    files.extend(p for p in (ROOT / "manuscript").iterdir()
                 if p.suffix in {".tex", ".bib"})
    files = sorted(set(files), key=lambda p: str(p.relative_to(ROOT)))
    manifest = [{"path": str(p.relative_to(ROOT)), "bytes": p.stat().st_size,
                 "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
                for p in files]
    (ROOT / "output").mkdir(exist_ok=True)
    manifest_path = ROOT / "output/artifact_manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    files.append(manifest_path)
    archive = ROOT / "output/research_bundle.zip"
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for p in files:
            z.write(p, Path("irreversible_representation_growth") / p.relative_to(ROOT))
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert len(z.namelist()) == len(files)
    print(f"Verified {len(files)} archived files: {archive} ({archive.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
