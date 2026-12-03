# Explicit additive correction to the frozen recovery ledger

The independent reviewer identified this omission while the frozen recovery batch was running: each branch computes both `(initial_loss-source_loss).mean()` and `(post_loss-continuation_loss).mean()`. The frozen ledger charges only the latter subtraction/reduction. The numerical implementation and all raw outputs are preserved unchanged.

There are 68 branches, each evaluated on 1,132 development examples. Add `68 * (2*1132+1) = 154,020` proxy units under `immediate_difference_reduction`. This includes the four continuation branches, where the same arithmetic still executes. The correction is 0.00712% of the original recovery total and changes no result or comparison.

Raw recovery total: 2,163,545,060. Corrected recovery total: **2,163,699,080**. Forward diagnostic total remains 1,297,498,284. Combined corrected diagnostic total: **3,461,197,364**. `raw/accounting_addendum.json` contains the same correction per source and in aggregate. Numerical code, the prospective freeze and the original ledger are not rewritten.
