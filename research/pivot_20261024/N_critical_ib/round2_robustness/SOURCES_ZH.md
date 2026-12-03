# N2：标量 BSC 与乘积信息分配的来源

2026-10-25。已读 [CONTINUE10_BOUNDARIES_ZH.md](../../CONTINUE10_BOUNDARIES_ZH.md)、本目录 [DISPATCH.json](DISPATCH.json) 和 [N1 来源笔记](../SOURCES_ZH.md)。本轮只做定向文献核验，没有运行数值、算术或训练程序；不扩展三态精确优化。

## 均匀标量 BSC：经典精确解

实际核对 **Agmon，arXiv:2306.09790v2**（版本标识 2023-07-25），附录 E 式(128)–(130)及其前后文字。模型是均匀二元源 X、BSC 翻转概率 ε∈(0,1/2)，并允许任意随机表示 T。对**每个** r∈[0,log 2]，全局 IB 曲线是

$$
f_\varepsilon(r)=\log 2-h\!\left(\varepsilon*h^{-1}(\log 2-r)\right),
\qquad \varepsilon*d=\varepsilon(1-d)+(1-\varepsilon)d.
$$

其中 h 的对数底数与信息单位一致，逆函数取 [0,1/2] 分支。独立噪声构造 T=X⊕V、V∼Bernoulli(d)、d=h⁻¹(log 2−r) 精确满足预算，并以至多两个表示状态达到此全局值。此处是精确最优曲线，不只是平稳解或低率分支。[作者原文附录 E](https://arxiv.org/html/2306.09790v2#A5)

Agmon 明确将该结论归于 **Wyner–Ziv（1973）的 Mrs. Gerber 引理**（Corollary 4、Theorem 1），并沿用 **Witsenhausen–Wyner（1975）§IV.A**；式(130)给临界 β 为 (1−2ε)⁻²。因此 N2 使用这条标量曲线须作为经典工具归因，不能以 N2 名义重新宣称发现。[附录 E 的归因与公式](https://arxiv.org/html/2306.09790v2#A5)

访问范围：Agmon 的 PMC 入口本轮出现浏览器验证，改读作者 arXiv 全文；只读附录 E 的上述范围。Wyner–Ziv 原 IEEE 全文在 N1 已遇验证阻挡，本轮未重新尝试；1975 原稿未在本轮获取。对两篇原始文献的具体定位以上述已读作者论文为依据，不冒称亲读原稿。

## 独立乘积：全曲线张量化与资源分配的边界

核对 **Polyanskiy–Wu 作者公开书稿**《Information Theory: From Coding to Learning》，PDF 页眉版本 2024-08-16：Definition 16.5、Example 16.1（印刷页325–326），Exercise III.32（页338），以及 Theorem 11.17 的陈述与单字母化证明附近（页227–228）。书稿由作者主页提供，属于经典工具的作者教材呈现，不据此认领其首创。[作者书稿](https://people.lids.mit.edu/yp/homepage/data/itbook-export.pdf)

Definition 16.5 的 $F_I(t;P_{XY})=\sup_{U-X-Y,\ I(U;X)\le t}I(U;Y)$ 正是本任务无额外基数约束的 IB 值；Example 16.1 再次给均匀 BSC 的上述精确曲线。Exercise III.32(a) **直接写出的量词是有限字母表、同一联合分布的独立同分布副本**：

$$F_I(nt;P_{XY}^{\otimes n})=nF_I(t;P_{XY}).$$

该习题同时陈述全曲线的凹性、连续性和最优值可达性。[Definition 16.5、Example 16.1、Exercise III.32](https://people.lids.mit.edu/yp/homepage/data/itbook-export.pdf)

N2 要用的不等强度形式为

$$
F_\infty(R;a,b)=
\max_{\substack{0\le r_1,r_2\le\log 2\\r_1+r_2\le R}}
\{f_a(r_1)+f_b(r_2)\},
$$

这里 $f_a$ 按 N2 记号指相关系数平方为 a 的标量曲线。**该不等分量公式不是上面习题的逐字结论。**应在 N2 正文保留基于独立性、链式法则、条件数据处理的短 converse，再以两个标量最优编码器的独立乘积证明可达；归类为经典单字母化/信息分配工具的直接应用。本轮未另行定位并审读一篇将此异强度公式单列为定理的原始论文，故不捏造定理编号。[经典单字母化证明：Theorem 11.17](https://people.lids.mit.edu/yp/homepage/data/itbook-export.pdf)

必须区别：

- 此公式针对独立源分量及独立分量信道、总信息预算和**不限制 T 基数**的全局优化；不能据它断言受限二态值也张量化。标量最优编码器的乘积至多四态，是 N2 可以明确写出的可达性步骤。[标量二态构造](https://arxiv.org/html/2306.09790v2#A5)、[N2 任务量词](DISPATCH.json)
- 相同噪声的多比特 MGL、起点斜率的 SDPI 张量化，与异强度的整条曲线分配不是可互换的引用。本轮只将已核 i.i.d. 全曲线恒等式作为经典背景，不以斜率结论替代全局 converse。[Exercise III.32 与 Definition 16.5](https://people.lids.mit.edu/yp/homepage/data/itbook-export.pdf)
- 固定 a−b>0 的低率边界，与 b=a−θR 的联合极限，其统一余项、分配转变和有限基数比较仍是本地论证责任；这里的来源没有直接认证 N2 候选阈值或渐近系数。若本批结论由 N1 加这些工具直接推出，应写成适用范围补充；不作外部新颖性认证。[N2 计划](../../CONTINUE10_BOUNDARIES_ZH.md)
