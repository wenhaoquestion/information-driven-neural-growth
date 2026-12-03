# v1 基线独立数学审计

审计日期：2026-10-07。对象为 `imports/v1/curvature_hierarchy_v1_source/` 的冻结导入；未修改导入文件、旧 Phase 1–7 或 v0。本文是本项目新增的一次独立内部审计，不是外部同行评审、形式化证明或新颖性认证。包内三份 `PASS/Approved` 文件作为待核对材料读取，其结论未作为证明前提。

## 审计结论和准确量词

**核心基线可成立：未发现使主定理失效的反例或证明缺口。** 本次从定义重建了 deterministic compatibility、spacing-uniform Poisson 上界、Chebyshev 下界、随机表下界及显式随机编码的完整链条。数值常数逐项重算；有限有理数和几何检查提供辅助证据，不能代替全称证明。

精确结论为：存在绝对常数 (c,C>0,r_0)，对每个整数 (r\ge r_0)，

\[
c\frac r{\log r}\le C_r^{\rm stoch}\le C_r^{\rm det}\le C\frac r{\log r}.
\]

上确界先允许选择非负、非零多项式曲率 (g=\varphi'')，其次数 **至多** (r)，再允许选择任意四个互异后验，源权重恰为 (1/4)。预算为 2 与 3，比较的是最优超额 Jensen distortion 比率。对每个选定的生成元和源，deterministic price 是对所有兼容层次取最小值；stochastic price 是对所有 (X\to Z_3\to Z_2) 取下确界。不存在 predictor 可观察的公共随机变量。

固定四点下界为 ((1/8,3/8,5/8,7/8))，但生成元随 (n) 改变，曲率次数 (r=4n)。该构造的两种价格分别渐近于 (r/(128\log r))、(r/(256\log r))。这不是任意固定生成元的发散定理，也没有决定两个最坏包络的最优常数或常数比。

## 1. 定义、正分母、随机平坦基准

`curvature_hierarchy.tex` 的定义和积分恒等式直接展开可得。非零非负多项式不可能在非空区间恒为零，故其二次原函数严格凸，即使曲率有孤立零点也成立。

四个互异后验保证 (\mathrm{OPT}_3>0)，因任意至多三格分区至少合并两个不同值，严格 Jensen 不等式使成本为正。反过来，四个输入若至多三个不同后验，可按后验分组，得到 (\mathrm{OPT}_3=0)。因此 envelope 中正分母条件等价于这里的互异限制，未隐含最小间距。

一个随机 encoder 可用独立于 (X) 的随机函数表 (U) 实现。塔式性质给

\[
E\varphi(E[x_X\mid Z])\le E\varphi(E[x_X\mid Z,U]),
\qquad D(Z)\ge E_U D(Z\mid U)\ge\mathrm{OPT}_k.
\]

故随机化不改善 flat denominator。揭示 (U) 仅用于下界证明；它既不进入输出预算，也未被加入可行策略。以上不等式方向正确。

## 2. 兼容最优解和所有 tie

固定有序 centers (a<b)，差值 (B_\varphi(x,a)-B_\varphi(x,b)) 对 (x) 仿射，斜率 (\varphi'(b)-\varphi'(a)>0)。取最近中心后再更新到算术平均值不增成本，因此存在连续区间型 flat optimizer。等中心可合并；对互异输入，若格数少于预算，拆分一个非单点格会严格降成本，所以最优解不会欠填。这里证明的是存在性，不是每个最优分区都连续。

记相邻 pair cost 为 (P_{12},P_{23},P_{34})。三格连续候选的成本即这三者，两格连续候选为 (T_{234},P_{12}+P_{34},T_{123})。对 hinge 逐点应用 Jensen 分解可得 triple kernel 支配每个 constituent pair kernel；相邻 pair kernel 的内部支集不交，从而

\[
T_{123}\ge P_{12}+P_{23},\qquad
T_{234}\ge P_{23}+P_{34}.
\]

若 outer pair (12) 最优，则唯一不兼容的连续 coarse split 为 (1\mid234)。其成本至少 (P_{23}+P_{34}\ge P_{12}+P_{34})，故可以选择兼容 coarse optimizer；右侧对称。若 middle pair (23) 最优但任一 triple split 也最优，也可兼容。因此 (R>1) 时必能采用 middle pair 与 outer-pair coarse split 的唯一冲突结构。遇到 ties 时上述弱不等式仍适用，未漏掉 degeneracy。

设 (q=P_{BC},Q=P_{AB}+P_{CD},T=T_{ABC})。两个可行 hierarchy 给

\[
R\le\frac{\min(P_{AB},P_{CD})}{q},\quad
R\le\frac{\min(T_{ABC},T_{BCD})}{Q}.
\]

这只是 **上界候选**，不要求排除非连续 hierarchy。故即使真正最优 hierarchy 是非连续的，不等式仍成立。推出

\[
q\le T/R^2,\qquad S=P_{AB}+q\le2T/R.
\]

实际还可取 (q\le T/(2R^2))，但不用这一增强不影响证明。

## 3. 三点 hull、曲率 kernel 和退化间距

将 ([A,C]) 仿射映到 ([-1,1])，令 (B=b)。应变换整个生成元 (\widetilde\varphi(t)=\varphi(x(t)))，使曲率乘以 Jacobian 平方。所有成本保持相同（另做正归一化也只共同缩放），次数和局部非负性保持。第四点 (D) 可映到 1 以外，但已进入 (q,Q,T) 的比较后，解析部分仅用 triple hull；无需假定多项式在更大实轴上非负。

原始源权重仍是 (1/4)，不可把 triple 改为三个 (1/3)。写 (w=1-|t|)，endpoint pair (AC) 的 kernel 恰为 (w/4)。Triple kernel 支配该 pair，并且在 hull 两端为零、各段斜率绝对值至多 (1/2)，所以

\[
w/4\le K_{ABC}\le w/2,\quad
2T\le\mu:=\int_{-1}^1wg\le4T.
\]

两 adjacent pair kernel 之和恰为 (\frac14\min(w,|t-b|))。这是等质量假设进入 sharp 上界的关键；任意质量下不能原样保留。

当 (R\ge4096)，取 (\epsilon=64/R\le1/64)，令 (I=\{|t-b|\le\epsilon w_b\})。在补集由 (w(t)\le w_b+|t-b|) 得

\[
\int_{I^c}wg\le\frac{4(1+\epsilon)}\epsilon S
\le\frac{1+\epsilon}{8}T\le T/4.
\]

因此 (I) 内至少有 (T) 的加权质量。连续性及其长度 (2\epsilon w_b) 给一点 (t_0\in I)，使 (w(t_0)g(t_0)\ge T/(2\epsilon w_b))。对

\[
F(\theta)=g(\cos\theta)\sin^4\theta,
\quad s=\sqrt{1-b^2},\quad h=\epsilon s,
\]

有 (F(\theta_0)\ge T/(4\epsilon))。这是 (w_b) 的精确抵消，不假定其远离零。由 (w_b\le s^2\le2w_b)，还得

\[
|\theta_0-\theta_b|\le2h,\qquad \sin\theta_0\le2s.
\]

所有间距趋零都是点态选取正 (s,h) 后推导相同绝对常数；无需在参数趋端点时交换任何极限或积分。

## 4. Poisson 平均：镜像、arc、常数

置 (a=1-h\ge63/64)，(d\nu=P_a(\theta-\theta_0)d\theta/(2\pi))。以圆周距离 (d\in[0,\pi]) 表示分母，

\[
P_a(u)=\frac{h(2-h)}{h^2+2a(1-\cos u)}
\le\frac{8h}{h^2+d^2}.
\]

函数 (|\sin\theta|) 在圆周上 1-Lipschitz，因此 **对两个中心** (\pm\theta_0) 都有 (\sin\theta\le2s+d)，进而

\[
P_a(\theta\pm\theta_0)\sin\theta
\le16s/h+4\le20/\epsilon.
\]

利用 (F) 偶性折半积分时必须保留两个 Poisson kernel。换元后，

\[
\frac{(1-t^2)^{3/2}}{w(t)}=(1+|t|)\sin\theta\le2\sin\theta
\]

给 (\int Fd\nu\le80\mu/(2\pi\epsilon)\le64T/\epsilon)。若错误地只保留一个镜像项，或者以无权 angular mass 替代这个量，就无法得到已声称的 spacing-uniform 证明；源码两处均正确。

取 (J=[\theta_b-5h,\theta_b-4h])。因为 (s\le\theta_b) 且 (5\epsilon<1)，该 arc 在 ((0,\pi))，无论 (b\to1) 还是 (b\to-1)。整段路径上 (\sin\theta\in[(1-5\epsilon)s,(1+5\epsilon)s])，积分给

\[
3\epsilon w_b\le3\epsilon s^2\le t-b
\le6\epsilon s^2\le12\epsilon w_b,
\quad 1-t\ge(1-12\epsilon)w_b\ge3\epsilon w_b.
\]

故 (BC) pair kernel 在 arc image 上至少 (3\epsilon w_b/4)，得到

\[
\int_JF\,d\theta\le64sq/(3\epsilon),\quad
\int_JF\,d\nu\le64q/(3\pi\epsilon^2)
\le T/(192\pi)\le T.
\]

又 (\left|\theta-\theta_0\right|\le7h)，Poisson 分母至多 (50h^2)、分子至少 (h)，因此

\[
\alpha=\nu(J)\ge1/(100\pi)=\alpha_0.
\]

156 个辅助 arc-point 检查覆盖 (b\) 距端点到 (10^{-15})、(\epsilon) 到 (10^{-8})；这是边界代数实现检验，不是替代上述解析证明。

## 5. Outer factor、单位圆零点与对数方向

(F) 是次数至多 (n=r+4) 的非负非零 trigonometric polynomial。需要选 **盘内无零点** 的 factor (p)，不是任意 spectral factor。对外部或单位圆根 (|\zeta|\ge1)，

\[
|az-\zeta|^2-a^2|z-\zeta|^2
=(1-a)[(1+a)|\zeta|^2-2a\Re(z\bar\zeta)]\ge0,
\quad |z|=1.
\]

乘各根得 (|p(az)|\ge a^{\deg p}|p(z)|\ge a^n|p(z)|)。因此

\[
\log F(\theta_0)+2n\log a\le\int\log Fd\nu.
\]

可独立构造 factor：令实际 trigonometric degree 为 (d)，把 (F) 乘 (z^d) 得 degree (2d)、常数项非零的 reciprocal-conjugate polynomial。非单位圆根成对 ((\zeta,1/\bar\zeta))；单位圆根的重数为偶数，因非负实解析边界函数只能偶阶消失。每对取外侧根、单位圆重数取一半，得到 degree (d) 的 (p_0)，其 modulus square 与 (F) 成正常数比。吸收常数即为所需 (p)。这也解释为什么不能留下零点 (z=0) 的 monomial 因子。

单位圆根的 (\log|e^{i\theta}-\zeta|) 为可积对数奇性。以 ((1+\eta)\zeta) 从外侧逼近，边界对数在 (L^1) 收敛；对当前固定内点，Poisson kernel 有界。逐因子取极限恢复 Poisson 等式，无 Jensen 零点修正项。参数趋端点时无需任何 uniform-(L^1) 极限，因为每个实例先固定再应用。

外部原文已另行直接打开核对：[Dritschel–Woerdeman, Introduction, p. 1](https://arxiv.org/pdf/math/0403099)。其 scalar statement 包含 degree bound 和盘内无零点选择；未要求单位圆也无零点。这里仅使用该经典 scalar fact，未依赖其 multivariate extension。

对 (J,J^c) 分别 Jensen，加二元 entropy 至多 (\log2)，

\[
\int\log Fd\nu\le\log(T/\epsilon)+\alpha\log\epsilon+\log128
\le\log(T/\epsilon)+\alpha_0\log\epsilon+\log128.
\]

最后一个方向利用 (\log\epsilon<0)。结合 peak 下界及 (-\log(1-h)\le2h\le2\epsilon)，得到源码的

\[
4(r+4)\epsilon\ge\frac1{100\pi}\log\frac1\epsilon-\log512.
\]

等价写为 (R\log(R/K)\le25600\pi(r+4))，(K=64\cdot512^{100\pi})。由 (R\le\sqrt{r+4}) 与其补集拆分，连同固定阈值吸收，推出绝对常数 (O(r/\log r))。这一 asymptotic extraction 正确。

## 6. Chebyshev lower family：次数、误差、全部格型

曲率 kernel 为

\[
p_{n,\epsilon}(s)=T_n\!\left(1+\frac{\epsilon^2-s^2}{16}\right)^2,
\qquad \kappa=p/Z,\quad |s|\le4.
\]

当 (\epsilon\le|s|\le4)，Chebyshev argument 在 ([\epsilon^2/16,1])，故 (p\le1)。当 (|s|\le\epsilon/2)，利用 (\operatorname{arcosh}(1+u)\ge\sqrt u) 以及 (\cosh v\ge e^v/2)，得到

\[
p\ge\tfrac14e^{(\sqrt3/4)n\epsilon},\quad
Z\ge\tfrac\epsilon4e^{(\sqrt3/4)n\epsilon}.
\]

后者中的 core 长度是 (\epsilon)，常数无遗漏。对 (H(t)=\int(t-s)_+\kappa(s)ds)，偶性和零均值给 (H(-t)=H(t)-t)。在 (|t|\ge\epsilon)，误差非负且至多

\[
\delta_{n,\epsilon}=32\epsilon^{-1}e^{-(\sqrt3/4)n\epsilon}.
\]

选 (\epsilon_n=16\log n/n)，有 (\delta_n=2n^{1-4\sqrt3}/\log n=o(\epsilon_n^3))，因为二者之比为 (n^{4-4\sqrt3}/(2048\log^4n)\to0)。从 (n\ge2) 起，首个满足论文 (\epsilon_n\le1/16) 的整数是 (1938)，对应 curvature degree (7752)。有限较小 (n) 不在这段下界定义适用范围，不能用其失败否定渐近定理。

在生成元实际区间 (z\in[-3/2,5/2])，两个 shifted hinge argument 始终严格位于 ((-4,4))。尽管截断密度在支集边界不光滑，这些边界从未被求导。每个 kernel polynomial 次数 (4n)，首项正，两移位求和不抵消；加 (8\epsilon_n^2>0) 确保严格正曲率。这里的次数是 curvature degree，generator degree 是 (4n+2)。

已从头枚举原始四点 ((-1,0,1,2)) 的所有非空 subset means：

\[
E=\{-1,-1/2,0,1/3,1/2,2/3,1,3/2,2\}.
\]

这些值距两个 hinge 至少 (\epsilon)，因此每个 deterministic partition 的误差至多 (4\delta_n)。没有用这个有限集合覆盖 arbitrary stochastic means。

将原始 (1/4) 权重计入，每种 cell 的准确成本是

\[
a=\epsilon/4+\epsilon^2/2,\quad s=\epsilon^2/2,
\quad b=t=(1-\epsilon)/4+2\epsilon^2,
\]
\[
q=(1-\epsilon)/2+(9/2)\epsilon^2,\quad
u=(1-\epsilon)/2+(14/3)\epsilon^2.
\]

所有 7 个 coarse partition、6 个 fine partition 和 18 个 nested pair 均已独立枚举。coarse 成本多重集为 (\{2a,2b,q+s,t,t,u,u\})，fine 为 (\{a,a,b,b,s,q\})。对 (0<\epsilon\le1/16) 的严格排序使 flat optima 唯一。只要 fine middle pair 被用，最低 coarse extension 是 (t)；其余 fine pair 至少 (a)。因此所有 deterministic hierarchy 的 ratio vector 被下面两种向量之一支配：

\[
(1,\alpha),\quad(\beta,1),\quad
\alpha=a/s,\quad\beta=t/(2a).
\]

近似多项式后反射对称保留，但 (b_n=t_n) 不必保留；证明仅需其严格间隙，误差 (o(\epsilon^3)) 足够。最终

\[
\rho_{\rm det,n}=\min(\alpha_n,\beta_n)\sim1/(2\epsilon_n).
\]

## 7. 任意随机链下界与显式随机链

分别取 fine encoder 与 coarsener 的独立随机函数表，条件于其联合变量后两个表示必为 nested deterministic maps。若预算欠填，可先把 fine 格拆到 3，保持每个子格在原 coarse 格内；再在 coarse 原为一格时把 3 个 fine 格分成 2 格，或保留原 2 格。成本两个坐标都不增加。

每个 exact deterministic hierarchy 的 ratio vector 至少一个上述 Pareto vector。可逐样本选择该被支配向量，取期望后得到同一个混合参数 (\lambda)。因此

\[
\rho_{\rm stoch,n}\ge
\min_{0\le\lambda\le1}\max\{\lambda+(1-\lambda)\beta_n,
\lambda\alpha_n+1-\lambda\}
=1+\frac{(\alpha_n-1)(\beta_n-1)}{\alpha_n+\beta_n-2}.
\]

把最小值和期望混淆会无效；源码使用向量凸组合，方向正确。这只是放松后的 lower bound，不声称公共随机混合能在原 cardinality budgets 内实现。

显式 stochastic channel 的 fine cell masses 为 (1/4,3/8,3/8)，means 为 (-1,1/3,5/3)；coarse masses 为 (5/8,3/8)，means 为 (-1/5,5/3)。所有这些 mean 都在已验证的 hinge 误差区外。直接有理数计算得到

\[
D_3=\epsilon/8+(2/3)\epsilon^2,\quad
D_2=1/8+\epsilon/2+(26/15)\epsilon^2.
\]

有些随机 mean 不在集合 (E)，但它们在这一步单独检查，故无漏项。分子、分母扰动后 ratio error 最坏 (O(\delta_n/\epsilon_n^3)=o(1))。两 ratio 的共同首项 (1/(4\epsilon_n)) 与 lower bound 匹配。

仿射送到固定 interior quartet，正曲率归一化，以及 proper loss 公式均直接复核。对称性给端点 generator 值相等，loss 非负；其两端最大值为 (\varphi'_n(1)=-\varphi'_n(0)\le1/2)。源分布与 binary target 联合 full support。最后选 (n=\lfloor r/4\rfloor) 把 subsequence lower bound 扩到每个足够大的 degree-at-most-(r) envelope。

## 8. 次要基线结论与外部依赖边界

全部主 TeX 已读取。固定生成元 finite-order-zero 的 local ratio/compactness、adjacent-interval 比较、monotone hinge-square feature map、endpoint subsequence 分类和 Markov 的两条 elementary 后续不等式已做桌面核查，未发现影响这些陈述的错误。它们不是 sharp 四点上下界所必需。

以下依赖区分记录：

| 组件 | 本次状态 | sharp 主定理是否依赖 |
|---|---|---|
| Scalar Bregman centroid / Jensen identities | 直接展开验证 | 是 |
| Contiguous flat optimum / compatible choices | 从仿射 assignment 和 kernel 重建 | 是 |
| Scalar outer Fejér–Riesz | 根配对独立重建；primary p.1 另行核读 | 是 |
| Poisson boundary-log identity | factorwise 重建，含单位圆根 | 是 |
| Chebyshev identity与 elementary tail estimate | 标准三角/双曲表示直接推导 | 是 |
| Phase 7 hinge gadget / random-table method | 使用来源归属，但全部必要公式在 v1 独立复核 | 是，其必要数学无需读取旧全文 |
| Classical Markov inequality | 视为经典引理，后续 mass estimate 重算；本审计未重证 Markov | 否，仅一般次数界 |
| Lin/Großwendt augmentation factor (4\gamma\delta) | 本审计未核原全文；加权 Hilbert 代数已检 | 否，影响 all-capacity 辅助结果 |
| Kroó–Szabados localization 原创归属 | 未独立查全文；实际所需估计已在本次重算 | 否，只是 attribution |
| 新颖性 / 外部同行评审 / 全文排版 | 未认证 | 否 |

## 9. 可复现实验、版本和数值稳定性

运行 `python3 research/audit/audit_checks.py`（在工作根运行）无需安装依赖。`audit_checks.json` 记录：

- 7 coarse、6 fine、18 nested hierarchy 的完整 combinatorial enumeration；4 个有理数 (\epsilon) 下参考下界所有 cell 和 stochastic channel 公式逐项精确相等。
- 19 个非负 polynomial curvatures、5 个 quartet，共 95 个 exact rational 实例；包含 interior curvature zeros、端点 gap (10^{-12})、middle gap (2\cdot10^{-12})。只有 1 例有真正 hierarchy conflict，价格 (7/6)；因此这些有限样本不能证明高 degree 的 extremal behavior。
- 156 个 endpoint arc-point 检查，最低 arc mass 约 (0.00740122)，大于所需 (1/(100\pi)\approx0.00318310)。
- 所有 assertion 通过。

v0 仅用于 diff：`fixed_quartet.tex` 完全同字节；主 TeX 从 `A polynomial kernel with small tail` 起至下一个 section 的 lower-construction body 也完全同字节，截取文本 SHA-256 为 `6b2e0bc9d7f7eba11ca7601896091b627e7420ab8592f3d1f9e086f6345a70f0`。

数值实现建议：高 degree 不展开 monomial 系数；Chebyshev 在 argument≤1 用 cosine，argument>1 用 log-cosh，再做 log normalization。直接对非负 Jensen curvature kernel 积分，避免很接近的 generator 值相减。计算 (s^2) 用 ((1-b)(1+b))，Poisson 分母用 (h^2+4a\sin^2(u/2))，保留 (h) 而不要从浮点 (1-a) 反算。很小角位移用三角差恒等式计算 (\cos(\theta_b-v)-b)。

显式常数 (\log K=1963.9863643566)，即 (K\approx10^{852.95})。因此现有 sharp proof 是真正的数学渐近界，但其具体常数不提供可行 degree 区间的定量 tightness。声称数值中必须已出现该上界的 logarithmic gain 属错误解读；源码本身未作此声称。

## 10. 冻结输入 SHA-256

| 文件 | SHA-256 |
|---|---|
| `curvature_hierarchy.tex` | `f4226f6e1d33599308e7b034780cd6de470c611d95feae19c80a2862b1edee6f` |
| `fixed_quartet.tex` | `da05b46bec298c4738473b04416ed2db247c4f0587cfc6f4f13abc4d38e9c8dd` |
| `uniform_log_upper.tex` | `b558e0e636c592432a5926dbbb2e3fdc46174bb5501fb44c579bd6688728c372` |
| `TECHNICAL_REVIEW_V1.md` | `8273dc3144795c4322408e41abf61aef06d6a7ad655ce195f550da348d97b3cc` |
| `SECOND_REVIEW_V1.md` | `50a020cb533f879c6c6cc7beb3738bbeccdf7370e3d9ddb3da43ebbcfad90554` |
| `FINAL_ASSEMBLY_REVIEW_V1.md` | `50f04a250aa69e4d1c7d6ca5e18db9f10b5ebaf1b97fe9dfefda6b54c73f7705` |
| `UNIFORM_LOG_BOUND_PROOF.md` | `f660d2ecd55e5e77eca9c8cbcfe5ff2f0dd54611246be32db996818624343644` |

这七个值由实际导入字节计算；三个 TeX 与原 assembly review 列值一致。PDF 未在本次审计重新编译或全页核对，不能把原 delivery record 的检查报告成这次重新执行。
