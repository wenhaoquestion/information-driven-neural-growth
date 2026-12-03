# M70 唯一正式非作者独立复核

任务：P09-M70-ARBITRARY-GRAPH-TWO-SUPPORT-TERMINAL。

结论：**PASS_full_frozen_M70**。全部冻结任意连通、集中父、严格二点支撑源满足 U_d≤16√(IR)，常数独立于 d、q、图覆盖数、度数、重边、质量、逐输入偏置及集中度。三个实际分区分支分别给常数 2、12、53/4；统一保守取 16 合法。该结论闭合 M67 对应的集中、连通、严格二点完整终端问题，不自动认证更广 M66/M65、M63 各层指数、G8/GN 独立预算或训练收益。

我未参与本轮作者推导或作者交叉核算。本轮只有这一次正式非作者复核，未派第二位复核者。开始及定稿前检查活动 `research/continuous_20261012/STOP.json`，均不存在。本报告不代表协调接收。

## 1. 读取与正式结论计数

完整读取三份冻结输入、主稿、正向作者稿、边界作者稿、结果、失败与发展、成本、来源文件、主作者及边界作者实际首稿，以及 review_baseline.json。实际读取 kernel_first_draft.md 的字节并确认与已全文读取的 kernel_note.md 逐字相同；因此该首稿全文内容也在本次检查范围内。共覆盖全部 13 项基线文件及 baseline。另逐项读取／比较 13 份实际原始副本。

M69 接收 JSON 本轮全文读取。M68 THEORY 与 M69 THEORY 已在此前对应轮次全文读取并正式核查，本轮核对未变版本和现证明实际调用的标量／同分区标签返回范围；M66 THEORY 本轮定点读取 §2–3（第 38–98 行），只核二元错误与 MAP 条件熵工具的历史归因。没有回溯旧全史或另开科学问题。

| 正式复核事项 | 数量 |
|---|---:|
| 科学阻断 | 0 |
| 形式修正 | 0 |
| 科学修正 | 0 |
| 措辞修正 | 0 |
| 排版修正 | 0 |
| 唯一正式非作者复核计数 | 1 |

本轮没有提出或执行审中修订；原／当前 13 项摘要一致，revision_log 为空。作者预基线科学、措辞、排版修正、行政重试和运行故障均为 0，与本次正式计数分开记录。

## 2. 原量、三个分支及全域量词

严格二点原输入满足 0<I≤ln2，原熵凹性给 I≤R。因此 k=ln2、α=(1/4)√(I/R)∈(0,1/4]、ρ=exp(−k/α)∈(0,1/16]，所有除法和阈值均合法。恒等式 I=16α²R、I/α=4√(IR)、αR=√(IR)/4 始终使用原源量，不在输入子类或粗标签中重设。

先按 αR≥k/4 分出大预算情形。其余情形中，父坐标小于 ρ 的稀有总质量 β 满足 βk/α≤R，故 β≤αR/k<1/4。于是不可能所有标签均稀有，常规标签数 c≥1。再分 r<2c 与 r≥2c，三支互斥且穷尽原源；没有假定常规标签覆盖全图。稀有—稀有边及主端稀有的其他边都由实际坏输入打包分支保留。

每支都构造一份原输入指标的确定分区，单独支付其容量与完整风险；最终是对每个源选一份见证。U_d 仍在全部原非连续 at-most d 分区取最小，没有缩成 MAP、阈值、固定覆盖或某种粗化策略。证明不需要从 q≤2d 推导任何子图稀疏性。

## 3. 原输入打包与大预算分支

对组 B 的总质量 M，把输入编号作为辅助随机变量，得到

\[
F\!\left(\sum_{i\in B}m_ip_i\right)
\le\sum_{i\in B}m_iH(p_i)+M H((m_i/M)_{i\in B})
\le\sum_{i\in B}m_iH(p_i)+M\ln |B|.
\]

该式对任意异质偏置、质量和重边成立，包含原内部熵与全部标签混合费。辅助编号只用于证明熵上界，每条原输入仍整体进入一个真实胞。

大预算分支取恰 ceil(q/2) 个至多二输入组，含可能的最后单胞；全局 q≤2d 给容量≤d。总风险≤I+k≤I+4αR≤2√(IR)。最后一步由 I≤√(IR) 及 4αR=√(IR) 得到，没有把大预算条件扩用于全部源。

## 4. r<2c 的完整 MAP/Fano 结算

若 c=1，则 r<2 给 d≤2，与 d≥4 矛盾，故至少两个父坐标不小于 ρ。任一最大坐标之外至少还有 ρ 的质量，因此 maxθ≤1−ρ，且

\[
R\ge-\ln\max\theta\ge-\ln(1-\rho)\ge\rho.
\]

由 d=c+r<3c、cρ≤1，得 ln d<ln3+k/α。由 I=16α²R≥16α²ρ，得 ln(1/I)≤k/α+2ln(1/α)−ln16；主稿丢弃负项 −ln16 只放宽上界，方向正确。

MAP 分区由每条原输入的较大概率端确定，至多 d 胞。设实际错误率 E=Σm_i min(p_i)，二元熵在 [0,1/2] 的弦界给 2kE≤I，所以 E≤I/(2k)≤1/2。错误指示与错误标签的条件熵链式式给

\[
H(Y\mid Z)\le h(E)+E\ln(d-1).
\]

正确时 Y 由 Z 确定，错误时至多 d−1 个标签；h(E) 明确保留错误事件成本。利用 h(E)≤Eln(e/E) 及 φ 在 [0,1] 上递增，得所写 I/(2k) 乘对数括号的上界。

代入两项尺度界后，括号≤1+ln(6k)+2k/α+2ln(1/α)。纯解析常数 2/3≤k<3/4、1+ln(6k)<3、2ln(1/α)≤1/α、3≤3/(4α) 给括号≤(2k+7/4)/α≤6k/α。因此完整风险≤3I/α=12√(IR)。这里 R≥ρ 及 ln d 上界确由本分支推出，没有把 Fano 估计误作任意父分布上的同一个无条件常数结论。

## 5. r≥2c 的原输入划分与整数容量

按 MAP 主端把原输入分成 A（主端常规）和 B（主端稀有），跨类概率并列优先常规端，同类并列固定。两类是不交完整原输入集合，I_A+I_B=I。

B 中每条输入至少一半质量落在稀有标签，其稀有主端质量是全父稀有质量的子量。因此 M_B≤2β≤2αR/k。即使两端都稀有也不遗漏或双计原输入。将 N_B 条输入恰打包为 ceil(N_B/6) 个非空组（N_B=0 时为 0），每组至多六个，完整风险≤I_B+M_B ln6≤I_B+6αR。常数来自 2ln6/k<6，即 6<8，没有科学数值验证。

每条 A 输入至少一端常规，至多一端稀有；若存在稀有端，其概率≤1/2。这使 A 的粗化保留两个不同端点，逐输入概率和原二元熵恰不变。B 在自己的原标签打包胞中结算，不需要对其粗化。

令 b=floor(r/(2c))≥1，r=2cb+s、0≤s<2c。前 b−1 桶各为 2c 个稀有标签，最后一桶为 2c+s 个，故桶大小在 2c 至 4c−1 间；b=1 的情形同样合法。各桶完整父质量 Θ_G>0 且≤β<1/4，故无需重桶分支。

A 使用每个常规主端一个低胞、每个常规主端与桶一个高胞，至多 c+cb 个。B 使用独立胞编号。由 r≥2c 及全局 q≤2d，

\[
N_B\le q\le2(c+r)\le3r,\qquad
cb\le\lfloor r/2\rfloor,
\]

所以总容量≤c+floor(r/2)+ceil(r/2)=c+r=d。这里 ceiling 与 floor 的方向正确，覆盖奇偶 r、b=1、N_B=0 及空高／低胞；没有隐含固定 c 或局部输入数限制。两类实际胞不交，因此容量与后续风险属于同一分区。

## 6. 未归一化 A 子源与原标签返回

令 g 保留常规标签、合并每个稀有桶。A 每条输入的两个端点仍不同，故其粗标签内部熵等于 I_A；这来自本次特定支撑结构，不是把一般 I_g≤I 改成相等。

最终胞号 Z 确定输入类 A/B。设 M_A 为 A 的质量，按条件于 A 的分布使用熵链式法则再乘 M_A，给

\[
\mathcal R_A^{\rm original}
\le\mathcal R_A^{\rm coarse}+M_A H(Y\mid g(Y),A)
=\mathcal R_A^{\rm coarse}+\sum_G F((\theta_j^A)_{j\in G}).
\]

该式没有把子源重新归一化后误用全父 R；零子源时两边直接为零，不作 M_A 的除法。因为胞号本身确定输入类，原总风险准确是两类胞风险之和，不缺额外的类身份混合熵。

A 的实际稀有端总质量 B_A 满足 2kB_A≤I_A。每桶至多 4c−1 个标签，因此一次返回费≤B_A ln(4c)。由 cρ≤1 得 ln c≤k/α，故

\[
B_A\ln(4c)\le\frac{I_A}{2k}\left(2k+\frac{k}{\alpha}\right)
=I_A\left(1+\frac1{2\alpha}\right)
\le\frac{3I_A}{4\alpha},
\]

最后正是 α≤1/4。这里只使用 A 子源真实标签质量 θ_j^A，没有用全部稀有父质量 β 向较小子源转嫁费用。全源粗父向量只作阈值参考及熵上界；其熵≤原 R，由 g 的确定性直接成立。没有多次粗化或漏计原内部熵下降。

## 7. 跨低胞汇总与重常规错误标签

对质量 M_z 的低胞选其常规主端为基准 a_z。完整向量熵满足

\[
F(v_z)\le\sum_j b_{zj}\ln(eM_z/b_{zj}),
\]

因为基准项 a_z ln(M_z/a_z)≤M_z−a_z，基准混合熵已支付。对固定错误标签 j，正错误质量对应的胞质量总和≤1；log-sum 或加权对数凹性给

\[
\sum_z b_{zj}\ln(eM_z/b_{zj})
\le B_j\ln\left(\frac{e\sum_{z:b_{zj}>0}M_z}{B_j}\right)
\le\phi(B_j).
\]

这个汇总只改变风险上界写法，没有合并实际胞。它使每个错误标签的 Young 父校正出现一次，而不是按常规标签数重复。某标签在自己的胞中为基准时，对该错误坐标取零即可。

桶错误端概率按构造≤Θ_G^α，且 0<Θ_G<1/4。非重常规错误端只来自 MAP 常规—常规输入，概率≤1/2≤θ_j^α，其中 θ_j≥ρ 且 θ_j≤1/2，M68 标量域合法。

若唯一重常规标签 j_* 作为错误坐标出现，该输入另一个端点必是另一个常规标签：稀有端主导的输入已归 B，而 A 中单常规端不可能作为错误常规端。因此 c≥2，补质量 δ=1−θ_j_*≥另一常规父坐标≥ρ，同时 0<δ<1/2。于是错误概率≤1/2≤δ^α，仍可合法使用 ξ=δ 的标量工具。c=1 时该重标签从不作为低胞错误坐标，不需要虚构 δ≥ρ。

A 每条低输入严格只有一个错误粗坐标，故分别给 B_j f(ξ_j^α) 的原内部熵集合互不重叠。非重常规父贡献与桶父贡献之和≤原 R；重参考 δln(1/δ)≤R（由合并所有非重标签的二元熵界，或非重坐标熵分解）。因此参考校正合计≤2R，所有低胞的完整粗风险≤2I_A,low/α+2αR。

这一步没有假定 B_j≤δ 才能使用 Young 界：已接收标量引理允许任意 b≥0，实际所需的是每条错误端概率≤δ^α。也没有将低胞子源的总质量当成 1；只使用真实不交胞总质量≤1。

## 8. 高胞实际质量与总风险

每个高胞 (c,G) 在粗空间只有常规端和桶端两坐标，稀有端概率 s_i>τ_G=Θ_G^α。二元交叉熵的常规端项由该胞原熵支付：h(s_i)≥(1−s_i)ln(1/(1−τ_G))。另一项精确保留实际桶端质量 B_cG，得

\[
F(v(H_{c,G})^g)\le I_{cG}+\alpha B_{cG}\ln(1/\Theta_G).
\]

同桶各高胞的原输入集合不交，Σ_c B_cG≤Θ_G，所以全部高胞合计≤I_A,high+αΣ_G Θ_Gln(1/Θ_G)≤I_A,high+αR。没有将每个实际 B_cG 先放宽到整桶质量再重复相加。

低／高集合覆盖 A 且互不重叠，α≤1 允许吸收系数 1，得到粗风险≤2I_A/α+3αR。加回 A 的一次原标签恢复费、B 的完整风险，并使用同一已核容量，

\[
\mathcal R(\mathcal Q)
\le\frac{11I_A}{4\alpha}+I_B+9\alpha R
\le\frac{11I}{4\alpha}+9\alpha R
=\frac{53}{4}\sqrt{IR}<16\sqrt{IR}.
\]

I_B 的吸收方向正确，因为 11/(4α)≥1。所有原输入整体且仅分到一个胞，全部原内部熵均保留。高胞可能为空（例如阈值≥1/2 时），只会减少费用和容量，不破坏证明。

## 9. 端点、链与科学范围

所有原父坐标正；没有使用统一质量或偏置下限。αR=k/4 归大预算，θ=ρ 归常规，r=2c 归多稀有支，父坐标=1/2 使用普通标量引理，阈值等号归低胞，MAP 并列固定。空输入类、零错误坐标和空输出胞按零费用处理，不计算 f(0) 或 log0 的商。任意重边、严格异质偏置、随 d 增长的顶点覆盖数及无界集中度都在这些逐输入论证内。

若构造少于 d 个非空胞，q≥d+2 保证可在终胞内部按原输入子集细分至恰 d 胞，风险不增。再从原 q 个输入单胞开始，仅在这 d 个终组内部逐对合并，恰 q−d 步达到同一终点；中间分区细于终点，完整风险不超过终点。该补链不额外提供逐层插值指数或独立相邻预算。

因此全冻结任意图终点成立，而非固定 r 中心的常数依赖结论。它确实闭合本轮所对应 M67 的集中、连通、严格二点完整终端问题。虽然若干域条件未在每步使用，本次不据此自动认证允许纯输入、非连通或一般后验的更广 M66/M65；也不声称外部原创性、最终旧全数学审计或神经训练收益完成。

## 10. 首稿历史、费用与版本

THEORY_first_draft 的条件路由观察及 obstruction_first_draft 的六项待付接口准确保留当时未闭合状态，没有被改写成当时已完成全域证明。其条件 log-sum／阈值观察与现稿不冲突；后续稳定稿给出冲突输入打包、适配桶、子源返回和重错误坐标支付，属于作者推导发展。kernel 首稿已给完整机制，其工作稿保持逐字相同。没有先宣布有效全分区反例再撤回的情形。

COSTS 保留原质量及 2q 个非零坐标／索引、支撑表示、原 I/R 与 α/ρ、分支发现、MAP 并列处理、桶和实际胞计数、阈值精度、完整风险及拒绝候选、路由、聚合、q−d 次同链合并、模型重拟合、日志与存储。有限存在性不构成免费精确实数计算或维度无关位复杂度保证。

M68 标量与完整胞／交叉熵工具、M69 同分区条件熵返回、M66 历史 MAP/Fano 归因均符合实际使用范围；本轮无需将任何旧受限核／纯储备定理升级为全图前提。三位参与推导者均是作者，不计正式独立复核者。

以下按实际文件字节绑定。13 当前项、13 原实际副本及 baseline 共 **27 项**，全部逐项匹配；原副本相对链接按原轮目录语义解释，字节未改。

| 当前文件 | 实际 SHA256 |
|---|---|
| QUESTION.md | `5e4f78b7697a49c59c10ca9ab08c19beb25cd4f001f37e6afdec326098e14a4d` |
| DISPATCH.json | `87883d020c1da49eda5611f8d55ea5671244e1228cc4f0b9b7cb0a3eaa7e8a2d` |
| DISPATCH_MESSAGE.md | `9b0e019457a5a1f26f6306e646bef5ba23e7873943237adb2a026312c5d86ddb` |
| THEORY.md | `af7dc91ce4576388981ee68c6b256dd43fd77836e35ca6de71842ef4ae571dab` |
| kernel_note.md | `46c5264a77d7c17c5a58f76cda3d499478c58b58fddeeb795605a853ce510047` |
| obstruction_note.md | `5b2aab07b286bf7928b13d588f9d81ea9b4bdab6e01d98ed87a87b85cfcc825b` |
| RESULT_ZH.md | `b865c543b1549b6c0eca03257f07186e32c05185cc2566a5aaffe64bafba381f` |
| FAILED.md | `5f57b40617da4118579082a09043a01d77c697ef3de2e1b4589db3aa3112ce38` |
| COSTS.md | `f2b159ac8aa22567eaadb6e148f84112b0e83edb5ffd2c36f19b7d0ab599262f` |
| SOURCE_BINDINGS.json | `329c631aff9309ddc75f814bb6067ec4aca342ded16da06b6a97e9fdc0702f65` |
| THEORY_first_draft.md | `eb8aa9f2da9fa05329cf6dbbfa527f8ef4380d9941198319c7de0dbbfcaae185` |
| kernel_first_draft.md | `46c5264a77d7c17c5a58f76cda3d499478c58b58fddeeb795605a853ce510047` |
| obstruction_first_draft.md | `e648dd12aaaed459e43bc7254a8d2341ff98300fa36557cb4db3ff109280fcc7` |
| review_baseline.json | `847f6bfa862c6cb976441f973a245ac9c4e8527ff0b6f8e00c6e0a74c93a01a9` |

| 原始实际字节副本 | 实际 SHA256 |
|---|---|
| original_baseline/QUESTION.md | `5e4f78b7697a49c59c10ca9ab08c19beb25cd4f001f37e6afdec326098e14a4d` |
| original_baseline/DISPATCH.json | `87883d020c1da49eda5611f8d55ea5671244e1228cc4f0b9b7cb0a3eaa7e8a2d` |
| original_baseline/DISPATCH_MESSAGE.md | `9b0e019457a5a1f26f6306e646bef5ba23e7873943237adb2a026312c5d86ddb` |
| original_baseline/THEORY.md | `af7dc91ce4576388981ee68c6b256dd43fd77836e35ca6de71842ef4ae571dab` |
| original_baseline/kernel_note.md | `46c5264a77d7c17c5a58f76cda3d499478c58b58fddeeb795605a853ce510047` |
| original_baseline/obstruction_note.md | `5b2aab07b286bf7928b13d588f9d81ea9b4bdab6e01d98ed87a87b85cfcc825b` |
| original_baseline/RESULT_ZH.md | `b865c543b1549b6c0eca03257f07186e32c05185cc2566a5aaffe64bafba381f` |
| original_baseline/FAILED.md | `5f57b40617da4118579082a09043a01d77c697ef3de2e1b4589db3aa3112ce38` |
| original_baseline/COSTS.md | `f2b159ac8aa22567eaadb6e148f84112b0e83edb5ffd2c36f19b7d0ab599262f` |
| original_baseline/SOURCE_BINDINGS.json | `329c631aff9309ddc75f814bb6067ec4aca342ded16da06b6a97e9fdc0702f65` |
| original_baseline/THEORY_first_draft.md | `eb8aa9f2da9fa05329cf6dbbfa527f8ef4380d9941198319c7de0dbbfcaae185` |
| original_baseline/kernel_first_draft.md | `46c5264a77d7c17c5a58f76cda3d499478c58b58fddeeb795605a853ce510047` |
| original_baseline/obstruction_first_draft.md | `e648dd12aaaed459e43bc7254a8d2341ff98300fa36557cb4db3ff109280fcc7` |

五项来源版本与 SOURCE_BINDINGS.json 一致：

| 来源 | 实际 SHA256 | 读取与使用范围 |
|---|---|---|
| QUESTION.md | `5e4f78b7697a49c59c10ca9ab08c19beb25cd4f001f37e6afdec326098e14a4d` | 本轮全文；冻结完整任意图域及终点 |
| ../round69_two_center_shared_leaf_terminal/COORDINATOR_ACCEPTANCE.json | `16d5af799f6f7fde7afc4f94c7b2ea642f5522b4e9831cd2857cf52e7918e00a` | 本轮全文；M69 已接收范围及全图开放边界 |
| ../round68_concentrated_multistar_terminal/THEORY.md | `9c83f3c3e3ba55857a3aff2d212332a399bf89ef592ce49994836b782a0a16c3` | 此前对应轮全文；本轮核未变版本及标量／完整胞／交叉熵适用域 |
| ../round69_two_center_shared_leaf_terminal/THEORY.md | `c7d9b9e0b06bbb0a9d6d3d5d862ab26bcc44334a121479edccf51fa43b5afbeb` | 上一轮全文；本轮核未变版本及同一原分区标签 lift |
| ../round66_two_support_terminal/THEORY.md | `84aad81ba152d7f90c10fb34ef8f1b523f25b4af3782df8ce6a28512b41b2469` | 本轮定点 §2–3，第 38–98 行；二元错误及 MAP/Fano 历史归因，现分支独立核算 |

三份实际首稿的独立版本记录（已包含在上述 27 项中，不重复增加绑定数）：

| 首稿 | 实际 SHA256 | 内容状态 |
|---|---|---|
| THEORY_first_draft.md | `eb8aa9f2da9fa05329cf6dbbfa527f8ef4380d9941198319c7de0dbbfcaae185` | 初始条件路由观察；明确全域未解的历史阶段 |
| kernel_first_draft.md | `46c5264a77d7c17c5a58f76cda3d499478c58b58fddeeb795605a853ce510047` | 完整构造首稿；与 kernel_note.md 逐字一致 |
| obstruction_first_draft.md | `e648dd12aaaed459e43bc7254a8d2341ff98300fa36557cb4db3ff109280fcc7` | 初始障碍与六项待核接口；当前稳定稿已结算 |

## 11. 执行终点

本次科学数值、源实例评价、风险／分区枚举、源采样、扫描、模拟、训练、外部检索、安装、付费和上传全部为 0。所有常数、整数容量、熵恒等式和量词核查均为解析工作；文本读取、字节比较、JSON、控制字符及 SHA256 仅属行政检查。

本复核者仅写本轮 independent_review.md，未改科学稿、三冻结、首稿、实际副本、baseline、旧交付或全局控制。未干涉 R19，未操作其他用户聊天，未另派复核或开展后续研究。

最终 **PASS_full_frozen_M70**；科学阻断 0，正式形式／科学／措辞／排版修正均 0，唯一正式非作者复核计数 1。完整冻结任意图 C=16 终点及对应 M67 集中连通严格二点终点通过；更广 M66/M65 不自动认证。报告完成后停止本轮复核。
