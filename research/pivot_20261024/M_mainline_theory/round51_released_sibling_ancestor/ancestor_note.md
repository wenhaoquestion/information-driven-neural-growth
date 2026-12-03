# M51 作者核对：共同祖先方向界与双链有限推论

P09-M51-RELEASED-SIBLING-ANCESTOR；2026-10-27。
**性质：已接收工具的有限适用性核对，不是新局部引理，不是正式独立复核。** 只写本文件；冻结问题、派工、旧稿及全局控制未修改。

## 1. 本次结论及适用范围

在冻结的原八源模型及实际证书
\[
P_2=12|345678\longrightarrow P_3=1|2|345678,
\qquad R(P_j)\le sU_j,
\]
\[
W_4=1|2C|D|E,\qquad CDE=345678,\qquad R(W_4)\le sU_4,
\]
以及 \(s\ge2T_8\)、\(v=U_7>0\)、\(\lambda=U_4/v\le8b\) 下，设
\[
p=U_2/v,\qquad u=U_3/v,\qquad
\mu=U_5/v,\quad\nu=U_6/v,\quad r=u/\lambda.
\]
保留原全部非连续确定性 at-most 分母、同一完整六层链、真实 T8、原质量与有序后验。因 \(U_k\ge v>0\)，所有原分母与 r 合法；\(p\ge u\ge\lambda\ge\mu\ge\nu\ge1\)。

以 r 是否超过 b² 选择两条各自完整的链，直接得到
\[
\boxed{\tau_8\le8sb.}
\]
这是一项有限推论：新右父 U3 预算恰好使旧三输入工具与旧方向界互补。没有证明“两个直接粗祖先在所有 r 下都具有统一 2sb 价格”的更强命题；低 r 区域改用另一条完整链即可。没有局部祖先反例或原 τ8 反例。

## 2. 旧工具及本轮实际预算

仅调用 [M45 low_cross_note §1、§5](../round45_two_six_tail/low_cross_note.md) 中已接收的有序实际输入工具：
\[
R(AB)R(BC)\le[R(A)+R(B)+R(C)]R(ABC),
\]
\[
J(A,B)\le b^3\min(Z_A,Y_B),\quad
R(AB)\ge c_0\min(Z_A,Y_B),\quad c_0=2\log2,
\]
其中 \(J(A,B)=R(AB)-R(A)-R(B)\)，\(Y_A=\sum_{i\in A}m_ix_i\)，\(Z_A=\sum_{i\in A}m_i(1-x_i)\)。实际有序聚合不重归一化；端点并列和零输入风险保持旧工具的适用域。

当前 P3 给出的是
\[
h_1+h_2+R(CDE)\le suv,
\]
尤其 **\(R(CDE)\le suv\)**。不再假设 R12≤suv，且后面的任何第三层支付都不需要该假设。

令
\[
W_5=1|2|C|D|E.
\]
它是实际 W4 拆开 2C 所得的精确五胞，因此 R(W5)≤R(W4)≤sλv。固定任一同链精确细化 W5→W6→W7。后三层的价格除以 s 依次至多
\[
\lambda/\mu,\qquad\lambda/\nu,\qquad\lambda,
\]
它们全部不超过 λ≤8b。第七层费用被明确支付，并未用 H0 替代 U7。

## 3. 高 r：两个方向增量的恒等式与共同祖先支付

两个相容粗祖先与共同第三层为
\[
A_L=12C|DE,\qquad A_R=1|2CDE,\qquad D_3=1|2C|DE.
\]
二者均被同一个 D3 细化，而 D3 被原 W4 细化。相对原 P2 的准确风险差是
\[
\begin{aligned}
R(A_L)-R(P_2)
&=R(12C)+R(DE)-R(12)-R(CDE)\\
&=J(12,C)-J(C,DE)\le b^3Y_C,\\
R(A_R)-R(P_2)
&=h_1+R(2CDE)-R(12)-R(CDE)\\
&=J(2,CDE)-J(1,2)\le b^3Z_2.
\end{aligned}
\tag{1}
\]
减去的 Jensen 增量均非负；未把任一风险差默认成非负。第一条只用 J(12,C)≤b³YC，第二条只用 J(2,CDE)≤b³Z2。所有涉及的实际聚合在后验次序中相邻且有序。

按 YC、Z2 中较小者固定选择一个 A*，由实际跨胞风险
\[
R(2C)\ge c_0\min(Z_2,Y_C),\qquad R(2C)\le s\lambda v
\]
得到
\[
R(A_*)\le R(P_2)+{b^3\over c_0}R(2C)
\le sv\left(p+{b^3\lambda\over c_0}\right).
\tag{2}
\]
故粗层价格除以 s 满足
\[
{R(A_*)\over sU_2}\le1+{b^3\lambda\over c_0p}.
\tag{3}
\]
只对实际选中的同一个 A* 使用该界，未强选另一祖先。

共同第三层则直接按本轮的新右父预算结算：
\[
\begin{aligned}
R(D_3)&=h_1+R(2C)+R(DE)\\
&\le R(W_4)+R(DE)\\
&\le s\lambda v+R(CDE)\le s(\lambda+u)v.
\end{aligned}
\tag{4}
\]
最后的父风险单调性来自 Shannon TOTAL 的合并非减。未向 DE 借用旧证书费用。

现在若 \(r=u/\lambda>b^2\)，则 p≥u>b²λ，因此
\[
1+{b^3\lambda\over c_0p}
<1+{b\over c_0}<2b,
\qquad
{R(D_3)\over sU_3}\le1+{\lambda\over u}\le2.
\]
完整链
\[
\boxed{A_*\to D_3\to W_4\to W_5\to W_6\to W_7}
\]
有精确 2、3、4、5、6、7 胞，六层价格除以 s 依次至多
\[
1+{b^3\lambda\over c_0p},\quad
1+{\lambda\over u},\quad1,\quad
{\lambda\over\mu},\quad{\lambda\over\nu},\quad\lambda.
\tag{5}
\]
全链在 8sb 内。这里未假定 W4 与原 P3 相容；它确实属于新祖先链。

## 4. 低 r：旧三输入选择使祖先强命题不再必要

若 r≤b²，则对实际 C、D、E 使用完整输入和真实父
\[
I=R(C)+R(D)+R(E)\le R(W_5)\le s\lambda v,
\qquad R(CDE)\le suv.
\]
三输入乘积可选某个实际相邻合并，其增量 j≤√(IR(CDE))≤sv√(λu)。记合并后得到的右二胞为 V2；V2→C|D|E 为同一真实细化。

取完整链
\[
\boxed{P_2\to P_3\to1|2|V_2\to W_5\to W_6\to W_7.}
\]
第四层的准确风险是
\[
R(1|2|V_2)=R(W_5)+j
\le sv(\lambda+\sqrt{\lambda u}).
\]
六层价格除以 s 依次至多
\[
1,\quad1,\quad1+\sqrt{u/\lambda},\quad
{\lambda\over\mu},\quad{\lambda\over\nu},\quad\lambda.
\tag{6}
\]
由 r≤b²，第三项≤1+b≤2b；后三项≤λ≤8b。因此全链同样在 8sb 内。

这条链的第四层是实际构造的 `1|2|V2`，不声称它等于 W4；它经拆分 V2 到达由 W4 支付的同一个 W5。两条链各自完整，选择其中一条不等于拼接便宜单层。

## 5. 有限去重、失败边界与成本

最初直接考虑 (3) 时，\(b^3\lambda/p\) 在没有额外比例条件下不能从该估计本身降为 O(b)；这只是该单项估计尚未付清，不是反例。主作者与另一作者给出 r 分段后，(3) 正好在高 r 区域闭合，低 r 则由 (6) 完成。因此没有继续追求更强的无条件直接祖先断言，也没有构造其反例。

与 M45 的差别仅在已冻结证书预算：M45 的跨胞测试依靠 R12/U3；本轮实际拆开 12 后，该费用可删除，而 R(CDE)/U3 被加强。相同旧工具通过两条已支付完整链闭合本轮指定低 λ 接口，故应归类为有限推论，不包装为新的熵交换引理。

原 s=2T8 时归一化为 τ8/T8≤16b；一般 s 保留 8(s/T8)b。此文件不扩张到高 λ、整个拆 12 类、所有 2+6 或全 G8，也不提供类内下界或网络训练结论。

科学数值、扫描、模拟、训练、安装、付费、上传均为 0；正式独立复核 0。启动只读检查未见新的 STOP.json。只写本作者稿，没有用户聊天或控制操作。本稿完成不等于协调接收。
