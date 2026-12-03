# M81 三标签八原子原全链价格独立复核

**PASS_full_frozen_M81_negative。** 原三次根全链界在三标签闭域失效。所给真实八原子族有 \(\gamma=e^{-L},\ T\to2,\ \tau\sim\sqrt L/3\)。即使要求所有行后验互异、三坐标严格为正且整体不共线，价格比 \(\tau/(T[1+\ln(1/\gamma)]^{1/3})\) 仍渐近于 \(L^{1/6}/6\)。两项受限二元转移和从任一真实细态取得二胞祖先的额外费用界均成立。

**正式非作者复核共 1 次，科学阻断 0，正式科学、形式、排版修正各 0，正式措辞修正 1，待修 0，复核报告自校 0。** 本人未参与作者推导。首次意见与本终稿属于同一次复核，首次意见保留原字节。已核 RESUME14、迁移、原派发及暂停优先级，终稿核对时未见后续人类暂停或活动 STOP。科学数值、实例评价、枚举程序、模拟、采样、训练与外检均为零。

## 首次意见的关闭

旧结果摘要漏列三层已经合并两个不同重类的情形。例如 \(A\mid BC\mid abc\) 也能细化到 \(A\mid B\mid C\mid ab\mid c\)。已读修改后的 RESULT_ZH.md。现在明确指出：五层让 \(a,b\) 单独共胞时，第三层不能是同标签三父；其三层要么混合重类、付固定阶风险，要么在三类重行已经分别占胞时错配轻行、至少付 \((1-o(1))wL\)。两种情况和主稿的全链下界一致。15 个主件中仅摘要有变；科学证明和附件均保留原字节。下列数学核算与首次意见一致。

## 独立核算

**源、实际质量和内部熵。** 用主稿记号 \(t=\sqrt L,\ w=e^{-L},\ z=we^t,\ \delta=w/t,\ M=1-2w-z\)。三个 A 行总重 \(M/3\)，B、C 各重 \(M/3\)，三个轻行总重 \(2w+z\)，故恰八个正质量原指标、总重 1。充分大 \(L\) 时 \(\gamma=w\) 恰在 \(a,b\) 取得。四个量级满足 \(\delta\ll w\ll z\ll1\)。小行 \(a,b\) 的单列熵各为 \(\delta(\ln t+O(1))=o(w)\)，\(c\) 的为 \(\delta(t+\ln t+O(1))\sim w\)。所以 \(H_0\sim w>0\)。

任一重行与本标签轻行形成的裸胞，其少数坐标是 \(\delta\)，多数坐标趋固定正常数，故费用 \(\sim\delta L=wt\)。若标签错配，仅保留重标签与轻行多数标签的坐标，二元齐次熵至少为 \((1-o(1))wL\)；对于 \(c\) 的较大质量，同一比较实际上有 \(z(L-t)\gg wL\)。两种重标签碰撞给固定正常数下界。\(ac,bc\) 至少付 \(\Phi(w-\delta,z-\delta)\sim wt\)；\(ab\) 合后质量 \(2w\)，后验趋近 \((1/2,1/2,0)\)，费 \(\sim 2w\ln2\)。齐次熵的坐标单调性保证这些碰撞界对含额外原行的胞仍成立。

**全部六个原分母。** 二胞中先只保留重行，记每种重标签总重 \(d=M/3\)。B、C 同胞时至少付 \(2d\ln2\)；分居时，对分到端点的 A 质量 \(x,d-x\)，重行总费用 \(\Phi(d,x)+\Phi(d,d-x)\) 是凹函数，两端给同一下界。合并两个同标签整父给匹配上界及 \(U_2\to(2/3)\ln2\)。三胞若不混重标签，三个重类必全体各居一胞，包括 A 的三个可分配副本。任何错误归属至少付 \((1-o(1))wL\)。因此三层在任意固定倍 \(wt\) 内只能是 \(D=Aa\mid Bb\mid Cc\)，有 \(U_3=R(D)\sim3wt\) 对充分大 \(L\) 成立。

在四胞中，五个代表 \(A_1,B,C,a,c\) 至少两者碰撞，每一对至少花 \((1-o(1))wt\)。\(E=A\mid B\mid Cc\mid ab\) 给 \(U_4\sim wt\)。五胞用全三个轻行及三个重代表，只有 \(ab\) 容许 \(O(w)\) 费用。若要保持此量级，\(ab\) 必同胞，由所有原行单列、只合 \(ab\) 的细化得完整风险下界 \(H_0+d_{ab}\)。候选 \(F=A\mid B\mid C\mid ab\mid c\) 达此下界，故 \(U_5=H_0+d_{ab}\sim (1+2\ln2)w\)。另两个纯 A 副本若额外并入 \(B,C,ab,c\) 任一胞即超此量级，故作者附录的低费形态唯一性成立。六胞 \(G=A\mid B\mid C\mid a\mid b\mid c\) 达 \(H_0\)；七胞可以拆开一条纯 A 行，或保持 \(G\)。故本基础族 \(U_6=U_7=H_0\)。所有下界针对原非连续 at-most 竞争者。

**相邻价格与整链。** 二至三层从合并 \(D\) 的两父到 \(D\)，两端原价趋于 1。三至四层在 \(D\) 中拆出 \(c\) 的见证付 \((2+o(1))wt\) 的四层费。任一有界价的候选三层被强制为 \(D\)，最多一次拆分留下至少两个完整父，四层原价至少 \(2-o(1)\)。四至七层可走 \(E\preceq F\preceq G\preceq G\)，有 \(t_2,t_4,t_5,t_6\to1,\ t_3\to2\)，所以 \(T\to2\)。

在任一原六层链上，若 \(P_3\ne D\)，错配或重标签碰撞使 \(v_3\ge(1-o(1))t/3\)。若 \(P_3=D\)，其任一五胞以内细化至少保留一个整父，给 \(v_5\ge(1-o(1))t/(1+2\ln2)\)，此系数大于 \(1/3\)。误差界对这些类别内的原分区一致，允许各层联合改选。为匹配常数，取 \(D'=Aab\mid B\mid Cc\)，二层合并后两个父，价趋于 1。\(Aab\) 的非 A 质量为 \(w,\delta\)，其费用 \(\sim wL\)；\(Cc\) 的 \(wt\) 为较低阶。于是三层原价 \(\sim t/3\)，往后拆出 \(ab\) 到 \(E\)，再经 \(F,G\) 到真实七层（可拆纯副本，亦可保持）。四个晚层各自原价趋于 1。由此 \(\tau\sim t/3\)，且 \(\tau/(T[1+\ln(1/\gamma)]^{1/3})\sim L^{1/6}/6\to\infty\)。

**严格内点。** \(q_i=(i/20,1/4,3/4-i/20)\) 对八个指标均严格为正，和为 1。取 \(\eta=w^3\)，原质量不变。相同的三个 A 行经 \(q_i\) 成为三个互异点；同标签的重、轻行原有间距至少为 \(\delta/z\gg\eta\)，异标签行趋不同顶点。因此扰动后八行均互异且全坐标为正，三个重代表最终仍不共线。对每胞，条件均值仍按同一个 \(\eta\) 混合。由熵凹性，以及在联合熵中加入混合指示位，上下界相差至多 \(h(\eta)+\eta\ln3=O(w^3L)=o(H_0)\)，下界为 \((1-\eta)R(P)\)。对全体分区有统一的 \(R'(P)/R(P)\to1\)。同一可行集合上的分母、逐层比值、最大值与最小值均保统一乘法误差。严格内点族因此保留 \(T,\tau\) 的首项；基础族中 \(U_6=U_7=H_0\) 的精确等式不用于扰动后结论。

**两个二元归约及真正的二层祖先。**

1. 若每行可在同两个标签中选 MAP，固定 \(M(i)\)，将第三标签按行变成 \(1-M(i)\)。行错误率 \(e_i=\Pr(Y'\ne M(i)\mid i)\le2/3\)，\(E=\sum m_i e_i\le H_0\)。对每个原分区，已知 \(Y\) 时仅第三标签需要分辨二元输出，故 \(R'\le R+E\ln2\le(1+\ln2)R\)。反向，各胞的二元输出分布逐坐标至少为 MAP 分布的三分之一，故 \(H(M\mid Z)\le3R'\)。已知 \(M,Y'\) 的剩余不确定性至多 \(E\ln2\)，且 \(E\ln2\le\sum m_i h(e_i)\le R'\)。于是 \(R\le5R'\)。同一个二元源与原源共享全部指标、分区和嵌套关系，\(U'_7>0\)。相邻预算的输入比较和同链价格的输出比较各用 \(5(1+\ln2)\) 一次，故常数为 \(800(1+\ln2)^2\)。
2. 固定另一种编码，将标签 \(j\) 映为公平比特，其余两标签一一映为比特。对任一真实胞，代理参数为 \(x=(p_1+1-p_0)/2\)。两指示量决定原标签，凹性给 \(H(p)\le h(p_0)+h(p_1)\le2h(x)\)。联合熵给 \(h(x)\le H(p)+p_j\ln2\)。若逐行 \(p_{ij}\le1/2\)，每胞亦满足此界，且 \(H(p)\ge h(p_j)\ge2p_j\ln2\)。因此同分区代理风险位于原风险的 \(1/2\) 与 \(3/2\) 倍之间，原链常数为 \(32\cdot3^2=288\)。若改用 \(\theta_j\ln2\le K U_7\)，则所有容量二到七的合格原分区均有 \(R'\le R+K U_7\le(1+K)R\)，反向 \(R\le2R'\) 仍在。相同论证的常数是 \(128(1+K)^2\)。公平比特只定义同原行上的新后验，未把指标拆分或做科学抽样。
3. 任一实物细态 \(W\) 的单位按其实际 MAP 合组，完整费 \(R(Z_3)\le2[1+\ln(1/\gamma)]R(W)\)，包括原已付内部熵。若恰三组，每组在其代表标签 \(a\) 上至少有 \(M_a/3\) 质量，组内至多八原行，可取一条原行在坐标 \(a\) 的联合质量至少 \(M_a/24\)。三组的代表来自互不相交的集合，在任一原二胞分区必有一对碰撞。坐标单调性及齐次性得 \(24 U_2\ge\min_{a\ne b}\Phi(M_a,M_b)\)。将实现最小值的两个整组合并，增量不超过组来源指示的齐次熵 \(\Phi(M_a,M_b)\)，故实际 \(Z_2\preceq Z_3\preceq W\) 且 \(R(Z_2)\le R(Z_3)+24U_2\)。若至多两组可直接复用。这项祖先界和两个受限域完整链均与全域否定相容。

一般三标签源的最佳全域上界仍开放。平方根是此族的精确价格阶。取得证书、读取精度、候选评价与拒绝、路由、存储和训练成本各自独立；外部原创性与全项目数学终审未在本审认证。

## 证据与冻结版本

三个作者实际首稿、补正前三处措辞的附件及其 BSD 统一差异均已核对。正式前作者措辞调整 1 批 3 处，科学与排版纠错 0；一次内部消息在派发前中断，科学执行与失败增量均 0。正式修订后读回了当前摘要、真实改前摘要、首次报告及两份基线，复现了摘要差异和基线差异的全部字节。当前基线保留初始 15 项摘要，与 15 个实际原副本相符。其单一修订事件绑定本次摘要修改。下表含 15 个当前件、15 个原件、当前基线、五个闭合附件和 11 个轮外来源。来源表的另外三项为本轮冻结件，已列在本地表。

### 本地 36 项

| 路径 | SHA256 |
|---|---|
| `COSTS.md` | `e08cbd578643adc8995a40c8ed21a66a67834d1f4a105a59619d8222871df626` |
| `DISPATCH.json` | `d821de543deab964e8cc206eea61593d2e629fd8ad5c73da4e5d9b1576427c42` |
| `DISPATCH_MESSAGE.md` | `dd3794b7f9477d86f1727681a1c780e347117baad561d17c5379fc689001055e` |
| `FAILED.md` | `6a07516315c84295df80ec47c45dbb82c74e0c994574ffede8c4518ea44dcbbc` |
| `QUESTION.md` | `b39613de963e3c4ebe6a0990f6c2ab265f4f7d4ebd523c512ba1ad7fad5f959a` |
| `RESULT_ZH.md` | `b8e26cf2217ad6893a0d15175de35ffaecbfa22e1341ba01856481f10d9b25dc` |
| `SOURCE_BINDINGS.json` | `d0aafc50970845d9613b16787e846f340a8dd41b6f8c2c73fd5bd8499f06f792` |
| `THEORY.md` | `ba3f8e02ab11dc256b4c603a41d265ee18426164b18cf59b3242dcf1c810ddd7` |
| `THEORY_first_draft.md` | `dbd7e667088cd7ef24b268dcc1078b1c91c322ee5a0dc9695cd07c7c8cd0f808` |
| `obstruction_before_wording.md` | `47165b488676148c04381ee71a0ec6b0e54a384fa243c4023c1ab54d4f7894a7` |
| `obstruction_first_draft.md` | `c5f07d83244011c3420d7a581e4761e0dfd5b0d60bd12f0a1a5511692de25fbf` |
| `obstruction_note.md` | `e9706724dbd0904b99e90958bd96ae0f2e3c2dfa17745115854395422b3056c3` |
| `obstruction_wording.diff` | `f0125aa5d6788d9183a8d916f594cce1f83afcb8d18a68fb49a765d9cf8d4050` |
| `positive_first_draft.md` | `bcd43ee0849e3654ccc5233598be37602978b0144346eed4ab2d4a6b7a9f50f2` |
| `positive_note.md` | `b473fd479bc6102defc58123eb2e33e9031d4603e06a60f29556901f1eabf09b` |
| `original_baseline/COSTS.md` | `e08cbd578643adc8995a40c8ed21a66a67834d1f4a105a59619d8222871df626` |
| `original_baseline/DISPATCH.json` | `d821de543deab964e8cc206eea61593d2e629fd8ad5c73da4e5d9b1576427c42` |
| `original_baseline/DISPATCH_MESSAGE.md` | `dd3794b7f9477d86f1727681a1c780e347117baad561d17c5379fc689001055e` |
| `original_baseline/FAILED.md` | `6a07516315c84295df80ec47c45dbb82c74e0c994574ffede8c4518ea44dcbbc` |
| `original_baseline/QUESTION.md` | `b39613de963e3c4ebe6a0990f6c2ab265f4f7d4ebd523c512ba1ad7fad5f959a` |
| `original_baseline/RESULT_ZH.md` | `7cb5426ee84b472543c68e07207aa2c07854e4c4535ebc2967d8f2762c1ec0f6` |
| `original_baseline/SOURCE_BINDINGS.json` | `d0aafc50970845d9613b16787e846f340a8dd41b6f8c2c73fd5bd8499f06f792` |
| `original_baseline/THEORY.md` | `ba3f8e02ab11dc256b4c603a41d265ee18426164b18cf59b3242dcf1c810ddd7` |
| `original_baseline/THEORY_first_draft.md` | `dbd7e667088cd7ef24b268dcc1078b1c91c322ee5a0dc9695cd07c7c8cd0f808` |
| `original_baseline/obstruction_before_wording.md` | `47165b488676148c04381ee71a0ec6b0e54a384fa243c4023c1ab54d4f7894a7` |
| `original_baseline/obstruction_first_draft.md` | `c5f07d83244011c3420d7a581e4761e0dfd5b0d60bd12f0a1a5511692de25fbf` |
| `original_baseline/obstruction_note.md` | `e9706724dbd0904b99e90958bd96ae0f2e3c2dfa17745115854395422b3056c3` |
| `original_baseline/obstruction_wording.diff` | `f0125aa5d6788d9183a8d916f594cce1f83afcb8d18a68fb49a765d9cf8d4050` |
| `original_baseline/positive_first_draft.md` | `bcd43ee0849e3654ccc5233598be37602978b0144346eed4ab2d4a6b7a9f50f2` |
| `original_baseline/positive_note.md` | `b473fd479bc6102defc58123eb2e33e9031d4603e06a60f29556901f1eabf09b` |
| `review_baseline.json` | `5c3181e4ca169fc017d4c8483b346410a21fb4b08eb479a17643512fcc4d555f` |
| `RESULT_ZH_before_formal_clarification.md` | `7cb5426ee84b472543c68e07207aa2c07854e4c4535ebc2967d8f2762c1ec0f6` |
| `RESULT_ZH_formal_clarification.diff` | `93a972e838905e8b43a6ad4c46b497e62667b10d07f8d5f0f461d31677b1b98e` |
| `review_baseline_original.json` | `be6c1205938f7c20c20e141f1f24518ea65ff0f327efdfd09f501801bd6ffa6b` |
| `review_baseline_revision.diff` | `6d1331e9e209ad29c78f9de85275b32ac9e9f5876987c0f50cafe7f33f92e240` |
| `independent_review_original.md` | `e9ceb5b00199e521c0607a7ab14788ecee4c32800a8ce6f35d68a4fdf24bd599` |

### 轮外 11 项

| 路径 | SHA256 |
|---|---|
| `../../RESUME14_20261106.json` | `fea869260f9f3efc0c1772b0f9678d0e285c93fd45559ebb923cb40c262b3776` |
| `../../MIGRATION_20261106.json` | `13b38716825827457996670e9af1a5f9082b372307b1b1183ebf69fb831e0a6c` |
| `../../CONTINUE119_TERNARY_EIGHT_CHAIN_AND_PASSIVE_LABELS_ZH.md` | `94f4371f90f1726bd496e3c164fa7ea4be4482c4f87d2f8a53ef00e0073c02b6` |
| `../../CONTINUE120_TERNARY_EIGHT_CHAIN_AND_ENTROPY_FLOOR_ZH.md` | `e52f6c37ef3c7b79d8f8ccedd6357913e40891a358dec9a46c7d37294e107a3d` |
| `../round59_global_range_obstruction/THEORY.md` | `e2002c9f8ce2b5e9868ef658be3b2160d500182e97ad62e4ff2530f3b39837f5` |
| `../round60_ternary_merge_kernel/RESULT_ZH.md` | `f444d865225a0693e88371c15327de7ad9a2626424b077caf55932097efe73aa` |
| `../round61_ternary_five_input_merge/RESULT_ZH.md` | `0ea8db32791149e60482f7915f2af4a209065967b0d3a202a5dd655f49aded2a` |
| `../round62_ternary_uniform_chain/RESULT_ZH.md` | `0c1166caee3dbbf40919e80796bdcdee75f1ec827a1596dc8b408b4926e97630` |
| `../round72_same_chain_log_ratio_curve/RESULT_ZH.md` | `3b06a46334f6040bfc421f8f3616023e5606517475d8241ab53f31e88477d541` |
| `../round80_full_eight_capacity_chain/THEORY.md` | `afe34e7c3ffdc2a939e2fc4941b8f79a5cb50600a5be98f1afa2d6f240fba868` |
| `../round80_full_eight_capacity_chain/COORDINATOR_ACCEPTANCE.md` | `ccafbc1978e0a7b3ca3a63862ab525137f03ba117f5232da9222958beed45919` |
