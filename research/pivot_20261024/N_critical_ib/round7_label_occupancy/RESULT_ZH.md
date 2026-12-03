# N7：第七标签的必要概率质量及稳健阈值

2026-10-25。本批两个目标均闭合。固定 N6 模型和 a∈(0,1)，令 K=a(1-a)、kappa=(1-1/sqrt(2))/2，
\[
\varepsilon_R=\kappa R-\beta R^{3/2},\qquad
\kappa<\beta<2\kappa.
\]
pi7 是标签概率补零到七项后的最小项；至多六个正标签时 pi7=0。所有标签计费，允许新标签边缘变化。

## 精确自由值下的最小质量

记 s=phi^{-1}(R/2)，Delta6 为已接收的六标签精确自由 recourse 阈值。对充分小 R，
\[
\boxed{
\eta_*(R,\beta)
=\min_{\substack{I(Y;T)=F_\infty(R),\,|T|\le7\\
\operatorname{TV}\le\varepsilon_R}}\pi_7(T)
=\frac{1+s}{2s^2}\bigl(\Delta_6(R)-\varepsilon_R\bigr).
}
\]
最小值达到，且
\[
\boxed{\eta_*=\frac{\beta-\kappa}{2}\sqrt R+O(R).}
\]
结论对 beta 的任意窗口内紧子区间一致。

可达构造在六／七标签自由角点编码器之间调整同一个七槽概率向量。每个角的总质量保持 1/4，所以输入率精确为 R、输出精确为 F∞；TV 线性变化。新增槽质量恰为 eta_*，并已逐项证明其余六个权重不小于它。没有额外免费混合变量或旁路存储。

必要性是全局的。自由编码器若存在可合并的重复角／组标签并降至六态，则 TV 至少为 Delta6。其余情况恰有一个未拆分角与三个拆分角。把未拆分角和最小质量所在角配对，对全部六种位置／符号关系求界，统一得到
\[
\operatorname{TV}\ge
\Delta_6-\frac{2\pi_7s^2}{1+s}.
\]
由此证明上述最小值，未依赖某个候选构造的最优性，也未固定新标签边缘。

## 一般编码器的质量上限

设 G_cap 为附加 pi7<=rho sqrt(R) 后，最优输出与精确自由值 F∞ 的差，rho>=0。
\[
\boxed{
\begin{aligned}
0\le\rho<(\beta-\kappa)/2
&\quad\Longrightarrow\quad G_{\rm cap}=\Theta(R^3),\\
\rho>(\beta-\kappa)/2
&\quad\Longrightarrow\quad G_{\rm cap}=0
\quad\text{对充分小 }R.
\end{aligned}}
\]
在下侧还有保守显式界
\[
\liminf_{R\downarrow0}\frac{G_{\rm cap}}{R^3}
\ge\frac K{54}(\beta-\kappa-2\rho)^2.
\]
对 beta 位于窗口内紧子集、参数位于紧集且与使用阈值有固定正间隔的情形，以上两侧结论一致成立。未处理等号 rho=(beta-kappa)/2。

下侧证明覆盖任意后验和标签拆分。六态基线具有 pi7=0，先给 O(R^3) 上界。因此所有受限最优编码器都接近自由值。由于 pi7趋于零，N5 的已接收全局紧性和等号条件强制恰有六个正极限角／组标签，另至多一个消失标签；其后验可以非局部。

对全部标签赋予实际坐标符号，有精确恒等式
\[
z\sigma+\eta z\sigma\tau
=1+\eta\tau-4\mathbf1_{\{\tau=\eta,\ z\sigma=-1\}}.
\]
六个大标签的指示量为零，故错误符号模式的总质量至多为 pi7。N6 全局势证书直接控制所有标签的误差，包括非局部小后验，给出
\[
\boxed{
G\ge\frac{K(1+s)^2}{54}
\left[\Delta_6-\operatorname{TV}
-\frac{2\pi_7s^2}{1+s}\right]_+^2.
}
\]
该有限率不等式有明确的支撑符号前提；本批证明全局近优序列和所有受限最优编码器最终满足此前提，**没有**把它扩称为无条件适用于任意七态编码器的公式。组质量、实际权重、临界均值及输入率松弛均被保留。

## 交付与边界

完整证明见 [THEORY.md](THEORY.md)，输入边界见 [SOURCES_ZH.md](SOURCES_ZH.md)。三项独立解析检查及一次有限整合核查用于验证新结论。新增科学计算与训练成本 **0 秒**；无安装、付费、上传、联系用户聊天或 N1–N6 旧证书重跑。

未研究临界等号、最优损失系数或其他源。这里的概率质量不解释为计算成本、神经元激活或训练收益；没有认证外部原创性，旧全部数学核验及最终质量规模总成本义务仍保留。

## 唯一建议的下一问题

当一般质量上限 u_R 比精确阈值 eta_* 只低一个 o(sqrt(R)) 的差时，最优损失是否一致满足
\[
G_{\rm cap}\asymp R^2(\eta_*-u_R)^2?
\]
现有 witness 提供下界方向，但本批六态 O(R^3) 上界不足以匹配更小缺口。需要新的可达构造及统一范围论证；本批未开展。
