# M71 唯一正式非作者独立复核

任务：P09-M71-GENERAL-POSTERIOR-TERMINAL。

结论：**PASS_full_frozen_M71**。对所有 d≥2、d+2≤q≤2d、正质量归一化且后验属于闭 d 标签单纯形的原源，原全部非连续 at-most d 分区最优值满足 U_d≤16√(IR)。常数独立于声明标签数、输入数、后验支撑数、质量及偏置；纯输入、零坐标、缺失标签、并列及 I=0／R=0／I=R 均包含。该结论闭合 M65 原同域 q/d≤2 的完整终端问题，不推出 M63 每层指数、G8/GN 独立预算或训练收益。

我未参与本轮作者推导或作者交叉核算。本次为唯一正式非作者独立复核，未派第二位复核者。开始及定稿前检查 live `research/continuous_20261012/STOP.json`，未发现活动停止文件。本报告不代表协调接收。

## 1. 读取、历史版本及计数

完整读取本轮三冻结、THEORY、kernel_note、obstruction_note、RESULT_ZH、FAILED、COSTS、SOURCE_BINDINGS、主作者与边界作者实际首稿，以及 review_baseline.json。kernel 首稿实际字节已读取并确认与已全文读取的 kernel_note 逐字相同。两份预基线澄清前全文也实际读取作完整文件差异，与已全文读取的当前正文逐字核对未改部分；差异只有相应旁述及边界稿修订记录。因此全部 15 项基线内容及两个历史版本均在本次检查范围内。另核 15 份 original_baseline 实际副本。

M70 接收 JSON、M65 原 QUESTION 与接收 JSON 本轮全文读取；M70 THEORY、M68 THEORY 已在对应前轮全文检查，本轮核未变版本及当前调用的接口范围，没有重审旧全史。

作者预基线的两个同源措辞澄清已正确完成：主稿和边界稿曾把更强的 2ln2·E≤I 旁述为二元专属，当前正文仅使用并证明一般闭后验的 E≤I。实际改前全文保留，全部公式未改。更强不等式也适用于一般后验：逐后验令 e=1−p_max，最大坐标≥1/2 时用二元粗化和熵弦界；最大坐标<1/2 时，−ln(1−e)≥2ln2·e 对 e≥1/2 成立；最后按原质量求和。该说明只核历史澄清准确性，不是本轮定理依赖或新增结果。

| 正式复核事项 | 数量 |
|---|---:|
| 科学阻断 | 0 |
| 形式修正 | 0 |
| 科学修正 | 0 |
| 措辞修正 | 0 |
| 排版修正 | 0 |
| 唯一正式非作者复核计数 | 1 |

没有审中修订或待修问题，revision_log 为空。作者预基线科学修正 0、措辞澄清 2 处（同一辅助范围旁述问题）、排版修正 0、行政重试 0、运行故障 0，与本次正式计数分开保留。

## 2. 原风险和声明维数的端点

F 是非负、一阶齐次的完整加权熵。对任意原输入分区，熵凹性及超可加性给 I≤R(Q)≤R。

R=0 时正质量输入全部在同一纯标签；I=0 时每个输入纯，按其原标签分组至多 d 胞且风险为零；I=R>0 时每份原分区的风险均等于 R。这些情形无需定义 α 或任何零量商。若需要恰 d 胞，q≥d+2 保证可继续细分原输入集合，即使只有一个实际标签也不受影响。

所有后续计数始终使用声明的全部 d 个标签。缺失父坐标归稀有集合，质量与熵贡献取零，但仍计入 r=d−c。没有把声明 d 替换为实际出现标签数后错误沿用 q≤2d。原允许类仍是全部非连续 at-most d 分区；每个分支构造其中一个见证，而非限制最优值的量词。

## 3. 二元两胞核的质量恢复和闭端点

对总质量 M>0 的任意有限二元输入，原二元内部熵 J 和父熵 K 均随 M 一阶缩放。先归一化时 J'=J/M、K'=K/M，所以局部参数 γ=√(J'/K')=√(J/K) 不改变；乘回 M 后 4M√(J'K')=4√(JK)。没有漏掉块质量。

若 K=0，全部输入同为一种纯标签；若 J=0<K，按两种纯标签分组，两胞零风险。正风险时 J≤K，选择父概率较小的一侧为叶，t∈(0,1/2]，γ∈(0,1]、τ=t^γ∈(0,1)。按原输入该侧概率 s_i≤τ 或 >τ 选出同一原指标低／高分区。

归一化低胞完整熵≤φ(b)=b ln(e/b)，且原低熵≥b f(τ)。M68 标量引理在本参数域给 2J_low/γ 加一份 γMtln(1/t)；高胞交叉熵的中心项由原高熵支付，叶端实际质量≤Mt，再加一份相同父项。因 Mtln(1/t)≤K、2/γ≥1，得到

\[
\mathcal R_{\rm bin}\le2J/\gamma+2\gamma K=4\sqrt{JK}.
\]

纯中心低输入没有错误叶质量，纯叶高输入没有错误中心质量；零项直接取零，不计算 f(0)。J=K 时 γ=1 仍合法，t=1/2、阈值并列、空组同样覆盖。该核不使用二元源的输入数上限，故原 d=2（冻结域 q=4）与任何局部块都可调用。它只选原输入分组，不拆成可独立路由的伪原子。

## 4. 同主标签块的精确原标签恢复

对同一标签 h 概率均>1/2 的非空原块 S，令 ε_i=1−p_i(h)∈[0,1/2)，尾分布为 r_i。逐输入准确链式分解是 I_S=J_S+L_S，其中 J_S=Σm_i h(ε_i)，L_S=Σm_i ε_iH(r_i)。ε_i=0 的尾项直接为零，无需定义条件商。

二元投影向量 m_i(1−ε_i,ε_i) 与原输入一一对应。二元核选择至多两个原指标胞，之后在原标签空间按这些相同指标执行分组。每个实际输出胞 A 的完整熵精确等于二元风险加

\[
T_A H\left(\frac{\sum_{i\in A}m_i\varepsilon_i r_i}{T_A}\right),
\qquad T_A=\sum_{i\in A}m_i\varepsilon_i.
\]

条件于尾事件，用原输入编号作为辅助变量，尾项≤Σ_{i∈A}m_iε_iH(r_i)+T_A ln B，其中 B 是块内输入数上界。它对二元核实际选出的每个胞都成立，并不另选一份恢复分区。T_A=0 时尾项为零。输入身份熵的字母表至多 B，尾标签支撑可任意大，因此没有隐藏 ln d 或支撑数因子。

两胞求和后得到完整原块风险≤4√(J_SK_S)+L_S+E_S ln B。残余熵 L_S 和全部尾质量均完整归还一次。二元熵弦界 2kE_S≤J_S 在 ε_i<1/2 上合法；B=8 时 ln8=3k，返回项≤L_S+(3/2)J_S≤(3/2)I_S；B≤10 时 ln10<4k，返回项≤L_S+2J_S≤2I_S。没有用较小的投影 J_S 冒充原 I_S。

## 5. 跨块预算与 Cauchy

每块 K_S 是其真实原聚合父向量的一次标签粗化熵，所以 K_S≤F(Σ_{i∈S}m_ip_i)。不同块原输入集合不交；补上其他未列输入作为额外组，完整分组风险不超过原父 R。因此

\[
\sum_SJ_S\le\sum_SI_S\le I,\qquad
\sum_SK_S\le\sum_SF\left(\sum_{i\in S}m_ip_i\right)\le R.
\]

各块主标签不同意味着它们使用不同二元映射，但上述逐块比较不要求全源存在共同二元映射。Cauchy 给 Σ_S4√(J_SK_S)≤4√(IR)，确实只支付一次原父预算。局部参数可以依赖本块 J_S/K_S；原风险最终通过真实块质量、尾恢复及此求和回到原 I/R，未重新设置全源内部熵。

纯主标签块有 J_S=K_S=L_S=0，一胞即可；空输入类不生成块。子块质量可任意小，齐次化后不遗失其权重。

## 6. 大预算、稀有质量和一般 MAP 分支

一般后验 I 可超过 ln2，主稿先行处理 I≥k 是必要且正确的：原输入至多二个打包，ceil(q/2)≤d，完整风险≤I+k≤2I≤2√(IR)。其他正风险情形固定原 α=(1/4)√(I/R)，0<α≤1/4；若 αR≥k/4，同一两两打包界≤I+4αR≤2√(IR)。

其余情形为 0<I<k、αR<k/4。常规坐标 θ_j≥ρ=exp(−k/α)，稀有坐标 θ_j<ρ；零坐标取零熵。稀有总质量满足 β≤αR/k<1/4，故 c≥1，且 cρ≤1。

若 r<5c 且 c≥2，至少两个父坐标≥ρ，从而 maxθ≤1−ρ、R≥−ln maxθ≥ρ。又 d=c+r<6c≤6/ρ，并有 I=16α²R≥16α²ρ。因此

\[
\ln d<\ln6+k/\alpha,\qquad
\ln(1/I)\le k/\alpha+2\ln(1/\alpha),
\]

后式只丢弃负项 −ln16，方向正确。MAP 原分区至多 d 胞，错误率 E≤I<k<1 来自 H(p)≥−ln p_max≥1−p_max。一般后验这里不必满足 E≤1/2。

完整 Fano 型界 H(Y|Z)≤h(E)+Eln(d−1) 保留错误事件熵。对所有 E∈[0,1] 有 h(E)≤Eln(e/E)，且 φ 在 [0,1] 单调，故风险≤I[1+ln(1/I)+ln d]。用 1+ln6<3、k<3/4、2ln(1/α)≤1/α、3≤3/(4α)，括号≤(2k+7/4)/α<4/α，得到≤4I/α=16√(IR)。父下界仅用于 c≥2 的本分支，未向 c=1 外推。

## 7. 坏类完整质量与风险

输入分为 B₀：p_max≤1/2，B₁：p_max>1/2 且唯一主标签稀有，以及 A：p_max>1/2 且唯一主标签常规。三类不交并穷尽全源；最大概率恰1/2 的并列输入进入 B₀，不获得免费主端。

B₀ 输入熵≥−ln p_max≥k，故质量≤I₀/k。B₁ 输入至少一半质量在稀有主标签，其总质量≤2β。于是 M_B≤I₀/k+2β≤I₀/k+2αR/k。这个估计没有把弥散输入也当作至少一半稀有的输入。

任意至多 b 条原输入合组，完整熵≤原内部熵和+组质量 ln b，由输入编号熵直接得到，适用任意支撑和偏置。对八输入坏类打包，风险≤I_B+3I₀+6αR≤4I_B+6αR。若全部坏类至多十条且合为一个胞，ln10<4k 给风险≤I_B+4I₀+8αR≤5I_B+8αR。两式均保留 I_B，没有把坏输入删除或用其投影熵替代。

## 8. 同一真实容量与剩余分支

r≥5c 时，A 按唯一常规主标签 h 分类，每类恰分 ceil(N_h/8) 个至多八输入块；每块至多两胞。B 恰分 ceil(N_B/8) 个至多八输入胞，空类为零胞。每条原输入整体且只在其一个块／坏组内出现。总容量为

\[
|\mathcal Q|\le2\sum_h\lceil N_h/8\rceil+\lceil N_B/8\rceil
\le N_A/4+2c+N_B/8+1
\le q/4+2c+1\le d/2+2c+1\le d.
\]

最后由 d=c+r≥6c、c≥1 得 d/2≥3c≥2c+1。所有 ceiling 余数和二元细分均已计入；中间给空类保留额外上界只会放宽，不产生实际空胞。仅用声明 d 和全局 q≤2d，不假设各主标签类或子块符合任何输入容量比。

这份同一分区中，好块风险≤4√(IR)+(3/2)I_A，坏类风险≤4I_B+6αR，合计≤4√(IR)+4I+6αR≤(19/2)√(IR)。没有把不同分区的容量与风险混拼。

剩余 c=1、r<5c 给 d≤5。d=2 已由二元核覆盖；d=3,4,5 时 q≤10，全部好输入有同一主标签，作为一个至多十输入块得至多两胞，全部坏输入合一胞，最多三胞≤d。完整风险≤4√(IR)+2I_A+5I_B+8αR≤11√(IR)。好类或坏类为空时相应胞省去；没有假设 c=1 时 R≥ρ。

端点、d=2、大 I、大 αR、r<5c 且 c≥2、r≥5c、以及 c=1 的小维情形穷尽全部冻结源。最大声明常数为 16。

## 9. 循环三点族的全分桶方法障碍

边界稿族取充分大偶数 n，L=ln n、ε=L^(−2)，声明 d=n+1、q=2n。n 个叶构成简单循环，每边的后验在中心为1−2ε、两叶各ε，复制两次，各质量1/(2n)。质量正规化、所列概率严格正、全部标签出现，且 n≥3 时 d+2≤q≤2d，属于 M71 原域。

每叶属于两条循环边、各边两副本，因此父叶质量准确为2ε/n。原 I=h(2ε)+2εln2，父 R=h(2ε)+2εln n。使用 h(x)=xln(1/x)+x+O(x²)，得到 I∼4ln L/L²、R∼2/L。于是 α=√(I/R)/4 的量级为 √(ln L/L)，αR→0、I<ln2 最终成立。

叶自信息 L+2ln L−ln2 远大于 k/α 的量级 √(L/ln L)，故每叶父质量<ρ，而中心为唯一常规标签。旧 M70 此时 c=1、r=n、b=n/2，每桶恰两个叶。所有这样的桶父质量均4ε/n；其阈值负对数 α(L+2ln L−ln4) 的量级为 √(Lln L)，大于 ln(1/ε)=2ln L，故阈值<ε。

对任意二叶分桶，每桶至多容纳一条简单循环内边，因此 n/2 个桶总共至多 n/2 条内边，至少 n/2 条循环边跨桶。每边两个相同副本使至少一半原质量同时有两个高桶，量词覆盖全部这些二叶分桶，而不是某一种排列。与此同时 I/α=4√(IR)→0，所以不能统一以 O(I/α) 控制该旧路线的多高桶原质量，也不能靠重排二叶桶消除所有多高桶。

同源将每边两个相同后验副本合组，得 n≤d 个真实原胞，风险恰 I；所有聚合风险≥I，所以 U_d=I，最优归一比√(I/R)→0。这仅是原有桶路由自动条件的方法障碍，既非全分区反例，也未与最终肯定结论冲突。整个验证是符号渐近和组合计数，未实例化、扫描或枚举来源。

初始低错误坐标观察也正确：MAP 之外每个 p_j≤1/2，且 h(p_j)≤2p_jln(1/p_j)，相加≤2H(p)。它只处理低坐标原熵费用，未被冒充已支付多高桶容量。

## 10. 同链、M65 原题范围及费用

任何分支输出不足 d 胞时，可利用 q≥d+2 在终胞内部按原指标细分至恰 d 胞，完整风险不增；随后从原 q 单胞出发，只在这些终组内部逐对合并，恰 q−d 步达到同一终点，中间风险不超过终点。纯输入、缺失标签和等熵端点也使用原声明 d。

已全文对照 M65 QUESTION：d≥2、d+2≤q≤2d、任意闭 d 标签后验、全部原 at-most d 分区与 I/R 定义均相同。因此本轮确实完成原 M65 未闭合的完整终端，而不是缩为固定支撑、连通、集中或某个主标签优势子类。旧 M65 接收的受限家族及条件容量交换仍保留其历史归因，不作为本证明隐含前提。q/d 无界的 M64 域不包含在这里。

COSTS 保留原 q×d 稠密或实际稀疏坐标及索引、原父量与内部熵、声明／实际标签数、零量判断、主标签分类、固定顺序分块、每块质量和 J/K、局部二元阈值及精度、完整尾标签恢复、跨块结算、候选评价与拒绝、路由、聚合、补链、模型重拟合、日志和存储。至多八个输入不表示其后验支撑或读取成本为常数；投影从未删除原后验。理论存在性不承诺维度无关位复杂度、算法最优性或实际训练收益。

三位参与者按作者归因，作者交叉核算不计正式非作者复核。本报告不认证外部原创性、旧全部数学终审、M63 逐层指数或 G8/GN 独立相邻预算。

## 11. 当前、原副本与来源版本绑定

全部摘要由实际字节计算。15 当前项、15 原实际副本及当前 baseline 共 **31 项**。原／当前映射一致，副本逐字相同；归档相对链接按原轮目录解释，未修改历史字节。三首稿及两份预基线改前全文都已包含在这 31 项中。

| 当前文件 | 实际 SHA256 |
|---|---|
| QUESTION.md | `3262e55bf370e12a7ca6e6f0e06c3909592f5280157f8ff9865deda8f6acce9c` |
| DISPATCH.json | `71be160f38c8ad8dd47ba61e4d10963552f81d133763ecf94d1bfc83b5616ccb` |
| DISPATCH_MESSAGE.md | `03045bf4bd88ccf19b14e2bf62cbb1164ff1e369c508f5b7401c6382fe8b2172` |
| THEORY.md | `a1cf200273abf8343fd9d9e2476ba327e963cc57bbfd9ed77f396c0ea8b95bea` |
| kernel_note.md | `6a5ee8672e16ae4a91032e994ab30aab8fd248f3dcb19614f1e4fbe13b87b5d7` |
| obstruction_note.md | `ab1a7dc8e697d35ae34be0a7a5409c0275cf650b112bceafa1e35d8b71df0797` |
| RESULT_ZH.md | `15ee0d484dfb66d4c63c5c23e0c9e3febd52f32e9fa5259d2516424a56e99b07` |
| FAILED.md | `3eed5cea989d2460ef3392719a00f773058dd106ab30f43de68cfedbced014e1` |
| COSTS.md | `ca6b371033b38487ee33b81302e12fad4b8bb88659a498033d03b21696862859` |
| SOURCE_BINDINGS.json | `b95286289cdc1048d1f64c57cd74db01bf2d5d095f1e65242a54438c0988132b` |
| THEORY_first_draft.md | `df40e75dd74ecefbdf1f1be17aba9d5d7a754f664c64b8b8cd283630b42b230b` |
| kernel_first_draft.md | `6a5ee8672e16ae4a91032e994ab30aab8fd248f3dcb19614f1e4fbe13b87b5d7` |
| obstruction_first_draft.md | `80f0171d52fb8c54d70462c282fbe324dac6e9266e96b394ed1c5eb7a458f1c3` |
| THEORY_before_scope_clarification.md | `491f3828d7b38e063af23b485c77d867e3e876370aab9172c648095c3733a2a8` |
| obstruction_before_scope_clarification.md | `d9a9358355b809485999eaef752e5e4834eb8a652d8c676a47bce1837b1f82e9` |
| review_baseline.json | `d980bf35ccef0fc70df5dcc9c048992b202c387beecd263e9648758f53ae3f01` |

| 原始实际字节副本 | 实际 SHA256 |
|---|---|
| original_baseline/QUESTION.md | `3262e55bf370e12a7ca6e6f0e06c3909592f5280157f8ff9865deda8f6acce9c` |
| original_baseline/DISPATCH.json | `71be160f38c8ad8dd47ba61e4d10963552f81d133763ecf94d1bfc83b5616ccb` |
| original_baseline/DISPATCH_MESSAGE.md | `03045bf4bd88ccf19b14e2bf62cbb1164ff1e369c508f5b7401c6382fe8b2172` |
| original_baseline/THEORY.md | `a1cf200273abf8343fd9d9e2476ba327e963cc57bbfd9ed77f396c0ea8b95bea` |
| original_baseline/kernel_note.md | `6a5ee8672e16ae4a91032e994ab30aab8fd248f3dcb19614f1e4fbe13b87b5d7` |
| original_baseline/obstruction_note.md | `ab1a7dc8e697d35ae34be0a7a5409c0275cf650b112bceafa1e35d8b71df0797` |
| original_baseline/RESULT_ZH.md | `15ee0d484dfb66d4c63c5c23e0c9e3febd52f32e9fa5259d2516424a56e99b07` |
| original_baseline/FAILED.md | `3eed5cea989d2460ef3392719a00f773058dd106ab30f43de68cfedbced014e1` |
| original_baseline/COSTS.md | `ca6b371033b38487ee33b81302e12fad4b8bb88659a498033d03b21696862859` |
| original_baseline/SOURCE_BINDINGS.json | `b95286289cdc1048d1f64c57cd74db01bf2d5d095f1e65242a54438c0988132b` |
| original_baseline/THEORY_first_draft.md | `df40e75dd74ecefbdf1f1be17aba9d5d7a754f664c64b8b8cd283630b42b230b` |
| original_baseline/kernel_first_draft.md | `6a5ee8672e16ae4a91032e994ab30aab8fd248f3dcb19614f1e4fbe13b87b5d7` |
| original_baseline/obstruction_first_draft.md | `80f0171d52fb8c54d70462c282fbe324dac6e9266e96b394ed1c5eb7a458f1c3` |
| original_baseline/THEORY_before_scope_clarification.md | `491f3828d7b38e063af23b485c77d867e3e876370aab9172c648095c3733a2a8` |
| original_baseline/obstruction_before_scope_clarification.md | `d9a9358355b809485999eaef752e5e4834eb8a652d8c676a47bce1837b1f82e9` |

六项来源版本均与 SOURCE_BINDINGS.json 一致：

| 来源 | 实际 SHA256 | 读取和使用范围 |
|---|---|---|
| QUESTION.md | `3262e55bf370e12a7ca6e6f0e06c3909592f5280157f8ff9865deda8f6acce9c` | 本轮全文；闭后验、声明 d、端点及完整终点 |
| ../round70_arbitrary_graph_two_support_terminal/COORDINATOR_ACCEPTANCE.json | `a38fc719ce12f8c15d00be0c70c5c138faad3047d4764417b40d771cbfa5cf3d` | 本轮全文；M70 已接收范围与一般后验缺口 |
| ../round70_arbitrary_graph_two_support_terminal/THEORY.md | `af7dc91ce4576388981ee68c6b256dd43fd77836e35ca6de71842ef4ae571dab` | 上一轮全文；本轮核未变版本及原预算分类／容量背景 |
| ../round68_concentrated_multistar_terminal/THEORY.md | `9c83f3c3e3ba55857a3aff2d212332a399bf89ef592ce49994836b782a0a16c3` | 此前全文及标量核查；本轮核未变版本和当前二元核实际参数域 |
| ../round65_bounded_input_ratio/QUESTION.md | `5d0f9ebe8fdd2c7a0f0c51d3a3243a44550a63a4a49febf7e54e669f14ee1233` | 本轮全文；确认 M65 原完整问题与当前冻结域一致 |
| ../round65_bounded_input_ratio/COORDINATOR_ACCEPTANCE.json | `707b6816b06729f9357e8e4aa0675b70a0e135efef706a3d03762aecee3fc2fc` | 本轮全文；受限历史结果和旧完整终点未解范围 |

历史文件独立版本记录（已包含上述 31 项，不重复增加绑定数）：

| 历史文件 | 实际 SHA256 | 历史状态 |
|---|---|---|
| THEORY_first_draft.md | `df40e75dd74ecefbdf1f1be17aba9d5d7a754f664c64b8b8cd283630b42b230b` | 初始多错误坐标与多高桶未解观察 |
| kernel_first_draft.md | `6a5ee8672e16ae4a91032e994ab30aab8fd248f3dcb19614f1e4fbe13b87b5d7` | 定长块完整作者首稿；与 kernel_note.md 逐字一致 |
| obstruction_first_draft.md | `80f0171d52fb8c54d70462c282fbe324dac6e9266e96b394ed1c5eb7a458f1c3` | 初始方法障碍与低错误坐标观察 |
| THEORY_before_scope_clarification.md | `491f3828d7b38e063af23b485c77d867e3e876370aab9172c648095c3733a2a8` | 保留辅助误差界范围旁述的真实改前全文；非当前有效措辞 |
| obstruction_before_scope_clarification.md | `d9a9358355b809485999eaef752e5e4834eb8a652d8c676a47bce1837b1f82e9` | 同一辅助范围问题的真实改前全文；非当前有效措辞 |

## 12. 执行终点

本次科学数值、源实例评价、风险／分区枚举、源采样、扫描、模拟、训练、外部检索、安装、付费和上传全部为 0。二元阈值、熵分解、整数容量、常数与渐近均为解析核查；文件读取、字节比较、JSON、精确差异、控制字符和 SHA256 仅属行政工作。

本复核者仅写本目录 independent_review.md，未改作者稿、三冻结、首稿、历史版本、实际副本、baseline、旧交付或全局控制。未操作其他用户聊天，未干涉 R20，未另派复核或研究后续方向。

最终 **PASS_full_frozen_M71**：C=16 的全部原闭后验终端及原 M65 同域完整终点通过；科学阻断 0，正式形式／科学／措辞／排版修正均 0，唯一正式非作者复核计数 1。报告完成后停止本轮复核。
