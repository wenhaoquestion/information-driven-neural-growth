#!/usr/bin/env bash
# Preview eight independent Codex conversations. Only --launch starts work.
set -euo pipefail
if [[ $# -lt 2 || $# -gt 3 || ( $# -eq 3 && $3 != --launch ) ]]; then
    echo 'Usage: bash tools/research_sessions.sh RUN_NAME BRIEF [--launch]' >&2
    exit 2
fi
run=$1
[[ $run =~ ^[a-z][a-z0-9-]{0,39}$ ]] || { echo 'Use a short lowercase run name.' >&2; exit 2; }
[[ -s $2 && -f $2 && -r $2 ]] || { echo 'Supply a nonempty, readable local brief.' >&2; exit 2; }
repo=$(git rev-parse --show-toplevel)
home=$(realpath -e "${GROWTH_HOME:?Set the project directory on scratch first}")
[[ $repo == "$home/repo" && -f "$repo/docs/agents/SESSIONS.md" ]] || {
    echo 'Run from the primary checkout under GROWTH_HOME/repo.' >&2; exit 2;
}
lab="$home/team-$run"
session="neural-$run"
roles=(scheduler issues review discovery theory mechanism formal synthetic)
base=$(git rev-parse --verify 'origin/main^{commit}')
printf 'Session %s, brief %s, base %s\n' "$session" "$2" "$base"
for role in "${roles[@]}"; do printf 'ING · %s · %s\n' "$run" "$role"; done
if [[ -e $lab || -L $lab ]] || tmux has-session -t "=$session" 2>/dev/null; then
    echo 'Run exists. Inspect its handoff and resume existing conversations.' >&2; exit 1
fi
[[ ${3:-} == --launch ]] || { echo 'Preview only. No conversations started.'; exit 0; }

command -v tmux >/dev/null
client=$(command -v codex)
codex app-server daemon version | python3 -c 'import json,sys; sys.exit(json.load(sys.stdin)["status"] != "running")'
umask 077
mkdir "$lab"
mkdir "$lab/status"
cp -- "$2" "$lab/TEAM.md"
unset CODEX_THREAD_ID CODEX_SESSION_ID CODEX_TOOL_CALL_ID CODEX_CI
for role in "${roles[@]}"; do
    prompt="ING · $run · $role
You are the $role conversation. Read docs/agents/SESSIONS.md, AGENTS.md and the local brief $lab/TEAM.md. Set LAB to $lab and GROWTH_HOME to $home in your shell commands. Record your own CODEX_THREAD_ID in the private file $lab/status/$role.id and hand off in $lab/status/$role.md. Follow the owner's authorized scope in the brief. Do not merge, perform live trials, access withheld data or start schedules. Leave the primary checkout read-only."
    if [[ $role == scheduler ]]; then
        window=(new-session -d -s "$session" -x 138 -y 45)
    else
        window=(new-window -d -t "$session:")
    fi
    tmux "${window[@]}" -n "$role" -c "$repo" "$client" --remote unix:// -C "$repo" \
        --search -m gpt-6.3-astra -c 'model_reasoning_effort="ultra"' --enable multi_agent "$prompt"
done
printf 'Inspect with codex agents or tmux attach -t %s. Verify all eight role IDs and model settings.\n' "$session"
