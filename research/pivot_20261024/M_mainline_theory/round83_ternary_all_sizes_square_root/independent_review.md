# M83 正式独立复核最终意见

**PASS_full_frozen_M83_affirmative。** 对每个允许的三标签有限源和每个整数 \(N\ge8\)，同一条原嵌套链在全部 \(2\le k\le N-1\) 同时满足 \(R(P_k)/U_k\le32\max(t_2,t_3)\sqrt{1+\ln(1/\gamma)}\)。最迟在第六层到达可保持至 \(N-1\) 的至多六胞分区，其完整风险至多 \(13\max(t_2,t_3)BH_0\)。对每个固定 \(N\)，克隆源族给出匹配的平方根阶。

本人未参加 M83 作者推导。正式非作者复核 1 次，科学阻断 0，正式科学修正 0，形式修正 0，措辞修正 1，排版修正 0，报告自校修正 0，剩余待修 0。已核人类控制与 live STOP。仅作解析推导及字节核对；科学数值、实例评价、枚举程序、采样、扫描、模拟、训练及外检均为零。

## 同次复核闭合

首次意见已逐项绑定送审时的 43 件本地材料及 9 件轮外材料。作者仅在 FAILED.md 第 1 项将“在第六层前已得到”改为“最迟在第六层得到”。高四层且 \(u\le Bm\) 时，第五层仍有一整父按 \(Ku\) 结算；第六层才拆此父，得到可保持的 \(3BH\) 真态。修订后的发展记录与该分支和定理量词一致。以实际改前字节重建 FAILED 的正式差异和两份基线间的完整差异均逐字匹配。第一次加强中 FAILED 差异的原目标可由 FAILED_before_formal_clarification.md 和 original_baseline/FAILED.md 两份相同字节定位。原报告、原基线以及 21 份原件副本均已保全；现行基线的 21 项作者材料中只有 FAILED.md 的摘要变化。

## 核算记录

令 \(H=H_0,\ B^2=\ell=1+\ln(1/\gamma),\ s=\max(t_2,t_3)\)，\(p,u,v,m\) 为原 \(U_2,\ldots,U_5\)。若 \(H=0\)，所有纯行按标签分至多三胞即给 \(U_{N-1}=0\)。故所有归一分母至少为正的 \(H\)。有限性保证原平坦最优及相邻最优可达；原竞争集允许闲置容量、任意非连续胞及相同后验的不同原指标。

**与 \(N\) 无关的两个祖先。** 同 MAP 的实际单位合组，非 MAP 坐标 KL 贡献至多 \(E\ln(1/\gamma)\)，锚坐标合计至多 \(E\)，其中 \(E\) 为总错误质量且至多原单位熵和 \(I\)。所以所得三父风险至多 \(2\ell I\)，并有 \(u\le2\ell H\)。质量为 \(g\) 的组在其聚合 MAP \(a\) 上至少有 \(g/3\) 质量；在原最优二层 \(X\) 的某一侧贡献至少 \(g/6\)。将该块暂记为纯 \(a\) 并整块放在此侧，只调用块在此侧的坐标贡献总和。各块不交，其他照原色保留的行也能计入同一逐坐标六倍界。若三个不同 MAP 父都在，必有两父染同色；在该原色内用两个不同标签坐标、熵单调性和齐次性，得这两父的来源熵 \(\Phi(g,y)\le6p\)。合并它们给真实二层祖先，费至多 \(R(Z_3)+6p\)。二父或单父直接保持。系数 6 无须某一原行承载组质量的固定比例。

**集中到最小胞及可延迟的整父。** 一个旧胞质量 \(M\)、固定聚合 MAP 后移出总质量 \(e\)，非该 MAP 坐标质量 \(D\ge e/2\)，包括原行 MAP 并列的情形。故 \(e\le2D\le2F(\mathrm{旧胞})\)。把所有非 MAP 坐标合并及对两个坐标分别取下界，有 \(F(\mathrm{旧胞})\ge\Phi(M/3,e/2)\ge\Phi(M,e)/3\)。记接收胞原质量 \(M_*\)，移入量 \(E=\sum e\le2I\)。凹函数 \(\Phi(M_*,\cdot)\) 在零点为零，因而次可加；由 \(M_*\le M\) 得 \(\Phi(M_*,E)\le3I\)。移入行自己的费至多 \(E\ln3\)，原胞删除行只降费。因此 \(R(W')\le(4+2\ln3)I\le(13/2)I\)。另有 \(M_V\le M_G+2E\)，接收胞一直含原最小胞的全部行。令 \(K=13/2\)。若起点为原三层最优，除 \(V\) 至多留下两个同标签核心；固定的三种原行 MAP 里至少一类 \(A_c\) 未由核心选中，其完整原行集合包含于 \(V\)，从而 \(F(A_c)\le Ku\)。这也容许空类。

**按误差率切每个原 MAP 父。** 原行 \(e_i=1-p_i(a)\le e^{-B}\) 时 \(e_i\ln(1/e_i)\ge B e_i\)，同 MAP 合并界给该侧费至多 \((1+B)I_{\rm low}\)。高侧非空时平均错误率同样大于 \(e^{-B}\)，实际胞费至多 \(M h_2(\bar e)+M\bar e\ln2\le(B+1+\ln2)M\bar e\le(B+2)I_{\rm high}\)。所有被切父的子胞总费至多 \(3B\) 乘其原行熵和。原行只整行落在一侧，等于阈值以及零错率的归低侧，空侧删除。全切完至多六胞，完整风险至多 \(3BH\)。

### 六个互斥分支

1. **\(u\le BH\)。** 取一份真实 \(2/3\) 见证。其二层按 \(p\) 付，三层起保持，完整费 \(\le su\le sBH\)。
2. **\(u>BH,\ v\le BH,\ p\ge Bu\)。** 取同一 \(3/4\) 对，由其实际三层先按单位 MAP 合出两个祖先，直接从二层祖先接回该三层，再到原四层。\(R_2\le2\ell su+6p\le8sBp\)。第四层起保持，费 \(\le sv\le sBH\)。
3. **低四层且 \(p<Bu,\ p\ge Bv\)**（仍假设 \(u>BH\)）。从原最优四层得到至多三个核心与 \(V\)，总费 \(\le Kv\)。将整块包括 \(V\) 按二色指派，暂记费 \(\le6p\)。恢复宏胞原标签至多 \(h_2(E)+E\ln2\le4\ell I\)，因为 \(E\ge M_j e_j,\ M_j\ge\gamma\) 及 \(e_j\ln(1/e_j)\le h(q_j)\)；错率为零时取连续值。于是 \(R_2\le6p+4K\ell v\le32Bp\)。恰三核心时合并两同色核心，异 MAP 的增量至多 \(6p\)，同 MAP 的合胞费至多 \(2\ell H\)。得到细于二层的三层，\(R_3\le Kv+6p+2\ell H\le15Bu\)。不足三核心时可直接取 \(W'\)。四层起保持 \(W'\)，完整费 \(\le KBH\)。
4. **低四层且 \(p<Bv\)**（仍假设 \(u>BH\)）。核心整块染色，仅 \(V\) 保留实际 \(X\) 颜色片。二色分区兼作三层。仅核心暂记原行标签，恢复用原行熵和 \(H\)，有 \(R_2=R_3\le6p+4\ell H\le10Bu\)。五层取各核心及各非空片，费 \(\le Kv\)，以后保持。若五层恰五胞，第四层合并一核和其同色片，确实细于所选二色父。记两者质量 \(g,y\)。若 \(y>2g\)，由 \(y\le g+2E\) 得 \(g+y\le6E\)；并胞费至多 \(12v\ln3\)，全层 \(\le(K+12\ln3)v\le20Bv\)。若 \(y\le2g\)，临时纯核及同色片在同一原色受六倍向量控制。核的非 MAP 质量 \(D\) 在局部恢复时多付至多 \(D\ln(g/D)+(1+\ln6)D\le4F(G)\)。其余胞费 \(J\) 与 \(F(G)\) 之和不超过五层费，故 \(R_4\le6p+J+4F(G)\le6p+4Kv\le32Bv\)。若至多四胞，直接复用第五层即可。
5. **\(v>BH,\ u>Bm\)。** 原五层最优集中后 \(W'\) 费至多 \(Km\)，并有 \(m<u/B\le2BH\)。用 \(W'\) 的 MAP 祖先付 \(R_3\le2K\ell m\le13Bu,\ R_2\le19Bp\)。四层只单列接收胞 \(V\)；余父是原标签核心组，总费 \(\le2\ell H\)，故 \(R_4\le Km+2\ell H\le9Bv\)。五层起直接保持 \(W'\)，真实末段费 \(\le13BH\)。
6. **\(v>BH,\ u\le Bm\)。** 三层为原行 MAP 父，二层为它的实际祖先。\(R_2\le8Bp,\ R_3\le2Bu\)。选择前述整类 \(A_c\)，第四、第五层依次切开另外两个父，第四层细化给 \(R_4\le2\ell H\le2Bv\)。第五层完整费 \(\le3BH+Ku\le10Bm\)。第六层才切 \(A_c\)，从此一个至多六胞的真实分区逐容量保持到 \(N-1\)，完整费 \(\le3BH\)。各步遇空父或只有一侧非空时保持原态。

所以所有原容量同时受 \(32sB\) 控制，且同一链满足 \(P_6=\cdots=P_{N-1}\)、末态绝对费 \(\le13sBH\)。晚层用的是每个 \(U_k\ge H\)；即使中间有任意多个整数容量，也不用额外证书。各阈值的等号均归入所列非严格支。全程固定原行 MAP 选择、核心选回共同 MAP、二色较大贡献平局可择一。局部零熵、缺失标签、宏胞质量最小并列或原后验相同都不影响构造。摘要给出的低四层、高四层外层条件与主稿一致。

### 每个固定规模的下界

\(N>8\) 固定时，把 M81 八行源的一条最大质量行均分为 \(N-7\) 个相同后验的不同指标。总行数正是 \(N\)，每副本质量至少 \(1/[8(N-7)]\)。取充分大 \(L\) 即可使其大于 \(w=e^{-L}\)，其余行保有原最小质量 \(w\)，且内部熵 \(H\) 不变。任一八行分区可用完整副本组提升；反过来，从任一大源分区按副本质量比例选一副本，将整行放至其所在原胞，得到随机指派的八行分区。目标胞向量的期望为原大源向量，齐次熵凹性给某个实际选择的总费不超过原值。故 \(U^{(N)}_k=U^{(8)}_k\) 对 \(2\le k\le7\) 精确成立；可取八个原行组时已达 \(H>0\)，以后的分母皆为 \(H\)。提升原相邻见证给 \(t_k^{(N)}\le t_k^{(8)}\) 对 \(2\le k\le6\)。提升原最优七层，再接八个原行组和后续重复态，给所有新增边价格恰为 1。因此 \(T_N\le T_8\)。

对任一实际大源全链，六个早层使用**同一副本**的整条路径，其他原行随其原父不动。每个选择都产生一个嵌套的八行六层见证；每层的费用期望不超过原大源该层。用六个相同的平坦分母归一再求和，必有同一副本的六项和至多大源链最大价格的 6 倍。故 \(\tau_N\ge\tau_8/6\)，\(\tau_N/T_N\ge\tau_8/(6T_8)=(1+o(1))\sqrt L/36\)。\(N=8\) 直接用 M81 的 \(\tau_8/T_8\sim\sqrt L/6\)。克隆证明容许不同副本分别走不同路径，且充分大 \(L\) 的起点可以依赖固定 \(N\)。这与以 \(N=8\) 即可给出的联合上确界下界是两个不同量词。这里用期望证明存在性，全程没有抽样。

### 附件、范围及费用

正向作者稿在较宽的集中常数 12 下，二色恢复可用 \(H(Y\mid\mathrm{单位MAP})\le2\ell R(W')\)，给整块分支 \(R_2\le30Bp\)。分片分支的较宽四层账为 \(6p+60v\le66Bv\)。高四层 \(u>Bm\) 的共同末态费 \(\le24BH\)，其余分支也在 \(24sBH\) 内。这与该稿的 66 及 24 两个断言相符。

另一作者稿还核算 \(d\ge2,\,k\le d\) 时的整类引理。非最小胞至多代表 \(k-1\) 种标签，其他标签的所有原行可汇入最小胞；\(\Phi(M/d,e/2)\ge d^{-1}\Phi(M,e)\)，且 \(e\le2F(G)\)。因此所有这些原行的合胞费至多 \((d+2\ln d)R(W)\)，只推广了这一引理。该稿的全三标签构造用 \(r=U_{N-1}\) 划支、集中常数 8，在浅域保真实 \(2/3\) 至末层、高四层分两种拆父次序，低四层直接祖先或同色核心、片的构造则有最宽的 \(6p+40v\le46Bv\)。以上各支在所列 \(48T_NB\) 内。此附件的低四层尾费按 \(r\) 支付；主稿较强的 \(13sBH\) 由主稿自身按 \(H\) 划支得到。

三份实际首稿均保留。首批同时加强主稿、摘要、路线记录，主稿的中间实际字节保存于 THEORY_before_display_space.md，第一份差异的目标文件头仍为 THEORY.md；第二批由该中间实物修复一处公式空格。四份统一差异均从相应实物逐字节再生，原 21 件与初始送审副本逐一等字节。科学纠错 0、正式前科学加强 1、排版修订 1 均与正式计数分开。求取最优及见证、源读取、数值精度、候选评价和拒绝、记录、实施路由和真实网络效果仍须单计。全项目数学终审、外部原创性、最优常数及更多标签的全链界均不在本次裁定中。


## 48 件本地实物

路径以本轮目录为基准。当前 21 件、送审副本 21 件、现行基线及 5 件修订实物分别读回。

| 文件 | SHA256 |
|---|---|
| `COSTS.md` | `63341354a5ab288a7cd9dab284018b0e4a54d19e7cfb7289ec05c074770ae9d9` |
| `DISPATCH.json` | `c5b6dd690930d22065acc9ece503fc64767d2d3ed7632c4da7ebe6be2b80f177` |
| `DISPATCH_MESSAGE.md` | `f2567f9d80af3f0bc19e3ea8b7b5705a9a089ed2fcade4fa74c2b7dab3aa4c08` |
| `FAILED.md` | `c0ca99ac46fa8c66052d24ce6a882172e4735de6b2731d9c94846e03b3507512` |
| `FAILED_before_sharper_purification.md` | `1f0e4550be138b043cad90903795df307453bc2077507679ac23b46d4954f8b1` |
| `FAILED_sharper_purification.diff` | `d6562ef4172e1626c9a420320febb224b100e5e9c4ceae1479bb2a7c10d2dff1` |
| `QUESTION.md` | `3aebcc639e6670b0dd61697c21750ef173ef4dc80c0f5b5da9d17327c2207c0c` |
| `RESULT_ZH.md` | `fd15cab1be67c1dd47c7d64f023037ac8cee2504cd2bbd30513a76e15fa9edec` |
| `RESULT_ZH_before_sharper_purification.md` | `c76ab4f69ab37fba5ddb9501424a8d69329cc49cafbccd40be773670a63d6515` |
| `RESULT_ZH_sharper_purification.diff` | `c24cd33f44104277e6ee53aa24c65b2b500aef9e1d85a2b637c715624d61ffd7` |
| `SOURCE_BINDINGS.json` | `797286cabc32f0abc1c766dfa779b512a6997a7084416abd81d13e69f829cb08` |
| `THEORY.md` | `5cc14ce9c6abd6209071e527dca2983f87549048bc11e5dbd3a209d119aacb82` |
| `THEORY_before_display_space.md` | `d63216f5529a7c4033f1fea85aad2ee85e8bebb6154467ac3f38626320ed5adf` |
| `THEORY_before_sharper_purification.md` | `24c94e00b2bfaa405a660a537143f816b119204260900c1ce849211fa4524dcc` |
| `THEORY_display_space.diff` | `e3335a5b285380e473d0f17026ebba04165f345690d0fb1799165021616a9b6f` |
| `THEORY_first_draft.md` | `a8db52eb4b3c8c70333cb0d42beba06bd1d50a33f452978b0f2615200bc08420` |
| `THEORY_sharper_purification.diff` | `a382dd7e3c544944687a32ffcaeca79651e94d3984f3025469115748013bad2b` |
| `obstruction_first_draft.md` | `282d2b9fa0ae3282120e97fefb94dbe3444591d8421be01e62eca07634cca2b9` |
| `obstruction_note.md` | `cbe4be9d849bdfba677ceb0a4d67d2edb200e447c0f77439130c73d19f497da9` |
| `positive_first_draft.md` | `1b34c027db5b1127207695b2e9cfecfd53259b5e59caa31c4654fa2083989750` |
| `positive_note.md` | `b4648302a09894ce38a23c6cca900aa6e082ff739438315000f89f21dab11617` |
| `original_baseline/COSTS.md` | `63341354a5ab288a7cd9dab284018b0e4a54d19e7cfb7289ec05c074770ae9d9` |
| `original_baseline/DISPATCH.json` | `c5b6dd690930d22065acc9ece503fc64767d2d3ed7632c4da7ebe6be2b80f177` |
| `original_baseline/DISPATCH_MESSAGE.md` | `f2567f9d80af3f0bc19e3ea8b7b5705a9a089ed2fcade4fa74c2b7dab3aa4c08` |
| `original_baseline/FAILED.md` | `c46c16bca8395c3f8606377dcc80446bb8db0d57ae78eaac150a879aadf196b3` |
| `original_baseline/FAILED_before_sharper_purification.md` | `1f0e4550be138b043cad90903795df307453bc2077507679ac23b46d4954f8b1` |
| `original_baseline/FAILED_sharper_purification.diff` | `d6562ef4172e1626c9a420320febb224b100e5e9c4ceae1479bb2a7c10d2dff1` |
| `original_baseline/QUESTION.md` | `3aebcc639e6670b0dd61697c21750ef173ef4dc80c0f5b5da9d17327c2207c0c` |
| `original_baseline/RESULT_ZH.md` | `fd15cab1be67c1dd47c7d64f023037ac8cee2504cd2bbd30513a76e15fa9edec` |
| `original_baseline/RESULT_ZH_before_sharper_purification.md` | `c76ab4f69ab37fba5ddb9501424a8d69329cc49cafbccd40be773670a63d6515` |
| `original_baseline/RESULT_ZH_sharper_purification.diff` | `c24cd33f44104277e6ee53aa24c65b2b500aef9e1d85a2b637c715624d61ffd7` |
| `original_baseline/SOURCE_BINDINGS.json` | `797286cabc32f0abc1c766dfa779b512a6997a7084416abd81d13e69f829cb08` |
| `original_baseline/THEORY.md` | `5cc14ce9c6abd6209071e527dca2983f87549048bc11e5dbd3a209d119aacb82` |
| `original_baseline/THEORY_before_display_space.md` | `d63216f5529a7c4033f1fea85aad2ee85e8bebb6154467ac3f38626320ed5adf` |
| `original_baseline/THEORY_before_sharper_purification.md` | `24c94e00b2bfaa405a660a537143f816b119204260900c1ce849211fa4524dcc` |
| `original_baseline/THEORY_display_space.diff` | `e3335a5b285380e473d0f17026ebba04165f345690d0fb1799165021616a9b6f` |
| `original_baseline/THEORY_first_draft.md` | `a8db52eb4b3c8c70333cb0d42beba06bd1d50a33f452978b0f2615200bc08420` |
| `original_baseline/THEORY_sharper_purification.diff` | `a382dd7e3c544944687a32ffcaeca79651e94d3984f3025469115748013bad2b` |
| `original_baseline/obstruction_first_draft.md` | `282d2b9fa0ae3282120e97fefb94dbe3444591d8421be01e62eca07634cca2b9` |
| `original_baseline/obstruction_note.md` | `cbe4be9d849bdfba677ceb0a4d67d2edb200e447c0f77439130c73d19f497da9` |
| `original_baseline/positive_first_draft.md` | `1b34c027db5b1127207695b2e9cfecfd53259b5e59caa31c4654fa2083989750` |
| `original_baseline/positive_note.md` | `b4648302a09894ce38a23c6cca900aa6e082ff739438315000f89f21dab11617` |
| `review_baseline.json` | `2edfba831725b85efac358ac04921fcb3e051ec14058fb2bcd1b21936c20905b` |
| `independent_review_original.md` | `ee309c1669bf2e5b8c17095ffbe13a8d2d0738242a6f55521283db28a142892d` |
| `FAILED_before_formal_clarification.md` | `c46c16bca8395c3f8606377dcc80446bb8db0d57ae78eaac150a879aadf196b3` |
| `FAILED_formal_clarification.diff` | `184cead7699df8df608c2230206b9b67c6cc0cdf9e20a89e43fa75ec9321c2f6` |
| `review_baseline_original.json` | `7f5e863d182bdb1b87f0a107b9c4e80853960e4f979fa13a785c4da0a6efd11f` |
| `review_baseline_revision.diff` | `02da67bd3f2249f50a97ceef86ade9b113d88fe3989e12afa09d5aecfa73373d` |

## 9 件轮外来源

| 文件 | SHA256 |
|---|---|
| `../../RESUME14_20261106.json` | `fea869260f9f3efc0c1772b0f9678d0e285c93fd45559ebb923cb40c262b3776` |
| `../../MIGRATION_20261106.json` | `13b38716825827457996670e9af1a5f9082b372307b1b1183ebf69fb831e0a6c` |
| `../../CONTINUE124_TERNARY_ALL_SIZES_AND_STREAMING_PLANNER_ZH.md` | `a1163a7f26913ac4670e40d995eb95bd26c4e93dc29f2e3f8594c4cd2ceb82d5` |
| `../round82_ternary_eight_square_root/THEORY.md` | `899be7daf39da7d9a616ac336258da1e4d215e0a100dd0431a1587ca0c546cc7` |
| `../round82_ternary_eight_square_root/COORDINATOR_ACCEPTANCE.md` | `19e982d2b754dcb959fd443c53f11e60c4d16bd4610df54f51c677ae76bd2aef` |
| `../round81_ternary_eight_capacity_chain/THEORY.md` | `ba3f8e02ab11dc256b4c603a41d265ee18426164b18cf59b3242dcf1c810ddd7` |
| `../round81_ternary_eight_capacity_chain/COORDINATOR_ACCEPTANCE.md` | `c37b250e4563c282e1f2378a292525e9cbc6e7467118cdae78492766d29527d9` |
| `../round80_full_eight_capacity_chain/THEORY.md` | `afe34e7c3ffdc2a939e2fc4941b8f79a5cb50600a5be98f1afa2d6f240fba868` |
| `../round53_true_merge_guard/THEORY.md` | `1930e81c2fb9d826ceb0a4d682e863f0ce025c17a6791c9b8a968619e8476374` |
