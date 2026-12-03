# M98 唯一正式非作者复核报告

结论：**PASS_strict_partial_M98_source_cost_output_comparison_full_complementarity_open**。

本次为 M98 第一次且唯一一次正式非作者复核。复核者 unique_review 未参与 M98 作者推导；root、finite_gate、schedule 的证明与核算均属作者工作。本报告认证稳定送审稿实际陈述的严格部分结果及其边界，不认证冻结主问的完整肯定端或负端。未发现科学阻断或必改项。

| 计数类别 | 本次结果 |
| --- | --- |
| 正式非作者复核次数 | 1 |
| 科学阻断／未闭合必改 | 0／0 |
| 正式科学纠错／科学范围加强 | 0／0 |
| 正式形式／措辞范围／显示修正 | 0／0／0 |
| 正式报告自校修正 | 0 |
| 正式意见后作者修改 | 0 |
| 本轮原目标 | 开放；严格部分通过 |

本报告首次写定为 review_report.md，随后以独立文件保存相同字节的 review_report_original.md；两件不含自身摘要，避免自指。本次没有先写后覆盖的其他正式意见，没有另派复核者，也没有协调接收或后继派发行为。

## 1. 控制、输入和本次范围

已读本轮 QUESTION、DISPATCH、原生派发文本、早期 INPUT_FREEZE、PROTOCOL、稳定基线、全部科学正文、结果／失败／成本稿、真实首稿及发展和修订材料。RESUME14 与迁移状态均为 activated；已读 CONTINUE158、最新 CONTINUE159，后者保持 M98 原问题。收束检查未见 live STOP.json、PAUSE_AFTER_CURRENT.json 或更晚暂停指令。旧归档暂停不能替代当前恢复状态；后到直接人类暂停仍优先。

旧 M97、M96 仅按表中已接收版本核对本轮调用的实际构造、费用及参数桥适用范围，不重新发起旧轮正式复核。M98 QUESTION 的 F0 至 F7 八条与 M97 QUESTION 逐行字节相同；早期 INPUT_FREEZE 三项摘要与实际三冻结一致。固定补集 D* 没有用新发现扩张或重新定义。

本报告保持原 N≥9、声明 γ、不可拆原行、四坐标闭后验、同次合法 MAP 选择、所有非连续确定性 at-most 分区及完整原分母。记 I=R(P)、J=U7、v=U4、S0=T+G。P 必须是冻结的 G 极小候选，E 必须是原平坦最优七端，锚与移动块必须来自冻结 M97 算法。没有改用任意便宜七端、任意拆块或另外选择的粗端。

在 D* 上，H>0、J>0，已接收出口补集给出
\[
J<BH/4<v/4,\qquad BJ/v>S_0\ge2,\qquad B>4S_0\ge8,
\qquad J>S_0U_8.
\]
严格号及后续除法均在该域内使用，不把 H=0 或 B≤8 的域外端点硬代入本轮证明。

## 2. 来源量与两份固定实际输出的双向比较

对至多七块、总质量 M、非主质量 d=Σd_l，已逐项核算恒等式
\[
\sum_l d_l\ln(M/w_l)
=d\ln(M/d)+d\,h((d_l/d)_l)
  +\sum_{d_l>0}d_l\ln(d_l/w_l).
\]
因 d_l≤w_l，末项非正；块数给中间项至多 d ln7，二元粗化给 d ln(M/d)≤F(整合胞)。d=0 取连续零值，不作零除法。这里的归一权重只用于证明恒等式，没有改变实际源或原行质量。

应用于同所选 MAP 的 E 整胞合父，得到
\[
\Psi\le I_E+J\ln7,\qquad I_E\le2J+\Psi.
\]
聚合错误总质量不超过 J；没有将聚合错误率换成原行错误率。合父实际分区 P_E 的风险是 I_E，至少为 U4=v；其另一粗预算至多 2J/(BH)<1/2。因此 A_{P_E}=I_E/v，且
\[
\left|\Psi/v-I_E/v\right|<1/2.
\]
P_E 不必为 G 极小；证明没有借此替换原 P 的极小量词。

修复路线中，每个最终锚保留块与来自其他原胞的至多六个真实 donor 块合起来至多七块。保留块的完整内部熵保留；其非主质量总和不超过原 J，移入块非主质量总和不超过 H_move/ln B≤H/ln B。将来源恒等式应用于实际最终锚，并加上 Ω 未计入的非负保留块项，确得
\[
\Omega\le J'+\ln7(J+H/\ln B)<J'+3J.
\]
结合原已收完整费 J'≤21J+4Ω，两边都针对同一次实际修复，不是把不同锚选择的费用拼起来。

对每个同一元组先比较，再在同一有限合法元组集取极小，得到
\[
K_{\rm src}-\frac34\le K_{\rm out}
 \le4K_{\rm src}+\frac{21}{4}.
\]
左式分别由 Ω/(BH)≤J'/(BH)+3/4 与 Ψ/v≤I_E/v+1/2 导出；右式分别由 J'/(BH)≤4Ω/(BH)+21/4 与 I_E/v≤Ψ/v+1/2 导出。取两路线最小与取元组最小的顺序合法；并非分别极小三个预算后拼成联合见证。因 S0≥2，两种归一极小量的发散确实等价。

K_out 只评价这两份冻结输出的完整风险，不能替换任意联合 Λ7，更不能替换所有真实链的 τ。稳定正文、摘要及失败说明保留了这一边界。

## 3. 实际锚由原 G 父支付的新增 Ω 界

对每个接收锚色 c，所有保护移入块确在原粗父 D_c 内。用 Z_c 表示最终锚中原 D_c 以外的质量，实际最终质量满足
\[
R_c\le M_{D_c}+Z_c.
\]
没有把已包含于 D_c 的移入量再加一次。最终锚互不相交，且外来留存行只能落入原高错集合、原粗错配集合或原 E 错配集合，故一次计数给
\[
\sum_c Z_c\le(G+1)BH+2J.
\]
它不是对四个锚各重复支付同一全局池。

设 d_c 为该锚全部移动块的非主质量，q_c 为原 D_c 相对同一合法选色的非主质量。已检查
\[
d_c\le M_{D_c}/B,\quad d_c\le q_c,\quad q_c\le3M_{D_c}/4.
\]
由 B>8，q_c/M 与 1−q_c/M 均至少为 d_c/M；二元熵的对称性和半区间单调性保证
\[
F(D_c)\ge M h_2(q_c/M)\ge M h_2(d_c/M)
       \ge d_c\ln(M/d_c).
\]
此处不错误使用 x ln(M/x) 在全区间单调。d_c=0 按零项处理；涉及实际移入的原父质量严格正。

每色实际 donor 块至多七个，故
\[
\sum_l d_{cl}\ln(M_{D_c}/x_{cl})
 \le F(D_c)+d_c\ln7.
\]
不同 c 对应不同原粗父，完整内部熵求和不超过 I。剩余接收质量项即使实际 R_c<M_{D_c} 而为负，也可由非负上界
\[
d_c\ln(R_c/M_{D_c})
 \le d_c\ln(1+Z_c/M_{D_c})\le Z_c/B
\]
控制。结合 Σd_c≤H/ln B，成立的是所有冻结合法元组上的真实不等式
\[
\Omega\le I+(G+1+\ln7/\ln B)H+2J/B
       <I+(G+5/2)H.
\]

由 I≤Gv 可得：若所要求的 K_src/S0 发散负族存在，则必有
\[
\frac{Gv}{BH(T+G)}\longrightarrow\infty.
\]
这是必要条件，不是充分条件，不是负族构造，也不是用一个新的费用子域替代主问。粗端预算带来的 Gv 尚未被普适压到 BHS0。

附稿关于 Ψ 的 raw/drift 分解亦正确：逐行原 MAP 与所选 E 胞 MAP 的概率差非负，乘以原行质量并求和正好补齐聚合错误质量。两部分使用同一胞质量来源对数；Ω 则只用真实保护移动块及目标锚质量。二者不能因都叫“尾质量”便互相抵消或交换权重。

## 4. 平坦最优性、真实合并间隙和尾支持分离

平坦七端的交叉熵比较是对实际整行换胞的必要条件：旧 donor 在该行支持上为正，另一旧胞若缺支持则目标交叉熵为无穷、比较自动成立；目标有限时，若严格更便宜，先用旧代表编码再重新优化胞代表就会降低 at-most 七端风险。删除空 donor 合法。未对无穷交叉熵作非法相减。

对任意至多六胞 C，与一份实际平坦八端作交集细化，最多 6×8=48 个非空原行集合块。KL 分解总增量至少 R(C)−U8。若为正，有一块的 KL 贡献至少该数的 1/48；该块是父胞的真子集，因为整父块的 KL 为零。单独抽出它是合法一次整行集合拆分，真实风险下降至少该贡献。这里只用了有限基数和平均原理，没有执行交叉块或路径枚举。

因此平坦最优 E 必须实际恰七胞；若任意两个整胞合并增量为 δ，则合并后的六胞风险 J+δ 可再作上述一次拆分。由原七端最优性，
\[
47\delta\ge J-U_8>J/2.
\]
覆盖每份平坦最优七端及其每个整胞对；不推广至任意子块对。系数 47 来自 48δ≥J+δ−U8，方向正确。

对任意实际八端 F 满足 R(F)≤TU8<J，它必须恰八胞。每一整胞合对满足
\[
\delta_F\ge J-R(F)\ge J-TU_8>\frac{GJ}{T+G}.
\]
这是单次真实八端本身的全部合对结论，不要求其父端也为平坦最优。原真实 t7 的细端包含在这个量词中；平坦八端另给更强的 J−U8 间隙。N=9 仍只用真实第八端和 t7，不借第九层或 t8。

若某原 G 极小 P 与平坦 E 的全部保护错色行都属于无锚色，旧已收联合质量界给 Xi<2I+23J<TBv，且 J<TBH；这正触发原固定 F5。故在 D* 中每个 P/E/MAP 元组都必须存在非空、保护、错色而本色有大锚的实际块，不能只声称某次选择有这样的块。

对任一合法本色大锚 c，其所选原 MAP 坐标 z_c>5/9；错色 donor 的同坐标 r_c≤1/2。平坦最优交叉熵比较排除这类块中的纯 c 行。对非空块 X，其非主量 d>0 且 d≤M(X)/B。若锚缺失块的某个正尾支持，则保留该严格缺失支持分支，donor 相应坐标仍严格正。若支持齐全，按块求和的有限交叉熵不等式给
\[
\sum_{j\ne c}v_X(j)\ln(r_j/z_j)
 >(M(X)-d)\ln(10/9).
\]
因此至少有一个正尾坐标满足
\[
v_X(j)>0,\quad r_j>0,\quad
z_j\le r_j(9/10)^{B-1}.
\]
缺失支持时 z_j=0 也满足该坐标结论。证明没有将一个坐标比例推广为全后验比较，也没有将概率比例自动变为 Ω 中的质量比例或来源费下界。粗端 P 的受约束 G 极小性不具备同样的平坦自由换行条件，正文没有移植该条件。

## 5. 条件路线常数、全链边界与未解主问

主稿只在“未来另证普适 K_src≤CS0”的假设下说明如何回到已收 M96 参数桥；该假设目前未证。若选中修复支，沿同一元组取 A=G、λ<T、ρ<21/4+4CS0，得到
\[
\tau/B<29G+3T+201/4+20CS_0
 \le(433/8+20C)S_0.
\]
若选中同端合父支，则 A<1/2+CS0、λ=0、ρ<1/4，得到
\[
\tau/B<159/4+29CS_0
 \le(159/8+29C)S_0.
\]
与原固定出口合并的系数正是
\[
\max\{64,\ 433/8+20C,\ 159/8+29C\}.
\]
每个出口仍是一份实际联合见证和一条原链，未从两路线拼取不同预算。这些只是清楚标示假设的路线系数，不是本轮完整正端。

所有风险含原行内部熵；中间分析细化、编码概率或 KL 分解不产生可免费拆分的伪原子。实际容量、空胞删除、合法 MAP 并列、零尾质量及缺失支持均按各证明的范围处理。调用旧桥时保留原 U_k、完整 T、原 γ 和所有后层；N=9 的终点为八层，无虚拟后续相邻价。

尚未解决：固定 D* 上存在绝对 C 使 K_src≤C(T+G) 的全称互补、排除全部冻结元组的真实负族、D* 非空性。K_out 的两固定输出比较也没有解决任意 Λ7 或所有真实链的负端。源依赖上界大、局部极小块、支持差异、一个候选失败，都不构成这些负端。一般四标签覆盖、项目数学终审、外部原创性和实际网络质量／规模／总物理费用也不由本轮认证。

## 6. 首稿、修订、费用与实物保管

已逐字核对 3 份真实首稿、root 与 optimality 的 2 份中间发展稿、7 份首次全文实际版本及 5 段发展差异。首次全文的 complement 和 optimality 字节分别在 complement_before_display_fix.md、optimality_before_display_fix.md，不能用当前修后稿冒充。

5 份发展 diff 与 2 份修订 diff 均用 SOURCE_BINDINGS 记载的实际 before、after 和历史 from/to 标签逐字重建，结果一致。审前实际修改为 2 批显示修正、共 10 处：complement 的 6 个 aligned 换行补双反斜线及 2 个列项孤立反斜线删除；optimality 式 (18) 的 2 个间距命令补反斜线。历史说明是各自同批更新。科学证明／范围逻辑／科学成本界修改均为 0，独立行政更正为 0；这些审前记录没有混入正式修正计数。历史原字节中的显示错误被保留，没有清洗后再造首稿。

26 份当前材料与 26 份原字节副本均逐字相等、不同 inode、非符号链接，实际摘要与 current/original 基线及副本路径映射全部一致。基线本身与派发摘要一致。SOURCE_BINDINGS 的 20 来源含已经列在本地的 3 冻结输入，表中不重复列；其余 17 轮外路径均实际读取核对摘要。总计 70 个不同实际路径，53 本地加 17 轮外。副本内相对链接按原轮目录语义解释，不修改其字节。

科学数值、源实例风险求值、PAVA、DP、切口／胞／交叉块／分区／路径执行枚举、扫描、采样、模拟、训练、外部检索、安装、付费、上传全部为 0。解析证明中的有限计数不是已执行科学枚举。文件读取、文本差异和 SHA-256 为行政核验。来源读取、评价及拒绝、联合选择、精度、存储、日志、路由和实际实施成本保持单列；期望真实物理成本问题没有被本轮纯数学界免费解决。

## 7. 实际 SHA-256 绑定

以下路径均相对于本轮目录，逐项对应实际文件。相同摘要的独立副本仍逐路径单列。报告自身及其独立副本不在输入表中，交付时另报摘要。

### 本地 53 项

| 路径 | 摘要 |
| --- | --- |
| `COSTS.md` | `d24f2c1baaa2c6af972c7d585bb15bda01e0cacff7cd27753943ca600caf1a36` |
| `DISPATCH.json` | `5b4fd864f614038191376b0e20866e68c31ef2ffd6a895a59a6fca306f46cb67` |
| `DISPATCH_MESSAGE.md` | `e169983168af70af5e26cc233c274ee2434e3aedfdfec7fbfcd324322aab5323` |
| `FAILED.md` | `a4a59a439f4780988e7612c40c0f89ef2dcc79ffc825c0556deda80619d5c8f8` |
| `INPUT_FREEZE.json` | `f920e16a3b3ab3110d40158a5ecf718e1304647aa3706cbea07d3dbc46fcc414` |
| `PROTOCOL.md` | `164a622378c0676b7ec9ada0bb58ca025d61b8c30147f39405d7d7b5913c7447` |
| `QUESTION.md` | `d27df53207f2b0b24a108c5c72d5872b6bb15fbe30797d44162a6548c929858e` |
| `RESULT_ZH.md` | `19fcae3114b0f129fb5f29ba327edaa61728574234dfd8c18f2298d04466824d` |
| `SOURCE_BINDINGS.json` | `ba701f0438fcbde36a902adec024fd3cd34861793ae0020817428d5d7a7abf7e` |
| `THEORY.md` | `cb608bec1ff03e199b9eefd0d42f9882ec5dd971f3c9b7e400023f35f9c9a121` |
| `THEORY_development.md` | `1d9eb28c8f3cc0e19555e7d2bc0f8d08775a3e4a67a0e838bf47fee8002078b3` |
| `THEORY_first_draft.md` | `34b80ce5ea02f60b884022ef623a0216dc183919069fa75577870d33df6e6512` |
| `complement_before_display_fix.md` | `919d2a47134bbfcd43e972e827256d5e2bd1e9afa06b05358a4cc43f52766cc8` |
| `complement_development.diff` | `419d87be44831bf7551b17b9f7a9aa4f8905ef2a971f1fdd68beb8817ac733ee` |
| `complement_display_fix.diff` | `0147db91dbd6ae9934004dd7b0d127252a2ff6561816050194f625068eabc0c4` |
| `complement_first_draft.md` | `b54fb7139512f60545cd6caf1053c12627fa00558a638a0d25285aa30c89c5b7` |
| `complement_note.md` | `dc5f9effd78d7ea1fcfa2cfa93a63823a23ded947f4acc5c55e61cdd32d5f947` |
| `development_THEORY_stage1.diff` | `5f025c3d57f2608e0f38959d678e6b822592582f5eeb7006e0ffa9f5b4b96d2b` |
| `development_THEORY_stage2.diff` | `bae0bcc73d23109eedfee374e7176c41edfb8017d4ba968c2cdbf916b90fc7f4` |
| `development_optimality_stage1.diff` | `dc5cce651ae3e45248cf1fccbd1d5c26e87507df68321851655d56de79f56bc4` |
| `development_optimality_stage2.diff` | `430b40cd075c5d03d3bfdc09748d5ddc652b9aaee999706a179501db76fe3df8` |
| `optimality_before_display_fix.md` | `78ffa9a3219a7efc3f52016152171705c8aa72c79041d5766a7ef52fe9889d5b` |
| `optimality_development.md` | `8286f7e5d7a627d70aa3401d02c93d593b0feb84dccb4745e0e4abe1598d0ca9` |
| `optimality_display_fix.diff` | `ea559881fe4ad83735d983d18ab36accb9e2fd5cf7f66e1904c33af8e1a0fa91` |
| `optimality_first_draft.md` | `5d79132057df7115a745fd079195b432b4e70eae11614017d7d08f6f395c9ecd` |
| `optimality_note.md` | `cac89a9b32fde4a8916b853fae3f4eb318545ac95aa461287872adc735dab0f9` |
| `original_baseline/COSTS.md` | `d24f2c1baaa2c6af972c7d585bb15bda01e0cacff7cd27753943ca600caf1a36` |
| `original_baseline/DISPATCH.json` | `5b4fd864f614038191376b0e20866e68c31ef2ffd6a895a59a6fca306f46cb67` |
| `original_baseline/DISPATCH_MESSAGE.md` | `e169983168af70af5e26cc233c274ee2434e3aedfdfec7fbfcd324322aab5323` |
| `original_baseline/FAILED.md` | `a4a59a439f4780988e7612c40c0f89ef2dcc79ffc825c0556deda80619d5c8f8` |
| `original_baseline/INPUT_FREEZE.json` | `f920e16a3b3ab3110d40158a5ecf718e1304647aa3706cbea07d3dbc46fcc414` |
| `original_baseline/PROTOCOL.md` | `164a622378c0676b7ec9ada0bb58ca025d61b8c30147f39405d7d7b5913c7447` |
| `original_baseline/QUESTION.md` | `d27df53207f2b0b24a108c5c72d5872b6bb15fbe30797d44162a6548c929858e` |
| `original_baseline/RESULT_ZH.md` | `19fcae3114b0f129fb5f29ba327edaa61728574234dfd8c18f2298d04466824d` |
| `original_baseline/SOURCE_BINDINGS.json` | `ba701f0438fcbde36a902adec024fd3cd34861793ae0020817428d5d7a7abf7e` |
| `original_baseline/THEORY.md` | `cb608bec1ff03e199b9eefd0d42f9882ec5dd971f3c9b7e400023f35f9c9a121` |
| `original_baseline/THEORY_development.md` | `1d9eb28c8f3cc0e19555e7d2bc0f8d08775a3e4a67a0e838bf47fee8002078b3` |
| `original_baseline/THEORY_first_draft.md` | `34b80ce5ea02f60b884022ef623a0216dc183919069fa75577870d33df6e6512` |
| `original_baseline/complement_before_display_fix.md` | `919d2a47134bbfcd43e972e827256d5e2bd1e9afa06b05358a4cc43f52766cc8` |
| `original_baseline/complement_development.diff` | `419d87be44831bf7551b17b9f7a9aa4f8905ef2a971f1fdd68beb8817ac733ee` |
| `original_baseline/complement_display_fix.diff` | `0147db91dbd6ae9934004dd7b0d127252a2ff6561816050194f625068eabc0c4` |
| `original_baseline/complement_first_draft.md` | `b54fb7139512f60545cd6caf1053c12627fa00558a638a0d25285aa30c89c5b7` |
| `original_baseline/complement_note.md` | `dc5f9effd78d7ea1fcfa2cfa93a63823a23ded947f4acc5c55e61cdd32d5f947` |
| `original_baseline/development_THEORY_stage1.diff` | `5f025c3d57f2608e0f38959d678e6b822592582f5eeb7006e0ffa9f5b4b96d2b` |
| `original_baseline/development_THEORY_stage2.diff` | `bae0bcc73d23109eedfee374e7176c41edfb8017d4ba968c2cdbf916b90fc7f4` |
| `original_baseline/development_optimality_stage1.diff` | `dc5cce651ae3e45248cf1fccbd1d5c26e87507df68321851655d56de79f56bc4` |
| `original_baseline/development_optimality_stage2.diff` | `430b40cd075c5d03d3bfdc09748d5ddc652b9aaee999706a179501db76fe3df8` |
| `original_baseline/optimality_before_display_fix.md` | `78ffa9a3219a7efc3f52016152171705c8aa72c79041d5766a7ef52fe9889d5b` |
| `original_baseline/optimality_development.md` | `8286f7e5d7a627d70aa3401d02c93d593b0feb84dccb4745e0e4abe1598d0ca9` |
| `original_baseline/optimality_display_fix.diff` | `ea559881fe4ad83735d983d18ab36accb9e2fd5cf7f66e1904c33af8e1a0fa91` |
| `original_baseline/optimality_first_draft.md` | `5d79132057df7115a745fd079195b432b4e70eae11614017d7d08f6f395c9ecd` |
| `original_baseline/optimality_note.md` | `cac89a9b32fde4a8916b853fae3f4eb318545ac95aa461287872adc735dab0f9` |
| `review_baseline.json` | `002b34e10a08c4efcb989cff8a22eaa3b7262cde5ae2d0d66e93e07adb6c1477` |

### 轮外 17 项

| 路径 | 摘要 |
| --- | --- |
| `../../RESUME14_20261106.json` | `fea869260f9f3efc0c1772b0f9678d0e285c93fd45559ebb923cb40c262b3776` |
| `../../MIGRATION_20261106.json` | `13b38716825827457996670e9af1a5f9082b372307b1b1183ebf69fb831e0a6c` |
| `../../CONTINUE158_SOURCE_COST_COMPLEMENTARITY_AND_EXPECTED_RESOURCES_ZH.md` | `8600976914bd208dead775b10589791090b3c48d037bca60032bc392ea363245` |
| `../../CONTINUE159_EXPECTED_TRUE_PHYSICAL_COSTS_AND_SOURCE_COMPLEMENTARITY_ZH.md` | `bce08701b6390773a1197f971438c96923f7b98f3bf50b29a681d870cac9718c` |
| `../round97_joint_coarse_seven_end_selection/COORDINATOR_ACCEPTANCE.md` | `bca3067c95c7e7aab361a9c469a47af3c3c3c0102e9c23407ef4d36bfef27813` |
| `../round97_joint_coarse_seven_end_selection/QUESTION.md` | `542188cba9f90eb0c181de7f58e6788e38eeeff982320cf61a08bbe1af0bbe43` |
| `../round97_joint_coarse_seven_end_selection/THEORY.md` | `7059dfda96beafc6be19de1870d923e3cb46caeac628419ca07f998203f2525b` |
| `../round97_joint_coarse_seven_end_selection/bridge_note.md` | `4ec79ee55296de423a8649180633d16fccde459a5fb8a1acbbec6ae069ca1f48` |
| `../round97_joint_coarse_seven_end_selection/selection_note.md` | `e8847414018c122cea450c760dae14dc7e60c5810cf37baa42d14f283a4b18bb` |
| `../round97_joint_coarse_seven_end_selection/FAILED.md` | `b2c841f95fb4fabd2ac063100a5469610d8682a67b65d3ba918fb1831d6305b1` |
| `../round97_joint_coarse_seven_end_selection/COSTS.md` | `0abc49fd7a74db4437e94454108072c28d63beb738ce65c268aade8ac6671b07` |
| `../round97_joint_coarse_seven_end_selection/review_report.md` | `22ddd10a63c2165572e0ad4a726a66f12130898dde8f5eb0d482f0037c4e8c5e` |
| `../round97_joint_coarse_seven_end_selection/review_report_original.md` | `22ddd10a63c2165572e0ad4a726a66f12130898dde8f5eb0d482f0037c4e8c5e` |
| `../round97_joint_coarse_seven_end_selection/SOURCE_BINDINGS.json` | `d3a15ce6c813d80fd0d70e4663d14a01a33c36a801a3d04d7a4041b6cb86d5cb` |
| `../round96_eight_capacity_coarse_interface/COORDINATOR_ACCEPTANCE.md` | `1016def6e16373ab08d6d4dca75a061ecb65a00e25a74991c308e38e9af91d81` |
| `../round96_eight_capacity_coarse_interface/THEORY.md` | `7e8ad81879f0d4b019230e1a10ad8ea67718905ce3df3736fc1a8f1f4011c893` |
| `../round96_eight_capacity_coarse_interface/interface_note.md` | `72fe7870fea3d79f7d1d3fc1327d757aaca6bed2489e0102ad231c74cbd1ee43` |

