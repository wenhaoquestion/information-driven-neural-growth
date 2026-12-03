# M78 唯一正式非作者独立复核

**PASS_full_frozen_M78_negative。** 在作者的同一族八原子二元源上，容量对 \((2,4)\) 的最优嵌套价格趋于 2，其余十四对各自趋于 1。记 \(\kappa=F(1,e)+5\)，则最便宜的完整原链仍有 \(\tau_8\sim L/\kappa\)，从而 \(\tau_8/D_2\sim L/(2\kappa)\to\infty\)。限制发生在同一条链必须同时选定第 2、4、5 层的时候。一般 G8 所需的质量对数归一化在这个源族上另有极限，见下文。

我未参与 M78 作者推导。正式独立复核 1 次，科学阻断 0，正式科学、措辞、排版、形式修正各 0，待修 0。先查 live STOP，检查时文件缺席；RESUME14 及迁移均为 activated。核查用符号推导和本地文件字节，科学数值、实例评价、分区或风险枚举、扫描、采样、模拟、训练、外检、安装、付费及上传均为 0。

## 1　原八行的归一化及任意一胞的统一展开

未归一化的零、一标签坐标为 \(wL^{-A_s},we^{L^{B_s}}\)，\(w=e^{-L^{10}}\)。后三行在第二坐标上各等于一，其他所有未归一化项趋零，故八行总质量 \(Z\to3\)。归一化后每个坐标均用同一个 \(c=w/Z\)。部分或全部后三行均可独立进入任何可行胞。所有质量正且合计为一，后验赔率 \(e^{L^{B_s}}L^{A_s}\) 随不同类型严格上升，在重类型的三行上相等。对充分大 \(L\)，第一行质量 \((1+e)c\) 严格小于其余行（其余行的第二坐标至少为 \(ce^{L^2}\)），因此可准确取此质量为 \(\gamma\)，有 \(0<\gamma\le1/8\) 及 \(\ln(1/\gamma)\sim L^{10}\)。

设非空胞 \(S\) 中最小、最大类型为 \(u,v\)，出现次数为 \(n_u,n_v\)。因 \(A_s,B_s\) 严格递增且至多八项，其坐标和满足 \(a=(n_u+o(1))cL^{-A_u}\)，\(b=(n_v+o(1))ce^{L^{B_v}}\)。当 \(v\ge2\)，
\[
\ln(b/a)=L^{B_v}+A_u\ln L+\ln(n_v/n_u)+o(1),\qquad
F(a,b)=a\ln(b/a)+(a+b)\ln(1+a/b).
\]
此时 \(B_v\ge2,\ a/b\to0\)，第二项为 \(O(a)\)，所以 \(G(S)=(n_u+o(1))cL^{B_v-A_u}\)。行数和类型数固定，误差同时适用于所有原胞，包括不连续胞及只含一部分重原子的胞。若 \(v=1\)，只有首行，精确付 \(cF(1,e)\)。逐行看，3 与三条重原子各贡献 \((1+o(1))c\)，2、4、5 各为 \(o(c)\)。故 \(H_0\sim c[F(1,e)+4]=c(\kappa-1)>0\)。

## 2　六个原分母

齐次熵在两坐标上非降，任意含实际原对的胞及其所在分区均至少付该对完整风险，细化单调性另给 \(R(P)\ge H_0\)。容量 2、3、4 分别取代表 \(\{1,3,6\},\{1,2,4,6\},\{1,2,3,4,6\}\)。代表比容量多一，必有同胞对。按指数 \(B_v-A_u\)，三组的最低值分别为 4（36）、2（12、24、46）、1（23、34），且不同类型对的最小类型系数为一。任意原 at-most 分区都受此界。主稿的 \(C_2,C_3,B_4\) 分别给同首项，来自右胞 \(345678\)、左胞 \(12\)、胞 \(23\)，因此
\[
U_2\sim cL^4,\qquad U_3\sim cL^2,\qquad U_4\sim cL .
\]

前六行的相邻不同类型对指数为 \(2,1,1,0,1\)，隔两隙的四种起点分别给 \(6,2,2,2\)，再延长跨度只会增大指数。因此不同类型中唯一能以 \(O(c)\) 合并的是 45。六个类型代表放入至多五胞，若整体为 \(O(c)\)，就只能并 45 并让其余四代表各自占一胞；重原子 7、8 也只能进 6 所在胞。候选 \(F_5\) 本身有此费用。统一的严格尺度差保证对充分大参数 \(F_5\) 是原问题唯一五胞最优（忽略胞名）。其 45 付 \((1+o(1))c\)，678 付 \((3+o(1))c\)，加上 1、2、3 得 \(U_5\sim c\kappa\)。拆开 45、只在相同后验的重原子内合并可得 \(F_6,F_7\)；它们的风险恰为 \(U_6=U_7=H_0\)。

## 3　十五个容量对与任意整链的不同量词

三串实际分区的上界分开使用。\(C_2\preceq C_3\preceq C_4\) 的端点风险除以 \(c\) 分别渐近于 \(L^4,L^2,2L\)，其中 \(C_4\) 的 34 与 5678 各贡献一个 \(L\)。由此覆盖 \((2,3),(2,4)\)。\(B_3\preceq B_4\preceq F_5\preceq F_6\preceq F_7\) 覆盖 3 至 7 中任选两个容量的十对，\(B_3\) 的 45678 给系数一的 \(L^2\)，\(B_4\) 的 23 给系数一的 \(L\)。\(C_2\preceq F_5\preceq F_6\preceq F_7\) 再覆盖 \((2,5),(2,6),(2,7)\)，其中 \(F_5\) 的每一个右侧胞都包含于 \(C_2\) 的 345678。三组穷尽十五对；所有价格都至少为一。非相邻对只在所取的两个实际端点计价。

为检验相反方向，任取原 at-most 链，容许跳层保持相同分区及重原子任意放置。

1. 在二胞或更少的原分区，行 1 与类型 3 或以上相遇便至少付指数 6；若 1 独占，余行只能同胞，26 付指数 5。故凡 \(P_2\ne C_2\) 都有 \(R(P_2)\ge(1-o(1))cL^5\)。
2. 在 \(C_2\) 的四胞或更少细化中，12 未拆即付指数 2。拆开后右父只余两胞。要避免指数至少 2 的对，3 须与 5 和每条重原子分开，4 也须与每条重原子分开。这迫使右父恰成 \(34\mid5678\)，其余任何细化都有 \(R(P_4)\ge(1-o(1))cL^2\)。与上一步一起，这证明能维持有界价格的 \((2,4)\) 对最终必须是 \(C_2,C_4\)。其最坏价格渐近于 2。结合前述三串和逐层价格下界一，得到 \(t_{2,4}\to2\)，其余十四个 \(t_{a,b}\to1\)，\(D_2\to2,\ T_8\to1\)。
3. 继承 \(C_4\) 时，4 与 5 已经分开。五胞容量必须让前六个不同类型代表中至少一对相遇；除 45 外任一对都至少付 \((1-o(1))cL\)。因此 \(R(P_5)\ge(1-o(1))cL\)。

三个分支归一后分别至少为 \((1-o(1))L,(1-o(1))L,(1-o(1))L/\kappa\)。分支界对所有实际链一致，且 \(\kappa>1\)。匹配上界由实际六层链
\[
 C_2\preceq C_3\preceq C_4\preceq
 (1\mid2\mid3\mid4\mid5678)\preceq F_6\preceq F_7
\]
给出。第五层的 5678 单独贡献首项 \(cL\)，其余五个容量价格有界，第七层恰付 \(H_0/U_7=1\)。所以完整链最优价格确为 \(\tau_8\sim L/\kappa\)。本族在原 G8 的归一比为 \(\tau_8/[T_8(1+\ln(1/\gamma))^{1/3}]\sim L^{-7/3}/\kappa\to0\)，一般 G8 仍开放。M59 的旧源在容量 2 与 4 的一个嵌套对就有发散下界，与本轮的三个容量强迫相区分。

## 4　两份附录

核算稿的正权加权和区间化引理成立。有限可行链中取一条最小链，并冻结所计价各层非空节点的后验。将任一原行改派到某最细节点，其对上层各祖先的加权交叉熵（除去行质量）是各层二元交叉熵之和。沿原分配此费用有限且总和恰等于原完整风险目标。路径上各预测均在内部时，费用是行后验 \(x\) 的仿射函数；有纯预测时，只在与之相符的纯端点可能有限。对固定树在最细节点之间选择最小费用，不会涨总价。内部仿射函数的最小区域为区间，重合函数可只取一条，交点的并列沿下包络按序处理。端点有独立纯路径时可单独收该端点；若选择内部函数，可在端点并列的最小者中延续相邻区间。若原行只有端点，分别选各自有限最小路径即可。相同后验的原行可统一指派，任何原行都未拆分。删空保持所有层在原 at-most 容量内，并用真实均值重算节点风险，各层的交叉熵只会下降；全局最优性迫使总目标仍最小。

仅这一轮选择保证最细层有序。固定所得最细区间作完整单位，它们的均值按原顺序非降；线性交叉熵允许以各单位真实总质量和均值重做较粗层的同一论证，已固定细层的费用是常量。由细到粗归纳，每次移动完整单位，不动已固定层，连续单位的并仍是原行区间。因此有全层区间最优解。取两个正权 \(1/U_a,1/U_b\)，其最小归一价和至多 \(2t_{a,b}\)，两项非负，所得区间两端各自也至多此数。该引理没有将一个任意给定见证的各层都逐项改好；本轮精确负向下界直接针对全原链。

边界稿的粗常数也成立。对 \(j\ge2\)，至多八项的两坐标界及一致的对数相对误差给单胞风险介于 \(\tfrac12cL^{B_j-A_i}\) 与 \(24cL^{B_j-A_i}\)；首行的固定常数 \(F(1,e)\) 也在该区间的系数范围。至多八胞求和给最大指数两侧系数 \(1/2,192\)，因此指数匹配时原价至多 384，差一个指数时原价至少 \(L/384\)。附录用只拆重原子的 \(V_6,V_7\) 也可达到其所声称的常数阶；主稿求十四对的准确极限时用拆开 45、保持同后验合并的 \(F_6,F_7\)。各自后缀的用途和精度正确。

## 5　送审实物与来源

完整读核三份冻结文件、主稿、作者附录、结果、失败与成本、三份实际首稿、边界稿改前版本和精确差异、来源与基线。15 项当前文件和 15 份送审原件逐一比较，实际字节相同，摘要与三套相应基线字段一致。按两个原始日期头重建的统一差异与提交字节相同。作者预基线科学及措辞均 0、排版 1，为边界稿联合质量术语的排字及其记录；正式修正单独计数。基线后修改列表为空。9 项来源含以下 6 项轮外来源及本轮已列出的 3 项冻结输入；轮外材料用于授权、原预算和比较范围核验。实际寻找、认证和执行见证的成本及网络效果均另行计量。

### 31 项本地文件

| 路径 | SHA256 |
|---|---|
| `QUESTION.md` | `88b123108b276bc4b1d86f1805c45ba141ee55a8ce5a1251b36a5713227e4718` |
| `DISPATCH.json` | `41a3f49569842bc290bfd99763008eb8e527c0e66b3fe785e2cbe6a4c4d9a0bc` |
| `DISPATCH_MESSAGE.md` | `397397f18a0c929d2579cd5811f7847b90a612bd72f7317bd872f470141b3702` |
| `THEORY.md` | `bbc9d3a940b8f853fc9f37887ef31112029ac7addd29814501e1f5d0721f7a03` |
| `kernel_note.md` | `0acd5a444ae3f902ea05bec24449f4a56a528b887f145e8055a506ec53525bae` |
| `obstruction_note.md` | `46a0bf4cffe68c8975dd38d50abca7c51ae2ff3dce11afe451ab12e7ca679124` |
| `RESULT_ZH.md` | `fca8f76bc030ea0c48eee69aa6e4307cc24defa2daf8a9d944e90d98f926c971` |
| `FAILED.md` | `d1698ffec52c8a91bed806aa91680a8567aa7ec1638d1e5d4ade445ffcc073ef` |
| `COSTS.md` | `92e232ae8157fa20ee7b9592a4d4bc903f7c0112f39c4a1c0ebb24c5168e1f13` |
| `SOURCE_BINDINGS.json` | `be4a483d7292a9ac7e60aabad3c06b051e1a4c0319e8c7987233fd8b799fd6d0` |
| `THEORY_first_draft.md` | `6a5bd8cfee65394e70d20dc048d4d52b95a03dc053f75274aa824c91c3b89f32` |
| `kernel_first_draft.md` | `9068cae2447184fe60066b97946ba71f9de64ff4f3c368b52ae74a7ed7c4b895` |
| `obstruction_first_draft.md` | `8ae6e527c0d25c0a0b27e4ff0a3a05b32ea8b75b8b19f197f58f89effd9c92e4` |
| `obstruction_before_label_typo.md` | `2d09cbabdc062572c53acc4a019e80e6739ee99d92f5c378e0261c51c364b352` |
| `obstruction_label_typo.diff` | `adfaee03ebccf0b6ca0f3df5901ed2d6c3b7a8df79070cb63ed8df81f55e019f` |
| `original_baseline/QUESTION.md` | `88b123108b276bc4b1d86f1805c45ba141ee55a8ce5a1251b36a5713227e4718` |
| `original_baseline/DISPATCH.json` | `41a3f49569842bc290bfd99763008eb8e527c0e66b3fe785e2cbe6a4c4d9a0bc` |
| `original_baseline/DISPATCH_MESSAGE.md` | `397397f18a0c929d2579cd5811f7847b90a612bd72f7317bd872f470141b3702` |
| `original_baseline/THEORY.md` | `bbc9d3a940b8f853fc9f37887ef31112029ac7addd29814501e1f5d0721f7a03` |
| `original_baseline/kernel_note.md` | `0acd5a444ae3f902ea05bec24449f4a56a528b887f145e8055a506ec53525bae` |
| `original_baseline/obstruction_note.md` | `46a0bf4cffe68c8975dd38d50abca7c51ae2ff3dce11afe451ab12e7ca679124` |
| `original_baseline/RESULT_ZH.md` | `fca8f76bc030ea0c48eee69aa6e4307cc24defa2daf8a9d944e90d98f926c971` |
| `original_baseline/FAILED.md` | `d1698ffec52c8a91bed806aa91680a8567aa7ec1638d1e5d4ade445ffcc073ef` |
| `original_baseline/COSTS.md` | `92e232ae8157fa20ee7b9592a4d4bc903f7c0112f39c4a1c0ebb24c5168e1f13` |
| `original_baseline/SOURCE_BINDINGS.json` | `be4a483d7292a9ac7e60aabad3c06b051e1a4c0319e8c7987233fd8b799fd6d0` |
| `original_baseline/THEORY_first_draft.md` | `6a5bd8cfee65394e70d20dc048d4d52b95a03dc053f75274aa824c91c3b89f32` |
| `original_baseline/kernel_first_draft.md` | `9068cae2447184fe60066b97946ba71f9de64ff4f3c368b52ae74a7ed7c4b895` |
| `original_baseline/obstruction_first_draft.md` | `8ae6e527c0d25c0a0b27e4ff0a3a05b32ea8b75b8b19f197f58f89effd9c92e4` |
| `original_baseline/obstruction_before_label_typo.md` | `2d09cbabdc062572c53acc4a019e80e6739ee99d92f5c378e0261c51c364b352` |
| `original_baseline/obstruction_label_typo.diff` | `adfaee03ebccf0b6ca0f3df5901ed2d6c3b7a8df79070cb63ed8df81f55e019f` |
| `review_baseline.json` | `e37935b044e3341150422150da185ad98f42054be4df89986c2815c9ca064886` |

### 6 项轮外来源

| 路径 | SHA256 |
|---|---|
| `../../RESUME14_20261106.json` | `fea869260f9f3efc0c1772b0f9678d0e285c93fd45559ebb923cb40c262b3776` |
| `../../MIGRATION_20261106.json` | `13b38716825827457996670e9af1a5f9082b372307b1b1183ebf69fb831e0a6c` |
| `../../CONTINUE114_ALL_CAPACITY_PAIRS_AND_LIGHT_ATOM_ACTIONS_ZH.md` | `924843e4f3af33a9492c9224265ee580924811cae03175099648bcd4e3c9a966` |
| `../round54_global_eight_atom/RESULT_ZH.md` | `a843d624c89f2c367ea15eed55a3a54ad0f4536eeae8d2386ee0607d5596852b` |
| `../round59_global_range_obstruction/THEORY.md` | `e2002c9f8ce2b5e9868ef658be3b2160d500182e97ad62e4ff2530f3b39837f5` |
| `../round59_global_range_obstruction/COORDINATOR_ACCEPTANCE.json` | `47a5728adcd6ecd3c96d9e79a3ac3c88d791e2a5d9d36d8ab55f275a4ba4f403` |
