# M72 唯一非作者正式独立复核报告

**结论：PASS_full_frozen_M72。** 本次复核确认：对冻结域的每个声明维数 \(d\ge2\)、整数 \(q>2d\)、归一化正质量及任意闭 \(d\) 标签后验，存在同一条实际原指标链
\[
\mathcal Q_q\to\mathcal Q_{q-1}\to\cdots\to\mathcal Q_d,
\qquad |\mathcal Q_k|=k,
\]
每步恰合并两个当前非空胞，并对全部整数 \(d\le k\le q\) 同时满足
\[
\mathcal R(\mathcal Q_k)\le32\sqrt{IR[1+\ln(q/k)]}.
\]
这里始终使用同一原源的完整内部熵 \(I\) 与父熵 \(R\)。结论覆盖全部冻结域，不是仅单终端、容量网格或各层独立分区的结论。

## 1. 独立性、唯一性与暂停约束

复核者为 `unique_review`，未参与 M72 作者推导。此前各轮的独立复核不构成本轮作者工作。本轮正式非作者独立复核次数为 **1**，没有另派复核者，也未开展后续科学问题。本文件是此次首次写入的唯一原报告。

开始及交付前读取 live `research/continuous_20261012/STOP.json`：`active=true`、`mode=finish_current_then_pause`，明确允许当前 `P09-M72-SAME-CHAIN-LOG-RATIO-CURVE` 的唯一正式复核收尾；禁止后继派发。读回的 live STOP 与本轮 `STOP_snapshot.json` 字节一致。冻结派发中的旧继续语言不覆盖此较新人类暂停。本报告完成后暂停，不修改控制文件，不操作其他用户聊天。

| 本次正式复核计数 | 数量 |
|---|---:|
| 正式独立复核 | 1 |
| 科学阻断／未闭合问题 | 0 |
| 正式形式修正 | 0 |
| 正式科学修正 | 0 |
| 正式措辞修正 | 0 |
| 正式排版修正 | 0 |

作者预正式科学修正 0、STOP 范围措辞更新 1、排版修正 0；行政写入格式重试 1、错误路径读取命令重试 1；科学失败 0。这些历史计数未转记为正式复核修正。审中没有要求作者修改，当前基线 `revision_log=[]`。

## 2. 实际读取及原件核验

完整读取三冻结、主稿、两作者工作稿、结果、失败记录、成本、来源绑定、三份实际首稿、实际改前稿、精确差异、STOP 快照及基线。工作稿已经完整读取；保存的 `kernel_first_draft.md` 与 `kernel_before_stop_scope_update.md` 逐字相等，二者与工作稿仅首段 STOP 范围句不同，原段及修改段均已核对。保存的 unified diff 与实际两文件所生成的精确差异一致，没有公式或科学内容变化。

逐一读取实际字节并核验 16 当前文件、16 `original_baseline/` 原件：当前摘要等于 `sha256`，原件摘要等于 `original_sha256` 及 `original_byte_copy_sha256`，每对当前／原件逐字相同。三份首稿、改前稿均是独立存在的实际文件，不以摘要清单代替原字节。历史首稿中的阶段性界或当时 STOP 状态按其历史语义读取，没有冒充最终证明或当前控制状态。归档 Markdown 相对引用按原轮次目录解释，不改归档字节。

旧数学来源限定于已接收 M71 的二元任意输入数接口、齐次性、尾恢复及原预算。读取本轮绑定的 M71 接收文件，并定点核对该版本主稿 §2–4 及所需 MAP 接口；其全文已在前轮读过。不重审旧全史，不调用 M71 的有限输入比终端结论来替代 M72。

## 3. 最大原基数引理与真实逐胞链

对初始 \(s\) 个非空胞，按固定规则始终等分当前原输入个数最多的胞。其余输入并未拆开。每次增加一个胞，故从 \(s\) 到 \(q\) 的每个整数状态都出现，倒序每步正是合并两胞。

在当前 \(k\) 胞状态，最大基数 \(M_k\) 不超过任何先前最大基数。当前至多 \(s\) 胞仍为未拆初始胞；其他当前胞在最后生成时来自当时的最大胞，因此各自至少含 \((M_k-1)/2\) 个原输入。由此确得
\[
q\ge (k-s)(M_k-1)/2,
\quad k\ge2s\Longrightarrow M_k\le5q/k,
\quad \ln M_k\le2L_k,
\]
其中 \(L_k=1+\ln(q/k)\)。初始各胞基数至多 \(B\) 时，全过程另有 \(M_k\le B\)。该证明允许初始胞不等大、质量任意小、并列及单胞；估计属于一条固定序列，未按不同容量另选分区。

输入编号熵界给同一当前胞的完整风险不超过原内部熵和质量乘 \(\ln M_k\)。从全源一胞运行该序列，所有保留层 \(k\ge d\ge2\) 因而满足同一链上的 \(\min\{R,I+2L_k\}\)。

## 4. 固定二元证书、任意细分与完整原标签恢复

M71 §2 的二元接口对任意有限原输入数成立；局部总质量只须正，不必归一为 1。其 \(4\sqrt{J_SK_S}\) 界齐次，\(J_S=0\) 按纯二元标签分组，\(K_S=0\) 包含在内。没有从旧 \(q\le2d\) 终端定理外推此接口。

M72 每个父块仅选择一次二元原指标分区。任何后续细分的二元风险均不增，故其上界仍有效。对指定标签 \(h_S\)，\(I_S=J_S+D_S\) 是精确恒等式；尾质量 \(e_C\) 的条件熵通过当前胞原输入编号展开，给
\[
e_CH(\text{尾混合})\le\sum_{i\in C}m_i\epsilon_iH(r_i)+e_C\ln M_k.
\]
零尾质量直接取零，不除零。这里编号数由当前胞的原输入个数控制，允许原后验尾支撑无界，并未把尾向量拆成伪输入。

逐父块二元粗化只减小其父熵，且原父块不交，故 \(\sum J_S\le I\)、\(\sum K_S\le R\)。Cauchy 给总二元项 \(4\sqrt{IR}\)；不同父块可指定不同标签，不需要全源共同映射。原尾内部熵、坏输入内部熵和相应混合费在同一实际状态相加，没有重置原 \(I\) 或重复借父预算。

优势好输入采用 \(E_A\le I_A/(2\ln2)\)；一般 MAP 块则只使用 \(E_{\rm MAP}\le I\)，其指定概率允许不大于 \(1/2\)。两种条件没有混用。主稿 §3 的任意指定标签版本也包含纯输入和零分量。

## 5. 全域分支及多稀有标签的全部层

令 \(\kappa=\ln2\)、\(A=\sqrt{IR}\)、\(L=1+\ln(q/d)\)、\(T_k=A\sqrt{L_k}\)。先使用同一通用链：\(I\ge\kappa\) 给常数小于 3；\(I<\kappa\) 且 \(\alpha R\ge\kappa/4\) 给常数至多 4，其中 \(\alpha=\frac14\sqrt{I/(RL)}\)。不要求一般多标签内部熵小于 1。

剩余原预算固定 \(C,D,\rho=2^{-1/\alpha}\)，并由稀有标签自信息得 \(\beta\le\alpha R/\kappa<1/4\)、\(c\ge1\)。缺失标签仍计入声明 \(r=d-c\)，不偷换实际出现标签数。

当 \(r\ge5c\) 时，原输入分为弥散坏类、稀有主标签坏类和唯一常规优势好类。不交原预算给
\[
m_B\le I_0/\kappa+2\alpha R/\kappa,
\qquad E_A\le I_A/(2\kappa).
\]
取 \(B=\lceil4q/d\rceil\)，按固定原顺序将各好类打包为 \(\lceil N_h/B\rceil\) 个父块，将坏类打包为 \(\lceil N_B/B\rceil\) 个胞。每个好父块只用一个至多两胞证书。空类不产胞，整数计数
\[
s\le2q/B+2c+1\le d/2+2c+1\le d
\]
依赖 \(d\ge6c\) 与 \(c\ge1\)，包括等号边界。

先在固定胞内补至恰 \(d\)，再运行最大基数等分。补胞阶段不会增加最大基数，也不会破坏证书。\(k\ge2d\) 用引理，\(d\le k\le2d\) 用 \(B\le5q/d\)，得到全链 \(\ln M_k\le4L_k\)。同一状态有
\[
\mathcal R(\mathcal Q_k)\le
\min\{R,4A+I+(I/\kappa+2\alpha R/\kappa)\ln M_k\}.
\]
利用 \(L_k\le L\) 与 \(\min(R,b)\le\sqrt{Rb}\)，得到常数
\(5+2/\kappa+\sqrt{4/\kappa}\le8+\sqrt6<11\)。父熵截断是同一分区的通用上界，不是另换候选链。因此 \(IL_k>R\) 也被覆盖，首稿中讨论的非平凡区间不成为最终附加假设。

## 6. MAP 粗层与二元细层确属同一链

在 \(r<5c,c\ge2\) 分支，先固定 MAP 父分区 \(\mathcal P\)。Fano 界结合 \(E_{\rm MAP}\le I<\kappa<1\) 给
\(\mathcal R(\mathcal P)\le I[1+\ln(1/I)+\ln d]\)。
两个常规坐标使 \(R\ge-\ln\max\theta\ge\rho\)，并有 \(d<6/\rho\)。代入原参数后括号小于 \(4/\alpha\)，故 \(\mathcal R(\mathcal P)\le16A\sqrt L\)。该父下界只在 \(c\ge2\) 使用。

各 MAP 父只选一次二元证书，逐个执行非平凡父内二分，得到 \(t\le2s\le2d\) 胞的固定骨架 \(\mathcal T\)，再由该骨架最大基数等分到 \(q\)。每一步增加一个胞；\(q>2d\) 保证末端足够，\(t<d\) 或 \(t\ge d\) 时截取恰 \(d\) 都合法。由此所有层均细于 \(\mathcal P\)，而细层进一步细于 \(\mathcal T\)。

粗层 \(d\le k\le\min(q,4d)\) 使用共同 MAP 父与 \(L<3L_k\)，得到 \(16\sqrt3\,T_k<28T_k\)。它不要求全部二元父内分裂已经完成。

细层 \(4d\le k\le q\) 已越过完整骨架且 \(k\ge2t\)。其 \(\ln M_k\le2L_k\)，固定二元证书及一般 MAP 尾恢复给 \(\min\{R,4A+I+2IL_k\}\le(5+\sqrt2)T_k<7T_k\)。若 \(q<4d\)，细层区间为空而粗层覆盖全部；交界层两界同时有效。这里没有改变原参数、逐层重选二元分区或把一般 MAP 概率当作优势概率。

## 7. 唯一常规标签、端点和声明维数

\(c=1,r<5c\) 仅推出 \(d\le5\)，不推出 \(q\) 有界。\(d=2\) 对全源直接选一次二元两胞证书并细分，全部层风险至多 \(4A\)。\(d=3,4,5\) 时，全部好输入用一个固定二元父，坏输入用一个胞，骨架至多 3 胞；补到 \(d\) 再等分。粗层只有 \(k\le2d\le10\)，故 \(\ln q=\ln(q/k)+\ln k\le3L_k\)；细层用最大基数引理。任意大的 \(q\) 均覆盖，风险仍小于 \(11T_k\)，未错误借用 \(R\ge\rho\)。

\(I=0\) 的原后验均纯，按实际纯标签形成不超过 \(d\) 的零风险胞后细分，逆向截取即可得到全部零风险层。\(R=0\) 属于该分支。\(I=R>0\) 时任何真实分区风险均为 \(R\)，任意链满足界。所有正预算商只用于 \(0<I<R\)。非空局部块质量正；空类别删除，零尾、缺失标签、阈值等号、MAP 并列、\(p_{\max}=1/2\) 的坏类归属均有合法定义。

各分支覆盖全部冻结源，最大所需常数小于 28，故统一声明 32 成立。证明对象始终是任意原输入集上的真实非连续分区，没有添加连通、集中、固定支撑、质量下限或优势比例条件。

## 8. 作者材料一致性、成本与认证边界

核对两作者稿对固定证书的细分方向、全层量词及当前基数费用的论证。作者稿中从较小骨架直接运行最大基数序列的构造，与主稿先补到 \(d\) 再等分的构造均是合法选项；没有将两条链的费用拼成一个主稿证书。作者更强的常数估计不影响保守 C32。三份实际首稿保留发展过程，最终全域结论以稳定主稿为准。

`RESULT_ZH.md` 的全域结论与主稿、冻结目标一致；`FAILED.md` 区分作者、行政与正式修正，未把行政错误计为科学失败。`COSTS.md` 保留读源、实际坐标、固定证书发现、精度、存储、逐胞链、原标签路由和评价／拒绝成本。解析存在性不等于已实现或计算免费。

本次复核仅认证冻结 M72 的同链风险曲线；不另行认证常数最优、匹配下界、外部原创性、M63 的另一组幂指数、G8 独立相邻预算、R 线物理费用联合保证或神经网络训练效果。没有执行科学数值、源实例评价、分区枚举、采样、扫描、模拟、训练或外部检索；安装、付费、上传均为 0。行政读取、字节比较、JSON 与哈希不计科学计算。

## 9. 精确版本绑定：33 个本地文件

以下均为本次实际读取字节所得 SHA-256。路径相对于本轮目录。前 16 项是当前文件，接着 16 项是实际原件，最后一项是当前基线自身；共 33 项。基线当前／原映射一致，无正式修订事件。此表不含报告自身，以避免自引用摘要。

| 文件 | SHA-256 |
|---|---|
| `QUESTION.md` | `13bf16e4a9fa293f85787fb5f4cf3b3c2fa186cdbef379ece1a86319a2f4a070` |
| `DISPATCH.json` | `d316fb55614856a41688e48eaec52f42b6926f8e153c837206b3515795373841` |
| `DISPATCH_MESSAGE.md` | `5b314806f7533eb901f62410bf4791edf56e34ff28d0548a653df6814a374de9` |
| `THEORY.md` | `7d917c888dbaa91487c3ad5da233eb17a950d7cba199135f86d2550e6eb9d25f` |
| `kernel_note.md` | `ab008ba45d57b59146d28e02285dc02a2ea760707e73d241910dbc1335518859` |
| `obstruction_note.md` | `f4e0d46b52b01bb3ee4c47e2764b702dfaabcd511c5efd23ffd70a7937253ae1` |
| `RESULT_ZH.md` | `3b06a46334f6040bfc421f8f3616023e5606517475d8241ab53f31e88477d541` |
| `FAILED.md` | `44f6b269a24963a6b93871e3c07e11dc96d48d65ee665db11a2be8ebada2f345` |
| `COSTS.md` | `9841d868674a8987ec49962e386cc257befcba672b2ad324e2a98c8f326a16d6` |
| `SOURCE_BINDINGS.json` | `a3f15b94e8595c45044eec60ad1637916c738e5d6cf88acd190c677308d31f4f` |
| `THEORY_first_draft.md` | `51ef732336456120aa15f9eccd3e92f8370ef0e9663336bcead1bc48a51e422e` |
| `kernel_first_draft.md` | `71452717d24dd3ab94fc8b166d773192fa83584809f2e75ab96a8808fc194d5a` |
| `obstruction_first_draft.md` | `b7e4c127ad904ed7245454045959b33c16890b0deed3b8d73f21fe5c43c80678` |
| `kernel_before_stop_scope_update.md` | `71452717d24dd3ab94fc8b166d773192fa83584809f2e75ab96a8808fc194d5a` |
| `kernel_stop_scope.diff` | `83813f5da30d92ad9092b995063d455e908e7978b070da29bd28225962924efd` |
| `STOP_snapshot.json` | `9589ec2257f0a65f18b934fa50cf5a79647babf42e13caf66680c419f2ca50c8` |
| `original_baseline/QUESTION.md` | `13bf16e4a9fa293f85787fb5f4cf3b3c2fa186cdbef379ece1a86319a2f4a070` |
| `original_baseline/DISPATCH.json` | `d316fb55614856a41688e48eaec52f42b6926f8e153c837206b3515795373841` |
| `original_baseline/DISPATCH_MESSAGE.md` | `5b314806f7533eb901f62410bf4791edf56e34ff28d0548a653df6814a374de9` |
| `original_baseline/THEORY.md` | `7d917c888dbaa91487c3ad5da233eb17a950d7cba199135f86d2550e6eb9d25f` |
| `original_baseline/kernel_note.md` | `ab008ba45d57b59146d28e02285dc02a2ea760707e73d241910dbc1335518859` |
| `original_baseline/obstruction_note.md` | `f4e0d46b52b01bb3ee4c47e2764b702dfaabcd511c5efd23ffd70a7937253ae1` |
| `original_baseline/RESULT_ZH.md` | `3b06a46334f6040bfc421f8f3616023e5606517475d8241ab53f31e88477d541` |
| `original_baseline/FAILED.md` | `44f6b269a24963a6b93871e3c07e11dc96d48d65ee665db11a2be8ebada2f345` |
| `original_baseline/COSTS.md` | `9841d868674a8987ec49962e386cc257befcba672b2ad324e2a98c8f326a16d6` |
| `original_baseline/SOURCE_BINDINGS.json` | `a3f15b94e8595c45044eec60ad1637916c738e5d6cf88acd190c677308d31f4f` |
| `original_baseline/THEORY_first_draft.md` | `51ef732336456120aa15f9eccd3e92f8370ef0e9663336bcead1bc48a51e422e` |
| `original_baseline/kernel_first_draft.md` | `71452717d24dd3ab94fc8b166d773192fa83584809f2e75ab96a8808fc194d5a` |
| `original_baseline/obstruction_first_draft.md` | `b7e4c127ad904ed7245454045959b33c16890b0deed3b8d73f21fe5c43c80678` |
| `original_baseline/kernel_before_stop_scope_update.md` | `71452717d24dd3ab94fc8b166d773192fa83584809f2e75ab96a8808fc194d5a` |
| `original_baseline/kernel_stop_scope.diff` | `83813f5da30d92ad9092b995063d455e908e7978b070da29bd28225962924efd` |
| `original_baseline/STOP_snapshot.json` | `9589ec2257f0a65f18b934fa50cf5a79647babf42e13caf66680c419f2ca50c8` |
| `review_baseline.json` | `465082b7f2c9b47ec1befab4f7af29c0d031733b9abfd58376704b22e40e01ff` |

## 10. 六个来源版本与历史材料对应

来源绑定的六项为：本轮 `QUESTION.md`、`DISPATCH.json`、`DISPATCH_MESSAGE.md`、`STOP_snapshot.json`，以及下列两个 M71 外部轮次文件。前四项的实际摘要已列于上表；不为凑数重复计入 33 项。后两项仅作有界旧接口依据，并已核其实际版本：

| 外部轮次文件（相对本轮目录） | SHA-256 |
|---|---|
| `../round71_general_posterior_terminal/COORDINATOR_ACCEPTANCE.json` | `65b2a88ec2fa1308f33d2ed287c6a4b40596d0e0e11f462e5b3f84357ab340fd` |
| `../round71_general_posterior_terminal/THEORY.md` | `a1cf200273abf8343fd9d9e2476ba327e963cc57bbfd9ed77f396c0ea8b95bea` |

三份首稿的实际摘要在第 9 节对应 `THEORY_first_draft.md`、`kernel_first_draft.md`、`obstruction_first_draft.md`；保存的改前稿和精确差异对应 `kernel_before_stop_scope_update.md`、`kernel_stop_scope.diff`。其实际字节、来源声明和基线一致；工作 kernel 仅 STOP 范围首段变化，没有公式差异。

**最终状态：PASS_full_frozen_M72；唯一正式复核 1 次，科学阻断 0，正式形式／科学／措辞／排版修正均 0。** 本报告不声称协调者已接收。本次复核至此结束，按 live STOP 暂停，不开启后继。
