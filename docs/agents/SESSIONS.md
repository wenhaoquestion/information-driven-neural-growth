# Run independent research conversations

[Monitor, finish or pause an offline round](OFFLINE_LOOP.md)

Start from the [research mandate](../../RESEARCH_TASK_EN.md). What can a learner observe that tells it which structural change is worth paying for? Treat old designs as hypotheses. A new team should have room to change the question, disprove a proposal and find a better fixed model.

## Find the existing team first

Open the Codex Command Center on the same host and account with `codex agents`. Search for `ING ·` under this project. The December 28 team uses the **Neural Growth** section and eight separate top-level conversations. The scheduler is the starting point. Use the existing conversations only. Do not launch helpers or independent background work. Only the reviewer publishes reviews.

| Role | Main responsibility | Deliverable |
| --- | --- | --- |
| scheduler | Read owner scope, inventory active tickets, assign compute, resolve overlapping paths and contradictions | Current scope handoff and a separate synthesis PR with links and the next decision |
| issues | Search previous issues, results and primary literature. Coordinate a distinct question for each writer | English issues with falsifiers, permitted inputs, tests and independent checker |
| review | Stay independent of authorship. Reconstruct the decisive claim on the exact submitted revision | One review per revision as needed, with blockers, limits and retest instructions |
| discovery | Choose a question from first principles before reading suggested solutions | A worked example, counterexample or experiment outside the existing path |
| theory | Ask which observations can distinguish competing structural choices | A precise bound or impossibility result and its boundary cases |
| mechanism | Implement an observation-driven change and compare it to strong controls | Reproducible paired evidence with costs, failures and negative controls |
| formal | Look for a gap in a proof, formalize a tractable claim or independently replicate it | A buildable proof with assumptions and axioms, or a precise replication report |
| synthetic | Stress the most fragile premise with a controlled shift | Frozen design, threshold or failure case and a runnable check |

**December 31, 2026 Pacific.** Finish offline round 021 only, then pause pending explicit owner resumption. This supersedes the December 30 continuous authorization. No new round or follow-up tickets. Check the [owner decision](../../research/growth_coordination_20261120/STATUS.md#offline-round-021-closeout) and [restart checklist](OFFLINE_LOOP.md#before-any-restart) against the latest handoff and live stops. The local supervisor can interrupt a turn. Reconcile interrupted work before reusing the conversation. Keep trial operations, field work, held data and the unfinished assessment paused.

On the original host, after [configuring scratch](STORAGE.md), inspect the private handoffs. Keep IDs and absolute paths local.

```bash
export LAB="$GROWTH_HOME/team-20261228"
cat "$LAB/status/scheduler.md"
tmux list-windows -t neural-lab
tmux attach -t neural-lab
```

In tmux press **Ctrl+b**, then **w** to select a window. Detach with **Ctrl+b**, then **d**. A detached terminal can still be running. If a window is missing, check the Command Center and its last handoff. After the restart checks and authorization, use the same ID to resume a saved conversation on the shared server.

```bash
role=scheduler
codex resume --remote unix:// "$(cat "$LAB/status/$role.id")"
```

If another process owns the conversation, finish its current turn there and exit that client before moving it. Never start a second writer to recover an active task. On a new computer, recover the Git and data receipts and start from the issue and PR history. Terminal state does not travel with Git.

## Start a new team only for a new assignment

The December 30 restart does not authorize these setup steps.

1. Check the owner scope, open issues and PRs, and existing conversations. Follow [Git synchronization](README.md) and verify the base. Keep the primary checkout read-only during the run. Each writer claims their own issue before editing a separate scratch worktree.
2. Prepare a private English brief outside Git. Name the question, base SHA, role assignments, allowed paths, inputs and publication rights. List the stop conditions, resource budget, excluded material and the current pause. Include a decision rule, evidence target and independent reviewer. Keep secrets out.
3. Use the [launcher](../../tools/research_sessions.sh) from the primary checkout on scratch. It targets a running local Codex daemon via `unix://` and keeps one tmux window per conversation. Check the local CLI, model and reasoning options first. This setup used Codex CLI 0.180.0, GPT-6.3 Astra with Ultra reasoning, Bash and tmux. Do not silently lower the requested reasoning level.
4. Preview first. The last command starts eight real conversations with access to the local account. Execute it once only for an authorized run. Replace the example run name and brief path.

```bash
python3 -B tools/test_research_workflow.py
codex app-server daemon version
run=next-study
brief="$GROWTH_HOME/briefs/$run.md"
bash tools/research_sessions.sh "$run" "$brief"
# After inspecting the preview and verifying authorization
bash tools/research_sessions.sh "$run" "$brief" --launch
```

The new local directory is `$GROWTH_HOME/team-$run`. Its brief is `TEAM.md`. Inspect `codex agents`, `tmux list-windows -t "neural-$run"` and the eight private `status/*.id` files. Verify distinct IDs, the model and effort in each window, and that the scheduler can see all claims. Use the Command Center to name or group the conversations for easy recovery. The launcher does not check for existing work under a different run name, verify a model response or grant publication rights. A partial launch leaves its directory intact. Recover the missing roles individually after checking their claims. No timer is installed.

## Work inside a conversation

Read the local brief and [agent instructions](../../AGENTS.md). Write your own role ID privately and keep a short `$LAB/status/ROLE.md` current. Check `$LAB/status/dispatch-ROLE.md` for scheduler notes. The durable record is the issue, branch, PR and evidence. The scheduler owns shared status and dispatch notes. Keep all project documents and GitHub exchanges in English.

- **Before the test**, search primary papers and the project archive. Record the nearest result, assumptions and what the proposed check could add. Identify a cheap rival, a likely failure case and a result that would change your mind. Freeze the protocol on the assigned branch before evaluating outcomes.
- **During the test**, isolate new outputs on [scratch](STORAGE.md), pin [dataset receipts](DATASETS.md) and coordinate CPU, RAM, GPU, build jobs and downloads. Count observation, search and training costs. Keep exploratory runs distinct from confirmation. Report protocol changes in dated amendments.
- **At handoff**, follow the [claim and PR workflow](README.md). Each writer pushes their own branch, verifies its remote SHA and opens their own PR. Include exact reproduction steps, negative results and remaining uncertainty. The scheduler compares the conclusions across PRs and records what survives the strongest alternative.
- **At review**, use the [exact revision checklist](REVIEW.md). With a shared GitHub account, sign each claim and review with the role. The reviewer submits a COMMENT on the checked commit. New commits require a new comparison. Only the owner or an authorized integrator can merge.

Optional external checking requires permission for that provider and material. On a host with an authorized DSH 6.2 Sol profile, use its highest supported reasoning setting for a small public-only replication or Lean check. Send only the scoped public statement or source. Record the model, command, toolchain, exit status, timeout and local rerun. Never count a timeout as verification. Keep credentials, private context and unpublished data local. For Lean, build from clean sources, check for unfinished proofs and inspect the axioms of the exact theorem claimed.

## Optional DSH replication

This example uses an existing, authorized GTL fleet client with a configured DSH `sol` profile. It is an optional local dependency. The main team runs independently. Use a separate state directory per attempt and a fresh one-job budget. The budget counts dispatches and places no limit on provider charges. Do not reuse an unrelated project's queue, copy login files or enable full access.

The following block **sends one public arithmetic question to the configured provider**. Use it only with permission. `SOL_FLEET` can point to a local GTL entry point that selects a project-specific runtime. Run inside a subshell to avoid affecting later work.

```bash
(
  set -eu
  umask 077
  client=${SOL_FLEET:-gtl}
  job=$(mktemp -d "${GROWTH_HOME:?Set up scratch}/runs/sol-check-XXXXXXXX")
  export GTL_FLEET_HOME="$job/fleet"
  mkdir -m 700 "$GTL_FLEET_HOME"
  cat > "$job/problem.txt" <<'QUESTION'
Standalone public arithmetic check, no tools or delegation. Three consecutive positive ReLU slope changes can be covered by singletons priced 1,2,3 respectively or by neighboring pairs priced 2,3 respectively. A legal partition uses each position exactly once. Give all legal costs, the least cost, and the cheapest partition. Then compute the five values of max(0,2x-3)-max(0,2x-5) at x=0,1,2,3,4 and their three second differences. Answer in at most 60 words.
QUESTION
  "$client" init 'ReLU price replication' --repo wenhaoquestion/information-driven-neural-growth --budget 1 > "$job/run.id"
  node=$("$client" spawn sol 'Price and curvature' --isolated --file "$job/problem.txt" --effort xhigh --timeout 330)
  printf '%s\n' "$node" > "$job/node.id"
  "$client" wait "$node" --timeout 360
  "$client" result "$node" > "$job/answer.txt"
  sha256sum "$job/problem.txt" "$job/answer.txt"
  "$client" finish 'Collected answer for local comparison.'
  "$client" seal
)
```

A wait timeout can leave the worker running. Check the isolated run's status before retrying. Separate time spent loading the local runtime from time spent requesting a response. Inspect the returned answer locally. A successful process exit alone cannot establish a correct calculation.

**December 28 replication.** The first, broader check timed out after 240 seconds. A slow duplicate arithmetic attempt was cancelled after a project-local run succeeded. The isolated run used DSH 0.3.0-rc.5, Node 24.22.3 and `gpt-6.2-sol` at `xhigh`. It completed in 41 seconds. The question above has SHA-256 `d367e63c6984d03f12b4c468486d7edcf3dc1e5bce0db19112e716f080e6c954` including its final LF. Local enumeration matched all three costs (6, 5 and 4), with the last pair plus the first singleton cheapest. Direct evaluation matched the values (0, 0, 1, 2, 2) and second differences (1, 0, −1). This checks two examples in [PR #20](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/20). The general theorem requires the separate Lean replay and independent review.
