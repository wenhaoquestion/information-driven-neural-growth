本轮建议采用“退化权重下四状态反例”作为主要扩展。完整证明稿为 `unequal_weights_endpoint.tex`，可直接加入 v1 主文；`verify_extension.pdf` 是独立编译的五页审阅版。独立数学审核已逐式重算全部 289 行，结论为无 gap、无需数学修订；正式审核记录由审稿代理写入 ../audit/。独立先行工作审查也已完整读过本节，确认 claim positioning 与技术归属边界准确。这是项目内部独立审核，不是外部同行评审或首创性认证。

先筛掉的方向：固定四个正权重的 Θ_p(r/log r) 并不是新的局部化问题。由 Jensen/Bregman 的中心最小化表达，对固定 partition 或 channel 有逐权重比较，再比较 flat optimum 与 hierarchy infimum 即得质量条件数乘子。因此只有让最小质量随 degree 退化，才真正超出 v1 已有结论。

本稿的可核验结论是：在任意正权重、四状态、容量 2/3 的 envelope 下，deterministic 与无公共随机种子的 stochastic price 都满足 Ω(r²/(log r)²)。这严格反驳把四等质量 O(r/log r) 统一推广到任意正权重的猜测。结合已有 O(r²) 上界，当前仍留下 log² r 的差距；本文没有关闭这个差距。

构造与证明关键如下。

- 令 d=(4 log n/n)²，内点质量 b=d²，外点质量 a=1/2−b；位置为 (0,2d,1−2d,1)。使用两侧端点 Chebyshev 针加常数 d²，曲率 degree 恰为 r=2n。
- 单侧针 κ 的尾质量 ≤8 d⁻¹ exp(−2n√d)=o(d³)，且 max κ≤32n²。后者只用经典 Markov 不等式。于是区间 [4b,d] 保留至少一半针质量，避开所有相关极小加权中心。
- 原始权重下 near-pair P∈[bd/2,4bd]、middle-pair q≤bd²、相邻 triple T≥b/4、outer-pair J≥b/2。这里的 b 必须始终保留，不能用不带权的生成函数 supnorm 误差替代。
- 遍历全部 fine pair：非 middle pair 的细层比率 ≥1/(2d)；middle pair 的三种 coarse 合并都有粗层比率 ≥1/(32d)。因此 rho_det≥1/(32d)。两层随机函数表的简单 averaging 给 rho_stoch≥rho_det/2，得到 ≥1/(64d)。不需要断言哪些 flat optimizer 必然唯一，也没有遗漏不连续分区。
- 针是全实轴的多项式平方，故可把位置仿射移到 (1/4,1/4+d,3/4−d,3/4)，并对整个 [0,1] 上曲率作正缩放，得到 0<φ''≤1 及 [0,1/2] 内的光滑严格 proper loss。此缩放只保留比率，不保留显著绝对损失。

受控计算已对同一端点多项式族做七个 n 值的全 18 个 deterministic hierarchy 枚举。n=128 时 rho_det≈5.27864；n=8192、r=16384 时 rho_det≈12984.72526，d*rho_det≈0.251368，凸松弛 stochastic 下界≈12586.63918。分段 Gauss–Legendre 双阶数交叉检查最大相对差约 2.03e−11。证据见 `../experiments/results/endpoint_polynomial.csv` 与相应 raw JSON、运行日志。n=128 另用 350 位精度的独立单项式递推和解析反导验证全部 11 个非平凡 cell，最大相对差约 1.32e−14。这些是有限数值验证，不能当作 stochastic 精确最优值或 asymptotic leading constant 的证明。实验 n≤8192 尚不满足证明中刻意取松的 Markov core 充分条件，故并未用这些实验确定定理的有限次数阈值；这不影响渐近证明或有限直接枚举。

多项式外部 Chebyshev 增长来自经典恒等式；可直接核对 [NIST DLMF 18.5.1](https://dlmf.nist.gov/18.5.E1)。端点能比内部更快局部化也有明确经典背景，参见 [Totik 的综述](https://www.math.u-szeged.hu/pot/4madridpaper.pdf)，印刷页 247。本文独立给出所需 tail estimate，不把 Fejér–Riesz、Kovrijkine、Kroó–Szabados 或外部 Chebyshev 局部化本身写成原创。可争取的研究增量是这个加权 hierarchy 反例及其明确程度范围；历史首创仍须进一步核查。

独立审稿另确认了一个保守显式范围：n≥2^16 已满足正文全部充分条件，因此所有整数 r≥2^17 可取 stochastic envelope 下界 r²/[16384(log r)²]。这只是可审查常数，不是最佳常数。

剩余问题是任意权重四状态 degree envelope 究竟接近 r²/log²r、r²，还是两者之间，以及 min-mass 与 degree 的最优联合依赖。本稿只给一条 min-mass=d² 的见证序列，没有把它升级为完整联合刻画。TeX 独立编译两次成功，最终日志无 LaTeX warning 或 overfull/underfull box。
