"""Verify or explicitly restore the eleven fixture link entries in portable/links.json.

Run "python3 tools/workspace_links.py verify" from a clone, or use "materialize"
to create its relative links. --root selects an alternative physical checkout.
Verification is read-only. Outputs use paths relative to the archive's base.
"""

import argparse
from contextlib import contextmanager
import errno
import hashlib
import json
import os
from pathlib import Path, PurePosixPath, PureWindowsPath
import posixpath
import re
import stat
import sys
import uuid


BASE = "experiment_line_20261011/round4"
REPARSE = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)


def special(st):
    return stat.S_ISLNK(st.st_mode) or bool(
        getattr(st, "st_file_attributes", 0) & REPARSE
    )


def safe_name(value, *, relative_target=False):
    if (
        not isinstance(value, str)
        or not value
        or "\\" in value
        or ":" in value
        or "\0" in value
        or value.startswith("/")
        or PureWindowsPath(value).drive
    ):
        raise ValueError("manifest path must be a portable relative path")
    parts = value.split("/")
    if any(p in ("", ".") for p in parts) or (".." in parts and not relative_target):
        raise ValueError("invalid path component in manifest")
    return value


def target_name(link):
    value = safe_name(link["target"], relative_target=True)
    joined = posixpath.normpath(posixpath.join(posixpath.dirname(link["path"]), value))
    return safe_name(joined)


def digest_pattern(entry):
    if not re.fullmatch("[0-9a-f]{64}", entry.get("sha256", "")):
        raise ValueError("expected a SHA-256 digest")


def regular_directory(path):
    info = path.lstat()
    if special(info) or not stat.S_ISDIR(info.st_mode):
        raise ValueError(
            "refused a symlink, junction or non-directory in a parent path"
        )


class Tree:
    def __init__(self, base):
        self.base = Path(os.path.abspath(base))
        for parent in [*reversed(self.base.parents), self.base]:
            regular_directory(parent)

    @contextmanager
    def slot(self, rel, create_parents=False):
        """Hold the parent directory open without following links on POSIX."""
        parts = PurePosixPath(safe_name(rel)).parts
        if os.name == "posix":
            flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
            fd = os.open(self.base.anchor, flags)
            try:
                for part in self.base.parts[1:]:
                    child = os.open(part, flags, dir_fd=fd)
                    os.close(fd)
                    fd = child
                for part in parts[:-1]:
                    try:
                        child = os.open(part, flags, dir_fd=fd)
                    except FileNotFoundError:
                        if not create_parents:
                            raise
                        try:
                            os.mkdir(part, dir_fd=fd)
                        except FileExistsError:
                            pass
                        child = os.open(part, flags, dir_fd=fd)
                    os.close(fd)
                    fd = child
                yield parts[-1], fd
            finally:
                os.close(fd)
        else:
            parent = self.base
            for part in parts[:-1]:
                parent /= part
                if create_parents:
                    parent.mkdir(exist_ok=True)
                regular_directory(parent)
            yield str(parent / parts[-1]), None

    def info(self, rel):
        try:
            with self.slot(rel) as (name, fd):
                return os.stat(name, dir_fd=fd, follow_symlinks=False)
        except FileNotFoundError:
            return None

    def text(self, rel):
        with self.slot(rel) as (name, fd):
            return os.readlink(name, dir_fd=fd)

    def load_file(self, rel, *, digest):
        with self.slot(rel) as (name, fd):
            info = os.stat(name, dir_fd=fd, follow_symlinks=False)
            if special(info) or not stat.S_ISREG(info.st_mode):
                raise ValueError(f"{rel} must be an ordinary file")
            flags = (
                os.O_RDONLY
                | getattr(os, "O_NOFOLLOW", 0)
                | getattr(os, "O_BINARY", 0)
                | getattr(os, "O_NONBLOCK", 0)
            )
            with os.fdopen(os.open(name, flags, dir_fd=fd), "rb") as src:
                opened = os.fstat(src.fileno())
                if not os.path.samestat(info, opened):
                    raise ValueError(f"{rel} changed during inspection")
                if not digest:
                    return json.load(src)
                h = hashlib.sha256()
                for chunk in iter(lambda: src.read(65536), b""):
                    h.update(chunk)
                if stamp(os.fstat(src.fileno())) != stamp(opened):
                    raise ValueError(f"{rel} changed while hashing")
                return h.hexdigest()

    def empty(self, rel):
        with self.slot(rel) as (name, fd):
            if os.name == "posix":
                d = os.open(
                    name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd
                )
                try:
                    return not os.listdir(d)
                finally:
                    os.close(d)
            regular_directory(Path(name))
            return not os.listdir(name)

    def mkdir(self, rel):
        with self.slot(rel, True) as (name, fd):
            try:
                os.mkdir(name, dir_fd=fd)
            except FileExistsError:
                if not self.empty(rel):
                    raise ValueError(f"{rel} is not the expected empty directory")


def validate_manifest(doc):
    if (
        doc["version"] != 1
        or doc["base"] != BASE
        or len(doc["symlinks"]) != 9
        or len(doc["hardlinks"]) != 2
    ):
        raise ValueError("unexpected fixture inventory")
    used = set()
    for row in doc["symlinks"]:
        path = safe_name(row["path"])
        target = target_name(row)
        if (
            target == path
            or path in used
            or row["kind"] not in ("absent", "empty_directory", "file")
        ):
            raise ValueError("invalid or duplicate symlink manifest entry")
        if row["original_style"] not in ("relative", "absolute"):
            raise ValueError("invalid original link style")
        if row["kind"] == "file":
            digest_pattern(row)
        used.add(path)
    for row in doc["hardlinks"]:
        names = {safe_name(row["source"]), safe_name(row["member"])}
        digest_pattern(row)
        if len(names) != 2 or names & used:
            raise ValueError("duplicate hardlink manifest entry")
        used.update(names)
    if used & {target_name(row) for row in doc["symlinks"]}:
        raise ValueError("a fixture link target cannot be another managed member")


def inspect_symlink(tree, row):
    path, target = row["path"], target_name(row)
    state = tree.info(target)
    create_dir = False
    if row["kind"] == "absent":
        if state is not None:
            raise ValueError(f"{target} must be absent for the dangling fixture")
    elif row["kind"] == "empty_directory":
        if state is None:
            create_dir = True
        elif (
            special(state) or not stat.S_ISDIR(state.st_mode) or not tree.empty(target)
        ):
            raise ValueError(f"{target} must be an empty ordinary directory")
    elif state is None or tree.load_file(target, digest=True) != row["sha256"]:
        raise ValueError(f"{target} does not match the pinned target file")
    state = tree.info(path)
    if state is None:
        return create_dir, "create"
    if not stat.S_ISLNK(state.st_mode):
        raise ValueError(f"{path} is occupied by a different object")
    raw = tree.text(path)
    if os.name == "nt":
        raw = raw.replace("\\", "/")
    if raw == row["target"]:
        return create_dir, "ok"
    # A copied historical absolute link is recognized lexically, never followed.
    # Its archive-relative tail binds its identity without storing the old host path.
    tail = PurePosixPath(BASE, target).parts
    if (
        row["original_style"] == "absolute"
        and PurePosixPath(raw).is_absolute()
        and PurePosixPath(raw).parts[-len(tail) :] == tail
    ):
        return create_dir, "rebase"
    raise ValueError(f"{path} has an unexpected link value")


def inspect_hardlink(tree, row):
    source, member = row["source"], row["member"]
    a, b = tree.info(source), tree.info(member)
    for name, state in ((source, a), (member, b)):
        if state is not None and tree.load_file(name, digest=True) != row["sha256"]:
            raise ValueError(f"{name} has divergent bytes")
    if a is None and b is None:
        raise ValueError(f"{source} and {member} are both missing")
    if a is None:
        return member, source, "create"
    if b is None:
        return source, member, "create"
    return source, member, "ok" if os.path.samestat(a, b) else "relink"


def stamp(st):
    return st.st_dev, st.st_ino, st.st_mode, st.st_size, st.st_mtime_ns, st.st_ctime_ns


def publish(tree, rel, action, make, expected):
    with tree.slot(rel, True) as (name, fd):
        if action == "create":
            make(name, fd)
            return
        before = os.stat(name, dir_fd=fd, follow_symlinks=False)
        if expected is None or stamp(before) != stamp(expected):
            raise ValueError(f"{rel} changed since validation")
        tmp = os.path.join(
            os.path.dirname(name), ".workspace-links-" + uuid.uuid4().hex
        )
        make(tmp, fd)
        try:
            after = os.stat(name, dir_fd=fd, follow_symlinks=False)
            if stamp(before) != stamp(after):
                raise ValueError(f"{rel} changed during materialization")
            os.replace(tmp, name, src_dir_fd=fd, dst_dir_fd=fd)
        finally:
            try:
                os.unlink(tmp, dir_fd=fd)
            except FileNotFoundError:
                pass


def run(root, materialize):
    checkout = Tree(root)
    doc = checkout.load_file("portable/links.json", digest=False)
    validate_manifest(doc)
    tree = Tree(checkout.base / BASE)
    # Validate every managed entry before making the first filesystem change.
    plans = [inspect_symlink(tree, r) for r in doc["symlinks"]]
    pairs = [inspect_hardlink(tree, r) for r in doc["hardlinks"]]
    pending = sum(bool(d or a != "ok") for d, a in plans) + sum(
        a != "ok" for _, _, a in pairs
    )
    if not pending:
        print(
            "Verified 9 relative symlinks and 2 hardlink pairs, including 3 intentionally dangling links."
        )
        return 0
    for row, (directory, action) in zip(doc["symlinks"], plans):
        if directory or action != "ok":
            print(
                f"{row['path']} — {action}"
                + (" and restore empty target directory" if directory else "")
            )
    for _, member, action in pairs:
        if action != "ok":
            print(f"{member} — {action}")
    if not materialize:
        print(f"{pending} entries need materialization. Verification made no changes.")
        return 1
    for row in doc["symlinks"]:
        original = tree.info(row["path"])
        directory, action = inspect_symlink(tree, row)
        if directory:
            tree.mkdir(target_name(row))
        if action != "ok":

            def symlink(name, fd):
                os.symlink(
                    row["target"],
                    name,
                    target_is_directory=row["kind"] == "empty_directory",
                    dir_fd=fd,
                )

            publish(tree, row["path"], action, symlink, original)
    for row in doc["hardlinks"]:
        originals = {row[k]: tree.info(row[k]) for k in ("source", "member")}
        source, member, action = inspect_hardlink(tree, row)
        if action != "ok":

            def hardlink(name, fd):
                with tree.slot(source) as (src, srcfd):
                    srcstat = os.stat(src, dir_fd=srcfd, follow_symlinks=False)
                    if originals[source] is None or stamp(srcstat) != stamp(
                        originals[source]
                    ):
                        raise ValueError(f"{source} changed since validation")
                    opts = {"src_dir_fd": srcfd, "dst_dir_fd": fd}
                    if os.link in os.supports_follow_symlinks:
                        opts["follow_symlinks"] = False
                    os.link(src, name, **opts)
                    if not os.path.samestat(
                        srcstat, os.stat(name, dir_fd=fd, follow_symlinks=False)
                    ):
                        os.unlink(name, dir_fd=fd)
                        raise ValueError(f"{source} changed during hardlink creation")

            publish(tree, member, action, hardlink, originals[member])
    return run(root, False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("verify", "materialize"))
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).absolute().parents[1],
        help="physical checkout path containing portable/links.json",
    )
    args = parser.parse_args()
    if os.name == "nt":
        print(
            "Windows symlink creation requires Developer Mode or the Create symbolic links privilege. Hardlinks require a supporting volume."
        )
    try:
        return run(args.root, args.action == "materialize")
    except (KeyError, ValueError, OSError) as exc:
        if isinstance(exc, OSError):
            msg = f"{exc.strerror or type(exc).__name__} (errno {exc.errno})"
            if exc.errno in (errno.ENOTDIR, errno.ELOOP):
                msg += " — refused a symlink or non-directory parent"
        else:
            msg = str(exc)
        print("Fixture verification failed: " + msg, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
