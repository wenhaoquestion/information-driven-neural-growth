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
build=$(mktemp -d "${TMPDIR:?Set TMPDIR to scratch storage}/boolean.XXXXXXXX")
cp Gram.lean Compression.lean check.py "$build/"
base=ed4cd64b0f8bd55830fea51d60e86022c06dfa9e
while read -r digest name; do
    case "$name" in
        Batches.lean|Mixtures.lean|Nested.lean) prior=67-formal/$name ;;
        previous.py) prior=67-formal/check.py ;;
        Channel.lean|Geometry.lean|Decision.lean|Grid.lean) prior=91-formal/$name ;;
        control_check.py|control_results.txt) prior=103-formal/${name#control_} ;;
        seq_check.py|seq_results.txt) prior=115-formal/${name#seq_} ;;
        Transfer.lean) prior=127-formal/$name ;;
        batch_check.py|batch_results.txt) prior=127-formal/${name#batch_} ;;
        Star.lean|Charge.lean) prior=139-formal/$name ;;
        cap_check.py|cap_results.txt) prior=139-formal/${name#cap_} ;;
        pool_check.py|pool_results.txt) prior=151-formal/${name#pool_} ;;
        Joint.lean|Cuts.lean|Fourth.lean) prior=163-formal/$name ;;
        sync_check.py|sync_results.txt) prior=163-formal/${name#sync_} ;;
        Masks.lean|Incidence.lean) prior=103-formal/$name ;;
        local_check.py|local_results.txt) prior=175-formal/${name#local_} ;;
        Late.lean|Incurred.lean|Terminal.lean) prior=187-formal/$name ;;
        late_check.py|late_results.txt) prior=187-formal/${name#late_} ;;
        Component.lean|Budget.lean) prior=199-formal/$name ;;
        input_check.py|input_results.txt) prior=199-formal/${name#input_} ;;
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
for mod in Batches Mixtures Nested Channel Geometry Decision Transfer Star Charge Joint Cuts Fourth Grid Masks Incidence Late Incurred Terminal Component Budget Gram Compression; do
    "$bin/lean" -j1 -DwarningAsError=true -o "$mod.olean" "$mod.lean" 2>&1 | tee -a axioms.txt
    "$bin/leanchecker" -v "$mod" 2>&1 | tee "$mod.replay"
    grep -Fqx "replaying $mod" "$mod.replay"
done
diff -u "$src/axioms.txt" axioms.txt
for name in control seq batch cap pool sync local late input; do
    python3 -B "${name}_check.py" > "${name}_replayed.txt"
    diff -u "${name}_results.txt" "${name}_replayed.txt"
    echo "Released $name replay matches"
done
python3 -B check.py | tee results.txt
diff -u "$src/results.txt" results.txt
echo "Boolean compression checks match"
