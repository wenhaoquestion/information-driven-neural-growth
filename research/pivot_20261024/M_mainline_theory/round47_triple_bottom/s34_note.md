# M47 作者稿：S34 剩余窗口由同一五输入完整链闭合

P09-M47-TRIPLE-BOTTOM；RESUME11；2026-10-27。
内部解析作者稿，非独立正式复核；本分工只写本文件。

在本轮实际末层为 S34 的全部证书类中，
\[
\boxed{\tau_8\le32s b,
\qquad b=[1+\log(1/\gamma)]^{1/3}.} \tag{1}
\]
其中真正尚未被已给出口覆盖的窗口有更直接的
\(\tau_8<7sb\) 完整链。
取原 \(s=2T_8\)，(1) 给本 S34 分支的
\(\tau_8/T_8\le64b\)；一般共同 s 版本保留因子
\(\tau_8/T_8\le32(s/T_8)b\)。
本稿不单独处理 S23 分支，也不声明整个 M45 或全 G8 闭合。

## 1. 原对象、已读入口与预算

使用本轮 [QUESTION](QUESTION.md) 的恰八个不可分原始原子、
\(m_i\ge\gamma>0\)、质量和1、有序二元后验、自然对数 Shannon TOTAL。
所有风险仍为原
\[
R(A)=M_Ah(x_A),\quad h_i=R(i),\quad H_0=\sum_i h_i,
\quad d_A=R(A)-\sum_{i\in A}h_i.
\]
原 \(U_2,\ldots,U_7\) 优化允许非连续胞的确定性 at-most 平坦分区；
\(v=U_7>0\)。构造的见证是原八原子上的一条实际精确
2/3/4/5/6/7 区间链，因此也属于这些原可行集合。
没有改变分母或引入商源分母。

共同 \(s\ge2T_8\ge2\) 支付实际
\[
P_2=12|345678,\qquad P_3=12|3|45678,
\qquad R(P_j)\le sU_j\quad(j=2,3), \tag{2}
\]
以及同一实际末边
\[
Q_6=1|234|5|6|7|8\longrightarrow
S_{34}=1|2|34|5|6|7|8,
\quad R(Q_6)\le sU_6,\quad\rho_{34}=R(S_{34})\le sv. \tag{3}
\]
只使用 \(\rho_{34}\le sv\)，没有假定 S23 廉价。

记
\[
(p,u,\lambda,\mu,\nu)=(U_2,U_3,U_4,U_5,U_6)/v.
\]
保留
\[
p\ge u\ge\lambda\ge\mu\ge\nu\ge1,\quad
H_0\le v,\quad p\le2b^3,\quad b\ge1. \tag{4}
\]
已读 M46 的
[COORDINATOR_ACCEPTANCE](../round46_singleton_bottom/COORDINATOR_ACCEPTANCE.md)、
[THEORY](../round46_singleton_bottom/THEORY.md)、
[NEXT_PAIR_BOTTOM_ENTRY](../round46_singleton_bottom/NEXT_PAIR_BOTTOM_ENTRY.md)、
[NEXT_TRIPLE_BOTTOM_ENTRY](../round46_singleton_bottom/NEXT_TRIPLE_BOTTOM_ENTRY.md)、
[NEXT_TRIPLE_BOTTOM_TRANSFERS](../round46_singleton_bottom/NEXT_TRIPLE_BOTTOM_TRANSFERS.md)，
M45 的 [NEXT_CROSSING_BOTTOM_ENTRY](../round45_two_six_tail/NEXT_CROSSING_BOTTOM_ENTRY.md)，
及 M44 的 [lower_and_obstruction_note](../round44_eight_atom_gap/lower_and_obstruction_note.md)。

以下三项是已给出口，不计作本稿新成果：

1. \(\lambda\le8b\) 或 \(u\le b^2\) 时，M45 已给 \(\tau_8\le8sb\)。
2. \(\nu\le p/b^2\) 时，原三胞实际末边的共同方向完整链给 \(\tau_8\le4sb\)。
3. 本 S34 支在 \(\nu\ge p^{1/4}\) 时，真实构造新的首两单胞6/7边，
   用明确共同 \(s'=4s\) 调用 M46，已有 \(\tau_8\le32sb\)。

因此本稿的新证明只需处理
\[
\lambda>8b,\qquad u>b^2,\qquad
\boxed{p/b^2<\nu<p^{1/4}.} \tag{5}
\]
既不从 M46 移入任何失败守卫，也不要求把新末边支付到固定4s内。

## 2. 新预算观察：窗口同时支付第五层，并压低第四层父尺度

(5) 的两端同时成立，直接给
\[
p/b^2<p^{1/4}
\quad\Longrightarrow\quad
\boxed{p^{3/4}<b^2.} \tag{6}
\]
这只是由真实本支未覆盖窗口推出的比例限制，没有作源实现性假设。
此外 \(p\ge u>b^2\) 与 \(\mu\ge\nu>p/b^2\) 给
\[
\boxed{\frac{\sqrt p}{\mu}
\le\frac{\sqrt p}{\nu}
<\frac{b^2}{\sqrt p}<b,} \tag{7}
\]
以及
\[
\boxed{\frac{p^{1/4}}\nu
<\frac{b^2}{p^{3/4}}<\sqrt b.} \tag{8}
\]
这些限制足以支付同一五输入层级的原 U4、U5、U6，
不必先将第六层降到常数倍的原 U6 再转入其他证书类。

## 3. 一个实际五输入层级，组成完整六层原链

在原右父345678内，把实际末层保留的34视为一个有序聚合输入，取
\[
E=(34,5,6,7,8).
\]
这里五个输入都是真实原子集，原质量保持，34不会在后续层级中拆开。
完整输入风险及父风险为
\[
I=R(34)+h_5+h_6+h_7+h_8
=\rho_{34}-h_1-h_2\le sv,
\qquad R(345678)\le spv. \tag{9}
\]
特别 I 只保证 \(I\le sv\)，没有替换成 v、H0 或仅取超额风险。

M44 已接收的五输入同链引理给同一个实际区间层级
\[
T_2\longrightarrow T_3\longrightarrow T_4\longrightarrow E,
\]
且
\[
\begin{aligned}
R(T_2)&\le6I^{1/4}R(345678)^{3/4}\le6sv p^{3/4},\\
R(T_3)&\le6I^{1/2}R(345678)^{1/2}\le6sv\sqrt p,\\
R(T_4)&\le3I^{3/4}R(345678)^{1/4}\le3sv p^{1/4}.
\end{aligned} \tag{10}
\]
每一式的 s 次幂之和为1，没有额外负 s 幂。
这是对五个实际输入调用五输入引理；没有把五个原子免费作为四个输入。

在该同一层级上构造
\[
\boxed{
P_2
\longrightarrow 12|T_2
\longrightarrow 1|2|T_2
\longrightarrow 1|2|T_3
\longrightarrow 1|2|T_4
\longrightarrow S_{34}.
} \tag{11}
\]
对应胞数依次为2、3、4、5、6、7。
第一步只将原345678细化为 T2；第二步只将12拆成1和2；
余下三步均使用同一个 T2→T3→T4→E。
因此没有拼接独立相邻见证，也没有在层间重新合并或回改标签。
新第三层不必等于给定 P3；P3 用于原比例入口 \(u>b^2\)，
而新第三层的风险由原 P2 的细化单调性支付。

## 4. 逐层原分母结算

第二层就是 P2，故价格/s 至多1。

第三层是 P2 的真实细化，因而
\[
\frac{R(12|T_2)}{sU_3}
\le\frac{R(P_2)}{sU_3}
\le\frac pu<2b, \tag{12}
\]
其中用 \(p\le2b^3,u>b^2\)，没有把 U2 当作 U3。

第四至第六层中，外侧两单胞的完整风险满足
\(h_1+h_2\le H_0\le v\)。由(10)，这三层的原价格/s 分别至多
\[
\frac{1/s+6p^{3/4}}\lambda,
\qquad\frac{1/s+6\sqrt p}\mu,
\qquad\frac{1/s+3p^{1/4}}\nu. \tag{13}
\]
现在对同一条完整链同时应用(5)—(8)：
\[
\begin{aligned}
\frac{R(1|2|T_2)}{sU_4}
&\le\frac{1/s+6p^{3/4}}\lambda
<\frac{1/2+6b^2}{8b}
=\frac1{16b}+\frac34b
\le\frac{13}{16}b<b,\\
\frac{R(1|2|T_3)}{sU_5}
&\le\frac{1/s+6\sqrt p}\mu
<\frac12+6b
\le\frac{13}{2}b<7b,\\
\frac{R(1|2|T_4)}{sU_6}
&\le\frac{1/s+3p^{1/4}}\nu
<\frac12+3\sqrt b
\le\frac72b<4b.
\end{aligned} \tag{14}
\]
此处 \(\mu,\nu\ge1\) 用于基线项，\(b\ge1\) 用于最后放宽。
第七层就是原实际 S34，其价格/s 至多1。

因此(11)各层价格/s 同时被
\[
(1,\ 2b,\ b,\ 7b,\ 4b,\ 1)
\]
严格或非严格地控制，得到新窗口结论
\[
\boxed{\tau_8<7sb\quad\text{在(5)中。}} \tag{15}
\]

## 5. 与既有出口合并及结论边界

先由已给 M45 处理低 \(\lambda\) 或低 u；其余满足高比例前提。
随后 \(\nu\le p/b^2\) 用已给方向完整链，
\(\nu\ge p^{1/4}\) 用已给真实末边共同4s转移。
若两者都不成立，则恰为(5)，由本稿的单条完整链(11)处理。
三个集合允许重叠，且无边界遗漏。
取这些分别完整见证的最大常数32，证明(1)。

高 \(\nu\) 分支调用 M46 时依旧先实际构造
\(Q'_6=1|2|T_4\to S_{34}\)，并验证
\[
R(Q'_6)/(sU_6)\le(1/s+3p^{1/4})/\nu<4.
\]
原 P2、P3 和新边均在同一个明确 \(s'=4s\) 下成立，才调用 M46。
本稿的新窗口分支则直接支付(11)的全部原层，完全不调用 M46 的
k、nu、lambda 失败必要性，也没有用测试阈值7s作为新固定 s 证书。

此稿只闭合原三胞末边以 S34 收尾的分支；没有给该子类匹配下界，
没有重新运行 M37 旧压力族、声称新成员性或给出更快合法源。
P2/P3 的证书、原八原子、原质量下限、全部原 Uk、真实 T8 均保持。
允许端点、后验并列和零单胞熵；所有分母正性来自原 \(U_7>0\)。

## 6. 尝试记录、旧范围及成本

早期观察仅看到(13)的第六项可在剩余窗口支付，第四、第五项暂未消除。
继续同时使用窗口的上下端与 \(\mu\ge\nu\)，得到(6)—(8)，
于是同一完整链全部结算。该中间未完成推导不是反例，也不计作已完成失败轮次。
本稿的新内容是剩余窗口的同链预算闭合；方向出口和共同4s转移均保持为已给输入。

依据已读 M44 原范围对照：Phase4 的随机平坦等价和稀有标签回改、
Phase7 的连续记忆维数与可变损失 excess、Phase9 的曲率阶与精确 refit、
Phase10 的最后两层及补点例、structural_recourse 的添加删除与暂驻宽度，
以及 N4 随机 IB 的 TV 标签修改预算，均不替代本稿的固定 Shannon TOTAL
确定性不可逆六层问题。本稿没有引入免费标签回改、随机链、额外原子或可变损失。
有限分区理论不证明神经网络训练优势。

旧全部数学最终核验、外部原创性、实际网络质量／规模／总成本义务继续保留。
本稿是作者交付，正式关键复核及协调接收另由根协调安排。
科学数值秒数、批次、模拟、扫描、训练、科学数值内存、安装、付费、上传均0。
文档读取、写入和链接检查是行政操作；未改控制、旧稿、正式复核或数据，
未创建或联系用户聊天。
