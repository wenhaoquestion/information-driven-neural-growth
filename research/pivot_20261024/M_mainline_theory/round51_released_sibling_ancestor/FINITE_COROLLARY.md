# M51 有限推论：已拆左胞下的双完整链支付

P09-M51-RELEASED-SIBLING-ANCESTOR；RESUME12_CONTEXT_RESET；2026-10-27。

**分类：旧三输入乘积与旧方向界的有限推论，不另立新独立科学批次。**
本轮在 [QUESTION](QUESTION.md) 的有界去重阶段即得到完整上界，因此结束当前接口，不继续构造局部祖先障碍或全链反例。

## 1. 原对象、证书与结果

保持原八个不可分有序二元原子、质量下限 \(m_i\ge\gamma>0\)、端点并列、自然对数 Shannon TOTAL。原 \(U_2,\ldots,U_7\) 为全部允许非连续胞的确定性 at-most 最优，\(v=U_7>0\)；\(\tau_8\) 优化同一完整第2至第7层嵌套链，\(T_8\) 为原真实相邻最优价最大值。

记
\[
p=U_2/v,\quad u=U_3/v,\quad\lambda=U_4/v,\quad
\mu=U_5/v,\quad\nu=U_6/v,\quad
b=[1+\log(1/\gamma)]^{1/3}.
\]
原分母单调性给 \(p\ge u\ge\lambda\ge\mu\ge\nu\ge1\)；\(b\ge1\)、共同 \(s\ge2T_8\ge2\)。

实际两层为
\[
P_2=12|345678\longrightarrow P_3=1|2|345678,
\qquad R(P_j)\le sU_j\quad(j=2,3).
\tag{1}
\]
此外，冻结接口给独立实际精确区间见证
\[
W_4=1|2C|D|E,\qquad CDE=345678,\qquad
R(W_4)\le sU_4,\qquad\lambda\le8b,
\tag{2}
\]
其中 C、D、E 为连续、非空、有序原子块。

**有限推论。** 整个 (1)–(2) 指定接口类满足
\[
\boxed{\tau_8\le8sb,\qquad
\frac{\tau_8}{T_8}\le8\frac{s}{T_8}b.}
\tag{3}
\]
原 \(s=2T_8\) 时为 \(\tau_8/T_8\le16b\)。不加廉价对、共同独立见证端点或 \(R_{12}\le sU_3\) 条件。

## 2. 旧工具与两项预算同时保留

与先前保留12的第三层不同，本证书只直接给 \(R_{12}\le spv\)，但给出更强的
\[
R_{CDE}=R_{345678}\le suv.
\tag{4}
\]
本证明恰使用 (4)，全程不用 \(R_{12}\le suv\)。

沿用已接收 M20：三个有序实际输入 A、B、C，完整 \(I=R_A+R_B+R_C\)，有
\[
R_{AB}R_{BC}\le I R_{ABC}.
\tag{5}
\]
因此可选择一对相邻输入合并，其增量 \(j\le\sqrt{IR_{ABC}}\)。选择较小因子不需要除以可能为零的局部风险。

沿用 M21 的方向费用，写 \(J(A,B)=R_{AB}-R_A-R_B\)、\(Y_A=\sum_{i\in A}m_ix_i\)、\(Z_A=\sum_{i\in A}m_i(1-x_i)\)、\(c_0=2\log2>1\)。对有序实际聚合，
\[
0\le J(A,B)\le b^3\min(Z_A,Y_B),\qquad
R_{AB}\ge c_0\min(Z_A,Y_B).
\tag{6}
\]
工具适用域和方向祖先的风险恒等式已在 [M45 low_cross_note §1、§5](../round45_two_six_tail/low_cross_note.md) 使用。本轮不重证旧工具，不调用商源分母。

先拆开实际 W4 中的2C，得到
\[
W_5=1|2|C|D|E,\qquad R(W_5)\le R(W_4)\le s\lambda v.
\tag{7}
\]
固定 W5 的任一逐次精确细化 \(W_5\to W_6\to W_7\)。八个原子使两个所需细化都存在；它们不是其他独立相邻边的端点。风险不增，真实末段价格除以 s 分别至多
\[
\frac{\lambda}{\mu},\quad\frac{\lambda}{\nu},\quad\lambda,
\tag{8}
\]
包括原第七层；由 \(\lambda\le8b\)，全部不超过8b。

## 3. 第一条完整链：保留原 P3，直接细分右父

对三个实际右输入 \((C,D,E)\)，完整输入及父风险满足
\[
I=R_C+R_D+R_E\le R(W_5)\le s\lambda v,
\qquad R_{CDE}\le suv.
\tag{9}
\]
使用 (5)，选一个固定两胞祖先 \(V_2=CD|E\) 或 \(C|DE\)，使
\[
R(V_2)=I+j,\qquad j\le sv\sqrt{\lambda u}.
\tag{10}
\]
完整链为
\[
\boxed{P_2\to P_3\to1|2|V_2\to W_5\to W_6\to W_7.}
\tag{11}
\]
胞数精确2、3、4、5、6、7。第四层到第五层只拆开 (10) 中选中的相邻合并，没有重新合并旧胞。

第四层的准确风险是
\[
R(1|2|V_2)=R(W_5)+j,
\]
故六层价格除以 s 依次至多
\[
1,\quad1,\quad1+\sqrt{u/\lambda},\quad
\lambda/\mu,\quad\lambda/\nu,\quad\lambda.
\tag{12}
\]
令 \(r=u/\lambda\ge1\)。若 \(r\le b^2\)，则第四层价格因子至多 \(1+\sqrt r\le1+b\le2b\)。其余层由 (8) 支付，(11) 给 \(\tau_8\le8sb\)。

这里没有绕回12的 U3 费用；原 P3 已拆12，而右父的 U3 恰使三输入增量使用 \(\sqrt{\lambda u}\)，不能误写成只有旧父预算的 \(\sqrt{\lambda p}\)。

## 4. 第二条完整链：大 r 支付共同粗祖先

余下 \(r>b^2\)，因此
\[
p\ge u>b^2\lambda.
\tag{13}
\]
考虑 D3 的两个相容粗祖先
\[
D_3=1|2C|DE,\qquad
A_L=12C|DE,\quad A_R=1|2CDE.
\]
相对真实原 P2，有准确风险差
\[
\begin{aligned}
R(A_L)-R(P_2)&=J(12,C)-J(C,DE)\le b^3Y_C,\\
R(A_R)-R(P_2)&=J(2,CDE)-J(1,2)\le b^3Z_2.
\end{aligned}
\tag{14}
\]
实际 \(R_{2C}\le R(W_4)\le s\lambda v\)，而 (6) 给
\[
c_0\min(Z_2,Y_C)\le R_{2C}.
\]
在 (14) 中选方向费用较小的一个固定祖先 \(A_*\)，得到
\[
R(A_*)\le R(P_2)+\frac{b^3}{c_0}R_{2C},
\qquad
\frac{R(A_*)}{sU_2}\le1+\frac{b^3\lambda}{c_0p}
<1+\frac b{c_0}<2b.
\tag{15}
\]
式 (15) 最后一步明确使用当前分支的 (13)，不是无条件的两个祖先强局部上界。

共同第三层直接按新右父预算支付：
\[
R(D_3)=R(W_4)+J(D,E)
\le R(W_4)+R_{DE}
\le s(\lambda+u)v,
\]
所以 \(R(D_3)/(sU_3)\le1+\lambda/u\le2\)。

使用同一完整链
\[
\boxed{A_*\to D_3\to W_4\to W_5\to W_6\to W_7.}
\tag{16}
\]
A_L 到 D3 拆12C为1与2C；A_R 到 D3 拆2CDE为2C与DE。然后拆DE得到 W4，再拆2C得到 W5。每一步均真实细化。

六层价格除以 s 依次至多
\[
1+\frac{b^3\lambda}{c_0p},\quad
1+\frac{\lambda}{u},\quad1,\quad
\lambda/\mu,\quad\lambda/\nu,\quad\lambda.
\tag{17}
\]
由 (13)–(15) 和 \(\lambda\le8b\)，整条 (16) 在8sb内。

两个互补区域 \(r\le b^2\)、\(r>b^2\) 穷尽所有源；各自选择完整 (11) 或完整 (16)，没有拼接不同链的单层。证明 (3)。

## 5. 去重分类、适用边界与剩余范围

本轮完整解答的是冻结的低 lambda、实际跨2|3四胞接口。旧工具的有限组合已足够：三输入乘积支付保留 P3 的替代链；当其比例大时，同一比例用原 \(p\ge u\) 支付旧方向祖先。这里没有新熵不等式、来源未明的风险预算或新的反例机制。

没有调用已给 \(R_{12}\le sU_3\) 分支的2s转移；即使 R12 不受 U3 控制，两条新列明的旧工具组合也完整成立。共同 s 全程保持，不把测试阈值当成证书参数。

低 r 区域中两个直接祖先是否另有统一 \(O(sbU_2)\) 的强局部界，本证明没有回答，也无需回答。不能用该未回答的局部命题来称原主问题仍开放；原冻结主问题已由替代完整链解决。没有构造或声称局部祖先反例，更没有原 tau8 的更快族。

\(\lambda>8b\)、其他 W4 形状、全拆12证书类、全2+6及全G8均不在本轮结论中。式 (8) 显示本构造离开低 lambda 区域后仍留下真实末层 \(\lambda\) 费用；此仅标识本构造的未付接口，不是新科学问题冻结或全链下界。

所有构造是原精确区间链，属于原允许非连续分区的可行集合；全部分母仍是原 at-most 最优。原 T8、原八个不可分原子、端点并列、零单胞熵和原第七层均保留。证明只除以正的原分母、\(\lambda\)、\(c_0\)，不发生局部0/0。也不需要额外调用 \(p\le2b^3\) 或四／五输入工具。

## 6. 交付与成本

作者展开见 [chain_note](chain_note.md)、[ancestor_note](ancestor_note.md)，均为作者核算而非正式复核。科学稿稳定后安排至多一次未参与本轮作者证明的独立适用性复核；实际结论见复核记录，最终交付另作哈希绑定。作者完成不等于协调已接收。

科学数值、扫描、模拟、训练、科学数值内存、安装、付费、上传均0；不计新独立科学批次，也不增加完成但无新证据的科学失败次数。旧全部数学最终核验、外部原创性与实际神经网络质量／规模／总成本义务保持开放。
