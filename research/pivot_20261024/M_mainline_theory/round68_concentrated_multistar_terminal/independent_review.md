# M68 唯一正式非作者独立复核

任务：P09-M68-CONCENTRATED-MULTISTAR-TERMINAL。结论：**PASS_full_frozen_M68**。

修订后的完整证明给出全部冻结 M68 源的肯定终点：存在同一份真实原 at-most d 分区满足 U_d≤4√2·√(IR)。没有附加 P 预算、偏置同带、重边数上限、非集中核或中心优势条件。一般非星形 M67/M66/M65、M63 逐层指数、G8 独立预算及训练收益不由此闭合。

我未参与本轮作者推导、阈值构造或作者交叉核算。本次为唯一正式非作者独立复核，未派第二位复核者，未以复核继续研究后续问题。开始及定稿前检查活动 `research/continuous_20261012/STOP.json`，均不存在。本报告不代表协调接收。

## 1. 读取、同次修复及计数

完整读取本轮 QUESTION.md、DISPATCH.json、DISPATCH_MESSAGE.md、THEORY.md、kernel_note.md、obstruction_note.md、RESULT_ZH.md、FAILED.md、COSTS.md、SOURCE_BINDINGS.json 和 review_baseline.json。核查十份 original_baseline 实际字节副本与原摘要；修订后读回精确差异、当前 baseline 与所保留原 baseline。M67 接收全文本轮读取；M67 THEORY、FAILED 已在本对话前一轮完整读取，本轮只核定其未变版本及所引用范围，不重审旧全史。

本次发现并在同一次复核内闭合两处排版遗漏：

1. THEORY 式 (11) 的主项与余项 αϑln(1/ϑ) 之间漏“+”。主作者与复核者审中并行发现，合计一次。
2. THEORY 式 (30) 的 δln(1/δ) 与 δH(剩余条件分布) 之间漏“+”，由本次复核指出。

两份作者稿的对应公式均有正确加法；主证明后续使用及 RESULT 的标量界也按正确加法结算。修订只补回这两个显示加号，FAILED 追加精确记录。已核当前 THEORY 相对原副本仅有这两处变化，FAILED 仅增加修订记录；其他八项当前文件与原副本逐字一致。原十份副本均未改，原 baseline JSON 也以真实字节保留。此为同一次复核的显示修复与复验，不是第二次复核。

| 正式复核事项 | 数量 |
|---|---:|
| 科学阻断 | 0 |
| 形式修正 | 0 |
| 科学修正 | 0 |
| 措辞修正 | 0 |
| 排版修正 | 2 |
| 唯一正式独立复核计数 | 1 |

作者预基线形式／科学／措辞／排版修正均为 0，行政重试和运行故障均为 0；本次两处排版修正不回写为预基线修正。没有未闭合的科学或显示问题。

## 2. 严格原域与同一实际分区

原输入为 m_i[(1−s_i)e₀+s_i e_{ℓ_i}]，m_i>0、0<s_i<1、总质量 1，每叶实际出现。因此全部父坐标严格正，I=Σ_i m_i h(s_i)>0，熵凹性给 0<I≤R。每叶父质量严格小于 1；若存在 θ_*>1/2 的叶，它至多一个，δ=1−θ_* 严格位于 (0,1/2)。

对固定 0<α≤1，普通叶使用 τ_j=θ_j^α；唯一重叶使用 τ_*=1−δ^α。所有阈值严格在 (0,1)。每条完整原输入恰作一次选择：s_i≤对应阈值进入一个公共低胞，s_i>阈值进入自己叶的高胞。等号归低，空组删除。因此输出是输入指标的确定性分区，最多 1+(d−1)=d 个非空胞；没有将中心与叶端分别路由。任意重边数、任意质量差异和任意偏置差异都不增加输出胞数。

证明不要求最优分区也遵循该规则；只构造全部允许原分区中的一份见证。中心不必是任何原输入或父分布的优势标签。父中心超过一半属于“无重叶”分支；父叶恰为一半也由普通叶分支覆盖。

## 3. 标量 Young 界的全参数核算

f(s)=h(s)/s 的导数为 ln(1−s)/s²<0；g(s)=h(s)/(1−s) 的导数为 −ln s/(1−s)²>0，两个符号均正确。低输入叶质量 b 与其原内部熵 I_B 满足 I_B≥bf(τ)。高输入中心质量 A 满足 I_B≥Ag(τ)≥A ln[1/(1−τ)]。它们都是按原输入求和的估计，没有聚合后替换原 I。

令 φ(b)=b ln(e/b)，φ(0)=0。对任意 λ>0，φ(b)−λb 的导数为 −ln b−λ、二阶导数为 −1/b；在 b=e^(−λ) 的全局最大值恰为 e^(−λ)。该结论覆盖全部 b≥0，不需要 b 小于某个父坐标。

取 0<ϑ≤1/2、0<α≤1，L=ln(1/ϑ)、x=αL、λ=2f(ϑ^α)/α>0。直接代入二元熵得到准确式

\[
e^{-\lambda}=\vartheta^2(1-e^{-x})^{2(e^x-1)/\alpha}.
\]

幂次至少为 2x/α=2L≥2ln2>1。底数在 (0,1)，所以可以将幂次降低为 1；再由 1−e^(−x)≤x、ϑ²≤ϑ，得到

\[
e^{-\lambda}\le\vartheta^2(1-e^{-x})
\le\alpha\vartheta^2L\le\alpha\vartheta L.
\]

于是修订后的式 (11) 正确：

\[
\phi(b)\le\frac2\alpha b f(\vartheta^\alpha)
+\alpha\vartheta\ln(1/\vartheta).
\]

证明不依赖小参数渐近、b≤ϑ、α 的正下限或 ϑ 远离零；ϑ=1/2 也包含在内。特别地，α→0、父坐标趋零及后面 δ→0 的情形没有未付余项。

## 4. 完整多类低胞与普通叶高胞

对任一真实胞 v=(a,b₁,…,b_r)，总质量 S≤1，直接展开得

\[
F(v)=a\ln(S/a)+\sum_jb_j\ln(S/b_j)
\le\sum_jb_j+\sum_jb_j\ln(1/b_j)
=\sum_j\phi(b_j).
\]

其中 a ln(1+Σb_j/a)≤Σb_j 支付了基准坐标的完整混合熵；它并未被丢弃。零坐标及空胞由连续性和 F(0)=0 处理。特别地，F₂(A,B)≤φ(A) 在 A+B≤1 时成立。

二元交叉熵界 F₂(A,B)≤A ln[1/(1−τ)]+B ln(1/τ) 对非归一化质量成立：差额是总质量乘非负 KL。它不把实际胞后验换成参考分布，也不要求胞质量为 1。

无重叶时，普通叶低质量 b_j 由原 I_j^-≥b_j f(θ_j^α) 支付。多类低胞界与标量引理相加，给

\[
F(v(S))\le\frac2\alpha I^-+\alpha R_{\rm leaf}.
\]

普通高胞仅有中心和其叶两坐标。因 s_i>τ_j，原熵中的中心项足以支付 A_j^+ln[1/(1−τ_j)]；其叶质量 B_j^+≤θ_j，支付另一项至多 αθ_jln(1/θ_j)。故全部高胞合计≤I^++αR_leaf。

低／高输入集合不交且覆盖全源，所以 I^-+I^+=I。利用 2/α≥1 和 R_leaf≤R，同一真实分区的完整风险≤2I/α+2αR。没有遗漏公共中心坐标费用，也没有按叶数额外重复支付原 I。

## 5. 唯一重叶的完整核算

设 θ_*>1/2、δ=1−θ_*。公共低胞中的重叶质量为 b_*，其余实际坐标向量为 w=(a₀,(b_j)_{j≠*})。每个 w 坐标都是对应全父坐标的子质量，故

\[
M_{\rm rest}=\|w\|_1\le\sum_{c\ne *}\theta_c=\delta.
\]

这个 rest 包含普通低输入的完整质量以及重叶低输入的中心质量；没有把任何原输入从分区中删除。准确的同胞熵分解是

\[
F(v(S))=F_2(M_{\rm rest},b_*)+F(w).
\]

对重叶低输入 s_i≤τ_*=1−δ^α，原熵至少包含 m_i s_i ln(1/τ_*)。交叉熵及 M_rest≤δ 给

\[
F_2(M_{\rm rest},b_*)\le I_*^-+\alpha\delta\ln(1/\delta).
\]

对 w 再使用完整多类胞界，以 a₀ 为基准，只向普通叶低输入的原熵收费，得到 F(w)≤(2/α)I_ord^-+αR_ord。a₀ 中包括重叶低输入的中心质量，这不造成遗漏或再次使用 I_*^-：多类胞界对任意基准质量成立，其混合熵由普通叶项支付；若没有普通叶质量，F(w) 本就为零。

重叶高输入满足 r_i=1−s_i<δ^α。由 h(r_i)=h(s_i) 和 f 递减，I_*^+≥A_*^+ f(δ^α)。该完整高胞质量≤1，所以

\[
F(v(H_*))\le\phi(A_*^+)
\le\frac2\alpha I_*^++\alpha\delta\ln(1/\delta).
\]

普通高胞继续由 I_ord^++αR_ord 支付。因此四部分原熵分别按下列系数出现：

\[
\frac2\alpha I_{\rm ord}^-+I_{\rm ord}^+
+I_*^-+\frac2\alpha I_*^+.
\]

它们是原输入集合的四个不交部分，和为 I；用 2/α≥1 后至多 2I/α。父熵余项为 2α(R_ord+δln(1/δ))。修订后的式 (30) 是准确的加法分解

\[
\sum_{c\ne *}\theta_c\ln(1/\theta_c)
=\delta\ln(1/\delta)+\delta H((\theta_c/\delta)_{c\ne *}),
\]

从而 δln(1/δ)≤R；也有 R_ord≤R。两项分别收费，得到同一分区的

\[
\mathcal R(\mathcal Q_\alpha)\le\frac{2I}{\alpha}+4\alpha R.
\]

这里没有使用一般不成立的 R_ord+δln(1/δ)≤R。公共胞的二元分解和 rest 多类分解只是对同一向量的准确熵恒等式，没有产生额外输出胞或单独路由中心质量。空低胞、空高胞及零子坐标均可直接取零；不用除以 rest 质量。

## 6. 全冻结域终点、实际链与范围

所有严格源有 0<I≤R，因此 α=√(I/(2R)) 位于 (0,1/√2]，所有阈值、比值和标量引理参数合法。两种分支共同给

\[
\mathcal R(\mathcal Q_\alpha)
\le\frac{2I}{\sqrt{I/(2R)}}+4R\sqrt{\frac{I}{2R}}
=4\sqrt2\,\sqrt{IR}.
\]

原最优 U_d 不大于这份合法见证，完成整个冻结 M68 的肯定结论。阈值只用原 I、R 和父叶坐标，没有先聚合同叶重边再重置熵；也没有混合不同候选的容量与风险。

容量构造不依赖 q≤2d、重边数上限或父集中度上限，因此特别涵盖冻结域的全部允许重边、质量、异质偏置以及无界集中度。证明没有把支撑中心视为优势标签；唯一重叶分支处理父质量集中在某个叶上的情形。严格正坐标允许任意接近纯端点，不加入统一距离下限。

q≥d+2 保证若删空组后不足 d 胞，可沿各胞内原输入子集细分到恰 d 胞，完整风险不增。再仅在这些终胞内部逐对合并原输入，恰 q−d 步得到同一实际链，各层风险不超过终点。这没有新增 M63 各层指数或 G8 独立预算保证。

统一上界排除了冻结星形域中 U_d/√(IR) 发散的全分区反例族；坏逐叶、MAP、固定阈值或投影预算不适用均不与此冲突。一般非星形源不具备本构造的共同中心坐标结构，M67/M66/M65 的相应一般问题仍开放。

## 7. 来源、费用与实际字节记录

M67 的星图方向此前未闭合，本轮没有把它冒称首次提出；旧独有叶桥及 P≤2J 条件结果也没有被当作本轮普遍前提。M68 所需标量、交叉熵、多类胞、重叶和容量证明均在本轮自足给出。三位参与推导者均按作者归因，不计作独立正式复核者。外部原创性未认证。

COSTS 保留 q 个质量、恰 2q 个非零坐标及叶索引、父向量与原 I/R 计算、重叶判断、幂阈值、比较与判等、分组路由、完整风险评价、精度、聚合、重拟合、日志和存储。一次逐输入分配说明容量，不构成免费精确实数计算或维度无关位复杂度承诺；实际补链仍需 q−d 次合并。

原十份科学／冻结文件已在 original_baseline/ 保存真实字节。当前原摘要映射与所保留原 baseline 完全一致，当前摘要只有 THEORY、FAILED 因本次两处显示修复及记录而变化；其余八项当前文件与副本逐字相同。全部十份副本均逐项计算摘要，和原映射及副本映射一致。副本中的相对链接仍按原轮目录语义解释，没有改写副本字节。

当前 10 项及当前 baseline 的实际绑定如下：

| 文件 | 实际 SHA256 |
|---|---|
| QUESTION.md | `403f3ea4b46855715798901605f1f4453bf9488a70ff2d5456441f2ab997f4ff` |
| DISPATCH.json | `67534d83e76d9527ddb8bc64100cf56aff7a9997af443bfb45a26406faf4870e` |
| DISPATCH_MESSAGE.md | `3c3a54c373d45fa2cf85a504517b83f168039faecb05b6956bb0a4b9b2cc39bb` |
| THEORY.md | `9c83f3c3e3ba55857a3aff2d212332a399bf89ef592ce49994836b782a0a16c3` |
| kernel_note.md | `bed692e2617837a1e989d01ba983a91f8a5750c17deb7ca6307de295c699f456` |
| obstruction_note.md | `099eaa6c9b4f13a705312628bb80392f31313072884416563864dc5bc2c64465` |
| RESULT_ZH.md | `4afcb907abe3180c88c0b50b5cacb6d406c8cd01e77bd9d76489f5b9db865138` |
| FAILED.md | `5f0ba5e7a9a049dc917a85b7b6b70a72943bb0790b9473ebfd72e11184a5353e` |
| COSTS.md | `d9cab9b545cca7019be603314bedd386fb8cdfa713540f1acf29e6b7e6ee1fea` |
| SOURCE_BINDINGS.json | `f6d5fdfec010fb01345b70d4f4876e7638209d48269aea5dc04cc9e089a31177` |
| review_baseline.json | `fc447c5f9864eff177ea7e8ab4fcc49f60befb89c80c9e292a3a21fb0210d6ab` |

原 10 份实际字节副本及原 baseline 的绑定如下；合计报告绑定 22 项：

| 文件 | 实际 SHA256 |
|---|---|
| original_baseline/QUESTION.md | `403f3ea4b46855715798901605f1f4453bf9488a70ff2d5456441f2ab997f4ff` |
| original_baseline/DISPATCH.json | `67534d83e76d9527ddb8bc64100cf56aff7a9997af443bfb45a26406faf4870e` |
| original_baseline/DISPATCH_MESSAGE.md | `3c3a54c373d45fa2cf85a504517b83f168039faecb05b6956bb0a4b9b2cc39bb` |
| original_baseline/THEORY.md | `7efc5e8f923f212913e9fe88872890c583b5400c1922771bec855ea9617aee9b` |
| original_baseline/kernel_note.md | `bed692e2617837a1e989d01ba983a91f8a5750c17deb7ca6307de295c699f456` |
| original_baseline/obstruction_note.md | `099eaa6c9b4f13a705312628bb80392f31313072884416563864dc5bc2c64465` |
| original_baseline/RESULT_ZH.md | `4afcb907abe3180c88c0b50b5cacb6d406c8cd01e77bd9d76489f5b9db865138` |
| original_baseline/FAILED.md | `75a31f1ba50afcc832d23b566a60726f3a9fe5dc253a85495a98e6fb30f7ea57` |
| original_baseline/COSTS.md | `d9cab9b545cca7019be603314bedd386fb8cdfa713540f1acf29e6b7e6ee1fea` |
| original_baseline/SOURCE_BINDINGS.json | `f6d5fdfec010fb01345b70d4f4876e7638209d48269aea5dc04cc9e089a31177` |
| original_baseline/review_baseline.json | `aa40c5e2ff22a487b9402ae24f5e7bba58235aee42e3057061a41432e16dbc12` |

四项来源版本均与 SOURCE_BINDINGS.json 一致，路径相对本轮目录：

| 来源文件 | 实际 SHA256 | 读取范围 |
|---|---|---|
| QUESTION.md | `403f3ea4b46855715798901605f1f4453bf9488a70ff2d5456441f2ab997f4ff` | 本轮全文；完整冻结域 |
| ../round67_connected_concentrated_two_support/COORDINATOR_ACCEPTANCE.md | `fe91e5ff40d56c882eec575b7ae9df097f2d337e6eda110fc5d9037102710489` | 本轮全文；旧受限范围及星图未解状态 |
| ../round67_connected_concentrated_two_support/THEORY.md | `51824dcfa4264f39adead1c88661d7d0789bcfb8b2e8b314cbcde89494b000ab` | 前一轮全文；本轮核定未变版本与风险范围 |
| ../round67_connected_concentrated_two_support/FAILED.md | `6bd1e1f7ec6296a106a1c29fd21351532159b7736b29ddc30b6ac7b5329dc98c` | 前一轮全文；本轮核定未变版本与历史归因 |

## 8. 执行终点

本次科学数值、原分区／风险枚举、源采样、扫描、模拟、训练、外部检索、安装、付费和上传均为 0。函数微分、极值、熵恒等式与全部参数检查均为解析推导；文件读取、字节比较、JSON 与 SHA256 核验仅属行政工作。

本复核者仅写 independent_review.md，未改作者稿、当前或原 baseline、实际副本、冻结文件、旧交付或全局控制；未操作其他用户聊天，未干涉 R17。修订由主作者完成，并在同一次唯一复核内复验。

最终 **PASS_full_frozen_M68**：C=4√2 的完整冻结域正向结论通过；科学阻断 0，形式／科学／措辞修正均 0，正式排版修正 2，唯一正式复核计数 1。一般非星形 M67/M66/M65 仍未解。报告完成后停止本轮复核，不另开复核或后续科学问题。
