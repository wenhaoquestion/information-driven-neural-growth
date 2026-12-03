# One proposal and three original forecasts

`gate_head.GateHead(width, mode, delay, warm_blocks, *, allowed_pairs=None)` uses modes `base`, `warm_anchor`, `warm_two`, `immediate`, `mixture`, `mutable_one`, `protected_two`, `joint`, `strict_joint`, `separate_no_fallback`, and `separate`. The final mode is the primary model with the deletion fallback. Both clocks, FIFO barriers, warm commissioning, entry order, original q, four-block ranking and all existing public fields and methods follow the [Round 14 contract](../../round_14/prototype/API.md). Every policy has an independent state and history.

`panel = head.issue(t, q, signs)` takes pre-outcome inputs and returns read-only float64 `probabilities`. A new nomination carries `served_state` (S), `challenger_state` (T), `shadow_probabilities` (T), `cut_state` (K) and `cut_probabilities` (K). K is the sorted intersection of the full signed IDs. IDs assigning different amplitudes to the same pair are distinct. A proposed deletion to empty has `challenger_state=()`. Insertion and deletion reuse one of the two issued arrays for K. On issues without a new nomination, both cut fields are None. `pending_review_block` identifies a still-open decision. Mixture panels have `components` keyed by `protected_two` and `mutable_one`, each with the complete original component records. Mixture probabilities equally weight the two independently issued predictions.

`head.release(t, labels, *, terminal=False)` accepts binary labels and missing outcomes (`None`, `NaN` or `-1`) for that issue, at its original first release. A nonempty `review` dictionary retains the Round 14 fields and adds the following.

| Field | Meaning |
|---|---|
| `incumbent_state`, `cut_state`, `challenger_state` | S, K and T as original signed-ID tuples |
| `incumbent_loss`, `cut_loss`, `challenger_loss` | Summed natural-log losses on the same valid original cases |
| `gain_st`, `gain_sk`, `gain_kt` | Respectively L(S)−L(T), L(S)−L(K), L(K)−L(T). `gain` equals `gain_st`. |
| `threshold`, `incremental_threshold`, `fallback_threshold` | Applicable joint and optional separate tests. An unused threshold is None. |
| `decision_branch`, `decision_state` | Eligible `S`, `K` or `T` and associated tuple, before terminal censoring |
| `cause` | `direct` for accepted insertion/deletion, `joint` for accepted standard/strict replacement, `incremental` for a separately validated replacement, `fallback` for an approved cut, `retain` for failed thresholds, `no_valid` for missing evidence |
| `qualified`, `installed`, `installed_state` | A non-S choice qualifies. An ordinary qualifying release installs it. `installed_state` is None otherwise. |
| `result_state`, `effective_issue_id` | Actual post-release state, and first subsequent issue that uses an installation. A terminal approval has no effective issue. |
| `proposed_action`, `action` | Original edit, and actual installed edit. A fallback proposes `replace` and installs `delete`. `removed_id`, `added_id`, `same_pair` describe the original proposal. |

`gate_branch(mode, proposed_action, valid_count, gain_st, gain_sk, gain_kt)` returns `(decision_branch, cause)`. All thresholds are inclusive on unrounded release gains. At least one valid outcome is required. For an insertion/deletion all gates use ln 10. Standard joint and both matched individual components use ln 10 for replacements. Strict joint uses ln 20. Both separate gates first accept T when the joint gain reaches ln 20 and the incremental gain reaches ln 10. Only `separate` next accepts K when the removal gain reaches ln 20. All other cases retain S. Terminal settlement still records the eligible branch and never changes the served state.

`accounting()` keeps the original warm/cut/scored accounting, numeric state, pending bytes, ranked candidates, historical rereads and mixture components. Counters under `decision_cut_*` charge the extra originally issued K, pending numerical representation, pair products and fresh K loss rows when the gate uses K. Counters under `audit_cut_*` identify corresponding retrospective audit support for a gate that decides on S and T alone. Physical high-water marks and elapsed timings include all recorded work, including audit-only cuts. Insertion/deletion aliases entail no third prediction, retained numeric array or fresh loss. The resource report separately gives on-disk audit storage. [Commission and history scopes](../../round_14/prototype/API.md)
