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
build=$(mktemp -d "${TMPDIR:?Set TMPDIR to scratch storage}/deadline.XXXXXXXX")
cp Resample.lean Deadline.lean check.py "$build/"
base=6ac405c64ee49ece83f59b979d7dd96a3b13a891
while read -r digest name; do
    case "$name" in
        Batches.lean|Mixtures.lean|Nested.lean) prior=67-formal/$name ;;
        previous.py) prior=67-formal/check.py ;;
        Channel.lean|Geometry.lean|Decision.lean) prior=91-formal/$name ;;
        control_check.py|control_results.txt) prior=103-formal/${name#control_} ;;
        seq_check.py|seq_results.txt) prior=115-formal/${name#seq_} ;;
        Transfer.lean) prior=127-formal/$name ;;
        batch_check.py|batch_results.txt) prior=127-formal/${name#batch_} ;;
        Star.lean|Charge.lean) prior=139-formal/$name ;;
        cap_check.py|cap_results.txt) prior=139-formal/${name#cap_} ;;
        pool_check.py|pool_results.txt) prior=151-formal/${name#pool_} ;;
        Joint.lean|Cuts.lean|Fourth.lean) prior=163-formal/$name ;;
        sync_check.py|sync_results.txt) prior=163-formal/${name#sync_} ;;
        local_check.py|local_results.txt) prior=175-formal/${name#local_} ;;
        Fifth.lean|Bridge.lean) prior=223-formal/$name ;;
        seven_check.py|seven_results.txt) prior=223-formal/${name#seven_} ;;
        Shared.lean|Hidden.lean) prior=235-formal/$name ;;
        grouped_check.py|grouped_results.txt) prior=235-formal/${name#grouped_} ;;
        Candidates.lean|Neighbors.lean) prior=247-formal/$name ;;
        hidden_check.py|hidden_results.txt) prior=247-formal/${name#hidden_} ;;
        Certificate.lean|Rescue.lean) prior=259-formal/$name ;;
        single_check.py|single_results.txt) prior=259-formal/${name#single_} ;;
        Odds.lean|Tree.lean|Shadow.lean) prior=115-formal/$name ;;
        Truncate.lean|Contacts.lean) prior=271-formal/$name ;;
        ordinary_check.py|ordinary_results.txt) prior=271-formal/${name#ordinary_} ;;
        Layer.lean|Prefix.lean) prior=284-formal/$name ;;
        intermediate_check.py|intermediate_results.txt) prior=284-formal/${name#intermediate_} ;;
        Packing.lean|Advice.lean) prior=297-formal/$name ;;
        advice_check.py|advice_results.txt) prior=297-formal/${name#advice_} ;;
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
for mod in Batches Mixtures Nested Channel Geometry Decision Transfer Star Charge Joint Cuts Fourth Fifth Bridge Shared Hidden Candidates Neighbors Certificate Rescue Odds Tree Shadow Truncate Contacts Layer Prefix Packing Advice Resample Deadline; do
    "$bin/lean" -j1 -DwarningAsError=true -o "$mod.olean" "$mod.lean" 2>&1 | tee -a axioms.txt
    "$bin/leanchecker" -v "$mod" 2>&1 | tee "$mod.replay"
    grep -Fqx "replaying $mod" "$mod.replay"
done
diff -u "$src/axioms.txt" axioms.txt
for name in control seq batch cap pool sync local seven grouped hidden single ordinary intermediate advice; do
    python3 -B "${name}_check.py" > "${name}_replayed.txt"
    diff -u "${name}_results.txt" "${name}_replayed.txt"
    echo "Released $name replay matches"
done
python3 -B check.py | tee results.txt
diff -u "$src/results.txt" results.txt
echo "Deadline checks match"
