# M10 cross-pair repair when one endpoint is a singleton

Analytical local lemma, 2026-10-25. This positive mode theorem remains valid independently of the counterexample in candidate_counterexample.md. It does not claim to repair every pair crossing two nonsingleton three-cell blocks.

## 1. Simultaneous three/four repair

Let S4 refine S3 be exact four- and three-cell partitions of six original atoms, with arbitrary memberships. Let e={i,j} cross two S3-cells, and suppose at least one endpoint is a singleton S3-cell. Write d_e=R(e)−H_i−H_j. There are exact partitions S4' refining S3', both containing e as a whole cell, such that

\[
R(S_3')\le R(S_3)+d_e,
\qquad R(S_4')\le R(S_4)+d_e. \tag{1}
\]

The construction uses the same S3' at both levels and permits a compatible exact-five refinement retaining only e.

### Exactly one singleton endpoint

Suppose {i} is an S3-cell and j belongs to a nonsingleton S3-cell C. Replace {i},C by e,C minus {j}, leaving the third S3-cell unchanged. The result S3' is exact three. Concavity gives R(C)>=H_j+R(C minus {j}), so its risk increase is at most d_e.

Let D be the S4-cell containing j; the cell {i} is also an S4-cell because S4 refines S3. If D is nonsingleton, replace {i},D by e,D minus {j}. This keeps exactly four cells, refines the new S3', and has risk increase at most d_e by the same inequality.

If D={j}, merge {i},{j} into e. This leaves three cells, which in fact are exactly e,C minus {j}, and the third S3-cell: the original exact-four count forces C to have only the two fine cells {j} and C minus {j}, and the third S3-cell to be unsplit. Split any nonsingleton among these three cells to obtain exact four. Such a cell exists because six original atoms occupy three cells. The split is within S3' and cannot increase risk. This proves (1) also in the empty-remainder case at the fine level.

### Both endpoints are singleton three-cell blocks

Now S3={i}|{j}|C, where C has four atoms. Since S4 has exactly four cells, it splits C into two nonempty whole cells C1,C2. Set

\[
S_3'=e\mid C_1\mid C_2.
\]

Its risk equals R(S4)+d_e and is at most R(S3)+d_e because splitting C does not increase risk. At least one of C1,C2 is nonsingleton; split such a cell to obtain S4'. This gives R(S4')<=R(S4)+d_e and preserves refinement of S3'. Both partitions retain e as an exact cell.

Finally the five-cell partition consisting of e and four original singletons refines S4', because S4' contains e and partitions the remaining four atoms into three cells. This completes the simultaneous repair for both cases. No global cheapestness or interval assumption about e was used.

## 2. A complete-chain consequence in the singleton-outside-ancestor setting

Suppose the M10 ancestor is P2=S|O with O one original atom, R(P2)<=t U2, and an independent middle witness obeys R(S3)<=t U3, R(S4)<=t U4. Suppose an original pair e has H0+d_e<=t U5, crosses S3, and has a singleton S3 endpoint. Applying (1),

\[
R(S_3')\le2tU_3,
\qquad R(S_4')\le2tU_4,
\qquad R(S_5')=H_0+d_e\le tU_5.
\]

Here we used d_e<=tU5 and U5<=U4<=U3; no baseline was removed from a denominator.

At most one S3'-cell contains the single original atom O. Thus the other two whole S3'-cells lie inside S. Merge those two cells, retaining the cell meeting O, to obtain an exact-two ancestor S2'. Their union is a subset of S, and its risk is at most R(S). Consequently

\[
R(S_2')\le R(P_2)+R(S_3')
\le tU_2+2tU_3\le3tU_2.
\]

The resulting one complete chain

\[
S_5'\preceq S_4'\preceq S_3'\preceq S_2'
\]

has price at most 3t=6T. Neither the original ancestor nor contiguity of the output is required to be retained.

The counting, risk increase, and coarse extension are valid for arbitrary noncontiguous cells. The unresolved case for this lemma is specifically a cheap pair crossing two nonsingleton S3-cells. The family in candidate_counterexample.md realizes that case with S3=12|345|6 and e=23; its diverging full price does not contradict this singleton-endpoint repair.

No numerical computation, old-certificate rerun, or writing outside the current M10 directory was used.
