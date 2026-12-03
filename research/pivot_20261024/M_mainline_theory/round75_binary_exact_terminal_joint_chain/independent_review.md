# M75 唯一正式非作者独立复核

**PASS_full_frozen_M75_negative。** 不存在满足冻结 M75 要求的普遍有限常数。即使只取声明 \(d=4,\ q=12\)，且全部原行共用两个有效标签，精确终点也能迫使所有合法链在第一步超出原幂预算任意倍数。对此十二行族（主稿尺度 \(t_{12}=\lambda\)），我核得
\[
\inf_{\mathcal C:\, H_4=U_4}\max_{4\le k\le12}\frac{H_k}{B_k}
\sim \frac{\lambda^{1/9}}{12^{8/9}16^{1/3}} .
\]
领先常数针对这一特定源族。因 M74 的一般闭后验问题包含这整个子族，其全域肯定命题也被否定。

我未参与本轮作者推导。正式非作者复核共 1 次，科学阻断 0，正式科学修正 0，措辞修正 0，排版修正 0，形式修正 0，待修 0。检查时 live STOP 缺席，RESUME14 与迁移文件均为 activated。工作限于解析复算与本地文件字节核验。科学数值、实例评价、枚举、扫描、采样、模拟、训练及外检均为 0。

## 1　原质量和对所有非空集合统一的熵估计

主稿十一条相邻间隙含八个比 \(\lambda\) 和三个比 16。故 \(t_1/t_{12}=16^3\lambda^8\)。\(m_i=we^{t_i}/t_i>0\) 的归一化给 \(\sum m_i=1\)，每一行在第二标签上的实际质量恰为 \(w/t_i\)。十二个后验严格有序、彼此不同且在二元面内部，声明的另外两个标签为零。严格凹性给 \(0<I<R\)。由于 \(w\le t_1e^{-t_1}\)，原父风险趋零。

让 \(a,b\) 为任意非空集合的最小、最大原下标，\(u=\sum1/t_i,\ v=\sum e^{t_i}/t_i\) 均在该集合求和。将完整二元熵除以 \(wu\) 后，得到 \(\ln(v/u)\) 加上 \([0,1]\) 内的项。加权平均给 \(\ln(v/u)\le t_a\)，保留 \(v\) 的首项并取 \(u\le12/t_b\) 给下界 \(t_a-\ln(12t_a/t_b)\)。因此所有集合的 \(G(S)/(wt_au)\) 与 1 的差都在 \(O((\ln\lambda)/\lambda)\) 内。可直接代入非连续集合、单行和全父。最后一种情况下 \(\sum_{i<12}1/t_i\le11/(\lambda t_{12})\)，故 \(I\sim12w,\ R\sim16^3w\lambda^8,\ \rho=R/I\sim(16^3/12)\lambda^8\)。原内部熵已由相同质量归一化计入。

## 2　所有 at-most 四胞竞争者和所有原链

四个连续三元组各付 \((1+o(1))w(1+\lambda+\lambda^2)\)。任何指标距离至少三的同胞对，跨过的最初三个间隙乘积恰为 \(16\lambda^2\)，其余间隙的因子大于一。该二行子胞的完整风险至少 \((16-o(1))w\lambda^2\)。将它从其所在胞中细分出来只会降低完整风险，因而整个竞争分区也付这一下界。统一误差和 \(16>4\) 保证对所有充分大的参数严格排除此类分区。余下的每胞直径至多二，至多三行。覆盖十二行迫使恰好四胞，每胞恰好三个连续整数。递取最小未覆盖指标强制唯一终点 \(T=123\mid456\mid789\mid(10,11,12)\)，忽略胞名。此处在所有原确定分区中排除了少胞、跳行和并列终点。

原操作只允许合并两个当前非空胞。抵达 \(T\) 的链在每一层均细于 \(T\)。首步只能取同一三元组中的两原行，其比至少 \(\lambda\)，所以每条链都有 \(H_{11}\ge(1-o(1))w\lambda\)。保留其他十行的非负风险合法，与完整恒等式 \(H_{11}=I+\Delta\) 一致。此层 \(N=9\)，\(1/9<1/2\)，故 \(B_{11}=P_{11}=I^{8/9}R^{1/9}\sim12^{8/9}16^{1/3}w\lambda^{8/9}\)。下界同时覆盖所有合法首对、后续步序和精确终点选择。

取首并 \(1,2\)，次并 \(4,5\)，分别添入 3、6，然后并 \(7,8\) 并添 9，末并 \(10,11\) 并添 12。八次操作均合并实际存在的两胞，终点恰为 \(T\)。该链 \(H_{11}\sim w\lambda,\ H_{10}\sim2w\lambda\)。\(B_{10}=P_{10}=\Theta(w\lambda^{16/9})\)；从 \(k=9\) 到 4，细化单调性给 \(H_k\le U_4\sim4w\lambda^2\)，且两预算都沿链非降，故 \(B_k\ge B_9=P_9=\Theta(w\lambda^{8/3})\)。这七个首步以后的层的归一比均趋零，叶层比恰为 1。因此同一条链的最大比最终在 \(k=11\) 取得，与全链类下界给出相同领先常数。

## 3　两份作者附录、范围和闭端点

核算稿的三条跨终胞边各付完整二行风险 \((17+o(1))w\)，扣除两行内部熵后增量为 \((15+o(1))w\)。八条允许的组内相邻边均有增量 \((1+o(1))w\lambda\)，乘积 \(W\sim(\lambda/12)^8\) 与 M53 的 \(W\le\rho\) 相容，而 \(W^{9/8}/\rho\) 发散。负向证明使用上节所有可行首对下界。这里 \(U_4=O(w\lambda^2)\)，原二元两胞工具给的 \(4\sqrt{IR}\) 则为 \(\Theta(w\lambda^4)\)。全用标签 0 当代表的 \(E/I\to0\)，但 \(R\to0\) 且没有单人终胞。M74 受限结果、M73 自由终点同链及 M71 二元终风险界均保留原适用条件。

边界稿另从 \(t_{12}=\ln\lambda\) 出发。它使用自己的正归一化 \(w\)。在其式 (1) 中相对误差最多为 \((\ln(t_a/t_b)+\ln12+1)/t_a\)，由 \(t_b>1,\ t_a\ge\ln\lambda\to\infty\) 一致趋零。因此相同的相邻比、根叶相对尺度、跨度严格排除及强制首步结论在该版本都成立。

对边界稿的条件正向引理，若区间最优终胞内部确有 \(\Delta\le KI\) 的一对，先合并后 \(I'=I+\Delta\)，重新排序可在并列处保留原终胞顺序。余下 \(N-2\) 条组内边的乘积受原父 \(R/I'\) 控制。在不交匹配排序前缀的 \(j'\le\lfloor(N-2)/2\rfloor\) 个位置，有 \(j'/(N-2)\le(1+j')/N\)，故前缀风险至多 \((1+K)P_k\)，这时 \(P_k\le\sqrt{IR}\le L_k\)。剩余粗层 \(P_k,L_k\ge\sqrt{IR}\)，同一最优的细化风险至多 \(4\sqrt{IR}\)。常数 \(\max(1+K,4)\) 的条件明确。其域外四行桥中，左侧吸收一中间行的代价除以 \(v\) 为 \(t\pm D+o(1)\)，右侧吸收 \(b=1,2\) 行的代价除以 \(v\) 为 \(b(t+1-\ln b)+o(1)\)。由此复得三个有序切口，\(D>1\) 保证中切严格最便宜。该段只比较域外的有序切口。主稿的十二行证据独立处理全体原分区。

若 \(R=0\)，所有层为零。若 \(I=0<R\)，仅有至多两类纯标签，当胞数大于 \(d\) 时总可找到同标签对一路并至 \(d\)。若 \(I=R>0\)，粗细风险的夹界给每层同值并精确到达终点。全域否定发生在 \(0<I<R\) 的合法内部。源发现、终点比较、表达精度与实际链执行的成本并未由该存在性证明支付。结论涵盖 M74 相同精确终点约束的一般源问题；近似终点、G8 和工程训练效果仍需各自证据。

## 4　送审字节和来源

完整核验三冻结、主稿、两附录、结果、失败与成本、来源文件、三份实际首稿、主稿措辞修订前全文和精确差异。重新生成统一 diff 与提交字节完全相同，三处预基线澄清分别为预算符号、明确八步链及定义代表误差。作者预基线科学 0、措辞 3、排版 0；与本次正式计数分开。逐一从磁盘重新读取 15 项当前文件与 15 份保存原件，核实同名字节完全相同，匹配基线的当前、原始、原件三套字段；基线后修订列表为空。源表的三个轮内冻结文件已列在第一张表内。轮外文件仅作受限来源与版本核验。

### 31 项本地绑定

| 路径 | SHA256 |
|---|---|
| `QUESTION.md` | `ad2182a0a815c8732efe344475e18e54279ce793daafa366f91e993f3ffbc425` |
| `DISPATCH.json` | `d28e23c69bdd9df62a44bf199d149df1a4fc69a818a4bc9165e7f6036bd1d3c2` |
| `DISPATCH_MESSAGE.md` | `92a7abc537ba1a7cb9ee2ed94c36932cbcc2caf388eb86ebd86444dd04a4b839` |
| `THEORY.md` | `5cee821323b28c9a46d0cdf264ef36bec3939650613f58f64bedad796f710d68` |
| `kernel_note.md` | `1792d62733b409ed364dd73db2dc24e424786ffcf25325b7b361fec5b84f66ac` |
| `obstruction_note.md` | `b21bad93a4284594e88036291fb40d5732f4b6fbb64dcf6dcb507a9f722a684f` |
| `RESULT_ZH.md` | `ac61ddc33a300ea7cda6d1f71d172ee1ccab8c85268221478e79a0b439d0909f` |
| `FAILED.md` | `cd71bf6a55c6afab948fe117787a829a3225c05419d9a9fb259672a914038e6f` |
| `COSTS.md` | `8d1d8b1440cc05b1ae0ab2e078d72968d80106efd8f685781c6b870378856fd2` |
| `SOURCE_BINDINGS.json` | `26ee48574572e21594837caea0ed4f1785210f83dd64e9107b0b33ee711545c8` |
| `THEORY_first_draft.md` | `3cfc75cc0108ce02737ad4eeaa2c8c96f3c18489c0c5d1d0ef8cdf3d23af5d4b` |
| `kernel_first_draft.md` | `90a648654686e539cc6ec603c4392c3b3a198051c3187781d65bcea38728272c` |
| `obstruction_first_draft.md` | `54906a41c6478ac5e090fbd2fc85b130db6e8580750f3fe488289799eb95ce5c` |
| `THEORY_before_notation_clarification.md` | `34641bab8c4a29ebd0489379348f9d9ef45f1b42df23529d3473e0caf5946d01` |
| `THEORY_notation_clarification.diff` | `e419245f21bd460c2e50c38ad51127e9807046b9ce5b5bcd209c48aa8501afa4` |
| `original_baseline/QUESTION.md` | `ad2182a0a815c8732efe344475e18e54279ce793daafa366f91e993f3ffbc425` |
| `original_baseline/DISPATCH.json` | `d28e23c69bdd9df62a44bf199d149df1a4fc69a818a4bc9165e7f6036bd1d3c2` |
| `original_baseline/DISPATCH_MESSAGE.md` | `92a7abc537ba1a7cb9ee2ed94c36932cbcc2caf388eb86ebd86444dd04a4b839` |
| `original_baseline/THEORY.md` | `5cee821323b28c9a46d0cdf264ef36bec3939650613f58f64bedad796f710d68` |
| `original_baseline/kernel_note.md` | `1792d62733b409ed364dd73db2dc24e424786ffcf25325b7b361fec5b84f66ac` |
| `original_baseline/obstruction_note.md` | `b21bad93a4284594e88036291fb40d5732f4b6fbb64dcf6dcb507a9f722a684f` |
| `original_baseline/RESULT_ZH.md` | `ac61ddc33a300ea7cda6d1f71d172ee1ccab8c85268221478e79a0b439d0909f` |
| `original_baseline/FAILED.md` | `cd71bf6a55c6afab948fe117787a829a3225c05419d9a9fb259672a914038e6f` |
| `original_baseline/COSTS.md` | `8d1d8b1440cc05b1ae0ab2e078d72968d80106efd8f685781c6b870378856fd2` |
| `original_baseline/SOURCE_BINDINGS.json` | `26ee48574572e21594837caea0ed4f1785210f83dd64e9107b0b33ee711545c8` |
| `original_baseline/THEORY_first_draft.md` | `3cfc75cc0108ce02737ad4eeaa2c8c96f3c18489c0c5d1d0ef8cdf3d23af5d4b` |
| `original_baseline/kernel_first_draft.md` | `90a648654686e539cc6ec603c4392c3b3a198051c3187781d65bcea38728272c` |
| `original_baseline/obstruction_first_draft.md` | `54906a41c6478ac5e090fbd2fc85b130db6e8580750f3fe488289799eb95ce5c` |
| `original_baseline/THEORY_before_notation_clarification.md` | `34641bab8c4a29ebd0489379348f9d9ef45f1b42df23529d3473e0caf5946d01` |
| `original_baseline/THEORY_notation_clarification.diff` | `e419245f21bd460c2e50c38ad51127e9807046b9ce5b5bcd209c48aa8501afa4` |
| `review_baseline.json` | `d97df4559128a552323b4eafedc8cb6e2c93cc1012c3efc840ea43f163643423` |

### 8 项轮外来源

| 路径 | SHA256 |
|---|---|
| `../../RESUME14_20261106.json` | `fea869260f9f3efc0c1772b0f9678d0e285c93fd45559ebb923cb40c262b3776` |
| `../../MIGRATION_20261106.json` | `13b38716825827457996670e9af1a5f9082b372307b1b1183ebf69fb831e0a6c` |
| `../round74_exact_terminal_joint_chain/COORDINATOR_ACCEPTANCE.json` | `3be9ab0e13465e9058ad61ddcdfbfb586085e3fd1f344928c17632bdc8ccdf01` |
| `../round74_exact_terminal_joint_chain/THEORY.md` | `71af0372ea55a9df1950a3808076c2145afa15f2c35e3606ed5fbb8b65d506b9` |
| `../round74_exact_terminal_joint_chain/obstruction_note.md` | `45b0698b252e2ea62af5150c7af9513fdb80f8f1622e3d838ee86427086d60c1` |
| `../round53_true_merge_guard/THEORY.md` | `1930e81c2fb9d826ceb0a4d682e863f0ce025c17a6791c9b8a968619e8476374` |
| `../round71_general_posterior_terminal/THEORY.md` | `a1cf200273abf8343fd9d9e2476ba327e963cc57bbfd9ed77f396c0ea8b95bea` |
| `../round73_joint_power_log_chain/THEORY.md` | `d21b36eb1266ed3ff37a654815f50a766fadd96708912598395c39cce8584a73` |
