# M85 唯一正式独立复核最终意见

**PASS_full_frozen_M85_affirmative。** 对冻结的四标签临界域 \(BH_0<U_4<B^2H_0,\ U_5>U_4/B\ge U_6\)，每个 \(N\ge8\) 均有一条实际全链，全部原容量的价格同时至多 \(64t_4B\le64T_NB\)。可以从第六层起保持同一分区，其完整费至多 \(64t_4BH_0\)。第七层在 \(N=8\) 时也按原分母支付。M84 更晚截点的普适平方根界仍开放。

本人未参与 M85 作者推导。本轮正式非作者复核 1 次，科学阻断 0，正式科学修正 0、形式修正 1、措辞修正 0、排版修正 0、报告自校修正 0，剩余待修 0。已核冻结授权、续行与 live STOP。仅作解析和文件核对，科学数值、执行算例与枚举、采样、扫描、模拟、训练和外检均为零。

## 存证形式修正的同次闭合

首次意见核验了初始基线与 16 个副本的实际摘要。现行 original_byte_copy_sha256 的 16 个键直接采用副本实际路径。按初始 original_byte_copy_paths 映射原键后，两份哈希字典逐项相等。16 项主件和 16 份副本仍逐字节相同，与首次送审版本全部匹配。初始 JSON 和首次意见实物已保留；从两份实际 JSON 字节重建的完整差异与存档一致。本次闭合未改作者科学稿，三个首稿至稳定稿的差异和全部 12 项来源再次核合。

## 数学核验

**风险与比较对象。** 固定 \(H=H_0,\ B^2=1+\ln(1/\gamma)\)，并写 \((p,u,v,m,n)=(U_2,U_3,U_4,U_5,U_6)\)。原风险由各胞的四标签联合质量向量的齐次熵 \(F\) 相加。若 \(H=0\)，纯行按标签可收进至多四胞，从而 \(U_{N-1}=0\)，与冻结域矛盾。因此每个原分母 \(U_k\ge H>0\)；\(p\ge u\ge v\ge m\ge n\)，且 \(n\le v/B<BH\)。分区与分区对均从有限的原指标集合上取，非连续、容量闲置及后验重复全都保留。代理标签和按输出标签选择的比较核均不改变这些分母。

**共同祖先与净化。** 同 MAP 的整单位合并时，非主 KL 贡献至多 \(E\ln(1/\gamma)\)，主坐标贡献至多 \(-Mq\ln q\le E\)，且 \(E\le I\)；故 \(R(Z_4)\le2B^2I\)。给质量排序前 \(j+1\) 个异标签父选择各自原最优 \(j\) 胞，保证其 MAP 坐标贡献至少为 \(M_i/(4j)\)。同色两父所选坐标互异，故 \(4jU_j\) 支付 \(\Phi(M_j,M_{j+1})\)。余父来源熵至多两两 \(\Phi\) 的和，给出两层同时成立的加费 \(24U_j\)。\(h=4,j=3\) 时只需合并第三、四名，且这两父的来源熵至多 \(12u\)。按质量选择的实际父序固定，费用核算时各 \(j\) 可用不同原最优。最小胞接收冲突原行，转出质量 \(e\) 至多原胞费用的两倍；分主/其他坐标得 \(F(G)\ge\Phi(M/4,e/2)\ge\Phi(M,e)/4\)。把接收胞与总转入质量合并的增费，由 \(\Phi(M_*,\cdot)\) 的次可加性付至多 \(4I\)。再加原胞费及转入行本身至多 \(2I\ln4\)，故净化费至多 \(8I\)。同一原 MAP 父按 \(e_i\le e^{-B}\) 和 \(e_i>e^{-B}\) 分档。前者有 \(I_{\rm cold}\ge B E_{\rm cold}\)，后者的实际聚合错率仍大于阈值。后者完整费至多 \((1+B+\ln3)E_{\rm hot}\)，所有已拆父合计至多 \(4B\) 乘其原行内部熵和。

**两种原 MAP 的二胞引理。** 给 \(E\) 中每行固定 \(K_i\in\{c,d\}\)，用输出 \(Y\) 为该 MAP 时留住它、否则输出另一标签的二元代理 \(Y'\)。每行的代理内部费 \(h_2(e_i)\le h(p_i)\)。对任一组内行，\(Y=c,d\) 时 \(Y'=Y\)，两个代理坐标逐个支配对应的两个原坐标。其他原坐标在每行至多 \(1/2\)。若原聚合最大概率 \(q\le1/2\)，其熵至少 \(\ln2\)，足以支付任意二元父；若 \(q>1/2\)，原最大在 \(c,d\) 中，代理最大概率至少 \(q\)，其熵至多 \(h_2(q)\le h(p_{\rm group})\)。故 \(J\le H_E,\ K\le F(E)\)（均为齐次量）。

归一父质量时，若 \(J>0\) 则 \(K>0,\alpha=\sqrt{J/K}\in(0,1]\)。以父的较稀标签概率 \(t\in(0,1/2]\) 定 \(\eta=t^\alpha\)。低侧真实胞的稀质量 \(b\)，费至多 \(b\ln(e/b)\)，而 \(f(s)=h_2(s)/s\) 递减给 \(b f(\eta)\le J_{\rm low}\)。取 \(\lambda=2 f(\eta)/\alpha\)；\(b\ln(e/b)\le\lambda b+e^{-\lambda}\)。其中
\[
e^{-\lambda}=t^2(1-\eta)^{2(t^{-\alpha}-1)/\alpha}
 \le t^2(1-\eta)\le\alpha t\ln(1/t).
\]
第一步用指数至少 \(2\ln(1/t)>1\)，第二步用 \(1-e^{-x}\le x\)。高侧用同一 \(\eta\) 的交叉熵，各行非稀项由其真实代理内部熵支付，稀项合计至多 \(\alpha t\ln(1/t)\)。以 \(K\ge t\ln(1/t)\) 合并并乘回父质量得 \(R'\le4\sqrt{JK}\)。\(J=0\) 直接按纯代理标签分至多两胞；\(K=0\) 已涵盖。边界行归低侧，空集不取平均。

在同一实际划分 \(Z\) 上，若 \(\mu\) 为胞内原 MAP 指示分布，代理后验满足 \(q'\ge\mu/4\)，即 \(q'\) 可写成以 \(1/4\) 为权重含 \(\mu\) 的混合，故 \(h(\mu)\le4h(q')\)。给定 \(K_i,Y'\) 时，只有两者不同才需区分最多三个余标签，总质量 \(\le H_E\)。对每胞用链式法则得到完整原费至多 \(5R'+H_E\ln3\)，即 \(20\sqrt{H_E F(E)}+H_E\ln3\)。代理是按真实行将事件映成两个标签，阈值分区在原行指标上实施，没有分流或换分母。

### 主稿四支的原路径

1. \(m\ge BH\)。原六层最优净化为 \(W'_6\)，早期为其整单位的共同二、三、四层祖先，因 \(B^2 n\le Bv\) 而付 \(40B,40B,16B\) 的相对预算。第五层只单列接收胞，仍细于第四层且由 \(W'_6\) 细化，费 \(\le8n+2B^2H\le10Bm\)。第六层起固定 \(W'_6\)，绝对费 \(\le8n<8BH\)。
2. \(m<BH,\ u\le Bm\)。原三层最优净化后，接收胞外至多两个同标签核心，于是取两个未用标签 \(c,d\)，其整类并集 \(E=A_c\cup A_d\) 在接收胞内，完整费 \(\le8u\)。直接使用 \(A_a,A_b,E\) 为第三层。每个非空父有一个不同坐标承载至少其质量的 \(1/8\)；在原最优二层上选色后同色两父合并只多付 \(16p\)，不足三父可原样保持。第四、五层分别拆 \(A_a,A_b\) 的原行误差档。这样 \(R_3\le2B^2H+8u\le10Bu,\ R_2\le26Bp,\ R_4\le10Bv,\ R_5\le4BH+8u\le12Bm\)。在第六层才分 \(E\)，只增至多一胞。\(u\le Bm<B^2H\) 给末态费 \(R_6\le4BH+20\sqrt{8Hu}+H\ln3<64BH\)。可用 \(\sqrt8<29/10,\ln3<2\) 检查严格常数。空类、纯代理和缺类均允许。
3. \(m<BH,\ Bm<u\le Bv\)。从净化的 \(W'_5\) 选共同质量序的 \(Z_2,Z_3\)，二、三层由 \(B^2m<Bu\) 付至多 \(40B\) 各自原分母。第四层仅把接收胞 \(V\) 从它在 \(Z_3\) 的实际父抽出；其余核心先按原共同 MAP 聚合，费和 \(\le2B^2H\)。如 \(Z_3\) 合过尾部两类，删去 \(V\) 后除这同一对剩余部分外无需额外合并，二者质量分别只减，仍由原有 \(12u\) 支付。\(V\) 可在这一对内或在对外，尾父也可以变空。故 \(R_4\le8m+2B^2H+12u\le22Bv\)，且胞数 \(\le4\)。第五层回 \(W'_5\) 并留至末层，绝对费 \(<8BH\)。
4. \(m<BH,\ u>Bv\)。固定实现 \(t_4\) 的同一 \(Y_4\preceq Y_5\)，从 \(Y_4\) 的单位取共同二、三层后接回 \(Y_4,Y_5\)。\(2B^2t_4v+24U_j\le26t_4 B U_j\)。第五层以后可固定 \(Y_5\)，绝对费 \(<t_4BH\)。本支用原 \(4/5\) 单边，前三支没有相邻见证依赖。

由此得到每层 \(\le64t_4 B U_k\)，共同六层至末层为同一个实际分区，费 \(\le64t_4BH\)。对 \(N=8\) 第七层依然使用 \(U_7\ge H\)。\(m=BH,\ u=Bm,\ u=Bv,\ n=v/B\) 均在相应分支中，排序和 MAP 并列可固定。重复分区是合法细化。

### 两份共同作者稿

正向补稿在同一冻结域证明 \(66\max(t_2,t_4)B\)。它的代理父风险由 \(H(Y'|Y)\) 额外至多 \(H_E\ln2\) 支付，故 \(K'\le F(E)+H_E\ln2\le9u\)，与同胞恢复给小 \(u\) 支的末段 \(4BH+60\sqrt{Hu}+H\ln3\le66BH\)。其 \(Bm\le u\le Bv\) 支使用真实 \(2/3\) 见证嵌套颜色。按每个净化宏胞的 MAP 坐标选择三层颜色，交集内至少有 \(M_G/12\)，二层直接沿该色的同一祖先。暂记项至多 \(12R(X_j)\)，还原时 \(H(Y\mid\text{宏胞 MAP})\le2B^2R(W')\)。若有四核心，至少两个同色，异 MAP 时同色两坐标给来源费 \(\le12 R(X_3)\)，同 MAP 时由原父费支付；第四层至多 \(22\max(t_2,t_4)Bv\)。补稿的 \(m\ge BH\) 及 \(u>Bv\) 两支和各自六层末态同样合法。它将 \(u=Bm\) 归中支，主稿归小 \(u\) 支，两个界均覆盖等号。

另一份补稿单独证明 \(u\le Bm\) 时 \(\tau_N\le32B\)（包括可行的 \(m\ge BH\)）。最优至多六胞可继续细化到六个非空胞，仍以平坦最优性保持费 \(n\)。若这些单位的所选 MAP 用齐四类，固定真实输出边缘后 \(H(Y|Z)\) 对 \(Y\mapsto Z\) 核为凹，确定映射到三色必合一对，且可只合最便宜的标签对。这给 \(\min_{C\ne D}\Phi(\theta_C,\theta_D)\le u\)。对所选两类，各真实 MAP 父质量 \(\le4\theta_j\)，第三、四层把这两父合为一父。第五层只合两父各自的一实际单位，仍细化同一个联合父，在 \(n+4u\le5Bm\) 内。第六层起原六胞见证费 \(n<BH\)。

若最优六胞有未选 MAP \(D\)，则 \(h_2(x)\ge2x\ln2\) 给 \(\theta_D\le n/(2\ln2)\)，从而 \(M_{A_D}\le4n\)。当原三层最优确有胞选 \(D\)，所有这类胞总质量至多 \(4\theta_D\)。在其余至多两个胞的 MAP 之外选取 \(C\ne D\)，其中来自 \(A_C\cup A_D\) 的错配质量至多 \(2u\)；总费可由 \(6u\ln4<9u\) 支付。若没有胞选 \(D\)，用任一最小胞之外至多两种 MAP 排除出 \(C\)。外胞移出质量 \(e\le2F(G)\)、来源费 \(\Phi(g,e)\le4F(G)\)，故扩大最小胞的完整费至多 \(F(V)+(4+2\ln4)\sum_{G\ne V}F(G)\le(4+2\ln4)u\)，含 \(A_C\cup A_D\) 全集。此处原 \(F(V)\) 仅计一次。第四、五层拆其他两个整父。第六层单出 \(C\) 冷行，把其暖行与 \(D\) 混合；\(x\le e^B H,\ y=M_{A_D}\le4n\) 给 \(\Phi(x,y)\le(B+1)y+H\)（零质量连续处理）。于是六层费 \(\le20Bn\)，七层将 \(D\) 抽出，费 \(\le4BH+4n\ln4\le10BH\)，第七层起保持。此支独立补稿付清了第七层；其第六层绝对风险按 \(Bn\) 核算，与主定理给的另一条六层共同末态分别成立。

**范围与实际成本。** 本次覆盖全部 M85 临界 \(t=6\) 域。更晚截点的 M84 问题及本域匹配下界均未解决。原平坦最优、相邻见证和阈值用作存在证明，未计算其实例；读取、评价及拒绝候选、精度、存储和实施成本独立计入。三个作者的真实首稿分别保留其当时尚缺的步骤，三条发展差异均从实际首稿和送审稿逐字重建。来源 12 项中本地冻结件 3 项已在本地表内列出。

## 36 项本地绑定

| 路径 | SHA256 |
|---|---|
| `COSTS.md` | `70c869acf53085a9319fb2093faf40e1c147d3bebfd29cb4bf43e002c9a194f3` |
| `DISPATCH.json` | `b937c766aec8d066a4a31aae18fce676daab660bbcd2b86a13b4961afbb2aaa0` |
| `DISPATCH_MESSAGE.md` | `779dbb4f2cdce434769a3272cbf933b49ca81c431a1e3790b87f95e8dfae5638` |
| `FAILED.md` | `75645dc9e393b66a5e0d98d0a8a75b02e3086854795f2aaf38ade63f41078c30` |
| `QUESTION.md` | `0b518597fdcccfb573a43a61df459e0123c39fbdb9b9d00ae74c88d3044dbd99` |
| `RESULT_ZH.md` | `0ede20dc85402cbe2b79b7b53b5832af9b8cfbc572c94e8083ae405bb13d6e48` |
| `SOURCE_BINDINGS.json` | `01046b455b8f3f00c0d05301c91aee566c019bd350bb857c7c990d2c50e74c74` |
| `THEORY.md` | `629270f515f1cb4ee5ddd60de042bc301f350d040673c59894c3bb92c9c9dd29` |
| `THEORY_first_draft.md` | `3a9ef7ae87e1427ea49f00d16d6f803488543695ab1f9d52d01049fb01530100` |
| `development_THEORY.diff` | `b585ca5e729dc862b973232c6c0d1ee160cc79ddf461cfcb9d83f7cce7c89a0d` |
| `development_obstruction_note.diff` | `4b1e602aec068200bbd74fc8a3d2d71b2b863052379eb62d15f6518d537a3208` |
| `development_positive_note.diff` | `9c17dad77ad20607bbf351a042fe1ca936ff278164465c2487a48d17a0f43607` |
| `obstruction_first_draft.md` | `fb9fe31c3da860d06653db6b273d2960366a1e99d2a4afe10d49b044e4ce6a53` |
| `obstruction_note.md` | `b6a9e69ad61e40d4d070ef4b14cbf569084cfcc6c3c097b9270b1e141960b05e` |
| `positive_first_draft.md` | `1d3e45893ccd0b04ada4039e522a97adc34e63a6d3e815885a2a948de72d4861` |
| `positive_note.md` | `8e8f09fa33df2be747616ef51952d2effe63f686e794a32b7c176537dc9c7b10` |
| `original_baseline/COSTS.md` | `70c869acf53085a9319fb2093faf40e1c147d3bebfd29cb4bf43e002c9a194f3` |
| `original_baseline/DISPATCH.json` | `b937c766aec8d066a4a31aae18fce676daab660bbcd2b86a13b4961afbb2aaa0` |
| `original_baseline/DISPATCH_MESSAGE.md` | `779dbb4f2cdce434769a3272cbf933b49ca81c431a1e3790b87f95e8dfae5638` |
| `original_baseline/FAILED.md` | `75645dc9e393b66a5e0d98d0a8a75b02e3086854795f2aaf38ade63f41078c30` |
| `original_baseline/QUESTION.md` | `0b518597fdcccfb573a43a61df459e0123c39fbdb9b9d00ae74c88d3044dbd99` |
| `original_baseline/RESULT_ZH.md` | `0ede20dc85402cbe2b79b7b53b5832af9b8cfbc572c94e8083ae405bb13d6e48` |
| `original_baseline/SOURCE_BINDINGS.json` | `01046b455b8f3f00c0d05301c91aee566c019bd350bb857c7c990d2c50e74c74` |
| `original_baseline/THEORY.md` | `629270f515f1cb4ee5ddd60de042bc301f350d040673c59894c3bb92c9c9dd29` |
| `original_baseline/THEORY_first_draft.md` | `3a9ef7ae87e1427ea49f00d16d6f803488543695ab1f9d52d01049fb01530100` |
| `original_baseline/development_THEORY.diff` | `b585ca5e729dc862b973232c6c0d1ee160cc79ddf461cfcb9d83f7cce7c89a0d` |
| `original_baseline/development_obstruction_note.diff` | `4b1e602aec068200bbd74fc8a3d2d71b2b863052379eb62d15f6518d537a3208` |
| `original_baseline/development_positive_note.diff` | `9c17dad77ad20607bbf351a042fe1ca936ff278164465c2487a48d17a0f43607` |
| `original_baseline/obstruction_first_draft.md` | `fb9fe31c3da860d06653db6b273d2960366a1e99d2a4afe10d49b044e4ce6a53` |
| `original_baseline/obstruction_note.md` | `b6a9e69ad61e40d4d070ef4b14cbf569084cfcc6c3c097b9270b1e141960b05e` |
| `original_baseline/positive_first_draft.md` | `1d3e45893ccd0b04ada4039e522a97adc34e63a6d3e815885a2a948de72d4861` |
| `original_baseline/positive_note.md` | `8e8f09fa33df2be747616ef51952d2effe63f686e794a32b7c176537dc9c7b10` |
| `review_baseline.json` | `aab47c9782e882cdd332bc0913e37a1934313a0a270fe818c0d570bc386ff297` |
| `review_baseline_original.json` | `6e0005b659fce60f290bffcea050730666b66568237e584db1e1d1d2d263b91d` |
| `review_baseline_revision.diff` | `18978c818127ab669f5b378f89ed22b4470dbc4046e802bb746185ac6e2939db` |
| `independent_review_original.md` | `91d235555f7250b1a70932d1535a62484b6e890d7ce56455656163d0e740dba7` |

## 9 项轮外来源

| 路径 | SHA256 |
|---|---|
| `../../RESUME14_20261106.json` | `fea869260f9f3efc0c1772b0f9678d0e285c93fd45559ebb923cb40c262b3776` |
| `../../MIGRATION_20261106.json` | `13b38716825827457996670e9af1a5f9082b372307b1b1183ebf69fb831e0a6c` |
| `../../CONTINUE129_FOUR_LABEL_FIFTH_CAPACITY_AND_ADAPTIVE_HIDDEN_MASSES_ZH.md` | `b57bade8b962d5fcf02bac164292e8236bc2e5d5ca5312464f3b94c756bdf494` |
| `../../CONTINUE130_FIFTH_CAPACITY_AND_APPROXIMATE_ORDER_ZH.md` | `3aa73526918197e5ee1ae7bdf70ca70b1c9232926b52924e22170f90aca3d3cd` |
| `../round84_four_label_square_root/THEORY.md` | `5a790e7f60c1a0c153dd32a2732e7b0ed1b8d47d431c3cce822524ad26daac7d` |
| `../round84_four_label_square_root/COORDINATOR_ACCEPTANCE.md` | `2c412de57f73c6c2bcdf48a8ad945189a0e29d7e3e470db3dbfc99710e46ac82` |
| `../round83_ternary_all_sizes_square_root/obstruction_note.md` | `cbe4be9d849bdfba677ceb0a4d67d2edb200e447c0f77439130c73d19f497da9` |
| `../round71_general_posterior_terminal/THEORY.md` | `a1cf200273abf8343fd9d9e2476ba327e963cc57bbfd9ed77f396c0ea8b95bea` |
| `../round68_concentrated_multistar_terminal/THEORY.md` | `9c83f3c3e3ba55857a3aff2d212332a399bf89ef592ce49994836b782a0a16c3` |
