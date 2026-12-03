# M41 高第四层、所选右祖先：两个完整链消去未付的 R12

本稿是本轮有界解析作者稿，不是独立正式复核。科学数值、扫描、训练均为0。
仅使用 [冻结问题](QUESTION.md) 的原七源 TOTAL、原非连续 at-most 分母、
真实相邻价格和实际证书；以下没有改用商源分母。

## 1. 结论与记号

沿用
\[
v=U_6>0,\quad p=U_2/v,\quad u=U_3/v,\quad
\lambda=U_4/v,\quad \nu=U_5/v,\quad
b=\ell^{1/3},\quad c_0=2\log2.
\]
有 \(b\ge1,\ s\ge2,\ p\le2b^3,\ p\ge u\ge\lambda\ge\nu\ge1,\ H_0\le v\)。
实际 \(P_2=123|4567\)、\(P_3=1|23|4567\)、\(S_{34}\) 分别在
\(sU_2,sU_3,sv\) 内。

假设
\[
\lambda>2b,\qquad p\ge b^2,
\]
且 cheap34 的方向选择实际支付了
\[
C_R=12|34567,\qquad
\frac{R(C_R)}{sU_2}\le A_0=1+\frac{\ell}{c_0p}<2b,\qquad
R(C_R)\le svP,\quad P=p+\ell/c_0<3b^3.
\tag{1}
\]
则
\[
\boxed{\tau_7\le6sb.}
\tag{2}
\]
这不要求 \(R(12)\le sU_3\)，不使用额外实际第四、第五层形状，
不把任何测试预算作为旧定理的固定参数证书。

令实际比例
\[
k=\frac{R(12)}{sv}.
\tag{3}
\]
原父层只能给 \(k\le p\)，下文始终保留这个真实比例并按它分支。

## 2. 若 \(k/u\le b\)：右祖先的四聚合完整链

使用有序的四个聚合输入 \((34,5,6,7)\)。其完整输入风险
\[
I=R(34)+h_5+h_6+h_7\le\rho_{34}\le sv,
\]
且只有因为 (1) 已选中右祖先，才有父预算
\(R(34567)\le svP\)。

已接收四输入引理给同一兼容 \(T_2\to T_3\)，使
\[
R(T_2)\le4svP^{2/3},\qquad
R(T_3)\le3svP^{1/3}.
\]
它们始终保持34不拆开。完整原七源链为
\[
C_R\longrightarrow12|T_2
\longrightarrow1|2|T_2
\longrightarrow1|2|T_3
\longrightarrow S_{34}.
\tag{4}
\]
精确胞数依次为2、3、4、5、6。逐层价格除以 \(s\) 不超过
\[
\max\left\{
 A_0,\quad
 \frac{k+4P^{2/3}}{u},\quad
 \frac{1/s+4P^{2/3}}{\lambda},\quad
 \frac{1/s+3P^{1/3}}{\nu},\quad1
\right\}.
\tag{5}
\]
特别第三层实际保留了 \(k/u\)，没有替换为1。

由 \(u\ge\lambda>2b,\ P<3b^3,\ s\ge2,\nu\ge1\)，
\[
\begin{aligned}
\frac{k+4P^{2/3}}u
 &<\bigl(1+2\cdot3^{2/3}\bigr)b<6b,\\
\frac{1/s+4P^{2/3}}{\lambda}
 &<\bigl(\tfrac14+2\cdot3^{2/3}\bigr)b<5b,\\
\frac{1/s+3P^{1/3}}{\nu}
 &<\bigl(\tfrac12+3\cdot3^{1/3}\bigr)b<5b.
\end{aligned}
\tag{6}
\]
因此这同一完整链给 (2)。

## 3. 若 \(k/u>b\)：乘积支付23，换回原父链

本分支的真实正下因子为
\[
R(12)>sbu v.
\tag{7}
\]
同时 \(k\le p\) 给出
\[
u<\frac pb\le2b^2.
\tag{8}
\]

左123的三原子 TOTAL 乘积只按其真实 \(U_2\) 父预算使用：
\[
R(12)R(23)\le H_{123}R(123)\le spv^2.
\tag{9}
\]
把已知正下因子 (7) 代入 (9)，合法得到
\[
R(23)<\frac{p}{bu}\,v.
\]
于是实际末层风险
\[
a=\frac{\rho_{23}}{sv}
 =\frac{H_0+R(23)-h_2-h_3}{sv}
 \le\frac1s+\frac{R(23)}{sv}
 <\frac1s+\frac{p}{sbu}
 <\frac12+\frac b2\le b.
\tag{10}
\]
最后一步用 \(p\le2b^3,\ u>2b,\ s\ge2,\ b\ge1\)。
这里结论是显式 \(\rho_{23}\le sbv\)，没有声称固定 \(sv\) 廉价性，
也没有据此调用旧证书类定理。

现在对原四尾 \(4567\) 使用另一套同链 \(T_2^\circ\to T_3^\circ\)。
其四个输入是真实原子，完整输入 \(H_{4567}\le v\)，
父风险由本轮实际 \(P_3\) 支付 \(R(4567)\le suv\)。故
\[
R(T_2^\circ)\le4v s^{2/3}u^{2/3},\qquad
R(T_3^\circ)\le3v s^{1/3}u^{1/3}.
\]
构造独立而完整的原父链
\[
P_2\longrightarrow P_3
\longrightarrow1|23|T_2^\circ
\longrightarrow1|23|T_3^\circ
\longrightarrow S_{23}.
\tag{11}
\]
这是另一条完整2/3/4/5/6链，不从 (4) 拼接中间层。
其第三层由实际证书支付，第四层因细化 \(P_3\) 而至多 \(sU_3\)。
全链价格除以 \(s\) 因而不超过
\[
\max\left\{
1,\quad1,\quad
\frac u\lambda,\quad
\frac{a+3s^{-2/3}u^{1/3}}{\nu},\quad a
\right\}.
\tag{12}
\]
由 (8)、\(\lambda>2b\) 得 \(u/\lambda<b\)；
由 (8)、(10)、\(s\ge2,\nu\ge1\) 得
\[
\frac{a+3s^{-2/3}u^{1/3}}{\nu}
 < b+3\cdot2^{-1/3}b^{2/3}<4b.
\tag{13}
\]
故 (11) 实际给 \(\tau_7\le4sb\)，也证明 (2)。

这个分支的关键不是把 \(p/u\) 宣称有界，而是：真实 \(R(12)/(sU_3)>b\)
同时使 \(u<2b^2\) 和23的末层风险至多 \(sbv\)，恰好支付原父完整链。
左123在全过程只有原 \(U_2\) 预算。

## 4. 配套低 p 出口

若 \(\lambda>2b\) 但 \(p<b^2\)，不必选择方向祖先。
原123乘积给一个 \(e=12\) 或23，满足 \(d_e\le v\sqrt{sp}\)；
记 \(E_e\) 为123内保留e的二胞。沿用上节原四尾
\(T_2^\circ\to T_3^\circ\)，构造
\[
P_2\longrightarrow E_e|4567
\longrightarrow E_e|T_2^\circ
\longrightarrow E_e|T_3^\circ
\longrightarrow S_e.
\tag{14}
\]
实际 \(P_3\) 仅被用来支付右4567的 \(sU_3\)，不支付 \(E_e\)。
其逐层价格除以 \(s\) 至多
\[
\max\left\{
1,\quad
1+\frac{1/s+\sqrt{p/s}}u,\quad
\frac{1/s+\sqrt{p/s}+4s^{-1/3}u^{2/3}}{\lambda},\quad
\frac{1/s+\sqrt{p/s}+3s^{-2/3}u^{1/3}}{\nu},\quad
\frac1s+\sqrt{p/s}
\right\}\le5b.
\tag{15}
\]
例如第四层用 \(u<p<b^2,\lambda>2b\) 放宽为
\((1/2+b+4b^{4/3})/(2b)\le 11b/4\)；
第五层用 \(u^{1/3}<b^{2/3}\le b\) 放宽为
\(1/2+b+3b\le(9/2)b\)。第三和末层也不超过 \(5b\)。
因此高 \(\lambda\) 的低p部分不依赖所选祖先，成本保持 \(5sb\)。

## 5. 范围与风险记录

(2)只关闭高第四层、实际选中右祖先的分支；配套 (15)关闭高第四层的低p。
本稿不宣称单独覆盖所选左祖先或低第四层。

未采用的错误捷径是把 (5) 第三层中的 \(k/u\) 写成1，或按方向价格
\(A_0=O(b)\) 作为共同参数调用旧2+5定理，再额外乘一个b。
实际方法是比较 (4) 和 (11) 两条分别完整的链，使用真实原子乘积的一侧正因子，
在原 \(U_k\) 和原 \(s\) 下消去未支付项。所有构造允许端点、并列和零单胞熵；
只在明确正的 (7) 上做除法。科学计算成本为0。

