# Advice before the first purchase

[Issue #297](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/297) · [Released game](../284-formal/PROTOCOL.md) · [Original columns](../67-formal/PROTOCOL.md) · [Benchmark proof](../284-formal/README.md)

## Decision and falsifier

Fix integer $d\ge3$, $n=2^d$, $\ell=\ln d$, $m=\lceil d/\ell\rceil$, $L=d^{3/4}$ and $j=L/\sqrt{d\ell}$. Choose a deterministic partition of the $md$ cells into at most $2^b$ nonempty classes before nature moves. Any informative message length counts toward that limit. Nature fixes an unknown common outer word, one flipped cell in its copies, arbitrary inner words and action bits before private coins. Supply only the cell's class, free, before the first list. Exclude all-equal outer tables.

Retain all original single-row purchases including field complements and both orientations of tagged probes. Each occurrence costs one and flips independently with probability $1/8$. Commit each global list before any of its answers. Allow arbitrary private mixtures, adaptive allocation from completed lists, stopping and direct decisions. Return all actions in at most seven lists even on overrun. For reads $Q$ and mistakes $H$ require simultaneously

$$
K=O(d^2j),\quad \Pr_x(Q>K)\le e^{-L}\text{ on every legal input},\quad
\max_x\mathbb E_x[Q+2nH]=O(md\ell).
$$

Charge every excess read. Seek the least advice in bits to within an additive constant or report the remaining interval. Compare no disclosure, both indices, the row alone, balanced groups of cells and arbitrary uneven partitions. In constructions use independent fresh odd majorities, fair pooled ties, unique proposals only, row order and lexicographic validation ties. Break ties in balanced partitions by row then coordinate.

Test the candidate label scale $d^{1/8}\sqrt\ell$. Try to characterize admissibility by **largest class size**. Test weighted row retries and a last search after failed verification. In the converse try packing whole rows of an arbitrary class into groups to keep two possible exceptions hidden through different purchases. Justify each transfer by an actual legal input of the same label. One legal tail violation or unbounded expected ratio refutes a construction. A cheaper valid encoding and policy refute a lower bound. A partition of the proposed size requiring a higher budget refutes size sufficiency.

Use only released work, public primary literature and fresh offline mathematics or synthetic arithmetic. No predictions or held observations. Kernel-check the decisive packing or incidence argument, report axioms and state what is proved on paper. There is no finite policy optimization target.

## Fixed counting check

Use the following public instance to check packing loss, the effect of revealing one group, and repeated purchases on a sparse layer. Use exact enumeration and a separate count by incidences. Check all ordered row loads from 0 through 3 for six rows and two groups of capacity at least four. Find the smallest total guaranteeing both groups in **every** order by the prefix rule, and compare with the unrestricted choice of disjoint row groups. Preserve any equality, shortfall and worst cases.

## Standalone arithmetic check

Rows 1 through 8 have respectively 3,2,1,3,2,2,3,1 distinct cells, numbered from 1 within each row. In order take the shortest unused consecutive prefix of rows containing at least four cells. Keep its first four cells in row order then cell order and discard any surplus in that prefix. Repeat until no such prefix remains. Number the groups in order. Choose a group uniformly, then a cell uniformly among its four kept cells, then independently a uniform two-element subset of positions 0,1,2,3. At every original cell (i,j) buy position 0 once and each position from 0 through h-1 once where h is the remainder of i+j on division by 5. Count repeats. X counts purchases on the chosen cell whose position belongs to the subset. How many purchases are there in total? Give the exact histogram of X over the equally likely cases for each group, the overall mean of X and the largest mean conditional on a group. Give a short checkable argument.
