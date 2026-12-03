# Phase 8 v1 基线审计结论

日期：2026-10-07。新增独立内部数学检查；不是外部同行评审或新颖性认证。冻结导入未修改。

**结论：核心基线未发现实质漏洞，可以作为后续研究的已复核基线。** 对四个等质量源、非负非零曲率多项式 degree≤r、任意互异后验、预算2/3的最优超额价格，两种 envelope 均为 Θ(r/log r)。下界使用固定 quartet，但生成元随次数变化。

完整证明审计见 [baseline_proof_audit.md](../research/audit/baseline_proof_audit.md)。本次复核包含：

1. Flat denominator 正性与随机平坦 optimum 等于 deterministic optimum。
2. Contiguous optimizer 存在性、全部 tie 的 compatible-optimizer reduction；上界不需假定 deterministic Pareto frontier 完备。
3. Triple-hull 归一化、原始1/4权重、两端 gap 退化、Poisson 镜像项与 inward arc 的常数。
4. Outer factor 的根方向、单位圆零点的对数可积性，以及 Jensen 负对数项的方向。
5. Chebyshev tail、normalizer、曲率次数4n、finite subset means、全部7×6分区中的18 nested hierarchy。
6. 随机函数表揭示只用于下界；显式随机 encoder/coarsener 及其额外 posterior means 单独计算。
7. Proper-loss 有界归一化与对任意足够大 degree limit 的floor扩展。

标准库脚本 [audit_checks.py](../research/audit/audit_checks.py) 及 [结果 JSON](../research/audit/audit_checks.json) 可重跑，全部 assertion 通过。它对参考 hinge 做有理数精确计算，对95个低次多项式实例枚举所有18个 hierarchy，并检查156个极端间距 arc 点。有限实验只作为代数实现证据，不代替全称解析证明。

最重要的边界：这个定理不能直接推广到任意质量、任意源数、任意budget pair；没有保证最优leading constant、非消失absolute excess、training表现或固定polynomial的发散。显式Poisson常数极大：logK≈1963.99，K≈10^852.95，不应解释为可行次数区间内的紧数值上界。下界规定epsilon≤1/16首次在n=1938（curvature degree7752）满足。

外部依赖已区分：Fejér–Riesz scalar outer statement 的 [primary introduction, p.1](https://arxiv.org/pdf/math/0403099) 已本次直接核读，且审计给出独立根配对说明。Sharp主定理不依赖Lin的augmentation theorem；该外引只影响其他all-capacity结论。本审计未重查Lin全文、Kroó–Szabados归属全文、PDF排版或原创性。

三个核心TeX的SHA-256与包内assembly记录相符：

| 文件 | SHA-256 |
|---|---|
| `curvature_hierarchy.tex` | `f4226f6e1d33599308e7b034780cd6de470c611d95feae19c80a2862b1edee6f` |
| `fixed_quartet.tex` | `da05b46bec298c4738473b04416ed2db247c4f0587cfc6f4f13abc4d38e9c8dd` |
| `uniform_log_upper.tex` | `b558e0e636c592432a5926dbbb2e3fdc46174bb5501fb44c579bd6688728c372` |

四个辅助导入文件的hash及已复核/未复核矩阵见完整审计。v0只用于版本比对；其fixed_quartet与完整lower-construction正文同v1字节一致。当前没有阻止把这个**准确范围内**基线用于后续研究的数学blocker。
