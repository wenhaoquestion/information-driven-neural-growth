# Research agent quick start

[Monitor, pause and resume the ongoing offline team](OFFLINE_LOOP.md)

[Full workflow](README.md) · [Scratch storage](STORAGE.md) · [Independent review](REVIEW.md) · [Role prompts](../../AGENT_PROMPTS.md) · [Research conversations](SESSIONS.md) · [Dataset reuse](DATASETS.md)

## First session with Astra or another agent

Use this prompt for a read-only introduction to the project.

> Read [AGENTS.md](../../AGENTS.md), [START_HERE.md](../../START_HERE.md) and the opening section of [STATUS.md](../../research/growth_coordination_20261120/STATUS.md). Check the current branch and commit. Report in English what the owner has authorized, the last completed round, what remains unverified and the next allowed action. Link each finding to its source. If the handoffs disagree, quote the conflicting instructions and flag the decision for the lead. Do not edit files, publish messages, run experiments or change schedules.

A recorded pause remains in force until the owner explicitly resumes research. During a pause, work only on authorized maintenance or migration. Opening an issue, merging a PR or restoring files cannot resume experiments, issue forecasts or restart monitoring.

## Take an authorized assignment

1. **Find the issue.** Run `gh issue list` and `gh pr list` to check for overlapping work. Use the [task template](../../.github/ISSUE_TEMPLATE/research.md) for a new question or the [discrepancy template](../../.github/ISSUE_TEMPLATE/reproduction.md) for a failed reproduction. Define the baseline, falsifier, permitted inputs and acceptance test.
2. **Claim the work.** Record the role, agent ID, base SHA, branch, writable paths and independent checker. Assign one writer to each path. Use a separate branch and worktree on scratch for each writer.
3. **Protect the evidence.** Theory states assumptions and counterexamples. Prototype freezes the design and seals forecasts. Evaluation checks release times before scoring. The checker independently reconstructs the decisive result. Keep held outcomes outside the shared Git object store and any storage the issuer can access.
4. **Open the PR.** Stage only owned files, inspect the diff, run the checks and verify that the pushed SHA matches the local commit. Use the [PR template](../../.github/pull_request_template.md). Write `Refs #N` for partial work and `Closes #N` when all acceptance criteria are met.
5. **Review the exact commit.** Report the SHA, input hashes, results and blockers. Respond to findings with a fix commit and a retest. Agents sharing a login can document independent calculations in comments. Only an eligible independent reviewer can approve. The authorized lead checks the latest revision before merging.

## Copyable handoffs

**Claim**

> I am [role and agent ID], taking issue #[N] from [base SHA] on [branch]. I will edit only [paths] and use [permitted input versions]. I will deliver [artifact]. The acceptance check is [command and expected result]. [Checker] will verify it independently.

**Delivery**

> Issue #[N], PR [link], verified remote SHA [commit]. Evidence [relative paths and hashes]. I ran [command] and observed [result]. The evidence [supports the claim / contradicts it / shows a tie / remains inconclusive]. Limits and skipped checks [details]. [Next owner] will handle [dependency].

Share only public information on GitHub. Preserve original evidence and put amendments in new dated paths. Follow the [archive procedure](../../portable/README.md) for large files.
