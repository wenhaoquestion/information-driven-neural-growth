# Recover the working archive

A normal clone contains the research code, manuscripts, agent handoffs, and compact results. For the December 3, 2026 transfer, Git carries **52,041 original working files**. A further **3,242 files, 22,577,761,832 bytes before compression**, use GitHub Release assets. Each large file has its original relative path, byte count, mode and SHA-256 in the [bulk inventory](bulk.jsonl). The [bundle index](bundles.json) binds that inventory to the stored archives, member lists and GitHub digests. [GitHub Release](https://github.com/wenhaoquestion/information-driven-neural-growth/releases/tag/workspace-data-20261203)

## Restore on another computer

Use `main` for the current working tree or `workspace-import-20261203` for the exact original import. The separate `workspace-data-20261203` tag was created early in the transfer to hold the downloads.

Install Python 3.12 or newer, Git and the GitHub CLI (`gh`). Use `gh auth login` with an account that has access. This also works if the owner subsequently makes the repository private. Run the following from the root of the clone. The helper uses the Python standard library. Scientific numerical dependencies are needed for later research runs.

```sh
python3 -B tools/workspace_assets.py verify-remote
python3 -B tools/workspace_assets.py restore
python3 -B tools/workspace_assets.py verify-local
python3 -B tools/workspace_dirs.py restore
python3 -B tools/workspace_links.py materialize
python3 -B tools/workspace_links.py verify
```

Some fixture paths are long. For a native Windows checkout, choose a short destination and run `git clone -c core.longpaths=true https://github.com/wenhaoquestion/information-driven-neural-growth.git C:\src\growth`. Windows long-path support is also needed by the Python interpreter. WSL on a Linux filesystem provides another way to preserve the Unix link fixtures. Windows execution was not part of the original migration test.

The complete restore needs roughly 23 GB of available space in addition to the checked-out Git files and room for one temporary archive. To recover only a specific round, append the same path filter to `restore` and `verify-local`. Repeated filters select a union of files or directory trees. For example, the Round 27 controlled study also refers to earlier R25 and R26 inputs. The [controlled study interface](../research/growth_coordination_20261120/round_27/prototype/STUDY_API.md) names them.

```sh
python3 -B tools/workspace_assets.py restore --prefix research/growth_coordination_20261120/round_27
python3 -B tools/workspace_assets.py verify-local --prefix research/growth_coordination_20261120/round_27
```

Restoration verifies the archive and member hashes before accepting each file, retains matching files, and stops on divergent contents. Use a clean checkout to restore historical versions. With two machines on the same network, `fetch --cache-dir PATH` can populate a transferable offline cache. The receiving machine can then use `restore --offline --cache-dir PATH`. After a pathname receives a new version, its previous Git commit still identifies the correct inventory. Original published assets must remain available under their recorded release tags.

## What was transferred

| Material | Representation |
|---|---|
| Original working files in Git | [Git byte manifest](original-git.jsonl), checked by `tools/verify_workspace_git.py`. The original workspace root README is now [WORKSPACE_OVERVIEW.md](../WORKSPACE_OVERVIEW.md). |
| Large files | [Original paths and SHA-256](bulk.jsonl) and [release assets](bundles.json). The index records the compressed size for each asset. |
| Empty directories and filesystem-only test fixtures | [Directory list](empty-dirs.json) and [link relationships](links.json). The helpers restore 491 empty directories, nine fixture symlinks and two hardlink pairs. Eight originally absolute links are rebound inside the new checkout. Windows may require Developer Mode or link privileges. |
| Local environments, package/build caches and machine metadata | [Individual paths and digests](environment.jsonl.gz). The [Python requirements](../requirements.txt), [Lean toolchain provenance](../formal_verification_20261011/technical/toolchain_provenance.json) and [Lake lock](../formal_verification_20261011/lean/lake-manifest.json) identify their replacements. These host-dependent files are inventoried separately from research bytes. |
| 115 source or mixed-archive files with redistribution limitations | [Per-file inventory](withheld.jsonl) and [source URLs, hashes, licenses and recovery](recovery_sources.json). Two mixed archives included third-party content. Every eligible member is recoverable, including the phase-three README preserved verbatim in the recovery map. |
| Earlier public archive | The original publication and its [historical manifest](../PUBLICATION_MANIFEST.json) are available at Git commit `eeb7baf104f6317daf050973794d5e0d2ecaa067`. Its publication scope and verification claims apply to that revision. |

To verify the original Git bytes after future edits, fetch the migration tag and check that revision. The verifier reads the published Git objects directly and checks every file's SHA-256 and Git executable bit.

```sh
git fetch origin tag workspace-import-20261203
python3 -B tools/verify_workspace_git.py --rev workspace-import-20261203 --check-inventory --expected-files 52041
```

The working archive includes the owner-authorized original handoffs, recorded machine paths and service identifiers. The prior published tree and its commit history are preserved. Historic timestamps, logs and sealed forecasts retain their original meaning. The transfer date records when these copies became available through GitHub.

## Publish the next checkpoint

Use ordinary Git for code, plans, reports, receipts and compact evidence. Add every new or changed large output to the bulk inventory, publish the content-addressed bundles, then commit the inventory, bundle index, explicit ignore entries and research notes together. Use new dated paths for amendments to frozen evidence. The new commit identifies the exact code, data and verification record behind each step.

```sh
python3 -B tools/register_bulk.py --dry-run -- path/to/new-large-output
python3 -B tools/register_bulk.py -- path/to/new-large-output
python3 -B tools/workspace_assets.py publish
python3 -B tools/workspace_assets.py verify-remote
git add -- .gitignore portable/bulk.jsonl portable/bundles.json path/to/round-note.md
git diff --cached --stat
git commit -m "Record the round result and its verified evidence"
git push
```

Use actual project paths in place of the examples. On an assigned specialist branch, publish the commit to that branch and tell the lead its hash. Verify `git rev-parse HEAD` against the hash returned by `git ls-remote origin refs/heads/<branch>`. A failed transfer can be retried with the same publish command. The local upload journal is disposable after the final index has been written. For each new original experiment state the falsifier, baseline, cost and negative results in its dated note. [Agent instructions](../AGENTS.md)
