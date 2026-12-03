# M84 唯一正式独立复核最终意见

**PASS_strict_partial_M84_general_square_root_open。** 对全部冻结域，存在一条实际完整链满足 \(\tau_N\le64s\max\{B,\min(a,\ell/\sqrt a)\}\le64T_N\ell^{2/3}\)。另一条实际完整链的平方根结算至多留下原容量 5、6、7；在 \(N=8\) 时第七层已经支付。式 (8) 给出了三项均获支付的充分条件。§5 在逐行低错率及四个原 MAP 类质量条件下给出 \(\tau_N\le40B\)。一般四标签源的普适平方根上界及超平方根反例均未判定。

本人未参与 M84 写作，正式非作者复核 1 次。科学阻断 0，正式科学修正 0，形式修正 0，排版修正 0，正式措辞修正 1 批、2 处，复核报告自校修正 0，剩余待修 0。核查冻结授权及 live STOP，全部科学数值、实例执行、程序枚举、采样、扫描、模拟、训练与外检均为零。

## 同次闭合

首次意见要求澄清同一细端的身份和祖先生成次序。现行 RESULT_ZH.md 先说明将 \(W_t\) 净化为 \(W'_t\)，再由它的整单位生成至多四个非空 MAP 父，并按质量取相容的粗祖先；现行 COSTS.md 亦明确在收费的 \(t\) 层及以后取 \(W'_t\)。这与主证明的实际分区、先后次序和上界一致。两份正式修订差异和一份基线差异，均已从独立保存的改前、改后实物精确重建。初始的 13 份副本、基线和首次意见完整保留。现行基线仅两项说明的摘要变化，定理与证明均与首次意见核查的版本逐字相同。

## 数学复核

**域和原风险。** 定义 \(H=H_0,\ell=1+\ln(1/\gamma),B=\sqrt\ell,s=\max(t_2,t_3)\)，并记 \(p=U_2,u=U_3,v=U_4\)。若 \(H=0\)，纯行按最多四种标签分胞便使 \(U_{N-1}=0\)，故冻结域中 \(U_k\ge H>0\)。每个平坦最优和相邻见证都从有限的原指标分区中取到。四坐标有零、质量或 MAP 有并列、父类为空时，分别取连续值、固定选择与删除空胞即可。允许分区重复，实际胞数只需不超过该层容量。\(U_N=H\) 只参与找截点。

**共同粗端。** 同 MAP 单位合并时，任一非主坐标在聚合备选分布中至少保有该单位坐标乘其质量占比（该占比至少为 \(\gamma\)）。非主坐标 KL 总费至多 \(E\ln(1/\gamma)\)，主坐标总贡献至多 \(-Mq\ln q\le E\)，且错质量 \(E\le I\)。得 (2)、(3)。对任意指定细端单位，先合成 \(h\le4\) 个不同 MAP 父，再按质量降序排定一次。取 \(j=2,3\) 且 \(h>j\)。前 \(j+1\) 个父各选一个原 \(j\) 层最优胞，使其所选标签在交集上至少承载 \(M_i/(4j)\)。同落一胞的两父选了不同标签，按两者质量从大到小看，分别至少为 \(M_j,M_{j+1}\)。故 \(4jU_j\ge\Phi(M_j,M_{j+1})\)。四标签源熵合并增量不超过来源指示熵。对余父总来源熵按每个坐标用 \(\ln(1+\sum x_i)\le\sum\ln(1+x_i)\)，即以两两的 \(\Phi\) 之和上界。余父中的任意两项可由 \(M_j,M_{j+1}\) 逐个控制，\(4j\binom{h-j+1}{2}\le24\)。所有 \(Z_2,Z_3,Z_4\) 由同一质量前缀给出，核算时的原平坦最优各自任取。\(h\le j\) 时原样复用。

**净化、排序与实单位二分。** 留住最小胞的全部原行，从其余每个胞移出 MAP 冲突行。其质量 \(e\) 至多该胞非主质量的两倍；按主/非主二分，原胞费至少为 \(\Phi(M/4,e/2)\ge\Phi(M,e)/4\)。以最小胞质量代入 \(\Phi\) 的第一参数，第二参数的次可加性给出混合新增至多 \(4I\)，移入组自己的费至多 \(2I\ln4\)。加上原保留胞费便得 \(R(W')\le(5+2\ln4)I\le8I\)，且 \(M_V\le M_G+2E\)。原最优 \(j\) 胞这样处理，外部至多留 \(j-1\) 类核心。其余至少 \(5-j\) 个整类（可含空类）全部在接收胞 \(V\)，完整风险和不超过 \(F(V)\)。不同 \(j\) 证明的一律是同一个按 \(F(A_c)\) 排序的最小项和。阈值 \(e^{-B}\) 的冷侧由 \(I_{\rm cold}\ge B E_{\rm cold}\) 和 (2) 支付，热侧均值仍大于阈值，胞费至多 \((B+1+\ln3)E_{\rm hot}\le4BI_{\rm hot}\)。等于阈值留冷侧。全程按所用单位自己的误差率处理，原行及净化核心分别用各自的完整内部费。

**任意规模的全层界 (1)。** 固定 \(B\le D\le\ell\)。低四层 \(v\le DH\) 时，\(u\le DH\) 可自真实 \(2/3\) 对保持。否则 \(\ell H\le Du\)。当 \(p\ge(\ell/D)u\) 时，由真实 \(3/4\) 对的三层给二层祖先，费至多 \(2\ell su+24p\le26sDp\)。此外按原二色交集的 MAP 坐标质量 \(g/8\) 给净化核心选色，保证纯化后按色计费至多 \(8p\)。若 \(p\ge(\ell/D)v\)，连同接收胞整块选色；错标恢复增加至多 \(h_2(D_0)+D_0\ln3\le4\ell I\)。故 \(R_2\le40Dp\)。三核心中总有两个同色；异 MAP 的合并增费至多 \(8p\)，同 MAP 的实际原行合胞费至多 \(2\ell H\)，给 \(R_3\le18Du\)。若 \(p<(\ell/D)v\)，仅将 \(V\) 切为两个原色片，二、三层共用，\(R_2=R_3\le12Du\)。五层为各核心和两片。四层确需减一胞时选同色的核心与片，若 \(y>2g\)，其合质量至多 \(6E\le12v\)；否则保留该片真实标签，暂记核标签，在质量 \(g+y\le3g\) 内恢复误差多付至多 \(5F(G)\)。其余胞费 \(J\) 满足 \(J+F(G)\le8v\)，得 \(R_4\le8p+40v\le48Dv\)，另一分支的 \((8+12\ln4)v\) 也在预算内。二、三、四、五层依次嵌套。从五层起至多 \(8sv\) 的实际状态可保持；早先的 \(u\le DH\) 支独用 \(sDH\)。

高四层取 \(v>DH,\ v\ge(\ell/D)^2H\) 及 \(z=(\ell/D)H\)，则 \(H\le z<v\)。在 \(5,\ldots,N\) 中首次 \(U_t\le z\) 必存在。先净化为不超过 \(t\) 胞的 \(W'_t\)，费至多 \(8z\)；在这些整单位上按 (2)、(4) 取早期所有祖先。由 \(\ell z\le Dv\) 得二至四层各自至多 \(40D U_j\)。五至 \(t-1\) 层只把 \(V\) 单列，其余核心父包含在各自的 \(A_c\)，故费至多 \(8z+S\le8z+2\ell H\le10D U_k\)。收费的 \(k\ge t\) 直接保留与前驱相容的 \(W'_t\)，费至多 \(8z\le8DH\)；\(t=N\) 时省去该末段。\(t=5\) 则中间段为空。不存在接回未经净化原最优的要求。

将 \(D=\max(B,\min(a,\ell/\sqrt a))\) 代入。若 \(a>D\)，必有 \(D\ge\ell/\sqrt a\)，正满足高支第二条件；\(a\le D\) 则由低支支付。分 \(a\le\ell^{2/3}\) 和 \(a\ge\ell^{2/3}\) 界定两个最小项，得 \(D\le\ell^{2/3}\)。\(a\le B\) 或 \(a\ge\ell\) 都有 \(D=B\)。每个判定只择一条完整链，各层始终用本源原非连续 at-most \(U_k\) 评价。因此 \(64sD\le64T_N\ell^{2/3}\) 成立。

**另一条完整链的三个中层账。** 若 \(v\le BH\) 已有全平方根界。否则取 \(z=v/B\)，则 \(H<z\le2BH\)。若 \(t=N\)，早期构造从第五层起费至多 \(8sv<8sB U_{N-1}\)。若 \(t<N\)，由 \(16\ell z=16Bv\) 付早期共同祖先。\(t\) 至末层用净化后的 \(W'_t\)，费至多 \(8z\le16BH\)。对 \(5\le k<t\)，第五层先单列 \(V\)，其余至多四个整核心父。以全源 \(F(A_c)\) 降序每层处理下一个标签；每个核心整块归入误差档并使总胞数每步至多增加一。所有已分档父的核心内部费合计至多 \(8z\)，故分档后的完整费至多 \(32Bz=32v\)。其余核心父是全源相应标签的子集，风险和至多 \(S_{\max(9-k,0)}\)。加 \(V\) 实付至多 \(8z\)，得 (7)。当 \(k\ge8\) 时，只余至多一个原父项，以 (6) 得 \(S_1\le8v\)；又 \(v<BU_k\)。所以仅 \(5,6,7\) 且 \(k<t\) 的至多三项还需 (8) 或其他依据。若满足 (8)，所有层都在 \(64sB\) 内。\(N=8\) 若 \(t=8\) 由上面的早期保持支结算第七层；\(t\le7\) 则它已取 \(W'_t\)。式 (7) 与 (1) 可选用不同整链，它们没有提供一般源同链逐层取二者最小的承诺。

**低错率子域及下界。** 若每行 \(e_i\le1/B\) 且每类原 MAP 质量严格大于 \(2v\)，原 \(k\ge4\) 平坦最优中错配到胞 MAP 的原行总质量至多 \(2U_k\)。因此全部四类均有代表；\(4\le k\le7\) 时至少 \(8-k\) 类各仅有一个代表胞。对一类留在唯一代表胞中的原行群 \(G\)，缺失质量为 \(y\)。把其余原行加回，\(G\) 的非主坐标增费至多 \(M_G\ln(1+y/M_G)\le y\)；新行的对应 KL 总费至多 \(By\)，共同主坐标增费至多 \(F(G)+y\)。加内部费给 \(F(A_c)\le2F(G)+5By\)。\(G\) 为空直接由 \(y\ln4\) 支付。各单代表类所用 \(G\) 在互异胞，\(\sum y\le2U_k\)，从而 \(S_{8-k}\le12BU_k\)。四个原行父及其质量祖先给早期至多 \(36B\)，随后按风险降序对原行分档，所有晚层至多 \(16B\)，故所述 \(40B\) 有余量。这里各原最优仅作核算，同一父序适用所有 \(k\)。补一个恒零坐标逐分区保留早先三标签源的完整风险、相邻最优及全链最优，故每个固定 \(N\) 的允许域继承 \(\Omega(\sqrt\ell)\) 下界，尚无真正超平方根的反例。

**范围、成本和版本。** 核查的是新全域 \(2/3\) 上界、另一条原链的有条件中层结算及 §5 的受限平方根结论。一般四标签平方根的肯定、否定终点均开放。所有选平坦最优、相邻见证、阈值和排序的操作均为存在论构造；真实读源、计算与拒绝候选、精度、搬运、存储和实施另行计费。实际首稿保留了当时的缺口；两次正式前措辞修订（摘要父数、主稿节名）的精确差异均已从两端实物重建。此前修订与正式计数分列。

## 34 件现行本地绑定

| 路径 | SHA256 |
|---|---|
| `COSTS.md` | `4e3d0f3d8e019a805a7178100f82eb87c188e58a8cfa90d634f5069823cc2ad0` |
| `DISPATCH.json` | `a5abb74a7e1cdfc7e81cd1923930024406198cb682c0c498bb215dff550439ed` |
| `DISPATCH_MESSAGE.md` | `6dd91b55d0fac2826edfb0fded30aa6bd96eb8e1f25a76c7fb92de4019403def` |
| `FAILED.md` | `00f36cc51471ed3b5cc8d9976d16d0701456b46644c9bd56c5c6420f5e39c2e1` |
| `QUESTION.md` | `6f4d5dd76d6f7c3a6fad131989dc8a841167d9278c6eae38c765b8b5c11632fd` |
| `RESULT_ZH.md` | `c8798886931d379dc8c95af1216fbce847d61db7bb59d4c02f80c9bc45e520f1` |
| `RESULT_ZH_before_parent_counts.md` | `7ea9e1d35e3d00bd5f873698307ecf4082233d08f7b9b80173862fe2b138ebc5` |
| `RESULT_ZH_parent_counts.diff` | `c6d80e42570c0f4bc7f4d5580bbf9232d6045f9baf26513863bedcbb306fbb4d` |
| `SOURCE_BINDINGS.json` | `3f07d225af036762da91799c8e6aae49b128d330fa58cecd8424d565d73d901f` |
| `THEORY.md` | `5a790e7f60c1a0c153dd32a2732e7b0ed1b8d47d431c3cce822524ad26daac7d` |
| `THEORY_before_heading.md` | `c9811ba23e1d0f8e3f8b2f583575fdea7ebce6e38c5972094fd93f2413222af8` |
| `THEORY_first_draft.md` | `7750c59295f0bcd225fa1e9a8b6cc3e01d6351d9cde24e28ce6b602284cd9e3a` |
| `THEORY_heading.diff` | `5c7867000eb23f210dbd0aba03452a704ffa0e015cb3585573cf179ddd78c113` |
| `original_baseline/COSTS.md` | `d13bff7dea1c4220a02ad1c3ef0b26ed97dcc99cc1c5dcbe26b2dd77c0fe3c02` |
| `original_baseline/DISPATCH.json` | `a5abb74a7e1cdfc7e81cd1923930024406198cb682c0c498bb215dff550439ed` |
| `original_baseline/DISPATCH_MESSAGE.md` | `6dd91b55d0fac2826edfb0fded30aa6bd96eb8e1f25a76c7fb92de4019403def` |
| `original_baseline/FAILED.md` | `00f36cc51471ed3b5cc8d9976d16d0701456b46644c9bd56c5c6420f5e39c2e1` |
| `original_baseline/QUESTION.md` | `6f4d5dd76d6f7c3a6fad131989dc8a841167d9278c6eae38c765b8b5c11632fd` |
| `original_baseline/RESULT_ZH.md` | `a8c5449e0afd0be5acecc0cef812c9ba46fd7b82bcdad01eb39585fc456994c6` |
| `original_baseline/RESULT_ZH_before_parent_counts.md` | `7ea9e1d35e3d00bd5f873698307ecf4082233d08f7b9b80173862fe2b138ebc5` |
| `original_baseline/RESULT_ZH_parent_counts.diff` | `c6d80e42570c0f4bc7f4d5580bbf9232d6045f9baf26513863bedcbb306fbb4d` |
| `original_baseline/SOURCE_BINDINGS.json` | `3f07d225af036762da91799c8e6aae49b128d330fa58cecd8424d565d73d901f` |
| `original_baseline/THEORY.md` | `5a790e7f60c1a0c153dd32a2732e7b0ed1b8d47d431c3cce822524ad26daac7d` |
| `original_baseline/THEORY_before_heading.md` | `c9811ba23e1d0f8e3f8b2f583575fdea7ebce6e38c5972094fd93f2413222af8` |
| `original_baseline/THEORY_first_draft.md` | `7750c59295f0bcd225fa1e9a8b6cc3e01d6351d9cde24e28ce6b602284cd9e3a` |
| `original_baseline/THEORY_heading.diff` | `5c7867000eb23f210dbd0aba03452a704ffa0e015cb3585573cf179ddd78c113` |
| `review_baseline.json` | `41d3074f18781c2bfe212d335fb90c4af806fde8faef8240f1be8b74cc1d8a83` |
| `independent_review_original.md` | `2498c8a387769db5eddaa730628b1bf594408004abc09c2b0ec31f9d7d05beac` |
| `RESULT_ZH_before_formal_endpoint_clarification.md` | `a8c5449e0afd0be5acecc0cef812c9ba46fd7b82bcdad01eb39585fc456994c6` |
| `COSTS_before_formal_endpoint_clarification.md` | `d13bff7dea1c4220a02ad1c3ef0b26ed97dcc99cc1c5dcbe26b2dd77c0fe3c02` |
| `RESULT_ZH_formal_endpoint_clarification.diff` | `88af539240f8d5da7650fb6395314be8fc329ca51ccfadd2642cc15e5cff4813` |
| `COSTS_formal_endpoint_clarification.diff` | `19db87162327e36d5814325b63fae90ed68181324840d02ca72f52a13264dd99` |
| `review_baseline_original.json` | `71c07a79962ace7cfb88a2161eb52b9ca4c720dcbe89e3452cac9f0aedb165d9` |
| `review_baseline_revision.diff` | `4dea2671d307a4164b3b004015d568cbad213559961f54d5ea02d8d890088bbb` |

## 9 件轮外来源

| 路径 | SHA256 |
|---|---|
| `../../RESUME14_20261106.json` | `fea869260f9f3efc0c1772b0f9678d0e285c93fd45559ebb923cb40c262b3776` |
| `../../MIGRATION_20261106.json` | `13b38716825827457996670e9af1a5f9082b372307b1b1183ebf69fb831e0a6c` |
| `../../CONTINUE126_FOUR_LABEL_CHAINS_AND_HIDDEN_MASSES_ZH.md` | `d3237a741faf6e2dca12109ef3053c8c6c7243d71adf541add09c73b5767f037` |
| `../../CONTINUE127_FOUR_LABEL_CHAINS_AND_LOW_ENTROPY_HIDDEN_MASSES_ZH.md` | `36e25d5b634412a8e9878c283f638fdd0c265dcd6556d585207b3fca31e84c02` |
| `../round83_ternary_all_sizes_square_root/THEORY.md` | `5cc14ce9c6abd6209071e527dca2983f87549048bc11e5dbd3a209d119aacb82` |
| `../round83_ternary_all_sizes_square_root/obstruction_note.md` | `cbe4be9d849bdfba677ceb0a4d67d2edb200e447c0f77439130c73d19f497da9` |
| `../round83_ternary_all_sizes_square_root/COORDINATOR_ACCEPTANCE.md` | `6568333b342216edf0633d5a84db1e8aa2819bde23f9839f82ba910de2b99b52` |
| `../round81_ternary_eight_capacity_chain/THEORY.md` | `ba3f8e02ab11dc256b4c603a41d265ee18426164b18cf59b3242dcf1c810ddd7` |
| `../round81_ternary_eight_capacity_chain/COORDINATOR_ACCEPTANCE.md` | `c37b250e4563c282e1f2378a292525e9cbc6e7467118cdae78492766d29527d9` |
