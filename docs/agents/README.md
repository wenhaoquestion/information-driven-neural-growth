# Coordinating research on GitHub

[Monitor, pause and resume the ongoing offline team](OFFLINE_LOOP.md)

[Agent quick start](QUICKSTART.md) · [Storage and recovery](STORAGE.md) · [Review a PR](REVIEW.md) · [Role prompts](../../AGENT_PROMPTS.md) · [Research conversations](SESSIONS.md) · [Dataset reuse](DATASETS.md)

Read the latest owner instruction, [AGENTS.md](../../AGENTS.md), [START_HERE.md](../../START_HERE.md) and the top of [STATUS.md](../../research/growth_coordination_20261120/STATUS.md). A GitHub issue tracks an assignment. Forecast issuance records a time-sensitive prediction. Opening a ticket, merging a PR or recovering files cannot issue a forecast, resume a paused round or restart the recurring check.

## 1. Find or define the task

From the repository root, check the remote, branch and overlapping work. Commands below assume Bash, Git and an authenticated GitHub CLI. Only publish within the owner's authorization.

```bash
git remote get-url origin
git fetch origin
git status --short --branch
git branch -vv
gh issue list --state open
gh pr list --state open
```

Fast-forward a clean tracking `main` with `git merge --ff-only origin/main` while on that branch. Keep divergent or unfinished work on its own branch. Check the base commit against the handoff.

Use [New issue](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/new/choose) or write the body in a local file and run `gh issue create --title "$title" --body-file "$body"`. Choose [task](../../.github/ISSUE_TEMPLATE/research.md) for one decision or [discrepancy](../../.github/ISSUE_TEMPLATE/reproduction.md) for a mismatch. The lead records the round, authorization, falsifier, allowed inputs, writer, checker and finish condition. For maintenance, specify what must remain unchanged.

**Example for a paused round.** Can a new checkout locate both pause records without reading held outcomes? The docs writer owns the entry links. The checker follows both from a clean worktree and fails the check if either path is missing or the text implies completion. No research run is needed.

## 2. Claim a bounded assignment

Comment on the issue before editing. If several agents share a login, use stable role IDs in comments. Coordinate overlaps with the lead before editing the same path.

> Taking #N as [role/ID] from [base SHA]. I own [paths] on [branch]. Inputs [released versions]. I will return [deliverable and test]. Waiting on [dependency or none]. Checker [ID].

Use the [scratch layout](STORAGE.md) first. Set `issue` to the ticket number and `role` to a short unique name. Start from the agreed base. This example assumes the lead selected the updated `origin/main`.

```bash
gh issue view "$issue" --json title,body,comments
branch="task/${issue}-${role}"
base=$(git rev-parse origin/main)
git worktree add -b "$branch" "$GROWTH_HOME/worktrees/$issue-$role" "$base" || exit 1
cd "$GROWTH_HOME/worktrees/$issue-$role" || exit 1
git log -1 --oneline
```

Worktrees isolate edits but share Git objects. Keep blinded evaluation inputs under separate access control. The lead owns STATUS and the shared brief. Designate one writer for the bulk inventory and release index. Theory can deliver a falsifying witness, prototype a sealed panel, evaluation a matched comparison after release, and the checker an independent reconstruction. Use linked issues for separate deliverables.

## 3. Publish an inspectable checkpoint

Freeze the protocol before opening outcomes. Record seeds, inclusion rules, versions, costs and checks in the assigned note. Preserve null results, failed checks and ties. Keep scratch outputs out of Git. For authorized public evidence follow the [bulk procedure](../../portable/README.md#publish-the-next-checkpoint).

Stage only owned paths. Inspect the staged diff locally for data, credentials, logs and absolute machine paths. Replace the example variables with the assigned path and a specific summary. Repeat the push and remote check for each checkpoint.

```bash
git add -- "$owned_path"
git diff --cached --check
git diff --cached --stat
git diff --cached
git commit -m "$summary (#$issue)"
git push -u origin "$branch"
git rev-parse HEAD
git ls-remote origin "refs/heads/$branch"
```

Compare both hashes. On mismatch, inspect the remote history and coordinate with the writer. Report a local-only commit as pending. For an authorized PR, copy the [PR template](../../.github/pull_request_template.md) to a file outside the checkout, fill in the evidence and set `body` to its path.

```bash
gh pr create --base main --head "$branch" --title "$summary" --body-file "$body"
```

Use `Refs #N` for intermediate steps and `Closes #N` when merging would meet all acceptance criteria. Add `--draft` for incomplete work. Link the PR from the issue and give the [reviewer](REVIEW.md) the exact head SHA and smallest decisive check.

## 4. Hand off

Reply to each finding with the fix commit and rerun, or the evidence for keeping the original decision. The designated integrator checks the reviewed SHA and resolves outstanding blockers before an authorized merge. Verify the resulting commit on `origin/main` and record any remaining dependency. The lead updates STATUS only when the scientific state changes.

> [Role/ID] · #issue / PR · branch and verified SHA · paths and receipt hashes · command and result · decision and limitations · next owner / dependency
