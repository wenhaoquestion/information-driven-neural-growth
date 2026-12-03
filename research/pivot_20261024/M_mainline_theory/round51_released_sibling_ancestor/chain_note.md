# M51 作者有限推论：早拆链与共同祖先链的互补支付

P09-M51-RELEASED-SIBLING-ANCESTOR；RESUME12_CONTEXT_RESET；2026-10-27。
本稿是作者分工，不是正式独立复核。结论由旧 M20 乘积、M21 方向界与两条实际完整链有限推出；不另包装新科学批次。只写本文件，不改旧稿、冻结文件或控制。科学数值、扫描、训练、安装、付费、上传均为 0。

## 1. 冻结输入与结论

保持 [QUESTION](QUESTION.md) 的原八个不可分有序二元原子、质量下限 gamma、自然对数 Shannon TOTAL、端点并列，以及原允许非连续胞的确定性 at-most 平坦分母 \(U_2,\ldots,U_7\)。令
\[
v=U_7>0,\qquad
(p,u,\lambda,\mu,\nu)=(U_2,U_3,U_4,U_5,U_6)/v,
\]
\[
b=[1+\log(1/\gamma)]^{1/3},\qquad c_0=2\log2>1.
\]
保留 \(p\ge u\ge\lambda\ge\mu\ge\nu\ge1\)、\(b\ge1\)、共同 \(s\ge2T_8\)。原证书为
\[
P_2=12|345678\to P_3=1|2|345678,
\quad R(P_2)\le spv,\quad R(P_3)\le suv.
\tag{1}
\]
另给实际低价精确区间见证
\[
W_4=1|2C|D|E,\quad CDE=345678,
\quad R(W_4)\le s\lambda v,\quad\lambda\le8b,
\tag{2}
\]
C、D、E 均为顺序连续非空原子集。W4 不要求与任何其他相邻见证共享端点。

**有限推论。** 整个 (1)–(2) 冻结接口类满足
\[
\boxed{\tau_8\le8sb.}
\tag{3}
\]
原 \(s=2T_8\) 时，\(\tau_8/T_8\le16b\)；一般 s 保留 \(8(s/T_8)b\)。本稿既不需要 \(R_{12}\le sU_3\)，也不证明每个源的两个直接粗祖先都便宜。

关键是同时保留新第三层提供的**右父 U3 预算**：
\[
h_1+h_2+R(CDE)=R(P_3)\le suv.
\tag{4}
\]
以下每一条完整链分别支付，最后只按比例选择整条链。

## 2. 一次实际拆分与共同尾段

把实际 W4 的跨界胞 2C 拆开，得真实五胞
\[
W_5=1|2|C|D|E,
\qquad R(W_5)\le R(W_4)\le s\lambda v.
\tag{5}
\]
固定任意一条精确细化 \(W_5\to W_6\to W_7\)。这是同一原八源上逐次拆分原子集的合法链，且每层风险均不超过 \(s\lambda v\)。所以第 5、6、7 层的真实价格除以 s 分别至多
\[
\lambda/\mu,\quad\lambda/\nu,\quad\lambda.
\tag{6}
\]
尤其第七层明确以 \(\lambda\le8b\) 支付，不免费追加末层，也不声称它是某独立末边给出的廉价对。

## 3. 第一条完整链：保留原粗层，先拆12

对三个实际有序右输入 C、D、E，完整输入和以及真实父风险满足
\[
I=R(C)+R(D)+R(E)\le R(W_5)\le s\lambda v,
\qquad R(CDE)\le suv.
\tag{7}
\]
这里父风险使用新 (4) 的 U3，不是旧 U2；完整 I 没有换成基线 \(H_0\) 或 v。

旧 M20 三输入乘积给
\[
R(CD)R(DE)\le I R(CDE)\le s^2\lambda u v^2.
\]
选择其中较小的一项，合并对应相邻两胞，得到固定两胞划分
\[
V_2=CD|E\quad\text{或}\quad C|DE.
\]
其合并增量 \(j\ge0\) 不超过被选并胞的 TOTAL 风险，故
\[
j\le\sqrt{I R(CDE)}\le sv\sqrt{\lambda u}.
\tag{8}
\]
不用除以局部风险；端点并列和零单胞熵不会造成 0/0。

完整链为
\[
\boxed{
P_2\to P_3\to 1|2|V_2\to W_5\to W_6\to W_7.
}
\tag{9}
\]
胞数严格为 2、3、4、5、6、7。第四层由 (5)、(8) 计算真实风险
\[
R(1|2|V_2)=R(W_5)+j
\le sv[\lambda+\sqrt{\lambda u}].
\]
因此六层价格除以 s 逐项至多为
\[
\boxed{
1,\quad1,\quad1+\sqrt{u/\lambda},
\quad\lambda/\mu,\quad\lambda/\nu,\quad\lambda.
}
\tag{10}
\]
没有在第三层重新合并12，因而不会产生未付 \(R_{12}/U_3\)。

若
\[
u/\lambda\le b^2,
\tag{11}
\]
第四层价格除以 s 至多 \(1+b\le2b\)，而 (6) 都至多 \(\lambda\le8b\)。于是完整 (9) 给 (3)。等号 \(u/\lambda=b^2\) 包含在本支。

## 4. 第二条完整链：方向选择共同粗祖先

另考虑与同一 W4 相容的两个粗祖先
\[
A_L=12C|DE,\qquad A_R=1|2CDE,
\]
以及共同第三层
\[
D_3=1|2C|DE.
\tag{12}
\]
沿用旧 M21 方向界，记 \(J(A,B)=R(AB)-R(A)-R(B)\)，\(Y_A=\sum_{i\in A}m_ix_i\)、\(Z_A=\sum_{i\in A}m_i(1-x_i)\)。相对原 P2 的准确差和上界为
\[
R(A_L)-R(P_2)=J(12,C)-J(C,DE)\le b^3Y_C,
\]
\[
R(A_R)-R(P_2)=J(2,CDE)-J(1,2)\le b^3Z_2.
\tag{13}
\]
实际跨界胞满足旧下界
\[
R(2C)\ge c_0\min(Z_2,Y_C),
\qquad R(2C)\le R(W_4)\le s\lambda v.
\]
故可选择一个固定 \(A_*\in\{A_L,A_R\}\)，使
\[
R(A_*)\le R(P_2)+(b^3/c_0)R(2C),
\qquad
\frac{R(A_*)}{sU_2}\le1+\frac{b^3\lambda}{c_0p}.
\tag{14}
\]
只给被选中的祖先此预算；没有声称两个祖先同时便宜。

新右父预算 (4) 直接支付共同第三层：
\[
R(D_3)=h_1+R(2C)+R(DE)
\le R(P_3)+R(2C)
\le s(u+\lambda)v.
\tag{15}
\]
每个候选祖先都被 D3 细化，而 W4 细化 D3。完整链为
\[
\boxed{
A_*\to D_3\to W_4\to W_5\to W_6\to W_7.
}
\tag{16}
\]
它的六层原价格除以 s 分别至多
\[
\boxed{
1+\frac{b^3\lambda}{c_0p},
\quad1+\frac\lambda u,\quad1,
\quad\lambda/\mu,\quad\lambda/\nu,\quad\lambda.
}
\tag{17}
\]

若第一支条件不成立，即
\[
u/\lambda>b^2,
\tag{18}
\]
则 \(p\ge u>b^2\lambda\)，所以
\[
1+\frac{b^3\lambda}{c_0p}
<1+b/c_0<2b,
\qquad1+\lambda/u\le2\le2b.
\tag{19}
\]
后三层仍按 (6) 至多 \(8b\)。因此完整 (16) 也给 (3)。

## 5. 两条链的选择与去重分类

两支由 \(u/\lambda\le b^2\) 或 \(>b^2\) 穷尽。若只概括支付代数，(10)、(17) 也给
\[
\frac{\tau_8}{s}\le
\max\left\{\lambda,2,
1+\min\left(\sqrt{u/\lambda},\frac{b^3\lambda}{c_0p}\right)\right\}.
\tag{20}
\]
这是比较两条各自完整链的最大价格；没有从它们挑选不同的便宜单层。阈值证明已经足以得到 (3)，不在本稿优化常数或扩展冻结范围。

真正消除旧未付项的事实，是 (4) 同时允许：第一条链在保留原 P2、P3 时按 U3 支付右父；第二条链在比值较大时利用 \(p\ge u\) 支付方向粗祖先。并未补造 \(R_{12}\le sU_3\)。这个论证不需要额外廉价末对、独立边共享端点或任何关于全部源存在性的推测，也不需要 \(p\le2b^3\)。

它只由旧三输入乘积与方向费用界完成有限组合，按本轮去重门应交为有限推论，不另立新局部不等式或新科学批次。两个直接祖先的更强无条件局部命题未被证明或否定；即使某源不适合第二条链，第一条链已经覆盖对应范围。

结论仅覆盖本轮低 lambda、指定实际跨2|3的 W4 接口，不宣布整个拆12第三层类、全2+6或全G8，也不附加子类匹配下界。原分母允许非连续，构造的区间链属于其可行集；原八源、质量、自然对数 TOTAL、真实 T8 与第七层均保持。

本作者分工已完成并停止探索，等待主作者整合；不自行发起正式复核或其他用户聊天操作。
