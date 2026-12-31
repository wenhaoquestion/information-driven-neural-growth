#!/usr/bin/env bash
# Lean 4.34.1 with leanchecker, GNU sha256sum and Python 3.10 or later.
set -euo pipefail
cd "$(dirname "$0")"
src=$PWD
sha256sum -c SHA256SUMS
bin="$(lean --print-prefix)/bin"
version=$("$bin/lean" --version)
echo "$version"
[[ "$version" == "Lean (version 4.34.1,"* ]]
python3 --version
build=$(mktemp -d "${TMPDIR:?Set TMPDIR to scratch storage}/capped.XXXXXXXX")
cp Star.lean Charge.lean Cap.lean check.py "$build/"
base=9d402dc4744f70216e13f68ecab038116e1a69e5
while read -r digest name; do
    case "$name" in
        Channel.lean|Geometry.lean) prior=91-formal/$name ;;
        Batches.lean|Mixtures.lean|Nested.lean) prior=67-formal/$name ;;
        previous.py) prior=67-formal/check.py ;;
        control_check.py|control_results.txt) prior=103-formal/${name#control_} ;;
        seq_check.py|seq_results.txt) prior=115-formal/${name#seq_} ;;
        batch_check.py|batch_results.txt) prior=127-formal/${name#batch_} ;;
        *) exit 1 ;;
    esac
    if [[ -f "../$prior" ]]; then
        cp "../$prior" "$build/$name"
    else
        git show "$base:research/adaptive_growth/$prior" > "$build/$name"
    fi
done < PREVIOUS.sha256
cd "$build"
sha256sum -c "$src/PREVIOUS.sha256"
export LEAN_NUM_THREADS=1 LEAN_PATH="$PWD${LEAN_PATH:+:$LEAN_PATH}"
if grep -nEw 'sorry|admit|sorryAx|axiom|unsafe|native_decide' *.lean; then
    exit 1
fi
for mod in Batches Mixtures Nested Channel Geometry Star Charge Cap; do
    "$bin/lean" -j1 -DwarningAsError=true -o "$mod.olean" "$mod.lean" 2>&1 | tee -a axioms.txt
    "$bin/leanchecker" -v "$mod" 2>&1 | tee "$mod.replay"
    grep -Fqx "replaying $mod" "$mod.replay"
done
diff -u "$src/axioms.txt" axioms.txt
python3 -B control_check.py > replayed.txt
diff -u control_results.txt replayed.txt
echo "Released three-batch control replay matches"
python3 -B seq_check.py > seq-replayed.txt
diff -u seq_results.txt seq-replayed.txt
echo "Released sequential control replay matches"
python3 -B batch_check.py > batch-replayed.txt
diff -u batch_results.txt batch-replayed.txt
echo "Released bounded batch replay matches"
python3 -B check.py | tee results.txt
diff -u "$src/results.txt" results.txt
echo "Hard cap checks match"
