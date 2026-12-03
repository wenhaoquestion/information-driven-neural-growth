#!/usr/bin/env python3
"""Capture the original workspace's physically empty directories, or restore their presence.

Capture writes portable/empty-dirs.json. Verify reads only. Restore creates missing
directories and preserves contents of existing ones. Run with --root for a different
checkout. Windows junctions and filesystem symlinks are never followed.
"""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import secrets
import stat
import sys

from workspace_links import Tree, regular_directory, safe_name, special


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "portable/empty-dirs.json"
SCHEMA = "workspace-empty-directories-v1"
# These were the top-level directories in the original workspace. GitHub publication
# overlays and subsequently added tooling are deliberately outside this inventory.
ORIGINAL = {
    "additive_pilot_20261007", "audit_20261007_phase8_10", "code", "experiment_line_20261011",
    "figures", "final_research_closure_20261007", "formal_verification_20261011", "manuscript",
    "output", "phase2", "phase3", "phase4", "phase5", "phase6", "phase7", "phase8", "phase9",
    "phase10", "research", "results", "sources", "theory_line_20261011", "tmp",
}
SKIP = {
    ".git", ".lake", ".venv", "__pycache__", ".cache", ".ruff_cache", ".pytest_cache",
    ".mypy_cache", ".hypothesis", ".ipynb_checkpoints", ".tox", "node_modules", "mathlib-cache",
}
HOST_TOOLCHAIN = ("formal_verification_20261011", "toolchain", "lean-4.34.1-darwin_aarch64")


def in_scope(parts):
    return parts[0] in ORIGINAL and not SKIP.intersection(parts) and tuple(parts[:3]) != HOST_TOOLCHAIN


def capture(tree):
    found = []

    def walk(location, parts):
        with os.scandir(location) as entries:
            physical = list(entries)
        if parts and not physical:
            found.append("/".join(parts))
        for entry in physical:
            sub = (*parts, entry.name)
            if not in_scope(sub) or not entry.is_dir(follow_symlinks=False):
                continue
            if special(entry.stat(follow_symlinks=False)):
                continue
            if os.name == "posix":
                child = os.open(entry.name, flags, dir_fd=location)
                try:
                    walk(child, sub)
                finally:
                    os.close(child)
            else:
                path = tree.base.joinpath(*sub)
                regular_directory(path)
                walk(path, sub)

    if os.name == "posix":
        flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        with tree.slot("portable") as (_, root_fd):
            walk(root_fd, ())
    else:
        walk(tree.base, ())
    return sorted(found)


def validated(doc):
    if not isinstance(doc, dict) or doc.get("schema") != SCHEMA or not isinstance(doc.get("directories"), list):
        raise ValueError("Unexpected empty-directory manifest format")
    dirs = doc["directories"]
    for name in dirs:
        parts = safe_name(name).split("/")
        if not in_scope(parts):
            raise ValueError(f"Out-of-scope directory {name!r}")
    if dirs != sorted(set(dirs)):
        raise ValueError("Directory list must be unique and sorted")
    members = set(dirs)
    for name in dirs:
        parts = name.split("/")
        if any("/".join(parts[:n]) in members for n in range(1, len(parts))):
            raise ValueError(f"Originally empty directory cannot have a listed descendant: {name}")
    return dirs


def write_manifest(tree, doc):
    validated(doc)
    old = tree.info(MANIFEST)
    if old is not None and tree.load_file(MANIFEST, digest=False) == doc:
        return
    with tree.slot(MANIFEST, create_parents=True) as (dest, fd):
        temp = str(Path(dest).with_name(".empty-dirs-" + secrets.token_hex(10)))
        options = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
        handle = os.open(temp, options, 0o644, dir_fd=fd)
        try:
            with os.fdopen(handle, "w", encoding="utf-8", newline="\n") as text:
                json.dump(doc, text, indent=2, ensure_ascii=False)
                text.write("\n")
                text.flush()
                os.fsync(text.fileno())
            os.replace(temp, dest, src_dir_fd=fd, dst_dir_fd=fd)
        finally:
            try:
                os.unlink(temp, dir_fd=fd)
            except FileNotFoundError:
                pass


def present(tree, name):
    info = tree.info(name)
    if info is None:
        return False
    if special(info) or not stat.S_ISDIR(info.st_mode):
        raise ValueError(f"Refusing symlink, junction or non-directory at {name}")
    return True


def check_or_restore(tree, names, restore):
    # Detect existing obstructions before creating any part of a missing path.
    absent = [name for name in names if not present(tree, name)]
    if absent and not restore:
        raise ValueError(f"{len(absent)} missing directories; first missing: {absent[0]}")
    for name in absent:
        with tree.slot(name, create_parents=True) as (leaf, fd):
            try:
                os.mkdir(leaf, dir_fd=fd)
            except FileExistsError:
                if not present(tree, name):
                    raise
    populated = sum(not tree.empty(name) for name in names)
    print(f"Verified {len(names)} directory paths. Created {len(absent)}; {populated} currently contain entries.")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=("capture", "restore", "verify"))
    cli.add_argument("--root", type=Path, default=ROOT, help="Physical workspace root")
    args = cli.parse_args()
    tree = Tree(args.root)
    if args.command == "capture":
        names = capture(tree)
        doc = {"schema": SCHEMA, "directories": names}
        write_manifest(tree, doc)
        counts = Counter(n.split("/", 1)[0] for n in names)
        print(f"Captured {len(names)} physically empty workspace directories in {MANIFEST}.")
        for name, count in sorted(counts.items()):
            print(f"{name}: {count}")
    else:
        names = validated(tree.load_file(MANIFEST, digest=False))
        check_or_restore(tree, names, args.command == "restore")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        print(f"workspace_dirs: {exc}", file=sys.stderr)
        sys.exit(1)
