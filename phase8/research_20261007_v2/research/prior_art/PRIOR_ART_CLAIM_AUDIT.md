# Phase 8 先行工作与主张边界审查

审查日期：2026-10-07。性质：有界的一手文献/主张审查；不是数学正确性证明、外部同行评审或发表优先权认证。旧项目与 imports 均未修改。

## 结论

v1 最值得保留的数学主张是：**对四个等质量源原子，曲率次数至多 r 的非负非零多项式生成元，其容量 2/3 最优确定性及随机层级价格的最坏包络均为 Θ(r/log r)**；上界允许任意不同后验位置，下界已在固定内点 quartet 成立。已检查的一手材料没有直接给出这条组合结论，但这一有界检索结果不支持 “first”“首次” 或无条件的原创性宣称。

经典性最清楚的部分是外 Fejér–Riesz 分解、解析传播、小区间/端点多项式集中、Chebyshev 针及其对数宽度、Bregman 质心/合并恒等式、以及同时容量层级的 augmentation 框架。具体的四点竞争几何、对退化间距仍一致的 Poisson 估计、将针形曲率变成最优确定性/随机价格下界，必须作为当前论文自己证明的组合步骤，而非改名后的新经典不等式。

## 输入与版本边界

已读 v1 的 `curvature_hierarchy.tex`、`fixed_quartet.tex`、`uniform_log_upper.tex`、`README.md`、`LOCALIZATION_PRIOR_ART_AUDIT.md` 和 `previous_reviews/PRIOR_ART_AUDIT.md`。本地两个 ZIP 的目录清单分别有 9 与 16 个条目；它们含上述 prior-art 文档，没有独立 `prior_art_followup` ZIP 或交接清单。本审查不声称阅读了缺失附录。旧 v0 audit 中 “log gap 未解”“不允许 sharpness” 的历史记录已被 v1 的新证明取代，不能再作为当前定理状态。

## 主张矩阵

| 项目 | 正确范围/依赖 | 先行工作边界 | 建议定位 |
|---|---|---|---|
| 四等质量 Θ(r/log r) | g=φ″ 非负非零、次数≤r；四个质量 1/4；容量 2/3；各 flat denominator>0，因而四位置不同；r→∞；生成元可随 r 变 | 未在本次可检查来源发现直接同型结论；这不证明优先权 | 保留为数学主定理；不写 first、optimal leading constant |
| arbitrary-spacing 上界 | 常数不依赖四点间距；只对等质量保证 | [S1] 是分解工具，并非层级定理；[S2] 是备选传播工具，v1 最终证明未调用它 | 应强调同时利用两个竞争层级与 spacing-uniform Poisson step |
| 固定 quartet polynomial 下界 | r=4n，固定 (1/8,3/8,5/8,7/8)，确定/随机序列常数分别 1/128、1/256 | 针的代数式及 log(n)/n 宽度已有 [S3]；hinge/Pareto/random-table/channel 来自 Phase 7 | 新增内容限于显式 degree-to-price 定量关系及匹配上界；不是发明针或随机表工具 |
| fixed-generator analytic/finite-order 条件 | 常数依赖生成元；任意有限正权重及源数；all capacities | Hessian-root coordinate、比较几何和层级转移有旧文献；本次未重做整条几何文献链 | 不把 nonlinear coordinate 称为新嵌入；不升级为 generator-uniform 定理 |
| monotone curvature | p_i≥α 时 32/α；允许 infinitely flat；无 α-independent 结论 | hinge 表示及 Hilbert 转移是工具；全新优先权未认证 | 以明确 scalar sufficient condition 陈述 |
| general weights/count polynomial 上界 | 两容量 O(r²)，所有容量 O(r⁴) | Markov 与 augmentation 为已知；32 常数有 [S5] | 与四等质量尖锐结论分开 |
| Phase 8 all-capacity 候选上界 | 任意 N、正权重与位置；g 非负非零、degree≤r；同一 hierarchy 对所有 k 有 O(r² log(r+2)) | h=∫√g 已有 [S11–S12]；h²≤symmetrized B 已有 [S15]；现稿独立给出每个有向 B 的 degree-uniform 双边比较 | 若独立 proof audit 通过，以具体 polynomial comparison 与由此改进 v1 的 O(r⁴) 为贡献；不称新坐标、新 augmentation 或 sharp all-capacity order |
| stochastic 情形 | X→Z₃→Z₂；predictor 无 public seed；随机 flat optimum=det flat optimum | 随机表揭示是 lower-bound device，不能把 convexified deterministic frontier 等同所有 admissible channels | 下界与显式上界 channel 各自陈述 |
| 比值与绝对风险 | excess-risk ratio；所有成本正比例缩放不改变 price | bounded proper loss 并不保证绝对 excess loss 不消失 | 不写大 absolute loss、total-risk price 或 training guarantee |

## 新扩展的审查意见

收到 extensions 分支的候选构造：位置 `(0,2δ,1−2δ,1)`，权重 `(a,b,b,a)`，`b=δ²`、`a=1/2−b`、`δ=(4 log n/n)²`，端点 Chebyshev 曲率次数 `2n`；拟证 deterministic 与 stochastic 下界 Ω(r²/log²r)。本文件的判断是**贡献定位**，最终定理状态须以独立 proof audit 为准。

若该证明通过，它确实超过 v1 已有 Ω(r/log r) 下界，也不是固定权重可比性推论：权重与间距同时随次数退化。它足以否定一个对任意正四权重一致的 O(r/log r) 上界，但不确定任意权重的最佳次数阶，也不分离“仅权重退化”与“仅间距退化”各自是否足够。

相反，固定正权重版本由简单比较推出：对 `u_i=1/4`，任何固定分区或 channel 的失真均可写作对输出中心最小化的非负 Bregman 加权和，故 `4p_min D_u≤D_p≤4p_max D_u`。对 flat optimum 和 hierarchy infimum 同样取极值得到 `ρ_u/κ≤ρ_p≤κρ_u`，`κ=p_max/p_min`。所以固定权重/权重比有界的 Θ(r/log r) 应定位为稳健性推论；它不控制 κ 随 r 发散的候选构造。

端点外移 Chebyshev 的 `exp(c n√δ)` 增长是经典的端点尺度现象。[S9] 足以支持所用恒等式；[S10] 给出端点比内部可更强集中的历史背景。候选式不是 [S3] 的内部平方针原式；不要为了补引用而把两者说成完全相同。可自行证明所需归一化与尾积分，不必调用更强的一般 fast-decreasing theorem。尤其不能把 [S10] 中 β<1 的全区间指数轮廓误写成 β=1。

### 任意有限源的全容量上界

已读 `research/all_capacity/all_capacity_candidate.tex`。该稿令 `K_r=2 log(64r²)+1/4`，对每个有向散度证明 `|Δh|²/K_r≤Bφ≤8r²|Δh|²`，再经 weighted factor-32 squared-distance hierarchy 得到 `256r²K_r`。它处理任意正实权重、任意 N、零 flat optimum，并单列 r=0 的 factor 32；只给存在性保证，不声称新的优化算法。当前这里仍按待独立 proof audit 的完整候选证明记录。

该坐标本身及 `h` 中质心的表达在 [S11] 已有；[S12] 的广义映射框架也比较 geodesic square 与 Bregman，但其 Theorem 6.1 带 C³、diffeomorphism 和导数乘积符号条件，不能无条件套给有零点或起伏的任意非负多项式曲率。[S15] 的 Fisher/Hessian 背景给出 `|Δh|²≤Sφ(u,v)=(v−u)∫g`，一维也直接是 Cauchy–Schwarz；这控制的是双向 Bregman 之和，不直接给每个方向的 log r bound。候选证明的 endpoint cutoff 正是需要当前正文单独证明的 quantitative step。普通 Hilbert-space squared-distance transfer 与文献中的 Hilbert/Birkhoff cone distance 是不同对象，不宜混称。

近邻比较文献 [S13] 的 p-power approximate symmetry、[S14] 的 μ-similar Bregman/Mahalanobis 框架，都说明“Bregman 可由更规则距离控制”并非新想法；已查的这些定理没有给出该稿允许零曲率点的、仅依赖 polynomial degree 的具体双边常数。对任意非负 polynomial 的最佳 asymmetry order，本轮没有完成穷尽式检索，不能宣布不存在更强旧结论。

两条扩展若均获证明，可安全给出不同问题的边界：任意正四权重的容量 2/3 包络介于 Ω(r²/log²r) 与已有 O(r²)；任意 N 的全容量统一上界改进为 O(r² log r)。不要把二者拼成 Θ 结论，也不要说已证 log factor 必需。

## 可直接使用的论文措辞

**核心结果：** “For four equally weighted source states, we determine the asymptotic degree order of the optimal deterministic and stochastic two-/three-output excess-risk hierarchy prices. The uniform upper bound allows arbitrarily degenerating posterior gaps; the lower order already holds at one fixed interior quartet. The factorization and polynomial localization tools are classical.”

**相关 Bregman 层级：** “Agglomerative hierarchies for Bregman costs have been studied, including the merge-cost formulation of Telgarsky and Dasgupta. Our criterion is the smallest multiplicative loss of a compatible hierarchy relative to separately optimal cardinality-constrained solutions.”

**候选扩展若通过：** “Allowing the source weights and posterior locations to vary with the curvature degree, we construct four-state instances with deterministic and stochastic hierarchy prices Ω(r²/(log r)²). Thus the equal-mass O(r/log r) upper bound cannot hold uniformly over all positive four-state weights. This lower bound does not establish the optimal unrestricted-weight order.”

**全容量候选若通过：** “Using the classical curvature coordinate h=∫√φ″, we prove a comparison with each oriented Bregman divergence whose constants depend only on the polynomial curvature degree. Combining this comparison with an established squared-distance hierarchy theorem yields an O(r² log(r+2)) all-capacity bound for arbitrary finite sources and positive weights. We do not claim that this order is sharp.”

**优先权：** “The comparisons and constructions are proved here. A bounded review of the sources cited below did not identify a theorem with the same quantitative scope; no publication-priority claim is made.”

## 尚存缺口与已补缺口

Lin 原始全文仍未取得：已找到作者原文链接，但返回 403；不能把 [S5]/[S6] 的一手重述记作阅读 Lin 原文。Plaxton 的 37 页作者预印本已找到；日期为 2005-02-26，不能使用期刊页码定位。Grosswendt 全文已本次重新核对。Kroó–Szabados 正式 20 页全文仍未取得；publisher 的 `pdf/pre/` 链接只给正式首 1 页，repository 16 页稿才有已查构造。Garcia–Nielsen 2010 作者全文再次访问失败，继续保留该缺口。

**需在新稿 bibliography 中修正的确定问题：** arXiv:2007.15473 的正确题名是 *From generalized arithmetic means to geodesics to Hamilton dynamics to Bregman divergences*。旧 v1 写成 *From Generalized Arithmetic Means to Bregman Divergences and Back*，与一手元数据不符。此处只在交付的 `verified_sources.bib` 给正确项，未修改 imports。

正文可保留这类访问边界，但不必因经典工具已知而削弱已经独立证明的具体数学结论。来源定位与搜索范围见同目录 `SOURCE_LEDGER.md`、`SEARCH_LOG.md` 和 `verified_sources.bib`。
