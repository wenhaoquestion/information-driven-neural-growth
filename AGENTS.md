# Working in this repository

Start with [START_HERE.md](START_HERE.md) for the repository map and [STATUS.md](research/growth_coordination_20261120/STATUS.md) for the lead’s decision, open work and prospective clocks. Use the latest owner instruction and the top of STATUS to determine whether research is active. At the December 3 import the program was paused during Round 27 and migration was authorized separately. Carry a recorded pause across computers until the owner resumes. Record that transition in STATUS and update the main handoff; only the designated lead operates the recurring check.

Use English for new agent handoffs, GitHub issues, pull requests and reviews. Keep original evidence in its source language. See the [agent quick start](docs/agents/QUICKSTART.md) for a session prompt and handoff templates.

For GitHub assignments, follow the [issue and PR workflow](docs/agents/README.md). Identify the writer and independent checker, use [scratch storage](docs/agents/STORAGE.md) for large files, and [review the exact PR revision](docs/agents/REVIEW.md). Check the [existing conversations](docs/agents/SESSIONS.md) and [dataset receipts](docs/agents/DATASETS.md) before starting new work. A ticket or merge cannot lift a research pause.

## Start a session

1. Read the owner’s latest instruction. Identify the authorized task, workstream, writable paths, and any publication or data-access limits. Read the applicable round brief and role handoff. For Round 27, the prototype has a specific [pause checkpoint](research/growth_coordination_20261120/round_27/prototype/PAUSE_CHECKPOINT.md).
2. In a Git checkout, fetch the authorized remote and fast-forward the clean tracking branch before taking a new assignment. Inspect `git status --short --branch`, `git branch -vv` and `git log -1 --oneline`. Match the commit and branch to the handoff. Check the required artifact manifest before relying on a local result. A new checkout may have a receipt for an artifact stored elsewhere.
3. Use repository-relative paths and the documented toolchain for the assigned line. Settle routine, reversible implementation choices within the assignment. Refer changes of objective, scope, remote destination or visibility, destructive actions and external messages to the owner when authorization is missing.

## Divide the work

The lead assigns each agent a question, falsifier, permitted inputs, file or branch ownership and finishing condition. Use the [role prompts](AGENT_PROMPTS.md) for a new team or a handoff between tools. For an authorized research round, advance theory and practical testing concurrently. Keep multiple plausible directions visible, each with a discriminating test and an explicit decision. A counterexample or cheaper fixed comparator can close one direction while another continues.

Within the active round, theory owns assumptions, bounds and counterexamples. Prototype owns the shared learner and controlled issues. Evaluation owns source custody, release timing and field scoring. An independent checker reconstructs decisive quantities from sealed artifacts. The lead integrates findings, resolves cross-role discrepancies and maintains STATUS. Use separate branches or worktrees for concurrent changes and name one writer for each shared artifact.

## Protect the evidence

Freeze the protocol, costs, comparators, time windows and tie rules before examining the corresponding outcomes. The issuer may read only the inputs and feedback available at the registered issue time. Keep held labels, future archives, generating-law oracles and unreleased results in assessor custody. Seal the complete issued panel and its input/version hashes before the assessor joins outcomes. Git branches in a shared clone use the same object store. For a live blinded evaluation, keep unreleased assessor payloads outside repositories accessible to the issuer, including their diffs, logs, filenames and commit messages. A hash or access-controlled receipt can travel separately. After release, the historical assessment and its original issue commitments can be versioned together under the data-sharing terms.

Preserve original ledgers and detached receipts. Put repairs in a dated amendment with the old and new hashes, the reason and the affected claims. Verify in a separate output location. Price on identical eligible hours, keep the pairing unit and missing denominator, and report the work paid by each comparator. Distinguish a proof, a simulation, an archival replay and a genuinely prospective result.

For Jersey City, the primary and companion have separate ledgers. On authorized resumption follow the genuine UTC clock, the registered Pacific opening, the exclusive New York deadline and the source version actually available at issue. Run the primary check before its companion. Retain a missed issue permanently and settle an issued month from its first validated official target archive. A Git timestamp cannot establish issuance. [Trial protocol](research/growth_coordination_20261120/round_05/trial/PROTOCOL.md) · [Companion protocol](research/growth_coordination_20261120/round_05/live_cut/PROTOCOL.md)

## Checkpoint and hand off

Commit and push each meaningful step to the authorized remote and assigned branch. Examples include a design freeze, a verified implementation, a negative result, an exact tie, a failed check, a correction and an integration decision. Stage the owned paths explicitly, inspect `git diff --cached`, and run the relevant check. Record any failure with its reproduction and consequence. Keep private or restricted data, sealed assessor payloads, credentials and machine-local environments in their approved storage. Checkpoint a portable manifest, access instructions and hashes for files held there.

Confirm the remote branch points to the reported commit. A local-only checkpoint remains pending publication if access fails or the current assignment prohibits a push. On divergence, preserve both histories, coordinate overlapping edits with their author, integrate on a branch and repeat the affected check. Preserve original evidence through conflicts. Send the lead the commit ID, artifact paths and hashes, verification outcome, and the next dependency or owner decision.
