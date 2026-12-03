# N1：临界 IB 的定向来源核验

核验日：2026-10-25。先读了 [onset_theorem.md](../../onset_theorem.md) 与 [CONTINUE08_CRITICAL_IB_ZH.md](../CONTINUE08_CRITICAL_IB_ZH.md)。本文只服务当前证明；没有运行训练或数值脚本，也不是穷尽查新。

## 必须保留的量词边界

本地原定理假设 **η>ρ²**，使 $Q=ηG-H$ 正定，远离 (p) 的比值极大后验承担稀有信息质量。N1 改为 **η=ρ²、L(q)=ηA(q)-B(q)>0（q≠p）、dim E≥2**；此时不存在非平凡的等号后验，且 (Q) 在 (E) 上退化。原证明的紧性、局部强制界及二阶公式不能直接移植。[本地原定理](../../onset_theorem.md)、[N1 计划](../CONTINUE08_CRITICAL_IB_ZH.md)

要比较的是 $F_m(R)=\sup_{|T|\le m,\ I(X;T)\le R}I(Y;T)$ 的**全局值**。局部平稳分支、局部稳定性、无基数限制的凹包，以及“每个 β 存在某个小基数 Lagrangian 最优解”，均不足以单独确定每个固定 R 的 $F_m$。最后一种区别在 Benger–Asoodeh–Chen 的引言中明确指出。[BAC §I](https://arxiv.org/html/2305.07000v2#S1)

## 三篇指定论文

### Ngampruetikorn–Schwab（NeurIPS 2021）

实际版本：会议正式 PDF（34:21008–21018）；精读 §3.1 式(13)–(18)、§3.2 式(19)–(27)、§6 式(37)–(38)，另查看 §5 式(33)–(36)。[正式 PDF](https://papers.nips.cc/paper/2021/file/af8d9c4e238c63fb074b44eb6aed80ae-Paper.pdf)

- 式(18)把真正 onset 定位为 $\beta_c^{-1}=\eta_{KL}=\sup_{q\ne p}B(q)/A(q)$。§6 的固定**未扰动支持**展开给出 $\eta_{\chi^2}=\rho^2\le\eta_{KL}$；固定支持与预先限定总字母表大小不是同一个限制。二者相等只消除了 onset 位置差，不提供四阶/固定基数最优系数。[§3.1、§6](https://pmc.ncbi.nlm.nih.gov/articles/PMC9806839/)
- §3.1 将新生标签的后验统一为单个非平凡 $r\ne p$；§3.2 得到 $L^{(2)}=-B(r)s+\kappa s^2/2$，并**假设 κ>0**才令 $s=B(r)/\kappa$。脚注7指出 κ≤0 需更高阶理论。该 κ 不是本地原定理的 κ_k；式(13)的平稳条件也不能当成“所有新后验必唯一”的一般证明。[式(13)–(27)、脚注7](https://pmc.ncbi.nlm.nih.gov/articles/PMC9806839/)
- 因 N1 对所有 $q\ne p$ 都有 L(q)>0，上述取得比值极值的非平凡 r 在 N1 不存在；这些单后验公式不能直接套用。脚注9的“一旧态加一新态”构造不证明多源临界方向下二元 T 全局最优。[式(17)–(18)、脚注9](https://pmc.ncbi.nlm.nih.gov/articles/PMC9806839/)

PDF 文本可读；截图工具未成功。脚注7、9由作者存档 PMC 版本核对；没有审读补充材料的全部推导。

### Parker–Dimitrov（Entropy 2022，24:1231）

实际版本：2022-09-02 期刊 PMC 全文。精读 §1 的模型、§2.3 Definition 1、§2.7 Theorem 3、§2.9–2.10 Theorem 5/6 及附近公式。其 Markov 链是 X→Y→T，压缩源叫 Y；表示大小 N 固定。[期刊全文](https://pmc.ncbi.nlm.nih.gov/articles/PMC9498195/)

- Definition 1 的 M-singular 要求相同块 $\ker B=\mathrm{span}\{v,y\}$ **恰为二维**：v 是一个跨零源方向，y 是永久零模；其余块各一维核，相关向量独立，且 $B\sum R_i^-+MI$ 可逆。由标签复制出现的 M−1 个跨零方向，不等于 N1 的多个独立源方向 dim E≥2。[Definition 1、Theorem 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC9498195/)
- Theorem 3 在上述条件、1<M≤N 及跨零条件 $d_\beta d^2\mathcal L[u,u]-d^3\mathcal L[u,u,L^-d_\beta\nabla\mathcal L]\ne0$ 下，对**每个** M=m+n、m,n>0 给出 $S_m\times S_n$ 对称分支；方向是若干 n v 与 −m v。[Theorem 3、式(26)](https://pmc.ncbi.nlm.nih.gov/articles/PMC9498195/)
- Theorem 5 给 β′(0)=0；还需 β″(0)≠0 才得非退化 pitchfork-like。Theorem 6 在足够小分支参数下，以相应 Hessian 正特征值排除局部最优（文章采用最大化）。稳定分支不因此成为全局最优；这些定理不直接给 $F_2$ 对 $F_4$ 的 R² 差。[Theorem 5/6](https://pmc.ncbi.nlm.nih.gov/articles/PMC9498195/)

### Benger–Asoodeh–Chen（2023）

实际版本：arXiv:2305.07000v2，2023-05-12。读 §I–II、Theorem 1–5、§III 的基数证明与 §IV 的最优表示构造；未逐行审读全部附录。[v2 全文](https://arxiv.org/html/2305.07000v2)

- 对均匀 n 元源、n≥3、非退化 Hamming 信道（非对角概率 α，0<α<1/(n−1)、α≠1/n），Theorem 3：**存在 Rc>0，使每个 0<R<Rc 的任何全局最优表示都有 |T|≥n+1**。Theorem 4 给起点线性段；Theorem 5 给常量表示与 Rc 处 n 元表示的时间共享构造及最小基数。[Theorem 3–5](https://arxiv.org/html/2305.07000v2#S3)
- 这是无基数限制全局值及达到它所需的基数，不是小于 n+1 时 $F_m$ 的精确曲率定理。两个独立 BSC 的乘积通常也不是四元 Hamming 信道：非对角概率随翻转位数改变。因此不能拿其 Hamming 结论直接认证 N1 临界乘积实例。[信道定义与 Theorem 3–5](https://arxiv.org/html/2305.07000v2#S2)

## 两个 BSC 乘积：有限补查

以 binary auxiliary、cardinality constraint、vector binary symmetric information bottleneck、Mrs Gerber equality，并补 two bits/low rate/product/tensorization 组合定向检索。未定位到直接陈述当前候选“以自然对数计，固定 |T|≤2 与 |T|≤4 的二阶系数分别为 λ²(1−λ²)/3 与 λ²(1−λ²)/6”的定理。这里的未定位是有限检索结果，不是不存在证明或新颖性认证；候选系数仍须本地可达与全局 converse 独立成立。

- 额外核对 Tang–Chen **arXiv:2610.06627v1（2026-10-05）Theorem 2.1**：任意二元源 X、有限 Y、每个 R≥0，均存在 |U|≤2 达到全局 IB 最优。实际读 §1–2 和证明概述，未审计整篇证明。该预印本不覆盖四字母的二比特乘积源；“二元目标/每个分量二元”不能替代“整个源二元”。[原文定理](https://arxiv.org/html/2610.06627v1#S2)
- 多比特 Mrs. Gerber 引理已有经典来源：Wyner–Ziv（1973），DOI 10.1109/TIT.1973.1055107。原 IEEE 全文入口被 JavaScript 验证阻挡，本轮只核到作者机构元数据；Levhari–Samorodnitsky（2022）§1 式(2)–(3)又明确重述立方体 MGL 与严格线性收缩。其 PMC 的 ψ 显示式与紧邻的 ψ(0)=0 有不一致，故没有照抄该显示式或据此认证完整等号条件。[原始文献记录](https://cris.technion.ac.il/en/publications/a-theorem-on-the-entropy-of-certain-binary-sequences-and-applicat/)、[2022 正式论文 §1](https://pmc.ncbi.nlm.nih.gov/articles/PMC9601360/)

**适用限制：**当前乘积实例的无限制/四态可达部分应与已有 MGL 对齐，不包装为新发现；需要单独证明的是固定二态约束的精确损失以及多尺度、消失权重等全局序列不能改进系数。三篇指定论文与上述补查均不替代这一证明，也未认证一般 dim E≥2 情形的统一定理。
