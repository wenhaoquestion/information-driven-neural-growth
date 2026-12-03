# Prospective transfer-task selection

Date: 2026-10-11 (America/Los_Angeles). This note is written before downloading the selected payload or running any model on it.

Selected task: **UCI Pen-Based Recognition of Handwritten Digits (Pendigits), dataset 81**, retaining its official training/test files. Selection is based on compact numeric inputs (16 features), the existing ten-class output interface, modest local CPU cost, a public primary source, and a writer-independent official evaluation split. It does not depend on any method outcome. This is a transfer pilot; optimization seeds are conditional replicates on a single fixed dataset, not independent tasks.

The official dataset page describes 10,992 examples, 16 integer inputs, classes 0--9, feature values 0--100, and examples collected from 44 writers. Thirty writers supply training/cross-validation/writer-dependent testing and the remaining fourteen supply writer-independent testing. The anticipated official files have 7,494 training and 3,498 test rows; payload format audit will verify this without predictive evaluation.

Primary source: https://archive.ics.uci.edu/dataset/81/pen+based+recognition+of+handwritten+digits

No project text match for `pendigits|pen[- ]based recognition|pen[- ]based.*digit|letter[-_ ]recognition` was found by `rg -n -i --hidden`, excluding `.venv`, `.git`, and both new round2 directories. Existing first-milestone data and protocol use Optical Recognition of Handwritten Digits, a different dataset. A file-path search also found no Pendigits-named files. These checks establish no recorded prior use in the accessible project; they cannot prove absence of unrecorded external use or anonymous embedded arrays. The evidence search will be saved verbatim with the download audit.

Data-access boundary: the data agent will inspect only primary-source metadata, filenames, hashes, shapes, finite/integer status, feature ranges, class labels, and duplicate-overlap counts. It will not train a model, compute predictions, or inspect model outputs. Test labels may be read solely for the declared format audit. Training-side fit/structure/development partitions and tuning will be specified separately by the experiment lead. No other dataset will replace this one because of an unfavorable result.
