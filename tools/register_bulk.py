#!/usr/bin/env python3
"""Register explicit project-relative bulk files before a separate asset publication.

    python3 -B tools/register_bulk.py --dry-run -- research/example/panel.npz
    python3 -B tools/register_bulk.py -- research/example/panel.npz

For previously issued evidence, register the correction at a new dated path and
retain the original issue and receipt. This tool writes only local checkpoint
metadata. It neither stages files nor uploads assets.
"""

from __future__ import annotations

import argparse
import contextlib
import importlib.util
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
import unicodedata

sys.dont_write_bytecode = True
from workspace_assets import AssetError, inventory, parse_mode  # noqa: E402
from workspace_links import Tree, safe_name, special, stamp  # noqa: E402

PROJECT = Path(__file__).resolve().parents[1]
CATALOG = "portable/bulk.jsonl"
SCOPE = "portable/publication_scope.py"
LOCK = "portable/.bulk-registration.lock"
CONTROL = {
    CATALOG,
    SCOPE,
    LOCK,
    ".gitignore",
    ".gitattributes",
    "portable/assets.json",
    "portable/recovery_sources.json",
    "portable/links.json",
    "tools/register_bulk.py",
    "tools/workspace_assets.py",
    "tools/workspace_links.py",
}
DEVICE = re.compile(
    r"(CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|(?:LPT|COM)[1-9¹²³])(?:\.|$)", re.I
)


def portable(name):
    safe_name(name)
    if name in CONTROL or any(
        p.casefold() == ".git"
        or p.endswith((" ", "."))
        or DEVICE.match(p)
        or re.search(r'[<>:"|?*\x00-\x1f\x7f]', p)
        for p in name.split("/")
    ):
        raise ValueError(
            f"Refused nonportable, Git or checkpoint-control path {name!r}"
        )
    return name


def plain(tree, name, optional=False):
    info = tree.info(name)
    if info is None and optional:
        return False
    if info is None or special(info) or not stat.S_ISREG(info.st_mode):
        raise ValueError(f"Expected an ordinary file at {name}")
    return True


def ignored(root, names):
    # Git is used only for reading applicable ignore rules. Machine-local ignores
    # do not protect a payload in another clone; only repository .gitignore files count.
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0")
    top = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "--show-toplevel"],
        capture_output=True,
        env=env,
    )
    if top.returncode or not os.path.samefile(
        os.fsdecode(top.stdout.rstrip(b"\r\n")), root
    ):
        raise ValueError("--root must be the Git worktree root")
    p = subprocess.run(
        [
            "git",
            "-C",
            str(root),
            "-c",
            "core.excludesFile=" + os.devnull,
            "check-ignore",
            "--no-index",
            "--verbose",
            "-z",
            "--stdin",
        ],
        input=b"".join(n.encode("utf-8") + b"\0" for n in names),
        capture_output=True,
        env=env,
    )
    if p.returncode not in (0, 1):
        raise ValueError(
            "Git could not read this checkout's ignore rules: "
            + p.stderr.decode(errors="replace").strip()
        )
    fields = p.stdout.split(b"\0")[:-1]
    already = set()
    for i in range(0, len(fields), 4):
        source, _, pattern, raw = fields[i : i + 4]
        if source.rsplit(b"/", 1)[-1] != b".gitignore":
            continue
        name = raw.decode("utf-8")
        if not pattern.startswith(b"!"):
            already.add(name)
        elif source != b".gitignore":
            raise ValueError(
                f"{name} has an overriding unignore rule in {source.decode()}"
            )
    return already


def atomic(path, content):
    mode = stat.S_IMODE(path.stat().st_mode) if path.exists() else 0o644
    with tempfile.NamedTemporaryFile(
        dir=path.parent, prefix=".bulk-write-", delete=False
    ) as f:
        temp = Path(f.name)
    try:
        with temp.open("wb") as out:
            out.write(content)
            out.flush()
            os.fsync(out.fileno())
        os.chmod(temp, mode)
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


@contextlib.contextmanager
def writer(tree, dry_run):
    if dry_run:
        yield
        return
    lock = tree.base / LOCK
    try:
        f = lock.open("x")
    except FileExistsError as exc:
        raise ValueError(
            f"Concurrent registration or stale {LOCK}. Check for an active writer before clearing it."
        ) from exc
    try:
        with f:
            f.write(str(os.getpid()) + "\n")
        yield
    finally:
        lock.unlink()


def run(root, paths, dry_run):
    tree = Tree(root)
    names = sorted(set(portable(p) for p in paths))
    for name in (SCOPE, ".gitignore", "portable/recovery_sources.json"):
        plain(tree, name)
    scope_spec = importlib.util.spec_from_file_location(
        "asset_publication_scope", tree.base / SCOPE
    )
    scope = importlib.util.module_from_spec(scope_spec)
    scope_spec.loader.exec_module(scope)
    with writer(tree, dry_run):
        mp = tree.base / CATALOG
        exists = plain(tree, CATALOG, optional=True)
        orig = mp.read_bytes() if exists else b""
        members = inventory(mp) if exists else {}
        lines = {
            json.loads(line)["path"]: line for line in orig.splitlines(keepends=True)
        }
        ending = b"\r\n" if b"\r\n" in orig else b"\n"
        keys = {unicodedata.normalize("NFC", n).casefold(): n for n in lines}
        parents = {n[:i] for n in keys for i, c in enumerate(n) if c == "/"}
        changed = 0
        for name in names:
            key = unicodedata.normalize("NFC", name).casefold()
            if key in keys and keys[key] != name:
                raise ValueError(
                    f"{name} collides with {keys[key]} on a case-insensitive or normalizing filesystem"
                )
            prefixes = {key[:i] for i, c in enumerate(key) if c == "/"}
            if key in parents or prefixes.intersection(keys):
                raise ValueError(f"{name} conflicts with a manifest file or directory")
            parents.update(prefixes)
            keys[key] = name
            reason = scope.exclusion_reason(name)
            if reason:
                raise ValueError(f"{name} excluded from publication: {reason}")
            plain(tree, name)
            info = tree.info(name)
            sha = tree.load_file(name, digest=True)
            if stamp(tree.info(name)) != stamp(info):
                raise ValueError(f"{name} changed during registration")
            mode = parse_mode(stat.S_IMODE(info.st_mode))
            old = members.get(name)
            if old and (sha, info.st_size, mode) == (old.sha256, old.size, old.mode):
                continue
            record = dict(path=name, size=info.st_size, mode=mode, sha256=sha)
            lines[name] = json.dumps(
                record, ensure_ascii=False, separators=(",", ":")
            ).encode("utf-8")
            changed += 1
        missing = sorted(set(names) - ignored(tree.base, names))
        ip = tree.base / ".gitignore"
        rules = ip.read_bytes()
        ignore = rules
        if missing:
            nl = b"\r\n" if b"\r\n" in rules else b"\n"
            if rules and not rules.endswith(b"\n"):
                ignore += nl
            for n in missing:
                escaped = n.replace("[", r"\[").replace("]", r"\]")
                ignore += ("/" + escaped).encode("utf-8") + nl
        updated = b"".join(
            lines[n] if lines[n].endswith(b"\n") else lines[n] + ending
            for n in sorted(lines)
        )
        if not dry_run:
            # Applying the ignores first makes an interrupted update safe to retry.
            if ignore != rules:
                atomic(ip, ignore)
            if updated != orig:
                atomic(mp, updated)
        verb = "Would register" if dry_run else "Registered"
        print(
            f"{verb} {changed} new or changed files from {len(names)} explicit paths. "
            f"{len(missing)} new literal ignore rules."
        )


def main():
    cli = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    cli.add_argument(
        "--root",
        type=Path,
        default=PROJECT,
        help="Git checkout root (paths are relative to it)",
    )
    cli.add_argument(
        "--dry-run",
        action="store_true",
        help="validate and report without writing metadata",
    )
    cli.add_argument("path", nargs="+", help="exact path to a regular project file")
    args = cli.parse_args()
    try:
        run(args.root, args.path, args.dry_run)
    except (ValueError, OSError, AssetError) as exc:
        print(f"Registration failed: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
