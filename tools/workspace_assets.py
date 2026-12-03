#!/usr/bin/env python3
"""Build, publish, authenticate, and restore the workspace's bulk GitHub Release assets.

    python3 -B tools/workspace_assets.py publish
    python3 -B tools/workspace_assets.py verify-remote
    python3 -B tools/workspace_assets.py restore
    python3 -B tools/workspace_assets.py verify-local
    python3 -B tools/workspace_assets.py restore --prefix research/growth_coordination_20261120/round_26

build and publish accept --cache-dir to retain the compressed assets. Without it they
stage at most one archive at a time. fetch fills a cache; restore --offline uses it.
Git operations and changes to tracked research artifacts are outside this tool.
"""
from __future__ import annotations

import argparse
import contextlib
from dataclasses import dataclass
import gzip
import hashlib
import json
import os
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
from time import sleep
from urllib.parse import quote


REPOSITORY = "wenhaoquestion/information-driven-neural-growth"
TAG = "workspace-data-20261203"
DEFAULT_ROOT = Path(__file__).resolve().parents[1]
CHUNK = 1024 * 1024
FORMAT = "workspace-assets-v1"
SHA = re.compile(r"[0-9a-f]{64}")
# Total backoff is five minutes. Sleeping never substitutes for a fresh API read.
ASSET_POLL_DELAYS = (1, 2, 4, 8, 15) + (30,) * 9


class AssetError(Exception):
    pass


class AssetPending(AssetError):
    """The remote upload could not yet be verified. The command can be retried."""


def require(ok, message):
    if not ok:
        raise AssetError(message)


def safe_name(name):
    require(isinstance(name, str) and name and "\x00" not in name and "\\" not in name, f"Unsafe member path {name!r}")
    parts = name.split("/")
    require(not PurePosixPath(name).is_absolute() and not PureWindowsPath(name).drive
            and all(p not in ("", ".", "..") and p.rstrip(" .").casefold() != ".git" for p in parts),
            f"Unsafe member path {name!r}")
    return name


def parse_mode(value):
    if isinstance(value, str):
        try:
            value = int(value, 8)
        except ValueError as exc:
            raise AssetError(f"Invalid octal mode {value!r}") from exc
    elif value in (100644, 100755):
        value = int(str(value), 8)
    require(type(value) is int and value >= 0 and stat.S_IFMT(value) in (0, stat.S_IFREG)
            and not value & 0o7000, f"Unsupported regular-file mode {value}")
    return value & 0o777


@dataclass(frozen=True)
class Member:
    path: str
    sha256: str
    size: int
    mode: int


def inventory(path):
    members = {}
    with path.open(encoding="utf-8") as handle:
        for number, line in enumerate(handle, 1):
            try:
                row = json.loads(line)
                name = safe_name(row["path"])
                sha, size = row["sha256"], row["size"]
                require(isinstance(sha, str) and SHA.fullmatch(sha), f"Invalid SHA-256 for {name}")
                require(type(size) is int and size >= 0, f"Invalid size for {name}")
                require(name not in members, f"Duplicate inventory path {name}")
                members[name] = Member(name, sha, size, parse_mode(row["mode"]))
            except (KeyError, TypeError, ValueError, AssetError) as exc:
                raise AssetError(f"{path}:{number}: {exc}") from exc
    for name in members:
        for parent in PurePosixPath(name).parents:
            require(str(parent) not in members, f"File is also a parent of {name}: {parent}")
    return members


def member_id(group):
    digest = hashlib.sha256()
    for m in group:
        # Normalize the logical identity independently of the input JSONL formatting.
        row = json.dumps([m.path, m.sha256, m.size, m.mode], ensure_ascii=False, separators=(",", ":"))
        digest.update(row.encode("utf-8") + b"\n")
    return digest.hexdigest()


def sha_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        while block := stream.read(CHUNK):
            digest.update(block)
    return digest.hexdigest()


def atomic_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, prefix=".asset-index-", delete=False) as stream:
        stage = Path(stream.name)
        try:
            json.dump(value, stream, indent=2, ensure_ascii=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        except BaseException:
            stage.unlink(missing_ok=True)
            raise
    try:
        if not path.exists() or path.read_bytes() != stage.read_bytes():
            os.chmod(stage, 0o644)
            os.replace(stage, path)
    finally:
        stage.unlink(missing_ok=True)


def valid_tag(tag):
    require(isinstance(tag,str) and re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_./-]*", tag) and ".." not in tag,
            f"Invalid release tag {tag!r}")
    return tag


def read_index(path, repo):
    doc = json.loads(path.read_text(encoding="utf-8"))
    require(doc.get("format") == FORMAT and doc.get("repository") == repo, f"Unexpected format or repository in {path}")
    require(isinstance(doc.get("bundles"),list), f"Invalid bundle list in {path}")
    names = set()
    for r in doc["bundles"]:
        require(isinstance(r,dict) and isinstance(r.get("sha256"),str) and SHA.fullmatch(r["sha256"])
                and r.get("name") == f"workspace-{r['sha256']}.tar.gz", "Invalid content-addressed asset name")
        valid_tag(r["tag"])
        require(type(r["size"]) is int and 0 < r["size"] < 2*1024**3, f"Invalid size for {r['name']}")
        paths = r["members"]
        require(isinstance(paths,list) and paths and all(safe_name(p) for p in paths)
                and paths == sorted(set(paths)) and not names.intersection(paths), "Duplicate or unordered bundle members")
        require(isinstance(r.get("member_id"),str) and SHA.fullmatch(r["member_id"]), "Invalid logical bundle identifier")
        names.update(paths)
    return doc


def verified_records(index, members, inventory_path):
    require(index.get("inventory_sha256") == sha_file(inventory_path), "Index and inventory file hashes differ")
    covered = set()
    for record in index["bundles"]:
        paths = record["members"]
        require(all(p in members for p in paths), f"Unlisted inventory path in {record['name']}")
        group = [members[p] for p in paths]
        require(member_id(group) == record["member_id"] and sum(m.size for m in group) == record.get("raw_bytes"),
                f"Inventory no longer matches {record['name']}")
        covered.update(paths)
    require(covered == members.keys(), f"Incomplete bundle index ({len(covered)}/{len(members)} members)")
    return index["bundles"]


def group_plan(members, old, limit):
    used = set()
    groups = []
    for record in old:
        paths = record["members"]
        if all(p in members for p in paths):
            group = [members[p] for p in paths]
            if member_id(group) == record["member_id"] and sum(m.size for m in group) == record["raw_bytes"]:
                groups.append((group,record))
                used.update(paths)
    group = []
    size = 0
    for path in sorted(members.keys() - used):
        m = members[path]
        if group and size + m.size > limit:
            groups.append((group,None))
            group, size = [], 0
        group.append(m)
        size += m.size
    if group:
        groups.append((group,None))
    return sorted(groups,key=lambda item:item[0][0].path)


def local_path(root, name, create=False):
    """Reject all symlink parents and symlink leaves, including dangling ones."""
    parts = safe_name(name).split("/")
    parent = root
    for part in parts[:-1]:
        parent = parent/part
        if create:
            parent.mkdir(exist_ok=True)
        if parent.is_symlink():
            raise AssetError(f"Symlink parent of workspace member: {parent}")
        if parent.exists() and not parent.is_dir():
            raise AssetError(f"Non-directory parent: {parent}")
    path = parent/parts[-1]
    require(not path.is_symlink(), f"Symlink at regular-file path {path}")
    if path.exists():
        require(path.is_file(), f"Expected a regular file at {path}")
    return path


def checked_file(path, m):
    require(path.is_file() and not path.is_symlink() and path.stat().st_size == m.size and sha_file(path) == m.sha256,
            f"Missing or divergent file {path}")


class HashedReader:
    def __init__(self, src):
        self.src = src
        self.digest = hashlib.sha256()

    def read(self, n=-1):
        data = self.src.read(n)
        self.digest.update(data)
        return data


def make_archive(root, group, stage, tag):
    with stage.open("xb") as raw, gzip.GzipFile(fileobj=raw,filename="",mode="wb",compresslevel=1,mtime=0) as gz:
        with tarfile.open(fileobj=gz,mode="w|",format=tarfile.PAX_FORMAT) as archive:
            for m in group:
                path = local_path(root, m.path)
                with open(path,"rb", opener=lambda name, flags: os.open(name, flags | getattr(os, "O_NOFOLLOW", 0))) as src:
                    before = os.fstat(src.fileno())
                    require(stat.S_ISREG(before.st_mode) and before.st_size == m.size, f"Size or type changed: {path}")
                    info = tarfile.TarInfo(m.path)
                    info.mode, info.size = m.mode, m.size
                    reader = HashedReader(src)
                    archive.addfile(info, reader)
                    after = os.fstat(src.fileno())
                    require(not src.read(1) and before.st_mtime_ns == after.st_mtime_ns and reader.digest.hexdigest() == m.sha256,
                            f"Source differs from inventory: {path}")
    size = stage.stat().st_size
    require(size < 2*1024**3, f"Compressed asset is {size} bytes; use a smaller bundle target")
    digest = sha_file(stage)
    return dict(name=f"workspace-{digest}.tar.gz",sha256=digest,size=size,tag=tag,
                member_id=member_id(group),raw_bytes=sum(m.size for m in group),members=[m.path for m in group])


def checked_archive(path, r):
    require(path.is_file() and not path.is_symlink() and path.stat().st_size == r["size"] and sha_file(path) == r["sha256"],
            f"Archive size or SHA-256 differs: {path}")


def read_archive(path, record, members, root=None, selected=None):
    """Authenticated archive members are read manually; tar paths and links never drive extraction."""
    checked_archive(path, record)
    with tarfile.open(path,mode="r|gz") as archive:
        for name in record["members"]:
            m = members[name]
            entry = archive.next()
            require(entry is not None and entry.name == name and entry.type in (tarfile.REGTYPE, tarfile.AREGTYPE)
                    and not entry.linkname and entry.sparse is None and entry.size == m.size and entry.mode == m.mode,
                    f"Unexpected tar member; expected regular {name}")
            data = archive.extractfile(entry)
            require(data is not None, f"Cannot read {name}")
            materialize = root is not None and (selected is None or name in selected)
            dest = local_path(root, name, create=True) if materialize else None
            needs_write = dest is not None and not dest.exists()
            if dest is not None and not needs_write:
                checked_file(dest, m)
            tmp = None
            try:
                with contextlib.ExitStack() as stack:
                    writer = None
                    if needs_write:
                        writer = stack.enter_context(tempfile.NamedTemporaryFile(dir=dest.parent, prefix=".asset-restore-",delete=False))
                        tmp = Path(writer.name)
                    digest = hashlib.sha256()
                    with data:
                        while block := data.read(CHUNK):
                            digest.update(block)
                            if writer is not None:
                                writer.write(block)
                    require(digest.hexdigest() == m.sha256, f"Member SHA-256 differs: {name}")
                    if writer is not None:
                        writer.flush()
                        os.chmod(tmp,m.mode)
                        os.fsync(writer.fileno())
                if tmp is not None:
                    # link() gives atomic create-if-absent on the same filesystem; never replace a user's file.
                    try:
                        os.link(tmp,dest)
                    except FileExistsError:
                        checked_file(dest,m)
            finally:
                if tmp is not None:
                    tmp.unlink(missing_ok=True)
        require(archive.next() is None, f"Unexpected extra member in {record['name']}")


class Releases:
    """GitHub CLI handles authenticated uploads/downloads; API digests are required on reuse."""
    def __init__(self, repo):
        self.repo = repo
        self.pages = {}

    def api(self, endpoint, missing_ok=False):
        cmd=["gh","api",endpoint]
        result=subprocess.run(cmd,capture_output=True,text=True)
        if result.returncode:
            if missing_ok and "HTTP 404" in result.stderr:
                return None
            raise AssetError(f"gh api {endpoint}: {result.stderr.strip()}")
        return json.loads(result.stdout)

    def assets(self, tag, refresh=False):
        if refresh or tag not in self.pages:
            release=self.api(f"repos/{self.repo}/releases/tags/{quote(tag,safe='')}",missing_ok=True)
            if release is None:
                self.pages[tag]=None
            else:
                by_name={}
                page=1
                while True:
                    batch=self.api(f"repos/{self.repo}/releases/{release['id']}/assets?per_page=100&page={page}")
                    for asset in batch:
                        require(asset["name"] not in by_name, f"Duplicate remote asset {asset['name']}")
                        by_name[asset["name"]]=asset
                    if len(batch)<100:break
                    page+=1
                self.pages[tag]=by_name
        return self.pages[tag]

    def ensure_tag(self, tag, create, target):
        if self.assets(tag) is not None:
            return
        require(create and target, f"Release {tag} does not exist. Use --create-release --target <pushed-commit> or create that release.")
        subprocess.run(["gh","release","create",tag,"--repo",self.repo,"--target",target,
                        "--title",tag,"--notes","Content-addressed workspace artifacts. The checked-in portable manifest records the hashes and restore paths."],check=True)
        require(self.assets(tag,refresh=True) is not None, f"Release {tag} is unavailable after creation")

    def present(self, r, refresh=False, await_visibility=False):
        name, tag = r["name"], r["tag"]
        location = f"{tag}/{name}"
        delays = iter(ASSET_POLL_DELAYS)
        while True:
            assets = self.assets(tag, refresh=refresh)
            actual = (assets or {}).get(name)
            if actual is None and not await_visibility:
                return False
            state = actual.get("state") if actual is not None else None
            digest = actual.get("digest") if actual is not None else None
            size = actual.get("size") if actual is not None else None
            if state == "uploaded" and digest and size is not None:
                require(digest == "sha256:" + r["sha256"] and size == r["size"],
                        f"Final remote asset digest or size differs: {location} (digest={digest}, bytes={size})")
                return True
            if actual is not None:
                require(state in ("open", "starter", "uploading", "processing", "pending", "uploaded"),
                        f"Unexpected remote upload state {state!r}: {location}")
            # An in-flight asset may temporarily disappear from a paginated listing.
            await_visibility = True
            delay = next(delays, None)
            if delay is None:
                raise AssetPending(f"Timed out waiting for final GitHub metadata for {location} "
                                   f"(state={state!r}, bytes={size!r}, digest={digest!r}). "
                                   "Retry this command after the upload settles.")
            sleep(delay)
            refresh = True

    def upload(self,r,file):
        result=subprocess.run(["gh","release","upload",r["tag"],str(file),"--repo",self.repo])
        # A concurrent upload, or a connection failure after acceptance, can still have succeeded.
        require(self.present(r,refresh=True,await_visibility=result.returncode == 0),
                f"Upload did not produce the expected remote asset (gh exit {result.returncode}): {r['name']}")

    def download(self,r,directory):
        require(self.present(r), f"Missing remote asset {r['tag']}/{r['name']}")
        subprocess.run(["gh","release","download",r["tag"],"--repo",self.repo,"--pattern",r["name"],
                        "--dir",str(directory)],check=True)
        file=directory/r["name"]
        checked_archive(file,r)
        return file


def cache_file(directory,r):
    return directory/r["name"] if directory is not None else None


def save_cache(file, cache, r):
    if cache is None:
        return
    cache.mkdir(parents=True,exist_ok=True)
    dest=cache/r["name"]
    if dest.exists() or dest.is_symlink():
        checked_archive(dest,r)
        return
    # Copy across filesystems safely, using a cache-local temporary file.
    try:
        os.link(file,dest)
        return
    except FileExistsError:
        checked_archive(dest,r)
        return
    except OSError:
        pass
    with tempfile.NamedTemporaryFile(dir=cache,prefix=".asset-cache-",delete=False) as handle:
        tmp=Path(handle.name)
        try:
            with file.open("rb") as src:
                shutil.copyfileobj(src,handle,length=CHUNK)
            handle.flush()
            os.fsync(handle.fileno())
            checked_archive(tmp,r)
            try:
                os.link(tmp,dest)
            except FileExistsError:
                checked_archive(dest,r)
        finally:
            tmp.unlink(missing_ok=True)


def build_publish(args, members, root, inventory_path, index_path):
    publishing=args.command=="publish"
    remote=Releases(args.repository) if publishing else None
    if publishing:
        remote.ensure_tag(args.tag,args.create_release,args.target)
    # A durable intermediate index makes interrupted uploads resumable. Only the complete index is installable.
    progress=index_path.with_name(index_path.name+".uploading")
    inv_sha=sha_file(inventory_path)
    previous=read_index(index_path,args.repository)["bundles"] if index_path.exists() else []
    journal=[]
    if progress.exists():
        partial=read_index(progress,args.repository)
        if partial.get("inventory_sha256")==inv_sha and partial.get("target_tag")==args.tag:
            journal=partial["bundles"]
    # A journal can include entries also present in the previous complete index.
    recovered={r["member_id"]:r for r in journal}
    plan=group_plan(members,previous,args.bundle_mib*CHUNK)
    result=[]
    index=dict(format=FORMAT,repository=args.repository,inventory_sha256=inv_sha,bundles=result)
    if not publishing and args.cache_dir is None:
        print("Building the index; use --cache-dir to keep the local archives.",file=sys.stderr)
    for i,(group,r) in enumerate(plan,1):
        logical=member_id(group)
        candidate=recovered.get(logical,r)
        if candidate is not None:
            require(candidate["members"]==[m.path for m in group] and candidate["raw_bytes"]==sum(m.size for m in group),
                    f"Resume index differs from inventory for {logical}")
        r=candidate
        cached=cache_file(args.cache_dir,r) if r is not None else None
        if cached is not None and (cached.exists() or cached.is_symlink()):
            checked_archive(cached,r)
        else:
            cached=None
        already_remote=publishing and r is not None and remote.present(r)
        # Existing complete index entries retain their release tags. Only a genuinely absent asset is uploaded under the new tag.
        if r is None or (publishing and not already_remote) or (not publishing and args.cache_dir and cached is None):
            if r is not None and publishing and r["tag"]!=args.tag:
                r=dict(r,tag=args.tag)
                already_remote=remote.present(r)
            if not already_remote:
                with tempfile.TemporaryDirectory(dir=args.temp_dir,prefix="workspace-bundle-") as temp:
                    folder=Path(temp)
                    if cached is None:
                        raw=folder/"archive.tmp"
                        new=make_archive(root,group,raw,args.tag)
                        if r is not None:
                            require(new["sha256"]==r["sha256"] and new["size"]==r["size"],
                                    f"Rebuilt archive differs from its index ({r['name']}). Supply its original --cache-dir.")
                        else:
                            r=new
                        local=folder/r["name"]
                        raw.rename(local)
                    else:
                        local=cached
                    if publishing and not remote.present(r):
                        remote.upload(r,local)
                    save_cache(local,args.cache_dir,r)
        require(r is not None,f"No archive for {logical}")
        result.append(r)
        if publishing:
            atomic_json(progress,dict(index,target_tag=args.tag))
        print(f"{i}/{len(plan)} {r['tag']} {r['name']} ({len(group)} files, {r['size']:,} bytes)",flush=True)
    verified_records(index,members,inventory_path)
    atomic_json(index_path,index)
    if publishing and progress.exists():
        progress.unlink()
    print(f"{index_path}: {len(result)} bundles, {len(members)} files",flush=True)


def select_members(members, prefixes):
    if not prefixes:
        return set(members)
    selected = set()
    for prefix in prefixes:
        name = safe_name(prefix.rstrip("/"))
        matches = {p for p in members if p == name or p.startswith(name + "/")}
        require(matches, f"No bulk inventory members match --prefix {prefix!r}")
        selected.update(matches)
    return selected


def consume(args, members, root, path, index_path):
    records=verified_records(read_index(index_path,args.repository),members,path)
    if args.command=="verify-remote":
        remote=Releases(args.repository)
        for r in records:
            require(remote.present(r),f"Missing remote asset {r['tag']}/{r['name']}")
        print(f"Verified remote digest, size and upload state of {len(records)} assets.")
        return
    selected = select_members(members, getattr(args,"prefix",None))
    if args.command=="verify-local":
        for name in sorted(selected):
            checked_file(local_path(root,name),members[name])
        print(f"Verified SHA-256 of {len(selected)} selected workspace files.")
        return
    restoring=args.command=="restore"
    offline=args.offline or args.command=="verify-cache"
    remote=Releases(args.repository) if not offline else None
    present=set()
    if restoring:
        # Refuse divergent selected members before making changes anywhere in the workspace.
        for name in sorted(selected):
            dest=local_path(root,name)
            if dest.exists():
                checked_file(dest,members[name])
                present.add(name)
        records=[r for r in records if not selected.isdisjoint(r["members"])]
    for i,r in enumerate(records,1):
        if restoring and all(p in present for p in r["members"] if p in selected):
            continue
        cached=cache_file(args.cache_dir,r)
        if cached is not None and (cached.exists() or cached.is_symlink()):
            read_archive(cached,r,members,root if restoring else None,selected)
        else:
            require(not offline,f"Missing offline cache asset {r['name']}")
            with tempfile.TemporaryDirectory(prefix="workspace-asset-",dir=args.temp_dir) as temp:
                local=remote.download(r,Path(temp))
                read_archive(local,r,members,root if restoring else None,selected)
                save_cache(local,args.cache_dir,r)
        print(f"{i}/{len(records)} verified {r['name']}",flush=True)
    if restoring:
        print(f"Restored {len(selected)-len(present)} selected files; retained {len(present)} existing matches.")
    else:
        print(f"Verified {len(records)} archives and {len(members)} members.")


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    subs=parser.add_subparsers(dest="command",required=True)
    for name,help_text in (
        ("build","Create a complete local index; --cache-dir also retains archive files"),
        ("publish","Upload new bundles and verify existing remote assets before publishing a complete local index"),
        ("restore","Restore missing members from the cache or releases; refuse divergent existing files"),
        ("fetch","Download and verify every asset into --cache-dir"),
        ("verify-local","Verify the complete index and SHA-256 of every restored file, offline"),
        ("verify-cache","Verify the complete index, compressed hashes and every archived member, offline"),
        ("verify-remote","Check remote digests, sizes and upload state using release metadata only")):
        sub=subs.add_parser(name,help=help_text)
        sub.add_argument("--root",type=Path,default=DEFAULT_ROOT,help="Workspace source/destination root")
        sub.add_argument("--inventory",type=Path,default=Path("portable/bulk.jsonl"),help="Relative to --root unless absolute")
        sub.add_argument("--index",type=Path,default=Path("portable/bundles.json"),help="Relative to --root unless absolute")
        sub.add_argument("--repository",default=REPOSITORY,help="GitHub OWNER/REPO")
        sub.add_argument("--cache-dir",type=Path,help="Optional persistent compressed archive directory")
        sub.add_argument("--temp-dir",type=Path,help="Existing directory for one temporary archive")
        if name in ("build","publish"):
            sub.add_argument("--bundle-mib",type=int,default=300,help="Target uncompressed member total for newly grouped bundles")
            sub.add_argument("--tag",default=TAG)
        if name in ("restore","verify-local"):
            sub.add_argument("--prefix",action="append",metavar="PATH",help="Select a literal inventory file or directory subtree; repeat to combine selections. Fetches whole matching bundles and writes only selected files.")
        if name=="publish":
            sub.add_argument("--create-release",action="store_true",help="Create a missing release at --target")
            sub.add_argument("--target",help="Pushed commit or branch for a new release")
        if name in ("fetch","restore","verify-cache"):
            sub.add_argument("--offline",action="store_true",help="Use only --cache-dir and existing workspace members")
    args=parser.parse_args(argv)
    require(re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",args.repository),"Invalid GitHub repository slug")
    root=args.root.resolve()
    require(root.is_dir(),f"Workspace root is missing: {root}")
    path=root/args.inventory
    index_path=root/args.index
    require(path.resolve()!=index_path.resolve(),"Inventory and bundle index must be separate files")
    if args.cache_dir:
        args.cache_dir=args.cache_dir.resolve()
    members=inventory(path)
    for manifest in (path,index_path,index_path.with_name(index_path.name+".uploading")):
        if manifest.resolve().is_relative_to(root):
            require(manifest.resolve().relative_to(root).as_posix() not in members,f"Bulk inventory includes its own control file {manifest}")
    if args.command in ("build","publish"):
        valid_tag(args.tag)
        require(args.bundle_mib>0,"--bundle-mib must be positive")
        build_publish(args,members,root,path,index_path)
    else:
        if args.command in ("verify-cache","fetch"):
            require(args.cache_dir is not None,"This command requires --cache-dir")
        consume(args,members,root,path,index_path)


if __name__=="__main__":
    try:
        main()
    except AssetPending as exc:
        print(f"workspace_assets: {exc}",file=sys.stderr)
        sys.exit(75)
    except (AssetError, OSError, KeyError, ValueError, tarfile.TarError, subprocess.CalledProcessError) as exc:
        print(f"workspace_assets: {exc}",file=sys.stderr)
        sys.exit(1)
