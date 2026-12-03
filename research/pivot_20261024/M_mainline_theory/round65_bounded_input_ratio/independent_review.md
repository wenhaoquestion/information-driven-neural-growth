# M65 唯一正式非作者独立复核

任务：P09-M65-BOUNDED-INPUT-RATIO。

结论：**PASS_restricted_results_general_target_open**。本次唯一复核内的措辞澄清已复验闭合，最终版本与原始字节档案均已绑定。

我未参与 M65 的作者推导、候选发展或常数简化。本轮只有这一次正式非作者独立复核，没有另派复核者，也没有以复核继续研究全域目标。开始检查 live STOP 时，`research/continuous_20261012/STOP.json` 不存在。唯一写入为本报告；作者稿、基线、冻结输入、旧交付和全局控制由本复核者保持只读。

本 PASS 仅认证容量交换引理、共同公共比例边源的受限界、M64 核加新纯标签源的受限 C=3 界，以及陈述的范围。一般 d+2≤q≤2d、任意质量与后验的平方根目标仍未解决；没有全域正向证明，也没有本域全部原分区发散反例。本报告不代表协调接收。

## 1. 读取范围与本次修正

完整阅读本轮 QUESTION.md、DISPATCH.json、DISPATCH_MESSAGE.md、THEORY.md、kernel_note.md、obstruction_note.md、RESULT_ZH.md、FAILED.md、COSTS.md、SOURCE_BINDINGS.json 和 review_baseline.json。旧来源有界读取仅为 M64 COORDINATOR_ACCEPTANCE.md、FAILED.md 全文，以及 THEORY.md 的 §1、§5、§6；只核对核的定义、旧结论范围和归因，不重审旧全史。

初次核验时，十项实际摘要同时与 baseline 的 original_sha256、sha256 一致，revision_log 为空；初始 baseline 自身 SHA256 为 `58428fdd226da4a34eb3470358bb95c0b2539badddaec1383cd100243ea602e3`。四项来源版本也全部匹配。

本次发现一处非阻断措辞歧义：主稿“尾部任意按每组至多 b 胞合并”单独表述不限制总组数，不能仅由组大小上限推出 ceil((a−h)/b) 的容量。kernel_note 已明确取恰 ceil((a−h)/b) 个非空组，因此所用数学构造和证明成立。已先通知主作者，在本次唯一复核内将一般尾部分组和纯锚尾部分组统一写明实际组数；这是同一打包条件的同步澄清，未改变分区构造、估计或常数。

已逐项读回 THEORY、RESULT_ZH、obstruction_note 和 FAILED 相对改前档案的精确差异：前三份只明确固定组数，FAILED 追加正式记录；无其他科学变动。当前 baseline 的单一 revision_log 正确记录这四份文件的前后摘要，original_sha256 十项保持初始值，review_baseline.original.json 保留原基线完整字节。修改后当前十项全部匹配，四份原字节档案分别匹配原摘要；本次措辞问题已闭合。

| 正式复核计数 | 数量 |
|---|---:|
| 科学阻断 | 0 |
| 科学修正 | 0 |
| 措辞修正 | 1 |
| 排版修正 | 0 |
| 正式独立复核次数 | 1 |

作者预基线科学修正 0、措辞澄清 2、排版修正 1，以及行政校验重试 1，均与本次正式计数分开。先前 C=8 到 C=3 是作者发展，不计正式修正。

## 2. 容量交换引理

原输入被 core 与非空实际储备胞 B_j 分割，core 的 P 是含 m 胞的真实分区；所有胞均为原不可分输入子集。储备胞对应互异标签 c_j，且 v(B_j) 的 c_j 坐标至少为 κM_j，其中 0<κ≤1。标签互异隐含 a≤d，是不重复支付父熵项的必要假设。

保留相关父坐标 θ_{c_j} 最大的 h 项。对任何尾部 j，连同所保留的 h 项共有 h+1 个不同坐标不小于 θ_{c_j}，故 θ_{c_j}≤1/(h+1)。这些是相关标签中的前 h 项即可，不必是所有父标签的前 h 项；并列任取不影响估计。又因 θ_{c_j}≥v(B_j)_{c_j}≥κM_j，全部尾部质量 T 满足

\[
R\ge\sum_{j\text{ 尾部}}\theta_{c_j}\ln(1/\theta_{c_j})
\ge\kappa\ln(h+1)\,T.
\]

core 或其他储备胞对同一标签的额外贡献不损坏这个论证：排名和尾坐标阈值始终对实际全父 θ 进行，尾标签不重复。

将尾部打包成恰 ceil((a−h)/b) 个非空组，每组至多 b 胞，这样的打包总能实现，例如任意排列后每 b 个一组、末组不足 b。每组的完整合并增量是该组质量乘 MI(J;Y)，至多该组质量乘 ln b。于是同一个真实分区的胞数及风险满足

\[
N=m+h+\left\lceil\frac{a-h}{b}\right\rceil,
\qquad
\mathcal R(Q)\le\mathcal R(P)+\sum_jF_d(v(B_j))+T\ln b
\le\mathcal R(P)+\sum_jF_d(v(B_j))+
\frac{R\ln b}{\kappa\ln(h+1)}.
\]

这里完整的 core 风险和全部储备胞既有聚合内部熵都保留；没有把它们换成较小的原叶熵。各尾组不交，外部胞不变，没有跨方案拼接或分流。只有进一步实际验证 N≤d，才成为本题容量内的 U_d 上界。

边界处理成立：core 为空时 m=0；h=a 时尾部空、容量 m+a 且无增量；h=0 只能用质量形式，不除以 ln1；a=0 或 1 不使用 1≤h<a 的公式；κ=1 是纯储备胞特例。R=0 时实际标签纯同一类，与多个正质量互异标签条件不相容时，只表示不存在该分解，并不引入额外源假设。零坐标、并列及任意小正质量均未被排除。

引理本身不需要 q≤2d，但也没有免费提供一般 M65 源所需的实际分解、终端容量和完整聚合熵控制。主稿保留这三项兼容性的未解缺口是准确的。

## 3. 共同公共比例边源

各边输入的两个端点互异，且与公共标签 0 不同；同一 ε∈[0,1] 适用于全部输入。质量可以任意不均匀，边集无需是完整图。每个后验熵均为 h(ε)+εln2，因此原完整 I 准确等于该数。

把原输入配成恰 ceil(q/2) 个大小至多 2 的实际胞，q≤2d 保证容量。对这一固定 Z=f(X)，H(X|Z)≤ln2，即使条件质量不均匀也成立。独立公共事件和公平端点 V 仅表示原后验，不进入 Z。完整风险差为

\[
\mathcal R(Z)-I
=\varepsilon\bigl[H(V\mid Z)-H(V\mid X)\bigr]
=\varepsilon\operatorname{MI}(X;V\mid Z)
\le\varepsilon\ln2.
\]

因为 I≥εln2 且 R≥I，得到 U_d≤2I≤2√(IR)。没有条件化掉原内部熵，也没有把两个端点作为可独立路由的输入。ε=0 时直接为零风险；ε=1 时公共标签缺失但仍合法，均不作零风险商。本结果没有覆盖各输入公共比例不同或一般后验。

## 4. 加任意新纯标签的 M64 核

### 4.1 真实源、容量域与完整熵

n≥5，q₀=n(n−1)/2、d₀=n+1；每条边质量 t/q₀，后验仍为公共标签 1/2、两端点各 1/4。a 个新纯输入各使用独立且与核不重叠的标签，质量 μ_j>0，总和为 1−t。a=0 时 t=1，a>0 时 0<t<1。真实 q=q₀+a、d=d₀+a，全部原质量正、实际标签恰 d、没有新增可分原子。

q−d=q₀−d₀≥2，且 q≤2d 等价于 a≥(n²−5n−4)/2。原核熵的齐次性及标签支撑互不相交准确给出

\[
I=tI_0,\quad I_0=\tfrac32\ln2,
\qquad
R=tR_0-t\ln t+\sum_j\mu_j\ln(1/\mu_j),
\quad R_0=\ln2+\tfrac12\ln n.
\]

所以 R≥tR₀≥tI₀>0，R 也大于等于所有纯锚坐标熵之和。这里使用的是原完整 I，没有把核的质量 t 丢掉或把聚合风险换回原风险。

### 4.2 两个完整真实分区

第一种分区为整核一胞、全部新纯输入各自一胞，容量 a+1≤d，完整风险恰 tR₀。对 5≤n≤15，由 n<16 得 R₀≤3ln2=2I₀，故归一风险至多 √2。这个分区已经覆盖小 n 的全部合法 a、t 和纯质量。

对 n≥16，写 L=ln n。容量约束给 a≥n²/4≥64；其中所需比较等价于 n²−10n−8≥0，可直接写成 (n−16)(n+6)+88≥0。令 k=floor(a/4)，保留最重 k 个纯输入，把其余分成恰 ceil((a−k)/4) 个非空组、每组至多 4 个。整数上取整余量至多 3/4，所以

\[
k+\left\lceil\frac{a-k}{4}\right\rceil
\le\frac{7a}{16}+\frac34\le\frac a2.
\]

最后一步只需 a≥12，已被满足；纯锚胞数因而至多 floor(a/2)。尾质量 T 的熵估计使用实际 μ 排序和实际父标签熵：每个尾质量≤1/(k+1)，且 k+1>a/4≥n²/16≥n，故

\[
T\ln(k+1)\le\sum_{j>k}\mu_j\ln(1/\mu_j)\le R,
\qquad T\le R/L.
\]

各纯组完整风险至多组质量乘 ln4，总锚风险≤(ln4)R/L。该费用没有把新标签识别视为免费保留，也没有假定 μ_j 均匀或有正下限。

核的原输入配成 ceil(q₀/2) 个至多两输入胞。保留完整原核熵后，核风险≤tI₀+tln2=(5/2)(ln2)t。单个余胞实际增量为零，不影响此上界。两部分合并的胞数满足

\[
\left\lceil\frac{q_0}{2}\right\rceil+
\left\lfloor\frac a2\right\rfloor
\le\left\lceil\frac{q_0+a}{2}\right\rceil\le d.
\]

这一奇偶不等式对全部整数 q₀、a 成立，因此第二种分区真实可用，不靠平均容量或分数胞数。

### 4.3 统一常数及量词

n≥16 时 R₀≤L。以 c₀=(3/2)ln2、c₁=(5/2)ln2、c₂=ln4 记常数，上述两个分区给

\[
U_d\le\min\{tL,c_1t+c_2R/L\}
\le c_1t+\sqrt{c_2tR}.
\]

后一步只用非负数的 min(x,c+y)≤c+min(x,y)≤c+√(xy)；乘积中的 L 正好消去。它表示从两份完整实际分区中取一份，没有混合分区、分别取不相容层或拆分输入。由于 R≥c₀t，

\[
\frac{U_d}{\sqrt{IR}}
\le\frac{c_1}{c_0}+\sqrt{c_2/c_0}
=\frac53+\sqrt{\frac43}<3.
\]

严格不等式可由 √(4/3)<4/3 得到，无须科学数值计算。结合小 n，受限家族的 C=3 对所有合法 a、t 和全部正纯输入质量统一成立。任意小 t 或极端不均匀 μ 均在证明范围内。这排除了该家族作为发散反例，并未证明一般源都属于该家族。

## 5. 同链、未解范围、成本及归因

在冻结域 q≥d+2 中，以上 at-most d 实际分区可沿原输入子集细分到恰 d 胞，风险不增；再仅在终端胞内部逐对合并，即得到同一真实 q→d 链。合并风险单调非减，所以各层不超过该终端风险。所有原内部熵、实际风险更新和末 d 胞保留；没有新增 M63 的逐层指数结论。

一般源 I=0 时正质量输入均纯，按标签分组可得到零风险，缺失标签不影响之后细分；R=0 被包含。I=R>0 时所有分区风险夹在 I 与 R 之间而相等。严格 0<I<R 的一般源仍可能没有合适的 core/储备分解或没有可控的已有聚合熵；三个待闭合条件不能由本引理或受限家族结果自动推出。

M64 的发散族 q/d 无界，本轮没有拿域外族直接反驳 q≤2d；加入纯锚后的允许分区不能被强制限制为每个锚标签独占一胞。M64 核的确切定义和归因保持原样，既有简单 min(R,I+ln2) 基线、q=d+1 旧核、未认证选题讨论及标准熵恒等式均未重新计作全域结果。

COSTS 保留 q 个输入、qd 个后验坐标、实际分解发现与 κ 核验、相关父坐标和质量选择、分区比较与拒绝、精度、聚合、路由、重拟合、日志和存储。q≤2d 不意味着常数读取或搜索成本；真实补链仍需 q−d 次合并。符号分区数量 Σₛ₌₁ᵈ S(q,s) 未被求值或枚举。容量交换不认证一般 core 搜索成本。

容量接口、受限家族分区和 C=8 到 C=3 的简化均明确归属于本轮参与作者；这些作者未被当作正式独立复核者。没有外部原创性认证、G8/GN 独立预算或训练收益结论，也没有干涉 R14 或重开已关闭路线。

## 6. 最终摘要绑定

以下 16 项均已实际读取或按已读改前字节逐项核验，并实际计算 SHA256。前 10 项为当前基线文件，第 11 项为当前 baseline；其后 5 项保留初始 baseline 与四份改前原字节。改前 Markdown 内的相对链接按原 M65 目录语义理解，未为档案目录改写任何字节。

| 文件 | 实际 SHA256 |
|---|---|
| QUESTION.md | `5d0f9ebe8fdd2c7a0f0c51d3a3243a44550a63a4a49febf7e54e669f14ee1233` |
| DISPATCH.json | `72457f9895b98a19b81fa8ff3846d170e764c98bddd5d21500b95591be814d8b` |
| DISPATCH_MESSAGE.md | `e233ff8212c4dd335dee66c9037b0c445697b26e143d04fed5b807ee495a359a` |
| THEORY.md | `da152d4f11842899558263819e7c026c1d631df7b1ae103571aaca08effb6ad3` |
| kernel_note.md | `2ca5a7c09bb10b4f2d54c1dda240f0243f8e773c08e878b688181b0b72f7f3e9` |
| obstruction_note.md | `1132f0302d5180760c54b2a1b711f8268179cd7224c236a5d669fd0bae26d400` |
| RESULT_ZH.md | `33cf0389d9f313f16d6f805a3f3f4153e0c6eb2650fb4f37ac2ce13e2f5a8607` |
| FAILED.md | `d6701124f8ec0836b6aa0efb4ee9767d9e904f4834857e80e8463e35c4b06516` |
| COSTS.md | `7f334b427810bb5aadfab0b9f23cac740d34df91595c915372541f26bdeea2f0` |
| SOURCE_BINDINGS.json | `daec42ab6cd65cd706076433ac0531aef4b260a91a992aeb8c49b853dca8c055` |
| review_baseline.json | `ac59bf717a2a62ebc3d5d63a4b93d1d975fa3285ca46b69faa5da5d8752d5a4d` |
| review_baseline.original.json | `58428fdd226da4a34eb3470358bb95c0b2539badddaec1383cd100243ea602e3` |
| original_baseline/THEORY.md | `287112491b51da12cf816e79022d5c048dd03f6dae1e3b1a000f34f2f79fe09e` |
| original_baseline/RESULT_ZH.md | `f52cd192d56a0dc4d801f85a134a62f80c19db1e01807855922bbcb54632633f` |
| original_baseline/obstruction_note.md | `0590a0cb5e01b314502ea6ca516f4f0604d1e371576716b2404edb651e7ac1ec` |
| original_baseline/FAILED.md | `1f2565db3d24a7db5593018ef845d7d6c4d5f44911a18a641cdef9ab76d45422` |

四项来源文件的实际摘要与 SOURCE_BINDINGS.json 逐项一致：

| 来源路径（相对本轮目录） | 实际 SHA256 | 本次读取范围 |
|---|---|---|
| QUESTION.md | `5d0f9ebe8fdd2c7a0f0c51d3a3243a44550a63a4a49febf7e54e669f14ee1233` | 全文；冻结量词及受限交付许可 |
| ../round64_terminal_square_root/COORDINATOR_ACCEPTANCE.md | `8430944a0241ddbf7bd4606e86ef0492a99d9a4c74dff603dc97e830c3b75fe8` | 全文；旧负向接收范围 |
| ../round64_terminal_square_root/THEORY.md | `b1ee24b969b6b5b9ddb90df59302ad92bae3824572f4382587b8347602e14860` | §1、§5、§6；摘要绑定整个文件版本 |
| ../round64_terminal_square_root/FAILED.md | `d2a88abfa0a39e62daf02f2b94fb4e657edee4e78a1158b244534edd85b29584` | 全文；作者发展、归因和范围 |

## 7. 执行终点

定稿前再次检查 live STOP，仍不存在。本次科学数值、源实例化／采样、候选或风险枚举、扫描、模拟、训练、外部检索、安装、付费和上传均为 0；文件读取、字节差异及 SHA256 验证仅属行政工作，不作为科学证据。本复核者仅写 independent_review.md，未改作者或冻结文件、基线、档案、旧交付和全局控制，未操作用户聊天，也未干涉 R14。

最终结论为 **PASS_restricted_results_general_target_open**：科学阻断 0、科学修正 0、正式措辞修正 1、正式排版修正 0。容量交换引理与两类受限源结论通过；一般 M65 目标保持开放。完成本报告后停止这一次正式复核，不另开复核或后续科学方向。
