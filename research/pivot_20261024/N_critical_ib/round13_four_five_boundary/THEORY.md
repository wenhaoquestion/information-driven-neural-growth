# 四/五标签临界带的统一有限率损失

P09-N13-FOUR-FIVE-BOUNDARY · 2026-10-25 · 信息量使用自然对数。

## 1. 模型、输入与主定理

令 \(X=(X_1,X_2)\) 为两个独立均匀符号，\(Y\) 由相关参数为 \(\sqrt a\) 的两个独立 BSC 产生，固定 \(0<a<1\)。定义
\[
K=a(1-a),\qquad
\phi(t)=\frac{1+t}{2}\log(1+t)+\frac{1-t}{2}\log(1-t),
\qquad f_a(r)=\phi(\sqrt a\,\phi^{-1}(r)),
\]
\[
s=\phi^{-1}(R/2),\qquad s_0=\phi^{-1}(R/4),\qquad
F_\infty(R)=2f_a(R/2).
\tag{1}
\]
逆函数取非负支。旧联合律保持为
\[
P_0(Z=z\mid X=x)=\frac{1+zs_0x_1}{2}.
\tag{2}
\]
编码器满足 \(Y-X-T\)、\(I(X;T)\le R\)，并以确定性映射 \(Z'=g(T)\in\{-1,1\}\) 恢复标签。全部实际 \(T\) 标签都计入 \(|\mathcal T|\le m\)，没有免费旧标签侧信息。约束为
\[
D_T=d_{\rm TV}(P_{X,Z'},P_0)\le\varepsilon.
\tag{3}
\]
新 \(Z'\) 边缘不固定，也不加标签质量帽。\(H_m(R,\varepsilon)\) 表示此全局可行类的最大 \(I(Y;T)\)，\(G_4=F_\infty-H_4\)。以下在新律下将 \(Z'\) 简记为 \(z\)。

只引用两项已接收输入，不重证旧结果：

1. [N4，Theorem A](../round4_recourse/THEORY.md)：在一个共同小率范围内，自由值的精确阈值为
   \[
   \Delta_4=\frac{s-s_0}{2},\qquad
   \Delta_5=\Delta_4-\frac{s(s-s_0)}{2(1+s)^2}.
   \tag{4}
   \]
   因而在 \(\varepsilon\ge\Delta_5\) 时 \(H_5=F_\infty\)。N4 的条件二元耦合也保证此联合 TV 是从实际旧 \((X,Z)\) 出发所需的最小改标签概率，不需要免费保存旧标签。
2. [N6，式 (10)–(17)](../round6_boundary_window/THEORY.md)：对整个后验单纯形成立的精确势与率松弛恒等式，详见下节。

**主定理。** 对每个固定 \(a\in(0,1)\)，存在 \(R_0(a)>0\)，使所有 \(0<R\le R_0(a)\) 及所有
\[
\Delta_5(R)\le\varepsilon\le\Delta_4(R),\qquad
d=\Delta_4(R)-\varepsilon
\tag{5}
\]
同时满足
\[
\boxed{\frac K6\,s^2d^2
\ \le\ G_4(R,\varepsilon)=H_5(R,\varepsilon)-H_4(R,\varepsilon)
\ \le\ 8K\,s^2d^2.}
\tag{6}
\]
这里 \(R_0\) 不依赖 \(\varepsilon\)、\(d\) 或其随 \(R\) 变化的速度。特别地，任意小的正缺口都有严格的五标签信息收益；在 \(d=0\) 端点，损失精确为零。常数只作为充分界，不主张最优。

证明还给出一个仅针对全局优化器的结构结论：在同一小率范围内，任意四标签优化器均恰有四个正质量标签；其实际后验符号四角各占一个标签，质量为 \(1/4+O(s)\)，且恢复映射等于第一后验系数的符号。这个结论不施加于任意可行四态编码器，也不声称优化器的四个权重精确相等或新标签边缘精确平衡。

## 2. 全局最大值达到与精确势接口

先将标签补零至 \(m\) 个。对每个固定 \(g\in\{-1,1\}^m\)，条件概率数组 \(Q(t\mid x)\) 属于有限维紧单纯形的乘积。有限字母表上的互信息和 TV 连续，故率与 TV 约束给出闭集。恢复映射只有有限种，取其有限并仍为紧集。可行集非空：原旧二标签编码器有 \(D_T=0\) 及 \(I(X;T)=\phi(s_0)=R/4\)。因此 \(m=4,5\) 的最大值都达到。用条件概率数组证明紧性，避免在零权重处定义后验的困难。

固定任意一个四标签全局优化器；删除零概率标签后，记
\[
w_i=P(T=i)>0,\qquad
\frac{q_i(x)}{p(x)}=1+\alpha_i x_1+b_i x_2+\gamma_i x_1x_2,
\qquad p(x)=\tfrac14.
\tag{7}
\]
以下 \(\mathbb E\) 对实际标签权重 \(w_i\) 取平均。源重心精确给出
\[
\mathbb E\alpha=\mathbb E b=\mathbb E\gamma=0.
\tag{8}
\]

N6 定义
\[
\lambda_s=f_a'(R/2)
=\frac{\sqrt a\,\operatorname{atanh}(\sqrt a\,s)}
        {\operatorname{atanh}s},
\]
\[
\mathcal P_s(q)=\lambda_sD(q\Vert p)-D(qW\Vert p)
                 -[\lambda_sR-F_\infty(R)],
\qquad
S_s(q)=(\alpha^2-s^2)^2+(b^2-s^2)^2+(\gamma-\alpha b)^2.
\tag{9}
\]
其中 \(p\) 也是均匀输出律。对所有后验，包括边界或远离均匀律的后验，充分小的 \(R\) 下有
\[
\mathcal P_s(q)\ge\frac K{24}S_s(q).
\tag{10}
\]
对任意可行编码器，令 \(J=I(X;T)\)，其真实损失满足
\[
G=F_\infty(R)-I(Y;T)
  =\lambda_s(R-J)+\mathbb E\mathcal P_s(q)
  \ge\frac K{24}\mathbb E S_s(q).
\tag{11}
\]
这里率松弛项非负，未假定优化器用满输入率。整个后续局部化由此全局证书导出，不先假定后验局部。

TV 对任意有界 \(F(X,z)\) 给出
\[
|\mathbb E_{\rm new}F-\mathbb E_0F|
\le2D_T\|F\|_\infty.
\tag{12}
\]
特别地，由旧律的 \(\mathbb E_0z=0\)、\(\mathbb E_0zX_1=s_0\)，
\[
|\mathbb Ez|\le2\varepsilon,\qquad
|\mathbb Ez\alpha-s_0|\le2\varepsilon.
\tag{13}
\]
这些等式和不等式允许新边缘变化。

## 3. 精确四态构造：上界始终保留 \(d^2\)

整个带内，
\[
0\le d\le D_s:=\Delta_4-\Delta_5
=\frac{s(s-s_0)}{2(1+s)^2}\le\frac{s^2}{2}.
\tag{14}
\]
取
\[
t_1=s-2d=s_0+2\varepsilon,\qquad
\phi(t_2)=R-\phi(t_1).
\tag{15}
\]
因为 \(2D_s<s-s_0\)，有 \(t_1>s_0\)；当 \(s\le1/2\) 时还满足
\[
\frac s2\le s-s^2\le t_1\le s\le t_2
\le\phi^{-1}(R)<1
\tag{16}
\]
（选择 \(R<\log2\)）。令四个实际标签为 \((\sigma,\tau)\in\{-1,1\}^2\)，各自权重 \(1/4\)，后验及恢复映射为
\[
\frac{q_{\sigma\tau}(x)}{p(x)}
=(1+\sigma t_1x_1)(1+\tau t_2x_2),\qquad
g(\sigma,\tau)=\sigma.
\tag{17}
\]
每个后验严格为正且归一，四后验的等权平均为 \(p\)。于是
\[
Q(T=(\sigma,\tau)\mid X=x)
=\tfrac14(1+\sigma t_1x_1)(1+\tau t_2x_2)
\tag{18}
\]
是有效条件概率数组，四个实际标签的边缘都为 \(1/4\)。没有增加辅助标签。

乘积后验和乘积 BSC 直接给出
\[
I(X;T)=\phi(t_1)+\phi(t_2)=R,\qquad
I(Y;T)=\phi(\sqrt a\,t_1)+\phi(\sqrt a\,t_2).
\tag{19}
\]
恢复条件均值为 \(\mathbb E[z\mid X=x]=t_1x_1\)。因此联合 TV 精确为
\[
D_T=\frac12\mathbb E_X|(t_1-s_0)X_1|
   =\frac{t_1-s_0}{2}=\varepsilon.
\tag{20}
\]

为控制损失，记
\[
r=\phi(s)=R/2,\qquad
h=\phi(s)-\phi(s-2d)\ge0.
\tag{21}
\]
输入两坐标的率分别为 \(r-h,r+h\)，均在 \([0,R]\) 内。\(f_a\) 在零点右侧解析；具体地，令 \(\psi(v)=\phi(\sqrt v)=v/2+v^2/12+\cdots\)，则局部
\[
f_a(r)=\psi(a\psi^{-1}(r))
      =ar-\frac K3r^2+O_a(r^3),\qquad f_a''(0)=-\frac{2K}{3}.
\tag{22}
\]
因此存在 \(r_*(a)>0\)，使在 \(0\le u\le r_*(a)\) 上
\[
\frac K3\le-f_a''(u)\le K.
\tag{23}
\]
这里 Taylor 展开仅用于取得一个固定导数邻域，随后全部损失界均用精确积分。

由 \(\phi'(t)=\operatorname{atanh}t\)，式 (16) 及 \(s\le1/2\)，
\[
sd\le h
=\int_{s-2d}^{s}\operatorname{atanh}t\,dt
\le2d\,\operatorname{atanh}s
\le\frac{2sd}{1-s^2}
\le\frac83sd.
\tag{24}
\]
取 \(R\le r_*(a)\)。精确的中心二阶差分为
\[
\begin{aligned}
G_{\rm prod}
&=2f_a(r)-f_a(r-h)-f_a(r+h)\\
&=-\int_0^h(h-v)\,[f_a''(r-v)+f_a''(r+v)]\,dv\\
&\le Kh^2
\le\frac{64K}{9}s^2d^2
\le8K s^2d^2.
\end{aligned}
\tag{25}
\]
全局最优损失不大于可行构造的损失，故
\[
0\le G_4\le8K s^2d^2\le2K s^6.
\tag{26}
\]
式 (25)–(26) 没有加性余项。\(d=0\) 时 \(h=0,t_1=t_2=s\)，构造精确达到自由值。

## 4. 优化器的实际四角占用：统一排除少标签与消失标签

令 \(L=\sqrt{48}\)。将全带基准 (26) 代入精确势 (11)，对任意全局优化器都有
\[
\mathbb E S_s(q)\le48s^6=L^2s^6.
\tag{27}
\]
定义实际符号 \(\sigma=\operatorname{sgn}\alpha,\tau=\operatorname{sgn}b\)，在零点固定取 \(+1\)。点态成立
\[
|\alpha-s\sigma|
=\big||\alpha|-s\big|
\le\frac{|\alpha^2-s^2|}{s},
\qquad
|b-s\tau|\le\frac{|b^2-s^2|}{s}.
\tag{28}
\]
又因 \(|\alpha||b|\) 介于 \(\alpha^2\) 与 \(b^2\) 之间，
\[
|\gamma-s^2\sigma\tau|
\le|\gamma-\alpha b|
  +|\alpha^2-s^2|+|b^2-s^2|.
\tag{29}
\]
若某系数为零，仍有 \(\alpha b=\sigma\tau|\alpha||b|\)，故 (28)–(29) 无零点例外。

Cauchy–Schwarz、(27) 和源重心 (8) 给出
\[
\mathbb E|\alpha-s\sigma|\le Ls^2,\qquad
\mathbb E|b-s\tau|\le Ls^2,
\qquad
\mathbb E|\gamma-s^2\sigma\tau|\le3Ls^3,
\tag{30}
\]
\[
|\mathbb E\sigma|\le Ls,\qquad
|\mathbb E\tau|\le Ls,\qquad
|\mathbb E\sigma\tau|\le3Ls.
\tag{31}
\]
这里完全使用实际后验符号；没有把任意后验先投影成一个假定四态族。

记
\[
p_{uv}=P(\sigma=u,\tau=v)
=\frac{1+u\mathbb E\sigma+v\mathbb E\tau
+uv\mathbb E\sigma\tau}{4}.
\]
则统一有
\[
\left|p_{uv}-\frac14\right|\le\frac{5L}{4}s,\qquad
T_s:=\sum_{u,v}\left|p_{uv}-\frac14\right|\le5Ls.
\tag{32}
\]
选择共同的小率范围使 \((5L/4)s<1/8\)，每角质量均至少 \(1/8\)。每个实际标签只能占据一个实际符号角；四角都正且实际标签至多四个，因此恰有四个实际标签，每角恰一个，且各标签质量至少 \(1/8\)。这同时处理零概率补齐标签、原本少于四个标签的可能性以及随 \(R\) 消失的标签。无须对近最优序列另取极限，因为全局最优已达到。

## 5. 允许新边缘变化时，恢复配置仍被唯一选定

每角只有一个实际标签，所以其确定性恢复值可记为 \(z_{uv}\in\{-1,1\}\)。由 (13)、\(\varepsilon\le\Delta_4\) 及 (32)，
\[
\left|\frac14\sum_{u,v}z_{uv}\right|
\le|\mathbb Ez|+T_s
\le2\varepsilon+5Ls
\le(1+5L)s.
\tag{33}
\]
左侧的可能值只有 \(0,1/2,1\)。取共同小率使右侧小于 \(1/2\)，则四个配置值恰有两个 \(+1\)、两个 \(-1\)。

这是四角配置的计数平衡；实际概率加权的 \(\mathbb Ez\) 仍可非零。未把新边缘约束成 \(1/2\)。

六种平衡配置为
\[
z=\sigma,\ -\sigma,\ \tau,\ -\tau,\ \sigma\tau,\ -\sigma\tau.
\tag{34}
\]
其中除 \(z=\sigma\) 外，所有配置在均匀四角下的 \(z\sigma\) 平均都不大于零。因此若配置不是 \(z=\sigma\)，利用 (30)、(32)，有
\[
\begin{aligned}
\mathbb Ez\alpha
&=s\mathbb Ez\sigma+\mathbb E[z(\alpha-s\sigma)]\\
&\le sT_s+Ls^2
\le6Ls^2.
\end{aligned}
\tag{35}
\]
然而 TV 的 \(zX_1\) 测试同时要求
\[
\mathbb Ez\alpha\ge s_0-2\varepsilon
\ge2s_0-s.
\tag{36}
\]
因为 \(s_0/s\to1/\sqrt2\)，令 \(\chi=\sqrt2-1>0\)，共同缩小小率范围后
\[
2s_0-s\ge\frac{\chi}{2}s,\qquad
6Ls<\frac{\chi}{2}.
\tag{37}
\]
式 (35) 与 (36) 矛盾。故每一个全局优化器都满足精确的实际标签配置
\[
\boxed{z=\sigma=\operatorname{sgn}\alpha.}
\tag{38}
\]
这一选择只依赖全带最大基准 \(2Ks^6\)；从未除以 \(d\)，也未要求 \(d\) 有任何正下界。

## 6. 精确下界、共同阈值与零端点

现在在实际优化器上应用 (13) 的另一侧。由 (38)，
\[
\mathbb E|\alpha|=\mathbb Ez\alpha
\le s_0+2\varepsilon=s-2d.
\tag{39}
\]
点态恒等式与三角不等式给出
\[
\begin{aligned}
\mathbb E|\alpha^2-s^2|
&=\mathbb E[(|\alpha|+s)\,\big||\alpha|-s\big|]\\
&\ge s\,\mathbb E\big||\alpha|-s\big|\\
&\ge s\,|\mathbb E|\alpha|-s|
\ge2sd.
\end{aligned}
\tag{40}
\]
再次使用 Cauchy–Schwarz，
\[
\mathbb E(\alpha^2-s^2)^2\ge4s^2d^2.
\tag{41}
\]
于是精确势 (11) 给出
\[
G_4\ge\frac K{24}\mathbb E(\alpha^2-s^2)^2
\ge\frac K6s^2d^2.
\tag{42}
\]
与 (26) 合并得到 (6)。

为明确统一量词，选取一个 \(R_0(a)>0\)，使所有 \(0<R\le R_0(a)\) 同时处于以下范围：

- N4 的两项精确阈值、N6 的全单纯形势均有效；
- \(R\le r_*(a)\)、\(R<\log2\)、\(s\le1/2\)；
- \((5L/4)s<1/8\)、\((1+5L)s<1/2\)；
- \(2s_0/s-1\ge\chi/2\)、\(6Ls<\chi/2\)。

这样的正 \(R_0\) 存在，因为 \(s\to0\)、\(s_0/s\to1/\sqrt2\)。没有一项依赖 \(d\) 或 \(\varepsilon\)。式 (39)–(42) 为无加性余项的精确链，因此即使 \(d\) 比任意指定的 \(R\) 幂更快趋零，下界仍成立。在 \(d=0\) 时，非负性和第 3 节的自由四态构造给出 \(G_4=0\)；没有使用含 \(1/d\) 的论证。

最后，\(H_5=F_\infty\) 直接来自已接收的 N4 阈值，故定理中 \(G_4=H_5-H_4\) 的等号不作为新的五态可达发现。

## 7. 同一定理的 \(R^3\) 窗口推论

令
\[
\mu=\frac1{\sqrt2},\qquad \kappa=\frac{1-\mu}{2},\qquad
\varepsilon_\beta(R)=\kappa\sqrt R-\beta R.
\tag{43}
\]
固定任意紧区间 \(B=[\beta_-,\beta_+]\subset(0,\kappa)\)。由 \(\phi\) 在零点的展开，
\[
s=\sqrt R+O(R^{3/2}),\qquad
s_0=\mu\sqrt R+O(R^{3/2}),
\]
\[
\Delta_4=\kappa\sqrt R+O(R^{3/2}),\qquad
\Delta_4-\Delta_5=\kappa R+O(R^{3/2}).
\tag{44}
\]
所以在一个可依赖 \(a,B\) 但不依赖 \(\beta\in B\) 的小率范围内，
\[
\Delta_5\le\varepsilon_\beta\le\Delta_4,\qquad
d_\beta=\Delta_4-\varepsilon_\beta
=\beta R+O(R^{3/2}),
\tag{45}
\]
\[
\sup_{\beta\in B}
\left|\frac{s^2d_\beta^2}{\beta^2R^3}-1\right|\longrightarrow0.
\tag{46}
\]
代入已经证明的精确有限率定理，
\[
\boxed{H_5(R,\varepsilon_\beta)-H_4(R,\varepsilon_\beta)
=\Theta_{a,B}(R^3),\qquad \beta\in B,}
\tag{47}
\]
其中上下界对 \(B\) 一致。更明确地，对任意固定 \(0<\eta<1\)，足够小时同时有
\[
\frac K6(1-\eta)\beta^2R^3
\le H_5-H_4
\le8K(1+\eta)\beta^2R^3.
\tag{48}
\]
该推论直接来自 (6)，没有把 N12 的固定 \(\lambda\) 渐近余项用于移动参数。

## 8. 结论边界与一个后续问题

新结果是整个精确四/五阈值带上的统一有限率损失律，并包含任意小缺口和零端点。全局性来自最优达到、全单纯形精确势和实际符号占用，不来自四态对称族的局部最优性。允许新边缘变化、未用满输入率和零质量补齐标签均已纳入证明。

本批仅用解析推导和一次有界独立整合核查；科学数值、算术实验、优化或训练脚本运行成本为 0 秒。没有重审 N1–N12、安装、付费或上传。连续性与紧性、Taylor 积分余项、TV 对偶和 Cauchy–Schwarz 是经典工具，来源边界见 [SOURCES_ZH.md](SOURCES_ZH.md)。内部核查不认证外部原创性，也不将有限标签的信息收益等同于神经元训练或计算优势；旧的全部数学核验和最终质量规模总成本义务仍保留。

唯一后续建议：确定 \(G_4/[s^2(\Delta_4-\varepsilon)^2]\) 在全带正缺口上的锐渐近常数，并判断本稿的四态乘积构造是否统一渐近最优。本批未开展该问题。
