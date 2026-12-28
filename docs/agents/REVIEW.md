# Review a research pull request

Start with the [assignment](README.md) and the linked issue. Record your role and whether you wrote any part of the change. A shared login can record a second agent's independent calculation as a comment. It cannot provide a separate GitHub approval. Authors label their own checks as self-checks.

## Identify the exact change

Set `pr` to the PR number and [configure scratch](STORAGE.md). From an existing clone, read the PR before running anything. Inspect unfamiliar code before executing it. Keep secrets and blinded inputs out of the review environment.

```bash
set -e
gh pr view "$pr" --json title,body
revisions=$(gh pr view "$pr" --json baseRefOid,headRefOid --jq '[.baseRefOid,.headRefOid] | @tsv')
read -r base sha <<< "$revisions"
git fetch origin "refs/pull/$pr/head" "$base"
test "$(git rev-parse FETCH_HEAD)" = "$sha" || exit 1
git diff "$base...$sha"
review_dir="$GROWTH_HOME/worktrees/review-$pr-${sha:0:12}"
git worktree add --detach "$review_dir" "$sha"
cd "$review_dir"
git rev-parse HEAD
```

Stop if the hashes differ. Use a fresh output directory. Restore only authorized inputs and verify their hashes. A clean worktree shares object storage with the author, so it cannot enforce an information barrier.

## Repeat the decisive check

| Change | Evidence to seek |
| --- | --- |
| Theory | State assumptions and quantifiers. Re-derive a critical step and test a boundary case or counterexample. |
| Experiment | Compare the frozen protocol with the executed version. Reconstruct the primary contrast from original receipts with a separate calculation. Check signs, pairing, costs, seeds, missing units and tie tolerance. |
| Field evaluation | Check what was available at issuance, release order, clock, matched hours and coverage. Preserve missed issues. Never issue or settle a forecast as a review check. |
| Repair | Find the first mismatch. Compare the original and amended hashes and identify every affected conclusion. |
| Documentation or migration | Follow the links from a fresh checkout. Check commands against the tool interfaces, inventory and pause. Do not run a study to check its documentation. |

Separate an untested claim from a failed check. If evidence is unavailable, specify which claim remains open and what would settle it. Keep sensitive details with the authorized custodian.

## Return the review

Copy this into the PR. Give one actionable finding per path and line, with the consequence and a retest.

```text
Reviewer / role and independence
Reviewed SHA and issue
Checks run, input receipts, expected and observed results
Blocking findings (path:line, impact, requested change, retest)
Optional improvements
Unchecked claims or missing evidence
Decision and next owner
```

Before submitting, repeat the revision query and compare both SHAs with the saved pair. If either changed, refresh the diff and repeat affected checks. With permission to post, use the GitHub review UI or one of the following commands with a completed review file.

```bash
# Shared login, including blockers. Pin the COMMENT to the checked revision.
gh api "repos/{owner}/{repo}/pulls/$pr/reviews" -f event=COMMENT -f commit_id="$sha" -F body=@"$review"
# Separate, eligible reviewer only
gh pr review "$pr" --request-changes --body-file "$review" # blocking issue
gh pr review "$pr" --approve --body-file "$review"         # eligible independent reviewer
```

A blocker includes a leaked outcome, altered original ledger, changed denominator without explanation or a decisive result that cannot be reproduced. Identify the fix SHA when resolving a finding. Leave integration to the authorized lead.
