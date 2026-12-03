#!/usr/bin/env python3
"""Verify the original workspace inventory against a Git tree without reading working files.

By default the manifest also comes from --rev. Use --manifest to supply an independent
JSONL inventory. --check-inventory checks bulk.jsonl, withheld.jsonl and coverage.json
from the same directory and source as the manifest. Exit 0 on success, 1 on a mismatch,
2 if verification could not run. Only the owner-executable bit is representable in Git.
"""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


DEFAULT_MANIFEST = 'portable/original-git.jsonl'
HASH = re.compile('[0-9a-f]{64}')
ENV = dict(os.environ, GIT_NO_LAZY_FETCH='1', GIT_NO_REPLACE_OBJECTS='1', GIT_OPTIONAL_LOCKS='0', GIT_TERMINAL_PROMPT='0')


class Findings:
    def __init__(self, limit):
        self.limit = limit
        self.counts = Counter()
        self.examples = []

    def add(self, kind, path, **details):
        self.counts[kind] += 1
        if len(self.examples) < self.limit:
            self.examples.append(dict(kind=kind, path=path, **details))


def git(repo, *args):
    return subprocess.run(['git', '-C', str(repo), *args], env=ENV, capture_output=True, check=True).stdout


def listing(repo, tree):
    entries = {}
    for raw in git(repo, 'ls-tree', '-rz', '--full-tree', tree).split(b'\0'):
        if raw:
            header, name = raw.split(b'\t', 1)
            mode, objtype, oid = header.decode('ascii').split(' ')
            entries[name.decode('utf-8', 'surrogateescape')] = (mode, objtype, oid)
    return entries


def parse_manifest(raw, source, findings):
    records = {}
    rows = 0
    for line_no, line in enumerate(raw.split(b'\n'), 1):
        if not line.strip():
            continue
        rows += 1
        try:
            row = json.loads(line)
            name, size, mode, sha = (row[k] for k in ('path', 'size', 'mode', 'sha256'))
            if not isinstance(name, str) or '\0' in name or any(part in ('', '.', '..') for part in name.split('/')):
                raise ValueError('invalid relative Git path')
            if type(size) is not int or size < 0 or type(mode) is not int or not 0 <= mode <= 0o7777:
                raise ValueError('size or original POSIX mode out of range')
            if not isinstance(sha, str) or not HASH.fullmatch(sha):
                raise ValueError('invalid SHA-256')
            if name in records:
                findings.add('duplicate_path', name, manifest=source, line=line_no)
                continue
            records[name] = (size, mode, sha)
        except (KeyError, TypeError, ValueError) as exc:
            findings.add('invalid_manifest_row', source, line=line_no, reason=str(exc))
    return records, rows


def contents(repo, oids):
    """One batch child stream for all distinct blob IDs, SHA-256 over each raw body."""
    results = {}
    with tempfile.TemporaryFile() as queries, tempfile.TemporaryFile() as errors:
        for oid in oids:
            queries.write(oid.encode('ascii') + b'\n')
        queries.seek(0)
        proc = subprocess.Popen(['git', '-C', str(repo), 'cat-file', '--batch'], stdin=queries,
                                stdout=subprocess.PIPE, stderr=errors, env=ENV)
        try:
            for oid in oids:
                header = proc.stdout.readline().split()
                if header == [oid.encode(), b'missing']:
                    results[oid] = None
                    continue
                if len(header) != 3 or header[:2] != [oid.encode(), b'blob']:
                    raise ValueError(f'unexpected cat-file response for object {oid}: {header!r}')
                size = remaining = int(header[2]); digest = hashlib.sha256()
                while remaining:
                    chunk = proc.stdout.read(min(remaining, 1024*1024))
                    if not chunk:
                        raise ValueError(f'truncated Git blob {oid}')
                    digest.update(chunk); remaining -= len(chunk)
                if proc.stdout.read(1) != b'\n':
                    raise ValueError(f'invalid cat-file separator for {oid}')
                results[oid] = (size, digest.hexdigest())
            if proc.stdout.read(1):
                raise ValueError('unexpected extra cat-file output')
            if proc.wait():
                errors.seek(0)
                raise RuntimeError(errors.read(4096).decode(errors='replace'))
        finally:
            if proc.poll() is None:
                proc.kill(); proc.wait()
            proc.stdout.close()
    return results


def verify(args):
    findings = Findings(args.max_errors)
    tree = git(args.repo, 'rev-parse', '--verify', '--end-of-options', args.rev+'^{tree}').strip().decode('ascii')
    entries = listing(args.repo, tree)
    manifest_path = args.manifest or Path(DEFAULT_MANIFEST)
    def source(path):
        if args.manifest is not None:
            return path.read_bytes()
        entry = entries.get(path.as_posix())
        if not entry or entry[0] not in ('100644', '100755'):
            raise ValueError(f'{path} is absent or not a regular file in tree {tree}; --manifest accepts an independent local copy')
        return git(args.repo, 'cat-file', 'blob', entry[2])

    original, rows = parse_manifest(source(manifest_path), str(manifest_path), findings)
    need = set()
    for name, (_, mode, _) in original.items():
        entry = entries.get(name)
        if entry is None:
            findings.add('missing_path', name)
        elif entry[0] not in ('100644', '100755') or entry[1] != 'blob':
            findings.add('wrong_entry_type', name, actual_mode=entry[0], actual_type=entry[1])
        else:
            need.add(entry[2]); expected = '100755' if mode & 0o100 else '100644'
            if expected != entry[0]:
                findings.add('mode_mismatch', name, expected=expected, actual=entry[0])
    actual = contents(args.repo, sorted(need)) if need else {}
    for name, (size, _, expected_hash) in original.items():
        entry = entries.get(name)
        if entry and entry[0] in ('100644', '100755') and entry[1]=='blob':
            info = actual[entry[2]]
            if info is None:
                findings.add('missing_blob', name, oid=entry[2])
            elif info != (size, expected_hash):
                findings.add('content_mismatch', name, expected_size=size, actual_size=info[0],
                             expected_sha256=expected_hash, actual_sha256=info[1])
    if args.expected_files is not None and args.expected_files != rows:
        findings.add('row_count_mismatch', str(manifest_path), expected=args.expected_files, actual=rows)
    counts = {'git': {'files':len(original), 'bytes':sum(size for size,_,_ in original.values())}}
    if args.check_inventory:
        owners = dict.fromkeys(original, 'git')
        for kind, filename in [('bulk','bulk.jsonl'), ('omitted','withheld.jsonl')]:
            path = manifest_path.with_name(filename)
            rows_by_path, _ = parse_manifest(source(path), str(path), findings)
            counts[kind] = {'files':len(rows_by_path), 'bytes':sum(size for size,_,_ in rows_by_path.values())}
            for name in rows_by_path:
                if name in owners:
                    findings.add('inventory_overlap', name, inventories=[owners[name],kind])
                else:
                    owners[name] = kind
                if name in entries:
                    findings.add('bulk_or_withheld_path_in_tree', name, inventory=kind)
        path = manifest_path.with_name('coverage.json')
        coverage = json.loads(source(path))
        for group, values in counts.items():
            for key, value in values.items():
                claimed = coverage.get(group, {}).get(key)
                if type(claimed) is not int or claimed != value:
                    findings.add('coverage_mismatch', group, measure=key, inventory=value, coverage=claimed)
    summary = dict(ok=not findings.counts, revision=args.rev, tree=tree,
                   manifest_source='working file' if args.manifest is not None else 'revision',
                   manifest_path=str(manifest_path), rows=rows, git_tree_entries=len(entries),
                   unique_blobs_read=sum(v is not None for v in actual.values()),
                   unique_blob_bytes_read=sum(v[0] for v in actual.values() if v is not None),
                   inventories=counts, mismatches=dict(findings.counts), examples=findings.examples,
                   additional_findings=sum(findings.counts.values())-len(findings.examples))
    print(json.dumps(summary, ensure_ascii=True, indent=2))
    return 0 if summary['ok'] else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', '--root', type=Path, default=Path(__file__).resolve().parents[1], help='repository to read')
    parser.add_argument('--rev', default='HEAD', help='commit, tag, or tree to verify')
    parser.add_argument('--manifest', type=Path, help='external original-git.jsonl, defaults to the file in the selected Git tree')
    parser.add_argument('--expected-files', type=int, help='optional expected original manifest row count')
    parser.add_argument('--check-inventory', action='store_true', help='check mutually exclusive publication inventories and coverage totals for git, bulk and omitted')
    parser.add_argument('--max-errors', type=int, default=20, help='maximum number of mismatch examples printed')
    args = parser.parse_args()
    if args.max_errors < 0 or (args.expected_files is not None and args.expected_files < 0):
        parser.error('counts must be nonnegative')
    try:
        return verify(args)
    except subprocess.CalledProcessError as err:
        print('Git could not read this revision: '+err.stderr.decode(errors='replace').strip(), file=sys.stderr)
    except (OSError, ValueError, RuntimeError) as err:
        print(str(err), file=sys.stderr)
    return 2


if __name__ == '__main__':
    sys.exit(main())
