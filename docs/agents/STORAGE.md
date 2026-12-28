# Keeping the workspace on scratch

Use a private project directory on a mounted scratch volume. The simplest layout puts the entire clone there, including Git objects, so the original relative paths in the inventory still work. On a host with that layout, run this from the primary checkout, including when you entered via a shortcut.

```bash
export GROWTH_HOME="$(dirname "$(git rev-parse --show-toplevel)")"
df -h "$GROWTH_HOME"
```

Confirm the device and directory before writing. On a new host, set `GROWTH_HOME` to a private **project directory** on that host's scratch mount. Keep the actual path in local configuration. Use the same value in linked worktrees.

```bash
: "${GROWTH_HOME:?Set the project directory on scratch first}"
mkdir -p "$GROWTH_HOME"/{cache,tmp,runs,worktrees}
export TMPDIR="$GROWTH_HOME/tmp"
export XDG_CACHE_HOME="$GROWTH_HOME/cache"
export PIP_CACHE_DIR="$XDG_CACHE_HOME/pip"
export UV_CACHE_DIR="$XDG_CACHE_HOME/uv"
export HF_HOME="$XDG_CACHE_HOME/huggingface"
export HF_HUB_CACHE="$HF_HOME/hub"
export HF_DATASETS_CACHE="$HF_HOME/datasets"
export TORCH_HOME="$XDG_CACHE_HOME/torch"
```

Only for a new checkout, clone into this directory.

```bash
git clone https://github.com/wenhaoquestion/information-driven-neural-growth.git "$GROWTH_HOME/repo"
cd "$GROWTH_HOME/repo"
```

For an existing checkout, enter its root. An optional shortcut can point to the **whole** checkout. The restore tool rejects symlinks at or below inventory paths, including parent directories. Avoid symlinking individual datasets into the tree.

| Location under `GROWTH_HOME` | Purpose |
| --- | --- |
| `repo/` | Primary checkout and verified released evidence at original relative paths |
| `worktrees/` | One directory per writer or independent review |
| `runs/` | New outputs under distinct issue, role and attempt directories |
| `data/`, `venv-*/` | [Versioned datasets](DATASETS.md) and local environments |
| `team-*/` | Private [conversation briefs and handoffs](SESSIONS.md) |
| `cache/`, `tmp/` | Disposable caches and temporary downloads |

A worktree starts without ignored release files. Restore the subset required by its protocol from **that worktree's root**. Allow space for Git, the selected expanded data, one temporary archive per transfer and any optional cache. Check scratch retention locally. A scratch copy alone is insufficient for preserving a new result.

## Recover or verify

Follow the [portable instructions](../../portable/README.md) for Python, GitHub CLI, original Git verification, fixture links and files with redistribution limits. For a full recovery, use the commands below. Use the same `--prefix` on `restore` and `verify-local` for a subset. Multiple prefixes form a union. Include earlier rounds when the protocol requires them.

```bash
python3 -B tools/workspace_assets.py verify-remote
python3 -B tools/workspace_assets.py restore --temp-dir "$TMPDIR"
python3 -B tools/workspace_assets.py verify-local
python3 -B tools/workspace_dirs.py restore
python3 -B tools/workspace_links.py materialize
python3 -B tools/workspace_links.py verify
```

Remote verification checks release metadata. Local verification checks bytes against the inventory. Neither establishes a scientific conclusion. On a mismatch, preserve the existing file and record the expected and observed hashes. Recover into a fresh checkout and open a [discrepancy](../../.github/ISSUE_TEMPLATE/reproduction.md) if it persists.

## New outputs

Use an explicit output directory under `runs/` or a fresh scratch worktree for commands that write relative to the checkout. Keep bulk outputs, model weights, virtual environments and logs out of ordinary Git commits. Record code SHA, input and output hashes, relative paths, command, seed and result in the handoff.

For **authorized, redistributable** evidence, give the designated publisher a new dated repository-relative path on scratch. Preview with `python3 -B tools/register_bulk.py --dry-run -- "$relative_path"` and follow the [publication procedure](../../portable/README.md#publish-the-next-checkpoint). Keep embargoed data and held outcomes outside issuer-accessible storage. Never include private filenames, payloads, paths or credentials in public logs or tickets.
