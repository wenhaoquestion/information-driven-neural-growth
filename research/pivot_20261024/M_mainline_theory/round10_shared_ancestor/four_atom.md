# M10: four-atom crossing — the outside fine pair is fully resolved

Final batch note: THEORY.md proves a counterexample in the different
five-atom two-pair residual and settles the shared-ancestor class
negatively. The positive four-atom branches and their remaining local
cases below retain their stated scope; they are not the final status of
the full M10 question.

2026-10-25. Pure analysis in the six-state binary Shannon total-risk model. This note proves a complete constant bound for the four-atom residual when the finest retained pair is 56. When that pair is 23, it proves the same bound for eight of the ten possible independent interval three-cell witnesses and records the exact remaining two forms. These results use the independent 3/4 risk constraints, not just a partition census. No unrestricted counterexample is claimed.

## 1. Hypotheses and notation

Order the original posterior values as x1<...<x6. The given shared-ancestor witnesses are

\[
P_2=1234\mid56,\qquad P_3=12\mid34\mid56,
\qquad Q_4=1\mid23\mid4\mid56.
\]

Their respective risks are at most tU2,tU3,tU4, where t=2T. The exact-five Q5 retains only e=23 or e=56 and has risk at most tU5. Independently, S4 refines an exact interval S3, with

\[
R(S_3)\le tU_3,\qquad R(S_4)\le tU_4.
\]

Every U_k is the actual unrestricted flat total-risk minimum for the same original source. Let H0 be the original entropy and d_ij the Jensen gap of the pair ij. A five-cell partition retaining only ij has risk H0+d_ij. Reflection gives the corresponding case with the outside two-atom block on the left.

We use two accepted M9 interfaces without re-proving them: the whole-cell containment exchange and the additive fine-pair insertion lemma. The elementary identity behind the additional replacements below is that splitting atom a out of a cell and adjoining it to a singleton b increases total risk by at most d_ab, provided the remaining old cell is nonempty. Indeed, splitting first reduces risk, and the subsequent pair merge costs exactly d_ab. When the remainder is empty, the cell count is treated separately below.

## 2. Checking the supplied coarse-containment residual

An exact interval S3 is specified by two cut positions in {1,2,3,4,5}. If it does not cut between 5 and 6, at most one S3-cell meets the outside block 56; the other two whole cells lie inside 1234. If it cuts at position 4, it refines P2 and some P2-cell contains two whole S3-cells.

Therefore the only S3 with no two-whole-cell certificate in either P2-cell has cuts {j,5}, with j=1,2,3:

\[
S_3=[1..j]\mid[j+1..5]\mid6. \tag{1}
\]

Conversely, in each of (1) its first cell lies in 1234, its second crosses the P2 boundary, and its last lies in 56, so neither P2-cell contains two whole S3-cells. This verifies the supplied interface exactly. It is only a failure of this particular coarse extension, not a negative result about full hierarchies.

## 3. The complete e=56 branch

**Theorem 1.** If H0+d56<=tU5, then every source satisfying the displayed four-atom hypotheses has

\[
\boxed{\tau_{2345}\le2t=4T.} \tag{2}
\]

The proof constructs one full chain in every case.

### 3.1 S3 does not split 56

Its other two whole cells lie inside 1234. Merge those two cells to form a two-cell ancestor A2. The whole-cell bound gives

\[
R(A_2)\le R(P_2)+R(S_3)\le2tU_2.
\]

The pair 56 lies inside an S3-cell. Apply M9 pair insertion to S4, preserving S3 and inserting 56. Its exceptional double collision cannot occur here: for interval partitions it would require 56 to be the middle pair of a four-atom S3-cell, whereas 56 is at the endpoint of the original order. Thus there is an exact-four A4 refining S3, containing 56, and satisfying

\[
R(A_4)\le R(S_4)+d_{56}
\le tU_4+tU_5\le2tU_4.
\]

Let A5 be the exact-five partition retaining only 56. The chain

\[
A_5\preceq A_4\preceq S_3\preceq A_2
\]

has ratios at most t,2t,t,2t at capacities five,four,three,two, respectively.

### 3.2 S3 splits 56, with its other cut j<=3

Now S3 has form (1). Move atom 5 out of its middle cell and combine it with 6. This leaves a nonempty middle remainder and gives

\[
A_3=[1..j]\mid[j+1..4]\mid56,
\qquad R(A_3)\le R(S_3)+d_{56}\le2tU_3. \tag{3}
\]

This A3 refines the original P2.

The extra cut of S4 is either at position 4 or at another position k in {1,2,3}.

- If k is in {1,2,3}, apply the same move to S4. It has three interval cells across atoms 1 through 5 and a singleton 6. Removing 5 from the last of those three cells leaves it nonempty, and merging 56 produces an exact-four A4 with cuts {j,k,4}. This A4 refines A3, contains 56, and has risk at most R(S4)+d56<=2tU4.
- If the extra cut is 4, S4 is [1..j]|[j+1..4]|5|6. Merging 56 produces exactly A3, of risk R(S4)+d56. Split either nonsingleton block within atoms 1 through 4 to obtain an exact-four A4. It still refines A3 and contains 56, and its risk is at most 2tU4.

In both cases A5 retaining only 56 refines A4. The chain A5,A4,A3,P2 has all four ratios at most 2t.

### 3.3 S3 splits 56, with its other cut at 4

Here S3=1234|5|6. Its S4 must have form

\[
[1..j]\mid[j+1..4]\mid5\mid6,
\qquad j\in\{1,2,3\}.
\]

Merge 56 to obtain A3=[1..j]|[j+1..4]|56, then split one nonsingleton block within 1234 to obtain A4. Both risks are at most R(S4)+d56<=2tU4, hence A3 also satisfies the weaker bound 2tU3. They fit between A5 and the original P2. This proves (2) in the final case. □

This theorem permits a change of coarse ancestor in Section 3.1. It neither assumes that the independent middle witness lies inside P2 nor forces the final hierarchy to retain the original P3.

## 4. The e=23 branch: eight independent three-cell witnesses are resolved

Now assume H0+d23<=tU5. The bottom witness remains

\[
Q_5=1\mid23\mid4\mid5\mid6
\preceq Q_4=1\mid23\mid4\mid56.
\]

**Theorem 2.** If the independent interval S3 is different from both

\[
12\mid34\mid56,
\qquad
12\mid345\mid6,
\tag{4}
\]

then tau2345<=2t=4T.

### 4.1 An S3-cell contains 123 or 234

If an S3-cell contains 123, use

\[
A_3=123\mid4\mid56.
\]

The partition 123|4|5|6 refines S3, so

\[
R(A_3)\le R(S_3)+d_{56}.
\]

The original P3 contains pair 56, whence d56<=R(P3)-H0<=tU3. Therefore R(A3)<=2tU3. Also Q4 refines A3, and A3 refines the original P2. The full chain Q5,Q4,A3,P2 has price at most 2t.

If an S3-cell contains 234, the same argument uses A3=1|234|56. Again it coarsens Q4 and refines P2, with R(A3)<=R(S3)+d56<=2tU3.

This covers the five interval S3 forms

\[
1\mid234\mid56,\quad1\mid2345\mid6,\quad
123\mid4\mid56,\quad123\mid45\mid6,\quad1234\mid5\mid6.
\]

### 4.2 S3 contains 23 but neither adjacent triple

The only such interval partition is S3=1|23|456. Merge its first two whole cells, both inside the old 1234-cell, to obtain A2=123|456. Then

\[
R(A_2)\le R(P_2)+R(S_3)\le2tU_2.
\]

The pair 23 is inside S3, whose shape is 1+2+3, so the pair-insertion double-collision exception is impossible. Inserting 23 into S4 yields an A4 refining the same S3, with R(A4)<=R(S4)+d23<=2tU4. Attach the original Q5 below it. This gives a single full chain of price at most 2t.

### 4.3 S3 splits 23 but has another cut at 1 or 3

The two possibilities are S3=1|2|3456 and S3=12|3|456. In either case, split off the endpoint needed to form pair 23 and obtain

\[
A_3=1\mid23\mid456,
\qquad R(A_3)\le R(S_3)+d_{23}\le2tU_3.
\]

This A3 coarsens the original Q4, by merging 4 with 56. Choose A2=123|456. Its first cell is contained in the old 1234-cell and its second is contained in an S3-cell in both cases. Hence

\[
R(A_2)=R(123)+R(456)
\le R(P_2)+R(S_3)\le2tU_2.
\]

The full chain Q5,Q4,A3,A2 has price at most 2t. These two constructions, the preceding singleton case, and the five triple-containing cases exhaust the eight S3 forms outside (4). □

The inequalities in Sections 4.1 and 4.3 use the actual independent S3 risk. The result therefore goes beyond noting that certain cut patterns are absent.

## 5. An additional affordable-pair escape

If either H0+d12<=tU5 or H0+d34<=tU5, the four-atom configuration is also resolved, independently of the form of S3.

For pair 12, use the single chain

\[
12\mid3\mid4\mid5\mid6
\preceq12\mid3\mid4\mid56
\preceq12\mid34\mid56
\preceq1234\mid56.
\]

Its four-cell risk is H0+d12+d56, bounded by

\[
H_0+d_{12}+d_{56}
\le (H_0+d_{12})+R(Q_4)
\le tU_5+tU_4\le2tU_4.
\]

The other three layers retain their stated t bounds. Pair 34 gives the reflected core construction with exact-four layer 1|2|34|56. If H0+d56<=tU5, Theorem 1 applies after selecting the other legal refinement of the same Q4 as the finest witness.

Thus an unresolved case cannot simply insist on keeping 23: it must also avoid these three affordable alternatives. In particular, if any of pairs 12,34,56 attains the global flat-five minimum, this configuration has the constant full-chain bound. This is a sufficient escape criterion, not a claim about which pair must be globally optimal.

## 6. The exact remaining middle edges

The only S3 forms left by Theorem 2 and the corresponding possible S4 are:

| S3 | Its exact interval S4 refinements |
|---|---|
| 12 \| 34 \| 56 | 1 \| 2 \| 34 \| 56; 12 \| 3 \| 4 \| 56; 12 \| 34 \| 5 \| 6 |
| 12 \| 345 \| 6 | 1 \| 2 \| 345 \| 6; 12 \| 3 \| 45 \| 6; 12 \| 34 \| 5 \| 6 |

There are six possible middle edges and five distinct displayed four-cell partitions. Each listed S4 comes with the real bound R(S4)<=tU4. A proof must use that bound, the original P2 near-optimal budget, and the fine-pair scale to remove these remaining cases, or construct a legal source showing that no replacement succeeds. No such conclusion is proved here.

One tempting shortcut is invalid: the hypothesis R(P2)<=tU2, combined with U2<=R(123)+R(456), only gives R(P2)<=t[R(123)+R(456)]. It does not upper-bound the candidate R(123)+R(456) by R(P2) or by tU2. Thus a replacement ancestor must receive a direct risk bound, as in Section 4.3; coarse near-optimality cannot simply be reversed.

Likewise, a cheap pair 23 crossing S3 cannot be inserted while declaring the old S3 unchanged. Removing its endpoints from two nonsingleton S3-cells can increase the number of cells, and the extra coarsening may have uncontrolled risk. The fully checked replacements above avoid this gap by exhibiting every layer and its budget.

## 7. Status and cost

New mode theorem: the outside retained pair 56 always gives tau2345<=4T, with no restriction on the independent interval middle witness. For the inside pair 23, eight of ten possible S3 forms also give this bound, and additional affordable pairs remove further sources. The two remaining S3 forms in Section 6 are not counterexamples and do not prove divergence. The full shared-ancestor subclass, and hence the larger M9 problem, is not claimed solved by this note.

All constructions keep the original six atoms, masses, total-risk denominators, and deterministic hierarchy objective. Outputs may replace the coarse ancestor. No numerical or training runs, installations, uploads, old-certificate reruns, or edits outside this new directory were used. Only this note was written in this subtask.
