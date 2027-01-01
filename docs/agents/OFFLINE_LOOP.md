# Offline research with the existing team

[Sessions](SESSIONS.md) · [Issue and PR workflow](README.md) · [Review](REVIEW.md) · [Scratch](STORAGE.md) · [Datasets](DATASETS.md)

**January 1, 2027 Pacific.** The owner resumed continuous offline research with the existing team from round 022. Read the [current scope and continuing holds](../../research/growth_coordination_20261120/STATUS.md#offline-round-022) and check live stops before acting. Trial operations, field work, held data and the unfinished assessment remain off limits. After another owner pause, wait for explicit owner authorization to resume.

## Before any restart

1. **Check authority.** Read the latest owner instruction, current private brief and scheduler handoff. Confirm what the owner now authorizes and which restrictions still apply. A static handoff, completed PR or copied configuration cannot authorize a run.
2. **Check live stops.** Inspect the owner pause marker, any request to finish the round and the local supervisor’s stop marker. An immediate pause or supervisor stop takes precedence over a request to finish the round. Halt safely, preserve partial work and leave the stop in place. Check again before computation, publication or integration. If you cannot verify the live state, stay paused. Keep local settings and logs private.
3. **Reconcile the work.** Compare the current plan and role handoffs with open issues, PRs, receipts and worktrees. List remaining assignments and blockers. For an interrupted task, check the original conversation and any running jobs. Account for partial files, commits and remote actions before reusing the assignment. Never duplicate a running task.
4. **Verify the revision.** Compare the remote head and base with the [independent review](REVIEW.md) and receipt. A changed pair needs a fresh review. Check integrated work against the default branch. Resolve discrepancies before resuming. Only the designated operator may restart under the latest owner instructions and local stop procedure.

## Public dispatcher and local supervision

The [public dispatcher](../../tools/offline_team.py) wakes existing conversations and uses read-only GitHub queries. Authors publish their own work. The independent reviewer posts COMMENT reviews. Only the scheduler on a separately assigned integration turn may merge or close reviewed work. No approvals.

The commands below describe the reusable dispatcher. Its pause is cooperative. The separate local supervisor can interrupt active work mid-round when its safety guard trips. The public status and resume commands cannot check or release that stop. Follow the current local handoff on a supervised installation.

## Check, pause or resume on this host

For the public dispatcher, open `codex agents` under the same account. Find the eight original conversations under Neural Growth. From the primary checkout, after configuring scratch, run the following commands.

```bash
export LAB="$GROWTH_HOME/team-20261228"
"$LAB/control" status
systemctl --user status neural-growth-offline.service --no-pager
journalctl --user -u neural-growth-offline.service -n 15 --no-pager
```

A healthy round can have idle roles. The editor waits after completing the tickets. The reviewer waits for a head that needs checking. The lead waits while researchers work. Check the service status, recent heartbeat, private handoffs and GitHub claims together. The sent list records dispatcher calls in this round and excludes work already underway when the service started.

**To finish the assigned round and then pause**, use this command while the round is active. Check the local controller version first. An earlier installation may support only immediate pause.

```bash
"$LAB/control" finish
"$LAB/control" status
```

The controller records the current round as `finish_after`. The existing writers, reviewer and lead can finish their assignments, including repairs and fresh reviews. With no assignment map it pauses immediately. Keep an eye on in-flight work. A request that overlaps a dispatch cannot recall an already started turn. An earlier safety hold takes priority.

After the exact synthesis and required reviews pass, look for `paused` and `completed` both true. The handoff stays in this round's `completed.json`. The proposed questions stay in `next.json` until the owner resumes. Check the published heads against the handoff before integration.

**To pause new dispatches**, run the following command or tell 01 to pause the entire offline team. The command writes a marker immediately. A chat request takes effect when the conversation processes it.

```bash
"$LAB/control" pause
```

This is a cooperative pause. It leaves running commands, model requests and remote jobs intact. A turn already in flight may still finish. For an immediate stop, also interrupt the affected turns in the Command Center and check their local jobs. Preserve partial receipts. The pause survives dispatcher restarts. For a full service shutdown after pausing, use `systemctl --user disable --now neural-growth-offline.service`.

**To resume the public dispatcher**, complete the [restart checklist](#before-any-restart) first. Inspect `$LAB/loop/PAUSED` and establish why dispatch stopped. Before resuming a completed round, verify the integrated results against the archived reviews, review the proposed questions and update the private brief with the new scope. A changed plan needs reconciliation. The controller saves the completed state before announcing the pause. It checks the saved completion record and plan before advancing. A resumed round keeps a digest of that archive and rechecks both the proposed and activated plans, including on a retry after an interrupted resume. If any differ, preserve all copies and reconcile them before continuing. It does not reopen the completed PRs. An earlier interruption resumes within the same round and preserves the stop request. If disabled, enable the service first.

```bash
systemctl --user enable --now neural-growth-offline.service
"$LAB/control" resume
```

The unit runs under the user's service manager. It depends on the host, scratch mount, authenticated local Codex daemon, model capacity and GitHub access. It retries transient failures. It does not keep a powered-off or logged-out host running. No changes to system-wide services or login persistence are needed.

## How a round advances

| Owner | Input | Completion evidence in the private round folder |
| --- | --- | --- |
| 01 scheduler | Previous results and unresolved alternatives | Five distinct directions in `plan.json` for the first round or `next.json` for the following one |
| 02 issues | The plan, primary literature and existing claims | `issues.json` mapping each writer role to one new issue number |
| 04–08 writers | Their ticket, allowed inputs and falsifier | `ROLE.json` after verifying the published PR head |
| 03 review | Exact base and head of each open PR | `review-PR-BASE-HEAD.json` referencing the posted GitHub review |
| Original writer | A fix verdict | A reply with evidence, a new verified SHA and the amended writer receipt |
| 01 scheduler | Independent checks for all five contributions | A synthesis issue, its own PR and `lead.json`, plus the next questions |

Roles are `discovery`, `theory`, `mechanism`, `formal` and `synthetic`. The first round on this host also tracks the lead's pre-existing [study #22](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/22) in `scheduler.json` and the workflow PR in `operations.json`. Those two routes are specific to the private `001/bootstrap.json`. Omit that file for a fresh team. The workflow PR is an operations check outside the scientific decision. When bootstrap enables this check, the first round stays open until that exact PR passes. A changed head or fix verdict requires the operator to reconcile the receipt, then request a fresh check by resuming after repair.

- Keep the assigned paths separate. A writer record has numeric `issue` and `pr` fields and a full, lowercase `sha`. Only the issuer of that record changes it. Write a temporary file and rename it atomically inside the same directory.
- The checker records `{"decision":"pass","review_id":123}` or a `fix` decision using the actual numeric review ID. The dispatcher verifies the author, COMMENT state and head on GitHub. Both base and head are in the receipt filename. A changed pair triggers a fresh comparison. The verdict comes from the trusted local reviewer. Public comments cannot trigger arbitrary commands.
- The dispatcher writes `inputs.json` when the scientific reviews pass. Its digest covers each scientific PR number, base, head and review ID. The lead checks this manifest against the assignment before publishing, writes `next.json` first, then atomically replaces `lead.json` with the issue, PR, SHA and an `inputs` field equal to that digest. Changed evidence requires a revised synthesis on the existing PR and a new independent review. An earlier synthesis cannot advance a changed set of inputs.
- Once each scientific contribution passes, the lead documents what survived, what failed, and what would change the decision. The lead's new PR gets the same independent review. Only then can a new numbered folder and its plan advance the team. Close weak directions and preserve useful negative results. Escalate exhausted questions to the owner.
- Use `blocked-ROLE.md` for a real dependency. The lead can resolve routine obstacles and archive their markers. An unresolved owner, access or evidence question gets a `blocked-scheduler.md` record and a pause. No new permission follows from a ticket.

## Integrate a reviewed batch

Keep the monitored PRs open while the controller is checking them. Wait for its completion record before changing their branches or base. The dispatcher has read-only GitHub access. The authorized integrator handles the queue separately.

1. Match every checked head to the remote PR, the review and the scientific decision. Check the effects of intervening base changes. If content changes, including a conflict resolution or a stacked PR entering a parent branch, obtain a fresh independent review of the resulting head. Repeat any affected checks.
2. Preserve sound negative findings and counterexamples. Merge work that meets its acceptance criteria. Return correctable problems to the author. Close a superseded or withdrawn contribution with a reason and a pointer to its replacement.
3. Supply the expected head SHA at merge time. Verify the result on the default branch and reconcile linked issues, including those on stacked branches. Keep the final handoff, unresolved limitations and owner pause visible. An integration decision cannot resume research.

## Failure and recovery

The polling interval is about 20 seconds plus local and network work. Transport errors back off up to three minutes. Local state is under `$LAB/loop`. The single-runner lock and dispatch journal protect against duplicate sends on restart. The service checks for busy conversations and queued input twice, including after writing its journal. A turn in progress overrides a stale idle listing. These checks and the final start are separate operations. Pause the team before taking over a role to avoid racing a dispatch. A missing receipt after an idle turn may prompt recovery in the same conversation, with a 90-second minimum between attempts. After three deliveries for the same action, it pauses for reconciliation.

An uncertain send, mismatched account, branch, receipt, interrupted turn or role identity warrants inspection. Check the private journal, actual conversation and remote work. Recover the expected receipt where possible. If delivery genuinely failed, pause and stop the service, preserve a dated copy of `state.json`, reconcile only the affected entry under `sent`, then restart with owner authorization. Never discard a running writer's progress. Keep machine paths, thread IDs, logs and private payloads outside Git. This coordination scheme assumes trusted local writers under one account. It provides no custody boundary for blinded evaluation.

## Reuse on another machine

These setup steps require a separate assignment. Keep the current team on its existing conversations.

1. Restore the [scratch layout](STORAGE.md) with the primary checkout at `$GROWTH_HOME/repo`. Keep a local `$GROWTH_HOME/env.sh` exporting this path and the cache and run directories. Authenticate `gh` as the authorized repository owner. Start the shared local Codex server and locate or register exactly eight [top-level sessions](SESSIONS.md) in the same checkout. Select GPT-6.3 Astra Ultra and give the team a local brief. Do not duplicate an existing team. Obtain the owner's current offline scope first.
2. The tested environment used Linux, Bash, Python 3.12, websockets 17.4, Codex CLI 0.180.0 and the default local Unix socket. Use the local CLI's schema for compatibility checks. Test in isolation before dispatching. A new team directory must contain `status/ROLE.id` for each actual conversation. Use the titles `ING · 01 Scheduler`, `ING · 02 Issues`, `ING · 03 Review`, `ING · 04 Discovery`, `ING · 05 Theory`, `ING · 06 Mechanism`, `ING · 07 Formal` and `ING · 08 Synthetic`. Each may have a suffix beginning with ` · `. The controller verifies each title against the corresponding ID, together with the local account, checkout, model and effort. After matching these eight conversations to their private ID files, pin the mapping once. The command refuses to replace `loop/bindings.json`. A changed or missing mapping pauses dispatch, even after restart. Reconcile an unexpected change against the original conversations. Preserve the old file and obtain an explicit owner decision before replacing a conversation. Keep credential files separate.
3. For a **new** team only, choose a private LAB path from the session setup. With its eight IDs already registered, provision the local copy from a reviewed checkout. This block refuses to replace a previous loop.

```bash
(
  set -eu
  umask 077
  : "${LAB:?Set the new team directory}" "${GROWTH_HOME:?Set the scratch project directory}"
  test -d "$LAB/status"
  mkdir "$LAB/loop"
  mkdir "$LAB/loop/001"
  mkdir -p "$GROWTH_HOME"/{tmp,runs,worktrees}
  python3 -m venv "$GROWTH_HOME/venv-hub"
  "$GROWTH_HOME/venv-hub/bin/python" -m pip install websockets==17.4
  cp tools/offline_team.py tools/offline/{BRIEF.md,WRITERS.md,worktree,sol-check} "$LAB/loop/"
  cp tools/offline/control "$LAB/control"
  "$LAB/control" pause
  # Check each private status/*.id against its actual conversation before pinning.
  "$LAB/control" pin
)
```

4. Adapt the private [scope](../../tools/offline/BRIEF.md) and [writer brief](../../tools/offline/WRITERS.md). Have 01 prepare `$LAB/loop/001/plan.json` as an object with the five role keys above and one distinct question string per role. The included [worktree helper](../../tools/offline/worktree) expects LAB directly below the scratch project directory. The optional [Sol helper](../../tools/offline/sol-check) requires a configured isolated `SOL_FLEET` client and a reviewed public question. The flag records your attestation. Inspect the contents manually. Each job directory permits one attempt per issue. A dispatch budget limits job counts. Provider charges may still apply. Verify results locally.
5. Run the offline test suite, then start the controller with the pause marker still present. For a foreground run, use `"$LAB/control" run`. For a persistent user service, use the [unit template](../../tools/offline/neural-growth-offline.service.in) with the actual absolute paths substituted locally. Put it under the user's systemd directory, reload the user service manager and enable the unit. Check for existing services before starting. Resume only when the owner permits continuing work. Standalone helper scripts never install a service.

```bash
python3 -B tools/test_offline_team.py
python3 -B tools/test_research_workflow.py
python3 -B tools/test_workspace_assets.py
```

For the export test in a sparse checkout include `research/growth_coordination_20261120/round_27/prototype/allocator_fixture.json`. The tests use disposable files and fake clients. They do not launch conversations or submit external requests.
