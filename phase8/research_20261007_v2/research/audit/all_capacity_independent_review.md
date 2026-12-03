# 多项式曲率全容量上界：独立第二审查

日期：2026-10-07。已完整读取并逐式核查 `research/all_capacity/all_capacity_candidate.tex`。

冻结源码 SHA-256：`cec2bde31e6de238bc46bd8d480dfaaba16d3f4cc45b3108d81edd9722c76617`。

**结论：通过独立内部数学审查，未发现实质缺口或需修改的常数。** 该稿证明任意有限源数、任意正权重、任意后验位置、非负非零多项式曲率degree≤r（r≥1）下，同一全容量确定性层级的因子至多

\[
256r^2\left(2\log(64r^2)+\frac14\right).
\]

这是内部复核，不是外部同行评审、形式化证明或历史优先权认证。

## 1. Markov质量估计与两个方向

固定任意正长度区间[u,v]，令L=v−u，μ=∫g，M=maxg。非零非负多项式在任何正长度区间的积分都严格正。经典Markov导数界为2r²M/L。从maximizer至少向一侧有L/(4r²)长度可用，其上g≥M/2，故M≤8r²μ/L。集合|t−a|<L/(32r²)长度至多L/(16r²)，质量至多μ/2，补集贡献给∫|t−a|g≥Lμ/(64r²)。常数与边缘截断均成立。

两种有向散度分别是∫(v−t)g和∫(t−u)g。从相应kernel消失的端点量距离s，均可写B=∫₀ᴸs g̃(s)ds，同时A=h(v)−h(u)=∫₀ᴸ√g̃。变量反射不会改变次数、非负性、μ或M。因此

\[
L\mu/(64r^2)\le B\le L\mu,
\quad M\le512r^4B/L^2
\]

对两个方向均有效。没有默用Bregman对称性。

## 2. Endpoint cutoff与对数

取δ=L/(64r²)，r≥1保证0<δ<L。近端

\[
A_0^2\le\delta^2M\le B/8.
\]

远端使用√(s g̃)乘s^(−1/2)的Cauchy–Schwarz，给

\[
A_1^2\le B\log(L/\delta)=B\log(64r^2).
\]

由于(A₀+A₁)²≤2A₀²+2A₁²，得到

\[
A^2\le[1/4+2\log(64r^2)]B=K_rB.
\]

另一方面√g≥g/√M，故A²≥μ²/M≥Lμ/(8r²)。与B≤Lμ合用得B≤8r²A²。这里容易误倒不等号的两处在稿中均正确。

在x=y时两边为零；曲率即使有零点，A及所有必要区间量仍合法。没有对min g施加正下界，没有依赖位置间距或源质量。

## 3. Center最小化和同一个hierarchy

h连续严格递增，h([0,1])是闭区间，包含任意cell中h(x_i)的加权算术平均。于是

\[
\min_q\sum p_i|h(x_i)-h(q)|^2=V_h(C).
\]

Bregman centroid identity独立给Dφ(C)=min_qΣp_iBφ(x_i,q)。将点态两侧比较乘权重、对相同q域最小化，得到V_h(P)/K_r≤Dφ(P)≤8r²V_h(P)。未把h(m_C)当成变换后的均值。

应用已有weighted squared-distance factor32 theorem得到**一个**满足所有k的hierarchy。其后

\[
D_\varphi(H_k)\le8r^2V_h(H_k)
\le256r^2\operatorname{OPT}_{h,k}
\le256r^2K_r\operatorname{OPT}_{\varphi,k}
\]

逐k成立。未对每个k分别换树，所以确为all-capacity statement。权重可为任意正实数，不需有理数复制；整体权重不归一化也仅共同缩放成本。

## 4. 零OPT、随机模型、r=0

上述完全使用成本不等式，不除以OPT；若OPTφ,k=0，则也强制Dφ(Hk)=0。重复posterior造成的零成本情况因此覆盖。

随机flat denominator等于deterministic flat optimum，由独立随机函数表及conditional Jensen给出。确定性嵌套hierarchy本身是可行的所有容量随机degradation chain，故相同上界自动适用。这里无需证明所有stochastic最优可被确定性实现。

r=0且非零非负曲率意味着正常数，成本是平方距离成本的正常数倍，factor32直接适用。此特例避免在log或分母中代入r=0。

## 5. 引用与主张边界

新解析引理依赖经典Markov inequality，后续代数本次已独立重算。层次转移依赖v1的weighted Hilbert factor32结论；其加权augmentation代数在基线审计已直接检查，外部augmentation theorem本次未从头重证。文献代理另行核读Großwendt 2020 pp.29–32；不能据此声称已读Lin原文全文。

原始h坐标不是本轮新发现；新稿准确限定贡献为degree-uniform有向比较及层次推论。没有证明O(r²logr)最优，没有证明log必需，没有替换更好的two-capacity O(r²)上界，没有给高维推广或新的高效优化算法。

新weighted四点lower Ω(r²/log²r)也可扩成全容量四点hierarchy，因此其quadratic polynomial scale为背景约束；但无法据此抹掉上下界log差距，亦不得声称all-capacity Θ结论。

审查期间只读该稿，未改源；无需新增数值测试来重复上述可精确核算的短证明。
