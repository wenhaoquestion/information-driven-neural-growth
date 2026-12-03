# M74 唯一非作者正式独立复核报告

**PASS_restricted_M74_general_target_open。** 定理 A–E 在各自条件下给出以指定或可选精确最优分区为终点的真实链，全部整数层满足相应双界。§6 的九行源族有唯一最优终点，两项充分条件可以同时失效。§7 在 \(q\ge d^3\) 时对任一精确终点有全层单对数界 \(72L_k\)。冻结的一般源同时满足精确终点和双界的正反问题仍开放。

复核者 \(\texttt{unique_review}\) 未参与 M74 推导。正式复核次数 1。开始及成稿时 live STOP 缺席，RESUME14 和迁移记录已激活。三冻结、主稿、两份作者附录、结果、方法记录、成本、来源、三个首稿、改前原件、精确差异及稳定基线均已核对。旧轮限于既有接口的适用域。本次报告交回主作者读回。

| 正式复核计数 | 数量 |
|---|---:|
| 非作者正式复核 | 1 |
| 科学阻断 | 0 |
| 科学修正 | 0 |
| 措辞修正 | 0 |
| 形式／排版修正 | 0／0 |
| 待修事项 | 0 |

## 原终点与同链量词

有限个原非连续 at-most \(d\) 分区中存在最优。胞内细化到恰 \(d\) 个非空胞既不增风险，又仍在允许类内，故可选恰 \(d\) 胞最优 \(T\)。其任一细化风险介于 \(I\) 与 \(U_d\) 之间。M72 给的 \(32L_d\) 只作为 \(U_d\) 的标量上界使用。A、B、§7 可指定任一精确 \(T\)，C、D、E 各自到达满足其假设的精确 \(T\)。

\(R=0\) 时全源同一纯标签。\(I=0<R\) 时按同纯标签合并到恰 \(d\) 胞风险始终为零。每个指定的零风险精确终胞也只含同一标签的行。\(I=R>0\) 时所有分区风险相等。各端点无需作商。正风险时使用原 \(N=q-d+1,\ j=q-k,\ S=\ln(R/I)\)。细半有 \(P_k\le L_k\)，粗半由 \(a_k\le k/q\) 和同层父帽得 \(\min(R,L_k)\le e^{1/e}P_k<2P_k\)。

## 定理 A、B、C

**A。** \(m=\lfloor(N-1)/2\rfloor,\ N\ge6\) 给 \(m\ge N/3,\ m+1=\lceil N/2\rceil\)。终胞内可取至少 \((q-d)/2\) 个不交原对，故可选足 \(m\) 个。合并这些对的状态仍细于 \(T\)，完整增量和至多 \(U_d-I\)。升序执行时任何前 \(j\) 项的和至多总和的 \(j/m\)。置 \(t=j/N\)，有 \(1+3Kt(1+S)\le(1+3K)e^{tS}\)。后续在同一 \(T\) 内合并，余下每层两预算均至少 \(A=\sqrt{IR}\)，而 \(U_d\le KI(1+S)\le2KA\)。从而 \(1+3K\) 通用于每个给定最优。原 MAP 的错误率 \(\le I\)，Fano 给 \(R\ge1/2,I<1,d\le\rho^\alpha\) 时的 \(K=2+\alpha\)。正向附录以 KL 界所有父内普通边总费为 \(2(U_d-I)\)，同一相位匹配得到较宽的 \(5C_0\)，亦成立。

**B。** 在 \(T\) 的最大原基数等分序列中，\(k>d\) 时 \(b_k\le1+2q/(k-d)\)。细半 \(k-d\ge(q-d-1)/2\)，且 \(q/(q-d-1)\le2+1/d\)，因此 \(b_k\le11\)。将原输入编号加入条件给 \(H_k\le I+\ln b_k\)，在 \(I\ge\ln2\) 时细半可由常数倍的 \(P_k\ge I\) 支付。粗半 \(k\ge2d\) 用 \(\ln b_k\le2\ell_k\) 和同层父帽得 \((1+\sqrt{2/\ln2})L_k\)。\(k<2d\) 用 \(U_d\le32\sqrt{1+\ln2}\,L_k\)。粗半转幂的因子小于 2，统一 96 足够。

**C。** 胞 \(B\subseteq T_g\) 的完整增量是 \(\sum_{i\in B}m_iD_{\rm KL}(p_i\Vert p_B)\)。对尾坐标 \(p_B(y)\ge m_ip_i(y)/m_B\)，该部分至多 \(\sum_{i\in B}e_i\ln(m_B/m_i)\)。锚坐标总贡献至多 \(-m_Bp_B(h_g)\ln p_B(h_g)\le\sum_{i\in B}e_i\)，零锚直接取零。将 \(m_B\le b\max_{i\in T_g}m_i\) 代入并逐胞相加得 \(H-I\le W+(1+\ln b)E\)。细半用 \(E+W\le KI,\ b\le11\)。粗半 \(k\ge2d\) 得 \((1+K)I+\min(R,2KI\ell_k)\)。其余用 B 的末端标量帽。所得常数正是主稿的三个上界之最大值。锚可跨父重复。质量比有界且同父共用 MAP 时，\(E\le I,\ W\le E\ln C_0\)。边界附录记 \(b\le10\) 的较紧计数亦成立。

## 定理 D 与常数 112

终胞内路径恰有 \(N-1\) 个位置。以密度 \(m/(N-1)\le1/2\) 作固定相位地板差，得到恰 \(m\) 个无相邻位置，每边的相位边际相等。可选确定相位使整批对数费用不超过相应比例。升序后的每个前缀是真实不交原对，且
\[
H_{q-j}/I\le V^{j/(N-1)}\le(K_P R/I)^{j/N}.
\]
补幂条件 \(V^{N/(N-1)}\le K_P R/I\) 收回原分母 \(N\)。前段费用至多 \(\sqrt{K_P}P_k\)，实际中层风险至多 \(\sqrt{K_P}A\)。

中层每个单位在其终胞排序内只含一个原输入或相邻的两个原输入。先在原行上取 M71 齐次阈值，再把被切的整个单位单列，每父至多三胞。全部例外为同一中层分区的不交胞，合计风险由中层风险支付。保留侧在原二元证书下细分，\(\sum J_g\le I,\sum D_g\le U_d\le R\)，二元总费至多 \(4A\)。原尾内部熵与尾编号混合费在该实际状态至多 \(I+E\ln b_k\)，零尾直接处理。从 \(T\) 逐次二分至骨架，按单位等分至前段实际中层，倒序后恰到 \(T\)。

后段 \(k\le6d\) 时 \(H_k\le32\sqrt3L_k\)。\(k\ge6d\) 时已完成至多 \(3d\) 胞的骨架，原基数至多 \(10q/k\)，故 \(\ln b_k\le3\ell_k\)。尾费与父帽给 \((\sqrt{K_P}+5+\sqrt{3K_E})L_k\)。后段从 \(j=m+1\) 起可转幂。两窗及前段准确覆盖全部整数。

\(R\ge1/2,E\le I\) 时，M63 的共同正基线 \(I\ge J_g\) 和度二尾费给 \(V\le4\prod_g(1+b_g)\)。零二元原熵及单人父均可用。各父锚正确质量之和至多 1，尾质量之和至多 \(I\)，故即使锚标签重复，齐次超可加与坐标单调仍给 \(\sum b_g\le1+\ln(1+1/I)\)。取 \(s=1/(N-1)\) 时，\((1+s)\ln(1+b)-b\) 的最大值至多 \(s^2/2\)。因 \(ds^2\le1,\ 1+1/I\le3R/I\)，得 \(K_P=48e^2,\ K_E=1\)。\(2\max\{32\sqrt3,\sqrt{48}\,e+5+\sqrt3\}<112\)。正向附录采用 M73 较宽帽和 \(2048\) 的构造亦合法。

## 定理 E 的最优交换

设两个相邻单人终胞的并费为 \(c\)。若另一非单人终胞的某次真二分收益超过 \(c\)，同时并该单人对即可构造严格更优的恰 \(d\) 胞竞争者。因此每个所需切口的整胞拆分收益至多 \(c\)。对于紧靠切口的连续左右子块，向两侧扩大至终胞的整左、整右会增加质量并使均值向外移动。二元 Jensen 间隙的质量偏导为相应 KL，固定质量时两均值外移的导数符号由 \(h'\) 递减得到。端点以连续性处理。因此每条相邻原对和“先合倒数第三、第二行，再并末行”的真实第二步费用均至多 \(c\)。

M53 全二元有序路径的原因子积至多 \(\rho\)。删去 \(d-1\) 个跨终胞边时已删去 \(1+c/I\)，正可给新增末位置使用，恢复恰 \(N\) 个位置。原末边与新增位置不能同选。若真实指标重叠，惟一相关普通边是倒数第二普通边，它费用至多 \(c\)，同费普通优先，故先成双元再合末行。图副本没有原质量，每步在同一终胞内合并两个当前非空胞。选 \(\lfloor N/2\rfloor\) 个的前缀风险至多 \(P_k\)。剩余两预算均至少 \(A\)，而 \(H_k\le U_d\le U_2\le4A\)，得 \(C=4\)。所需区间次序允许固定处理并列。附录关于二元最优父中心的 KL 线性比较、相同中心的腾胞、只剩一个非单人父时的相邻单人结论均按其限定成立。

## §6 的真实源与所有最优

取 \(L=3\ln\lambda,\ w=\exp(-L\lambda^3)\)。三中间行质量 \(w e^{t_i}/t_i\) 与纯 1 行质量 \(b=w\lambda/(16L)\) 均趋零，五个纯 0 行各自质量趋于 \(1/5\)，故九行合法且正。由 \(h(e^{-t_i})=(1+o(1))t_i e^{-t_i}\) 得 \(I\sim3w\)。根正质量 \(b+\sum_iw/t_i\sim b\)，其负对数主项为 \(L\lambda^3\)，所以 \(R\sim w\lambda^4/16,\ \rho\sim\lambda^4/48\)。

当 \(z/x\to0\)，\(F_2(x,z)=z[\ln(x/z)+1+o(1)]\)。扣除真实原内部熵后，一个纯 0 与中间 \(i\) 的增量相当于 \(wL\lambda^3/t_i\)，与纯 1 的增量相当于 \(w\lambda^4/16\)。两个中间行 \(i<j\) 合并时，负质量由 \(m_i\) 主导，正质量由 \(w/t_j\) 主导，故增量相当于 \(w t_i/t_j\)。中间 1、2 与纯 1 各自的费用相当于 \(bt_i\)，远大于 \(w\lambda\)。中间 3 与纯 1 的费用相当于 \(2b\ln\lambda=w\lambda/24\)。其余所有异类对均至少为 \((1-o(1))w\lambda\)，有限类型故严格价差对充分大参数同时成立。

任一分区若含禁对，可先合这对再完成分区，完整风险至少为 \(I+\delta_{\rm 禁对}\)。候选分区用四胞并达到 \(I+\delta_{3,\text{纯1}}\)。五种类型在至多四胞中必混类，因此任何最优均须将 3 与纯 1 同胞。此时零行、1、2 各需一个独占类型的胞，故五个纯 0 必全在同一胞，四胞全部用尽。这覆盖少于四胞及任意非连续原分区，给原指标意义的唯一性（仅差胞编号）。

所有最优胞的最优预测标签均为 0，包括 \(m_3/b=16\lambda^2\) 的最后一胞。故 \(\min E/I\sim\lambda/(48L)\to\infty\)。同时 \(U_d/I\sim\lambda/72,\ \ln\rho=4\ln\lambda+O(1)\)，得定理 A 的比值也趋无穷。真实链先做四次零增量合并归并五个零行，最后一次才合 3 与纯 1。此前各层 \(H=I\)，末层 \(\rho^{5/6}\) 和 \(\sqrt{\rho\ell_4}\) 都增长快于 \(\lambda\)。这一精确终点也具备定理 E 的相邻单人 1、2。其已证结论是两项数量性充分条件可失效，冻结全域否定仍欠全部最优链的发散证明。

## §7、附录边界与执行记录

对任一精确 \(T\)，其与原 MAP 的非空交叉数 \(d\le v\le d^2\)，交叉块各取二元阈值，得 \(s\le2v\)。从 \(T\) 逐次分到该非空骨架再等分原行至叶。\(z=\min(q,4v)\) 时，\(k\le z\) 用 \(U_d\le32 L_d\) 得 \(32\sqrt{\ell_d/\ell_z}L_k\)。\(k\ge4v\) 已有 \(k\ge2s\)，原行数至多 \(5q/k\)。总 MAP 尾质量至多 \(I\)，投影后再恢复原尾，故 \(H_k\le\min(R,4A+I+2I\ell_k)\le(5+\sqrt2)L_k\)。两个窗口共用同一实际分区序列，空窗可略。当 \(q\ge d^3\)，由 \(z\le4d^2\) 和 \(q/z\ge d/4\) 得 \(\ln(z/d)\le\ln d+\ln4\)、\(\ln d\le\ln(q/z)+\ln4\)。于是 \(\ell_d\le2\ell_z+2\ln4\le5\ell_z\)，且 \(32\sqrt5<72\)。该结论只认证对数轮廓。

边界附录的固定 \(r\ge d+2\) 使两种加锚都严格满足 \(q>2d\)。当新增 \(d-1\) 个不同非零标签锚，必有同质纯 1 对。固定其他行，两个接收胞关于这对同质质量分配的总熵凹，所以某个精确终点允许这两行同胞，视它们为一单位亦可补回恰 \(d\) 胞。仅加 \(d-2\) 个新标签时 \(N=r\)，锚的父熵费 \(\Theta(h_0\lambda L)\) 使原首层幂尺度相应变化。这里分别限定两条反例尝试。预正式作者科学适用范围修正 1，措辞及排版 0，实际改前原件和精确差异匹配。作者记录旧目录读取失误 1，行政写入重试 0。复核撰写时另有一次工具调用格式错误，未执行写入，重试后首次落盘报告。两次操作记录均不计科学失败或正式修正。

本轮为纯解析。科学数值、实例运行、枚举、采样、扫描、模拟、训练、外检、安装、付费及上传均为 0。取得或认证精确终点、选择、精度、存储、路由和实际评价成本仍分别计费。一般 G8、外部原创性、全数学终审和真实网络表现超出本次认证。

## 本地版本绑定　31 项

逐一读取当前 15 份文件及 15 个实际送审原件，核对各自两份基线映射和字节相等性。最后一项为送审基线自身。首次原报告和最终报告采用同一实际字节。

| 本地文件 | SHA-256 |
|---|---|
| `QUESTION.md` | `b9f0a3a84c4705207c455a483fc864313f576638e9fa0ab8d08a68c6ea2e1038` |
| `DISPATCH.json` | `9b796ab89ac11f9b1a6a07f0762ff62970d8a7657f31c5ff21ed19dad897d3ac` |
| `DISPATCH_MESSAGE.md` | `82dfb720264fc13c1a22b92100194ab87859c2d8ccb1d8f297990fee21f1194d` |
| `THEORY.md` | `71af0372ea55a9df1950a3808076c2145afa15f2c35e3606ed5fbb8b65d506b9` |
| `kernel_note.md` | `ac921bdd8a12394c54db19baa821863262964feff97a893d95fd8520f77c6e31` |
| `obstruction_note.md` | `45b0698b252e2ea62af5150c7af9513fdb80f8f1622e3d838ee86427086d60c1` |
| `RESULT_ZH.md` | `6c14def7c84162a1ab9d7b97d7b93638c6d98bf17f51818e50dc4dec25ce9d9b` |
| `FAILED.md` | `c4e04e880a30f0591abdc9bcc85deef99d6e24fea726b2f1148c93cd13bd1455` |
| `COSTS.md` | `d7e0981d05f0768dde33ec29fe4eba8fcc0a77ccc7844d949557dfd3e6af4aac` |
| `SOURCE_BINDINGS.json` | `04fae998ec869928d517f9873dc6f9d5141132154710b278125728c3b2063321` |
| `THEORY_first_draft.md` | `8194758f5fff765dedabaa5b69d8c0a32c5f9b73313e752d8c803a2447b6e524` |
| `kernel_first_draft.md` | `222731d1609ebff84135ca577b51b3b23bc970464cfba37dd427aba878e8222b` |
| `obstruction_first_draft.md` | `a0cf70ed6e74a4e25f01c94fe683a9a7825263a992f3aa98ca2c18bc329a160e` |
| `obstruction_before_range_clarification.md` | `82da3b3899b0317bd28048f9d600f8a1fea6d487de85085dfcd6115ea0c26d08` |
| `obstruction_range_clarification.diff` | `41357f5b9e3d077b49f60908f0fc13f8e40ad14df6e2fe2083d98c91a09ad321` |
| `original_baseline/QUESTION.md` | `b9f0a3a84c4705207c455a483fc864313f576638e9fa0ab8d08a68c6ea2e1038` |
| `original_baseline/DISPATCH.json` | `9b796ab89ac11f9b1a6a07f0762ff62970d8a7657f31c5ff21ed19dad897d3ac` |
| `original_baseline/DISPATCH_MESSAGE.md` | `82dfb720264fc13c1a22b92100194ab87859c2d8ccb1d8f297990fee21f1194d` |
| `original_baseline/THEORY.md` | `71af0372ea55a9df1950a3808076c2145afa15f2c35e3606ed5fbb8b65d506b9` |
| `original_baseline/kernel_note.md` | `ac921bdd8a12394c54db19baa821863262964feff97a893d95fd8520f77c6e31` |
| `original_baseline/obstruction_note.md` | `45b0698b252e2ea62af5150c7af9513fdb80f8f1622e3d838ee86427086d60c1` |
| `original_baseline/RESULT_ZH.md` | `6c14def7c84162a1ab9d7b97d7b93638c6d98bf17f51818e50dc4dec25ce9d9b` |
| `original_baseline/FAILED.md` | `c4e04e880a30f0591abdc9bcc85deef99d6e24fea726b2f1148c93cd13bd1455` |
| `original_baseline/COSTS.md` | `d7e0981d05f0768dde33ec29fe4eba8fcc0a77ccc7844d949557dfd3e6af4aac` |
| `original_baseline/SOURCE_BINDINGS.json` | `04fae998ec869928d517f9873dc6f9d5141132154710b278125728c3b2063321` |
| `original_baseline/THEORY_first_draft.md` | `8194758f5fff765dedabaa5b69d8c0a32c5f9b73313e752d8c803a2447b6e524` |
| `original_baseline/kernel_first_draft.md` | `222731d1609ebff84135ca577b51b3b23bc970464cfba37dd427aba878e8222b` |
| `original_baseline/obstruction_first_draft.md` | `a0cf70ed6e74a4e25f01c94fe683a9a7825263a992f3aa98ca2c18bc329a160e` |
| `original_baseline/obstruction_before_range_clarification.md` | `82da3b3899b0317bd28048f9d600f8a1fea6d487de85085dfcd6115ea0c26d08` |
| `original_baseline/obstruction_range_clarification.diff` | `41357f5b9e3d077b49f60908f0fc13f8e40ad14df6e2fe2083d98c91a09ad321` |
| `review_baseline.json` | `79bd0714ecf1bf03e33c024a97da4286343c8a53b023bd5803b02bdc3c3f0b1b` |

## 来源版本

来源共 15 项。三份本轮冻结文件已列于上表，其余 12 个轮外文件的实际摘要如下。M53 的原排序乘积、M63 的共同基线与残余增量、M71 的二元核、M72 的基数界和末层标量、M73 的轮廓比较按已接收范围使用。M5、M11、M59、M64 仅作旧分离范围的背景核对。

| 轮外文件 | SHA-256 |
|---|---|
| `../../RESUME14_20261106.json` | `fea869260f9f3efc0c1772b0f9678d0e285c93fd45559ebb923cb40c262b3776` |
| `../../MIGRATION_20261106.json` | `13b38716825827457996670e9af1a5f9082b372307b1b1183ebf69fb831e0a6c` |
| `../round73_joint_power_log_chain/COORDINATOR_ACCEPTANCE.json` | `afd3abfaeeb25bf19c8189aae8760b91dfd3e281884a4767fa4ee326b8fc4c98` |
| `../round73_joint_power_log_chain/THEORY.md` | `d21b36eb1266ed3ff37a654815f50a766fadd96708912598395c39cce8584a73` |
| `../round72_same_chain_log_ratio_curve/THEORY.md` | `7d917c888dbaa91487c3ad5da233eb17a950d7cba199135f86d2550e6eb9d25f` |
| `../round71_general_posterior_terminal/THEORY.md` | `a1cf200273abf8343fd9d9e2476ba327e963cc57bbfd9ed77f396c0ea8b95bea` |
| `../round63_label_uniform_chain/THEORY.md` | `a5b8ff0d5fd3937f4f9413c23841dfc4a7d6080464e11161bf7688721745308b` |
| `../round53_true_merge_guard/THEORY.md` | `1930e81c2fb9d826ceb0a4d682e863f0ce025c17a6791c9b8a968619e8476374` |
| `../round5_total_sharp/RESULT_ZH.md` | `e0bcb346dd00c7b4daa439a548ea50cb2c28f3a67d23908492716b1ab1fb7d7c` |
| `../round11_polynomial_separation/RESULT_ZH.md` | `823284f0aff414bce70e9a492f394d772acec9ab7a35bb99210873a2e143ce78` |
| `../round59_global_range_obstruction/RESULT_ZH.md` | `6c45f1b1a773bd13aa28e04e9d26c07331b9d7d39297dd91452bbbe133832190` |
| `../round64_terminal_square_root/RESULT_ZH.md` | `ea3a6afd52b17c8316588f6bf6dc30152c358d420a8a271126e4bfeb2b9d984f` |

正式结论为受限结果通过，待修事项 0，一般 M74 终点开放。本轮唯一复核至此完成。
