# M82 三标签八原子完整链独立复核

**PASS_full_frozen_M82_affirmative。** 对冻结域的每个源，同一条实际原链在容量 2 至 7 的六项原价格均至多 \(84T\sqrt{1+\ln(1/\gamma)}\)。与 M81 相同量词下的下界结合，
\[
 \sup_{\min_i m_i\ge\gamma,\ U_7>0}\frac{\tau}{T}
 =\Theta\!\left(\sqrt{1+\ln(1/\gamma)}\right),\qquad\gamma\downarrow0 .
\]
上确界取于冻结的三标签八原子域。

**唯一正式非作者复核 1 次。科学阻断 0；正式科学、形式、排版修正各 0；正式摘要措辞修正 1 批，共 2 处；待修 0，报告自校 0。** 本人未参与 M82 作者推导。先核冻结题面、派发与审前基线，关闭时重新核对了暂停状态；未见更新人类暂停或活动 STOP。科学数值、实例评价、枚举程序、扫描、采样、模拟、训练与外检均为零。

## 首次意见关闭

首次意见请作者明确低、高四层路线各自的外层条件。现行结果页在 \(u>Br\) 的前提下，明确以 \(v\le Br\) 约束第一项，以 \(v>Br\) 约束第二项；“否则”“其余情形”因而分别只在各自分支之内。读回现行文件及实际改前件后确认，修订仅涉及这两项的开头。主证明、两个附录及逐层常数均无变动。以下为本次原数学核算。

## 数学复核

令 \(B^2=\ell=1+\ln(1/\gamma)\)，按照容量依次记 \((p,u,v,m,n,r)=(U_2,\ldots,U_7)\)。若 \(H_0=0\)，至多三个纯标签胞便给 \(U_7=0\)，故本域 \(r\ge H_0>0\)。六个分母始终是在八个原指标上允许任意非连续、容量可闲置的最小完整风险。有限性保证最优可达。实际相邻见证可先在细层切原行补足，再在粗层按整细胞补足，两端只会降低费用。特别在七胞态，只有一个原对；其六胞祖先只有一组三行或两对不交原行这两类非单行形状。M81 的 \(24p\) 只用于不超过三个、按不同 MAP 形成的整组祖先。

### 两个引理与代表费用

**集中异标签行。** 设旧胞质量 \(M\)，要移出的整行质量 \(e\)，其非该胞 MAP 坐标质量为 \(D\)。任何被移行在该坐标至多一半，故 \(e\le2D\)，即使原行 MAP 并列也成立。完整胞熵 \(F\) 至少为 \(D\) 和 \(D\ln(M/D)\)；第一式来自 \(H(p)\ge-\ln\max p\ge1-\max p\)。由 \(x(1+\ln(M/x))\) 在 \([0,M]\) 单调及 \(e\le2D\)，得到 \(e[1+\ln(M/e)]\le 2D[1+\ln(M/D)]\le4F\)。若 \(2D>M\)，直接用左边 \(\le M\) 即可。

各旧胞移出质量合计 \(E\le2I,\ I=R(W)\)。接收胞选为质量最小的 \(M_*\)，自身原行全保留。转出胞费用不增，全部移入行聚为一胞的费至多 \(E\ln3\)，来源指示所加至多 \(\Phi(M_*,E)\)。当 \(0<E\le M_*\) 时，后项至多 \((1+\ln2)E+E\ln(M_*/E)\)，对数项由所有 \(e\ln(M/e)\) 之和控制；当 \(E>M_*\) 时可用 \((1+\ln2)E\)。两种情形相加均给 \(R(W')\le12I\)。任一剩余非空核心 \(G\) 的旧质量至少 \(M_*\)、至多 \(|G|+E\)，故 \(|V|\le |G|+2E\)。\(E=0\) 时受纳胞仍非空。核心全体原行共用的那个 MAP 仍是其聚合 MAP，在后续并列选择中固定使用。

**投影一份完整相邻见证。** 对每个不交块 \(D\) 用其内部质量比例选一个原指标，在所有计价层沿同一个代表的路径放整块。每个目标胞的期望向量等于将每个 \(D\) 内原行后验改为 \(p_D\) 后的向量；齐次熵凹性给期望费用上界。只在块内独立重取标签时，给定落入该块，两标签有相同边缘 \(p_D\)，失配率 \(e_D=1-\sum p_D(a)^2\le H(p_D)\)，且 \(h_2(e_D)\le2H(p_D)\)。全源失配率 \(E=\sum|D|e_D\)，由 \(E\ge|D|e_D,\ |D|\ge\gamma\) 可把 \(E\ln(1/E)\) 按块分摊，得 \(h_2(E)\le\ell E+\sum|D|h_2(e_D)\)。恢复真实三标签至多另付 \(E\ln2\)。因此每层期望完整费至多 \(R(P)+6\ell\sum F(D)\)。单独抽出的块删去后，其向量不再影响其余原父，明确加回自身的 \(F(D)\) 即可。把若干层按各自原分母所得的价格相加，取有限代表组合中和不超过期望的一个，即得一个确定的全程见证；不需要各层分别挑代表或真正取样。

**二色与局部恢复。** 一块质量 \(g\) 的聚合 MAP 坐标至少 \(g/3\)，故可在该块中选原行贡献至少 \(g/24\)。整块按这一代表在原最优二层 \(X\) 的颜色归类。暂把此块记作其 MAP 时，质量向量被同色代表的真实向量逐坐标放大 24 倍所控制。不交块的代表互异，照原色保留的其余行也能一起计算，暂记风险至多 \(24p\)。对所选单位内部熵和 \(I\)，原标签恢复代价至多 \(h_2(E)+E\ln2\le4\ell I\)，用 \(E\ge M_j e_j,\ e_j\le H(p_j),\ e_j\ln(1/e_j)\le H(p_j)\)。若仅恢复核心内各原行，以其原行计算即可取 \(I\le H_0\)。错误为零按极限解释。

### 全域的六层

1. **\(u\le Br\)。** 保留真实 \(2/3\) 见证的第三层至七层，各晚层费用至多 \(Tu\le BTr\)。余下 \(u>Br\)，可用 \(B^2H_0\le Bu\)。
2. **\(v\le Br\)。** 若 \(p\ge Bu\)，从真实 \(3/4\) 见证的三层用 M81 取二层祖先，费至多 \(2\ell Tu+24p\le26BTp\)。四至七层保持其同一细端，费至多 \(Tv\le BTr\)。若 \(p<Bu\)，从一个平坦最优四层集中原行，得 \(V\) 和至多三个核心，\(R(W')\le12v\)。若此时 \(p\ge Bv\)，按整单位的代表颜色定二层，费 \(\le24p+48\ell v\le72Bp\)。有三个核心时取同色两核心真并作三层。若其 MAP 不同，整对来源费用至多 \(24p\)，由同色代表的两个不同坐标支付；若相同，整胞费至多 \(2\ell H_0\)。总三层风险至多 \(12v+24p+2\ell H_0\le38Bu\)。核心少时三层可直接取 \(W'\)。四至七层均可取 \(W'\)。
3. **上述低四层中的 \(p<Bv\)。** 核心整块照代表颜色；仅 \(V\) 按原二层切片，所得二色分区占二、三层，费 \(\le24p+4\ell H_0\le28Bu\)。第五层取各核心及 \(V\) 的非空片，其费 \(\le12v\le12Br\)，六、七层可复用。若实际有五胞，四层合并某核心 \(G\) 和同色片 \(V_j\)。写 \(g=|G|,\ y=|V_j|\)。当 \(y>2g\)，由 \(y\le g+2E\) 得 \(g+y\le6E\)，该并胞费至多 \(12v\ln3\)。当 \(y\le2g\)，临时把 \(G\) 改为质量 \(g\) 的 MAP 向量，和真实 \(V_j\) 的同色向量共费至多 \(24p\)。令核心的非 MAP 联合质量为 \(D\)，则恢复所需局部未归一熵至多 \(D\ln(g/D)+(1+\ln6)D\le(2+\ln6)F(G)<4F(G)\)（\(D=0\) 时取零上界）。余胞费至多 \(12v\)，且 \(F(G)\le12v\)，故第二种情形的总费 \(\le24p+60v\le84Bv\)；第一种亦足付。若五层实际少于五胞可在四层直接复用。在需要合并的情形，所选片与核心确处在已付二层的同一个父内。
4. **\(v>Br,\ u>Bm\)。** 有 \(u\le2\ell H_0\)，从而 \(m<2BH_0\)。从原最优五层得到同一 \(W'\) 与 \(V\)，费至多 \(12m\)。其单位 MAP 祖先给三层费至多 \(24\ell m\le24Bu\)，二层再加 \(24p\) 足够。四层只把 \(V\) 抽出，余下至多三个原 MAP 核心组，总费 \(\le2\ell H_0+12m\le14Bv\)。同一 \(W'\) 细于该四层并实际支付五、六、七层 \(\le24Br\)。
5. **\(v>Br,\ u\le Bm\)。** 若 \(u\le Bn\)，取恰七胞最优中的唯一原对 \(S\)，用同一代表将它投影至原 \(2/3\)。各早层期望归一价 \(\le7BT\)，因为 \(F(S)\le r,\ u>Br\)。第四层单列 \(S\)，其他原行仍照原三层，费 \(\le Tu+r\le2BTn\)。此态可保持至六层，所选七层以原单行细化其余部。二、三层的和可用一组代表确定在 \(14BT\) 内。
6. **在前支中 \(u>Bn\)。** 取同一精确 \(W_6\preceq W_7\)，各付 \(Tn,Tr\)。六层的非单行块总费 \(\le Tn\)，以其共同代表路径投影到真实 \(2/3\)，早层期望价各 \(\le7BT\)。第四层先单列七至六合并形成的块 \(D\)。若六层只有一个三行块，此时已无待投影块；若是两对，剩余的一对 \(S\) 的确也是 \(W_7\) 的胞，故 \(F(S)\le Tr\)。第四层期望完整费 \(\le Tu+Tn+6\ell Tr\le8BTv\)，使用 \(u\le Bm,\ v>Br\)。第五层所有非单行块单列，费用 \(\le Tu+Tn\le2BTm\)，余部仅由六层单行组成，\(W_6\) 必细于此态，随后再取 \(W_7\)。每抽出一块至多增一胞。按二、三、四层价格和确定同一组代表，三项均 \(\le22BT\)，晚层已用真实 \(U_5,U_6,U_7\) 支付。

这些条件穷尽全部源。阈值相等时 \(u=Br\) 归首支，\(v=Br\) 归低四层，\(p=Bu,p=Bv\) 在相应比较的“\(\ge\)”支，\(u=Bm,u=Bn\) 在相应比较的“\(\le\)”支。\(T,B\ge1\)，全域统一常数可取 84。原子及聚合后验并列时固定选择；零坐标、重复原行、单色、失去全部行的旧胞和某层提前达到较细态均不改变费用或相容性。需要只有一个受纳胞时，它保留旧最小胞的全部原行，确实非空。

### 两份附录的附加结论

- 正向稿的较宽引理以 \(\phi(e)\le3\phi(t)\)、\(t\ln(1/t)\le H(p_D)\) 给常数 12 的移出费用界，继而给 \(R(W')\le50R(W)\)。由来源标志或原行错误标志分别恢复宏胞或核心，把低四层三支的常数统一到 500，可按同一分区次序实施。其另一组 \(U_5\le Br,\ u\ge Bm,\ v\ge BH_0\) 的界为 125；其中 \(Z_3\) 与 \(Z_2\) 取自同一五层，包含 \(V\) 的父可单切，\(W'\) 的末三层由 \(U_5\le Br\) 支付。另在 \(m\ge BH_0\) 时可保原 MAP 三父到五层；各父仅投影“该标签／其余”，共享基线 \(H_0\) 覆盖二元行熵。父全并增量至多 \(\ell H_0\)，故中点两带各 \(\le\sqrt{1+\ell}\,H_0\)。在三个已分开的真实父内取带，总共至多六胞，恢复费只付总错误质量乘 \(\ln2\)，足付真实七层，无全源三标签排序假设。
- 高四层附录中，对旧胞的 MAP 质量和总非 MAP 质量分别保留 \(M_j/3,e_j/3\)，按齐次性、坐标单调性及分组熵可得 \(\Phi(M_j,e_j)\le3F(j)\)。\(\Phi(M_*,\cdot)\) 非降、凹且零点为零，故可次可加地汇总到接收胞。得到 \(R(W')\le(4+3\ln3)U_5<8U_5\)，给 \(v\ge Br\) 子域的 40 常数。其投影证明逐块替换时，误差指示与是否在块内的互信息至多为错误率乘 \(1+\ln(1/M_S)\)，故写出的 \(6\ell F(S)\) 预算也足够。
- 对至多六种不同后验，同类型的原行按质量选择原叶以把整类放在同一祖先路径，期望向量保留，熵凹性给同一加权和不增。因此能保留整类型平坦最优及两端各 \(\le2T\) 的整类型 \(2/3\) 见证。若 \(u\le Bm\) 复用三层；若 \(v>Bm\) 从五层 MAP 向上，若 \(v\le Bm,\ u>Bv\) 则从四层 MAP 向上。剩下 \(u>Bm,\ u\le Bv\) 时，至多五类型可在五层全拆；恰六类型时，整类型最优五层只合一个类型对，以同一代表填早层并在四层抽出，五层恢复整类型最优，六、七层达 \(H_0\)。这给该子域的独立 40 界。
- M81 下界用于每个充分大的 \(L\)，实际最小质量 \(e^{-L}\)，\(T\to2,\ \tau\sim\sqrt L/3\)。对任意充分小的给定 \(\gamma\) 取 \(L=\ln(1/\gamma)\)，即得该质量下限的上确界至少有 \(\sqrt L/6\) 的渐近下界，且可用严格内点、互异后验。结合本轮全域上界确定 \(\Theta(\sqrt{1+\ln(1/\gamma)})\)。更多原子、最优常数、全历史终审、外部原创性及真实网络规模、质量、总成本均须另证，查找或实施见证的成本仍单计。

## 最终实物绑定

三份真实首稿、两批送审前修改的实际前件及精确差异均已核对。作者正式前的科学加强 1 项（统一常数由 1024 收紧到 84）、措辞澄清 2 项、排版修正 1 项与本次正式计数分开。初始基线完整保留，与 17 个实际原件副本逐项一致；初始意见绑定了 35 个本地与 10 项轮外摘要。现行基线仅变更 RESULT_ZH.md 的主件摘要，记录一项同次审中修改。用前后文件再生了结果页和基线两份统一差异，均逐字节一致。下表绑定 17 件现行稿、17 个原件副本、现行基线及五个闭合文件；来源中的三件冻结输入已计入本地。全套源选择、原分母认证及实际路由成本亦已与本证明分开。

### 40 项本地绑定

| 路径 | SHA256 |
|---|---|
| `COSTS.md` | `46f9e2027a2d121ef84b1f2058c6a41cb378df3b06dd30d5671acbf1a7ff1b18` |
| `DISPATCH.json` | `1eee4d0eae60dc507eadebfe120b490ac617f8dfaa77cc14b0d44744209e0589` |
| `DISPATCH_MESSAGE.md` | `0c46006375d3305a1158449838933efdfaa13ee455c625935090b8483253dffa` |
| `FAILED.md` | `e317a3b6d394bce2e68f19e855f58a778993d9d156c4233756f060bbe68d2013` |
| `QUESTION.md` | `f01553681e7f57b4125a336c3eab630e90fca4f407166ff47335b90d68a0d385` |
| `RESULT_ZH.md` | `a5dbcdb3da49e901057e1e62b54df6ab17205f41ee8e50a57c5ad4b680286a50` |
| `SOURCE_BINDINGS.json` | `999ee8e30b97a52c7cda7b2380c0b82a1653f6a3b7ac662503b498cf8535beae` |
| `THEORY.md` | `899be7daf39da7d9a616ac336258da1e4d215e0a100dd0431a1587ca0c546cc7` |
| `THEORY_before_constant_and_ties.md` | `2e2bd17d535c5f6698f3a7fa327ceb847114a230dba97818057c39c612fbff5a` |
| `THEORY_constant_and_ties.diff` | `02005de90125b5a65f6c4176ff9acdd5e2cb8c15e69b844523a337cc584aabd1` |
| `THEORY_first_draft.md` | `ffb02ff2cbace378e997fab1497d802e2e8ab6f2645d20ed15792ec6eea6b1fa` |
| `obstruction_first_draft.md` | `1e4414b791819efe15dd179147bdcb9b65e7c6daf160f677e3518a06195e07c3` |
| `obstruction_note.md` | `91003bbadb221bdc65b4abe4bd6bcf536fc59ea5e5d5ea4a1532b646a247fc05` |
| `positive_before_clarity.md` | `aad51ee30d371c5ac7c378f52738bac5d1f5d37beb29b16cd4afe72e65cbd142` |
| `positive_clarity.diff` | `d84fd5bee644b1832cd093809979806ff833b7ed9429b4d8433b352dbe362624` |
| `positive_first_draft.md` | `0b0b4d015b88546c8bee2bee698d3b031dc52afb450a98d870f4f1f4122e5f25` |
| `positive_note.md` | `76e447c3ca14f152bba404cdd414aeac4544424fe0a56332d3e611ea9957682e` |
| `original_baseline/COSTS.md` | `46f9e2027a2d121ef84b1f2058c6a41cb378df3b06dd30d5671acbf1a7ff1b18` |
| `original_baseline/DISPATCH.json` | `1eee4d0eae60dc507eadebfe120b490ac617f8dfaa77cc14b0d44744209e0589` |
| `original_baseline/DISPATCH_MESSAGE.md` | `0c46006375d3305a1158449838933efdfaa13ee455c625935090b8483253dffa` |
| `original_baseline/FAILED.md` | `e317a3b6d394bce2e68f19e855f58a778993d9d156c4233756f060bbe68d2013` |
| `original_baseline/QUESTION.md` | `f01553681e7f57b4125a336c3eab630e90fca4f407166ff47335b90d68a0d385` |
| `original_baseline/RESULT_ZH.md` | `5c09a0cce180235655f9ab79e64414970ede38edb3bf61eea02a44847aa1b5e9` |
| `original_baseline/SOURCE_BINDINGS.json` | `999ee8e30b97a52c7cda7b2380c0b82a1653f6a3b7ac662503b498cf8535beae` |
| `original_baseline/THEORY.md` | `899be7daf39da7d9a616ac336258da1e4d215e0a100dd0431a1587ca0c546cc7` |
| `original_baseline/THEORY_before_constant_and_ties.md` | `2e2bd17d535c5f6698f3a7fa327ceb847114a230dba97818057c39c612fbff5a` |
| `original_baseline/THEORY_constant_and_ties.diff` | `02005de90125b5a65f6c4176ff9acdd5e2cb8c15e69b844523a337cc584aabd1` |
| `original_baseline/THEORY_first_draft.md` | `ffb02ff2cbace378e997fab1497d802e2e8ab6f2645d20ed15792ec6eea6b1fa` |
| `original_baseline/obstruction_first_draft.md` | `1e4414b791819efe15dd179147bdcb9b65e7c6daf160f677e3518a06195e07c3` |
| `original_baseline/obstruction_note.md` | `91003bbadb221bdc65b4abe4bd6bcf536fc59ea5e5d5ea4a1532b646a247fc05` |
| `original_baseline/positive_before_clarity.md` | `aad51ee30d371c5ac7c378f52738bac5d1f5d37beb29b16cd4afe72e65cbd142` |
| `original_baseline/positive_clarity.diff` | `d84fd5bee644b1832cd093809979806ff833b7ed9429b4d8433b352dbe362624` |
| `original_baseline/positive_first_draft.md` | `0b0b4d015b88546c8bee2bee698d3b031dc52afb450a98d870f4f1f4122e5f25` |
| `original_baseline/positive_note.md` | `76e447c3ca14f152bba404cdd414aeac4544424fe0a56332d3e611ea9957682e` |
| `review_baseline.json` | `ea7aa77bab7b1dcdfca9ca13d7d1f0da02eaf40d01f2df05744683c3f71a5b44` |
| `independent_review_original.md` | `1d72bfdc06d8db887a59be3958bc9201a40ec4726234434f347f47f2c33015a0` |
| `RESULT_ZH_before_formal_clarification.md` | `5c09a0cce180235655f9ab79e64414970ede38edb3bf61eea02a44847aa1b5e9` |
| `RESULT_ZH_formal_clarification.diff` | `04bca4c6e4bcd69a29f4e711a39cee14f7f0a5a2f7dc1cef07195cdf6142f059` |
| `review_baseline_original.json` | `b53386d546cbda9d536d3197851ee76e0a6dff17f0e34cffc990f9d9a8660592` |
| `review_baseline_revision.diff` | `742ec017b106bdef5034b17b038b855d57a6ac94bfe379c825267b66715bc29e` |

### 10 项轮外绑定

| 路径 | SHA256 |
|---|---|
| `../../RESUME14_20261106.json` | `fea869260f9f3efc0c1772b0f9678d0e285c93fd45559ebb923cb40c262b3776` |
| `../../MIGRATION_20261106.json` | `13b38716825827457996670e9af1a5f9082b372307b1b1183ebf69fb831e0a6c` |
| `../../CONTINUE121_TERNARY_SQUARE_ROOT_AND_ENTROPY_FLOOR_ZH.md` | `4413e6eeb7163bdd2bd4c8f51beb305a6bf31009afb503ef0eb52892417c21d4` |
| `../../CONTINUE122_TERNARY_SQUARE_ROOT_AND_JOINT_LABEL_RATE_ZH.md` | `9d114f08da3e37bdf566231ee2f99207fe8d46cdecc6bb4d56e59d7aceb46bbf` |
| `../../CONTINUE123_TERNARY_SQUARE_ROOT_AND_UNKNOWN_ENTROPY_ZH.md` | `df0ac9334213ade0233bac6f75f952a1e9c9d61b9a1df3cea389337acc1201cf` |
| `../round81_ternary_eight_capacity_chain/positive_note.md` | `b473fd479bc6102defc58123eb2e33e9031d4603e06a60f29556901f1eabf09b` |
| `../round81_ternary_eight_capacity_chain/THEORY.md` | `ba3f8e02ab11dc256b4c603a41d265ee18426164b18cf59b3242dcf1c810ddd7` |
| `../round81_ternary_eight_capacity_chain/COORDINATOR_ACCEPTANCE.md` | `c37b250e4563c282e1f2378a292525e9cbc6e7467118cdae78492766d29527d9` |
| `../round80_full_eight_capacity_chain/THEORY.md` | `afe34e7c3ffdc2a939e2fc4941b8f79a5cb50600a5be98f1afa2d6f240fba868` |
| `../round53_true_merge_guard/THEORY.md` | `1930e81c2fb9d826ceb0a4d682e863f0ce025c17a6791c9b8a968619e8476374` |
