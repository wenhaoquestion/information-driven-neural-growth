# M79 独立非作者复核最终报告（同一次）

**PASS_full_frozen_M79_affirmative。** 对冻结域内每个八原子源和每组三个指定容量，存在一条真实嵌套三层链，使三个原价格均至多 \(100T_8[1+\ln(1/\gamma)]^{1/3}\)。二十组可选不同链。最坏源上的 \(D_3/T_8\) 有匹配的三次根阶。一般六层 G8 仍开放。

本人未参与本轮作者推导。本轮首次且唯一正式非作者复核 1 次。科学阻断 0，作者稿在正式复核中的科学、形式、措辞及排版修正各 0，待修 0。复核报告自校 1 处：首次报告在条件四次根段误称四个出口共用一个细态；本报告改为逐项指明实际细态，作者原证明中四条链均已正确。首次报告保留原字节。核查时 RESUME14 与迁移有效，未见更新暂停或 live STOP。以下记录实际解析核算和字节核对，科学实例评价、枚举、采样、扫描、模拟、训练及外检均为 0。

## 原分母、闭域和前缀构造

- 若 \(H_0=0\)，全纯行按标签分成至多二胞即得 \(U_7=0\)。故可按 \(h=H_0>0\) 归一。有限性保证最小值达到，单调性给 \(p_2\ge\cdots\ge p_7\ge1\)。原相邻证书两端归一风险和至多 \(2T_8=s\)。正权两层区间化保总和，因而单端均可用 \(s\)。M9 的接口与 M78 对有限闭二元域的加权区间化配合，覆盖端点和相同后验。将同一嵌套树二叉化，在各层容量相应的分裂次数截取，所得状态逐层细于原状态。这样可取相邻层只拆一父。所有平坦分母和下界仍量化于原非连续 at-most 状态。
- 记 \(\ell=1+\ln(1/\gamma), B=(2\ell)^{1/3}\)。实际聚合单位质量仍至少为 \(\gamma\)。按其 MAP 粗化，少数坐标的正 KL 项受 \(\ln(1/\gamma)\) 倍错误质量控制，多数坐标贡献至多错误质量，原完整内部熵加回一次。两半相加得 \(R(\mathrm{MAP}(W))\le B^3R(W)\)，包括共有一侧 MAP 与纯输入。因此 \(p_2\le B^3\)。相等的后验和 MAP 平局可在同一有序切口处理。
- 在有序连续块上置 \(g(l,r)=I+\Delta(l,r)\)，以同一 \(I\) 覆盖原内部及共同外部熵。M53 允许增加非负公共基线。将相邻重叠区间乘积不等式逐左端与逐右端相乘，公共因子相消，得到 \(g(1,t)g(l,r)\le g(1,r)g(l,t)\)。取 \(t=l\) 即得单块风险上界 \(I\exp(z_r-z_l)\)。同理扩张区间右端时只乘相应的前缀风险比。合三子时的 \(\pi_{12},\pi_{23}\) 均含同一外部熵，乘积至多 \(I R_{\rm parent}\)。外部不动的单父连续回退链逐步使用实际完整风险。无需除以局部的零熵。
- 两半分别从外端向中心取三档，反向一侧反射次序即可。各半最大前缀比至多 \(B^3\)，故每档实际胞费至多 \(B h\)，共同分区 \(S\) 至多六胞。将切口送往本档末指标，固定半区末端和零号切口，空档不占胞。非空同半区胞的内端扩张至多一档，外端只收缩。跨中线胞的两端均收缩；碰合切口删除。映射相同，原嵌套切口集的包含关系保留。相加得到 \(R(V')\le |V|B R(V)\)，其中原熵也在每个上界内。对于任意非连续 \(W\)，可以先按其实际单位后验排序，两个 MAP 半区各取两档，得到至多四胞祖先，费用 \(\le4B^{3/2}R(W)\)。

## 二十组与实际相邻预算

| 容量 | 主证明中所用相邻证书 |
|---|---|
| 234、235、236、237 | 2/3，按相应分支取用 |
| 245 | 一支用 4/5 |
| 246、247、256、257、267 | 无 |
| 345 | 分支分别用 3/4、2/3 或无 |
| 346、347 | 3/4 |
| 356、357 | 中间支用 2/3 |
| 367、456、457、467、567 | 无 |

以下费除以 \(h\)。表中共二十组，未指定容量可在同一树内补分裂。每个指定层即使原样复用前一分区，也以该层自己的原 \(p_k\) 计价。

1. **直接接细端。** 将同一个相邻证书的两端舍入到 \(S\) 的祖先，再接 \(S\)，同时控制两端及原第六或第七层。只需一个较粗层的组可舍入平坦最优后接 \(S,S\)。对 \(a\ge4\) 令 \(x=p_b/p_c,y=p_a/p_c\)。若 \(y\le B\) 可保持最优 \(a\)。若 \(x\ge\sqrt B\)，最优 \(c\) 的四胞祖先费 \(\le4Bp_b\)，可占 \(a,b\)。余下 \(y>B,\ x<\sqrt B\)，用最优 \(b\) 的四胞祖先于 \(a\)，其费 \(4B^{3/2}p_b<4Bp_a\)，并将 \(b\) 保持至 \(c\)。只有一个 MAP 半区时二胞祖先已足够。
2. **二层配晚端。** 对 \(b\ge4,c\ge6\)，若 \(p_b<p_2/B^2\)，以最优 \(b\) 的 MAP 祖先占二层，\(b\) 可保持到 \(c\)。否则在原最优二父中各保留首档宽 \(\ln B\)，将剩余档二分，先至多四胞、再至多六胞。两级总费分别 \(\le4\max(B,p_2/B)\le4Bp_b,\ 6B\)。另核实特殊源类 \(p_2\le B^2\) 的六层结论。若 \(p_3\le B\)，原 2/3 证书后全程保持三层。否则保持最优二层到三层，随后每父切两档，总费至多 \(4\sqrt{p_2}\le4B\)。
3. **235、345。** 写 \(u=p_3,v=p_4,m=p_5\)。235 的两端 \(u\le Bm\) 和 \(u\ge B^2m\) 分别复用实际第三层、复用最优五层的 MAP 祖先。中间从确实只拆 \(G\) 的 2/3 证书保留另一父 \(J\)，其费至多 \(su\)。置 \(\alpha=2sBm\)；\(G\) 首档与余档各付至多 \(\max(\alpha,sB^3/\alpha)\)，将余档再切开即三档各付至多 \(\alpha\)。\(J\) 两个细档分别 \(\le\sqrt{su}\le sBm\)。235 的二、三、五层同父相容。345 的低 \(v\) 分支使用 3/4 原边，低价五层的高 \(u\) 分支使用其 MAP 祖先和祖先内部一次真对合并。在余支 \(Bm<v\le u<B^2m\) 中，三层先粗分 \(G\)，四层只细分 \(J\)，五层才细分 \(G\)。四层有 \(\alpha\le2sBv,\ sB^3/\alpha=B^2/(2m)\le Bv\)，所以三、四、五层分别不超过 \(5sBu,6sBv,8sBm\)。
4. **245。** 记 \(p=p_2,v=p_4,m=p_5\)。当 \(m\ge p/B^2\)，每父二档合计 \(\le4\sqrt p\le4Bm\)，可付四、五层。当 \(v\le p/B^2\)，真实 4/5 的四层单位构成 MAP 祖先，费 \(\le s Bp\)。其余 \(m<p/B^2<v\)。若 \(v\le Bm\)，把最优二区间与四区间的切口取并得到至多五单位，费 \(I\le v\)。若恰五单位，同一父内取连续三子，择一对的完整回退费 \(\le\sqrt{Ip}\le Bv\)。若 \(v>Bm\)，保最优五层，以其 MAP 祖先收于 \(Bp\) 内，祖先内一次回退至多 \(B^{3/2}m\le Bv\)。各支用同一实际中层。
5. **234 的五单位与换祖先。** 写 \(u=p_3,m=p_4,p=p_2\)。低 \(u\) 时复用 2/3。\(u>Bm\) 且 \(p\le B^2m^2\) 时，在原 2/3 二父每父置两档，只拆原证书所拆父即可先到三层；四层完整费至多 \(4\sqrt{sp}\le4sBm\)。剩下 \(p>B^2m^2\)。共同细化 \(W=X_2\vee Q_4\) 的四或五单位费 \(I\le m\)。\(1+4\) 用单父链得四层 \(I^{2/3}(sp)^{1/3}\)、三层 \(I^{1/3}(sp)^{2/3}\)，各在相应 \(sBm,sBu\) 内。\(1+3\) 的真对根号界足够；\(2+2\) 先合回原证书未拆父，其余单位保留，三层费至多 \(su+m\)。
   
   \(2+3\) 时反射排序后 \(W=A,B_0\mid C,D,E\)，原最优 \(Q_4=A\mid B_0C\mid D\mid E\)。若 \(\min(\pi_{CD},\pi_{DE})\le sBm\)，执行这一次真实合并，四层变成 \(2+2\)；再合回原未拆父，总费 \(\le su+sBm\)。若两对都贵，\(\pi_{CD}\pi_{DE}\le Isp\) 给 \(\pi_{DE}\le p/B\le B^2\le Bu\)。改走 \(Q_4\) 的有序 MAP 二胞祖先，费 \(B^3m<Bp\)，仅一父时可补一刀。若 \(1+3\)，一真对足付三层。若 \(2+2\)，\(D,E\) 恰在同一右父，三层从 \(Q_4\) 合 \(DE\) 的全费准确为 \(\pi_{DE}+(m-I)\)：两个比较状态的差仅是 \(B_0,C\) 的新增合并。此分支从新的二胞祖先一路到 \(Q_4\)，没有沿用旧证书的祖先费用。
6. **356、357 的共享四层链。** \(u\le B\) 或 \(u>B^2m\) 分别保持最优三层、用五层的 MAP 祖先再保持五层。中间 \(B<u\le B^2m\)，在同一条真实 2/3 的两父用正平移基准 \(s\)，原单列归一费为 1。两父前缀最高比各至多 \(1+p_2\le2B^3,\ 1+u\le2u\)。保留 \(\ln(2B)\) 的第一档，只切余档为二。两父细档各 \(\le2sB\)，粗第二档分别 \(\le sB^2,\ su/B\)。依次取 \(G\) 粗及未拆 \(J\)、\(G\) 细及 \(J\) 粗、两父均细，然后原样保持。这四个状态的总费分别 \(\le4sBu,9sBm,12sB,12sB\)，每层仍以原 \(p_k\) 作分母。公共平移仅用在上界中。全部分支可统一用 \(32sB=64\cdot2^{1/3}T_8\beta<100T_8\beta\)。

## 附录的额外命题和限制

- 正向附录的父内顺序是各父的真实步骤按 \(r/(n_g-1)\) 并排，父内先后保持。两个父总步数为 6 时，用两项向下取整之和下界得前三次用过的最大比例 \(\le1/3,1/2,2/3\)。只有一父时为 \(j/7\)。单单位父不动，局部零熵时先同纯标签合并。对各父实际费用用 Hölder 合计可用同一比例。故 267 另可从 \(U_2\le\beta^2U_6\) 或一条实际 6/7 支付；567 可从 \(U_6\le\beta U_7\) 的实际 5/6 或同一 MAP 两父时序支付。固定六档路线也核过：同半相邻两档费用至多 \(\sigma^2h,\ \sigma=B\)。高 \(U_5\) 时四条同半边至少一条未被三层切断。低 \(U_5\) 时舍入五层保证至少一条廉宏边；若两整半都贵，廉三层必有含 34 的跨半中胞。外边或中缝廉可走 \(12|34|56\)，内边 23 或 45 的出口仍需相应三单位并的条件。该路线的 \(24\beta\) 上界只用于明列出口。全源的 356、357 另由两父不同精度的构造完成。
- 障碍附录的另一套 235、245、345 记号取 \(B=\beta\)，相应保留半区系数 \(2\ell\)；逐支也可得附录所列 \(8s\beta,4s\beta,8s\beta\)。其六块四次根上界要求式 (5) 的四份真实形状证书。取 \(I=\sum F(i)\)、\(K=2s\ell^{1/4}\)。若前三出口皆失败，则 \(sU_4>KU_5\)，且 \(g(345)g(456)\le g(45)g(3456)\)，推出 \(g(3456)/I>(K/s)^4\)。第三块偏右时与同 MAP 界 \(2\ell\) 矛盾；偏左且第四出口也失败时，\(g(13)/I>(K/s)^5\) 又与同 MAP 界矛盾。第四出口的粗层 \(123|456\) 用坐标最大值所在两块及二元齐次性得 \(F(123)\le3\max(F(12),F(13),F(23))\)。第一出口经 \(X_4\) 到五胞 \(1|2|34|5|6\)。第二、第三出口分别经 \(1|2|345|6\)、\(1|2|3|456\) 到 \(V_5=1|2|3|45|6\)；第四出口经 \(Y_4\) 也到 \(V_5\)。四条实际链各付本支的细态，给条件界 \(8s\ell^{1/4}\)。
- 双侧源的 \(Z\to3,\ v=w/Z,\ J=\ln L,\ w=\exp(-L^4J)\)。两条竞逐最小质量的真行分别为 \(v(LJ+L^{-2})\) 和 \(v(LJ+1)\)，充分大时第二类严格最轻，其他六行相对更重。逐行赔率依类型递增并在三条 6 上并列。原内部熵中第三行和各条 6 各贡献 \((1+o(1))vJ\)，故 \(H_0\sim4vJ,\ \ell\sim L^4J\)。由小坐标乘对数比的一阶展开，以 \(vJ\) 为单位，12、13、26、23、24 的首项依次为 \(L^2/2,L^5J/2,L^5J,2L\ln2,L^2J\)；34、35、36、45、46、56 的首项依次为 \(L,L^2,L^4,1,L^2,L\)。额外的 6 副本仅改变右端大坐标的常数倍。
- 原分母的下界分别由 \(\{1,3,6\},\{1,2,4,6\},\{1,2,3,5,6\}\) 中的碰撞及原 \(H_0\) 给出，允许任意非连续竞争者。两条文中展示的真实链给匹配上界，且 \(X_2\preceq V_5\)，覆盖全部十五个独立容量对。于是 \(T_8\asymp1\)。任一 \(P_2\ne X_2\) 在粗层支付 \(\gtrsim LJ\)。若二层是 \(X_2\) 且四层价小于足够小的常数倍 \(L\)，12、35、36、46 必分别分开，右父的两胞只能是 \(34|56\)，所有 6 均归 56。第五层至多拆一胞，必留 34 或 56，价格 \(\gtrsim L\)。上界在 \(X_4\) 后拆 34 得到。故 \(t_{245}/T_8\asymp L\asymp(\ell/\ln\ell)^{1/4}\)。附录末尾的单侧单项式上限仅约束指定的门：\(A_4-A_3\ge2r,\ f_{36}\ge u_5+4r,\ A_3-A_1\ge5r\) 给 \(B_6-A_1\ge u_5+9r\)。这支持其规范化的 \(1/9\) 边界。
- 配套最坏阶由 M59 原低价二层强迫及其所有四层细化直接给出。该源真实 \(\gamma=e^{-L}\)、五条原边 \(T_8\le4\)，任意原二层及其四层细化至少一端需付 \(L^{1/3}/16\)。故 \(D_3/T_8\ge t_{234}/T_8\ge L^{1/3}/64\)。M78 的质量对数和价量级亦与上界相容。二十组证书不要求拼成同一六层链；实际网络质量、取得原最优、读源精度、路由、存储与总成本均另列。

## 稳定版本与首稿记录

三个实际首稿、发展前件和最终件均已核对。障碍附录加入 345 的系统统一差异在本轮原目录用 BSD diff 的原文件名和原时间头逐字重建。正向附录增强 356/357 的第一次差异实际落点对应现存的 kernel_before_equation_labels.md，第二次差异从该字节串到 kernel_note.md。两份都用原记录的文件头和 difflib 的布局复现。成本台账的第四份差异也与实际前后字节相符。各自的正式前增补两项、公式编号修正一项、成本记录更新一项均与正式复核计数分开。首份基线原/现映射一致，revision_log 为空。以下摘要以文件实际字节计算，22 项当前件与 22 个保真副本逐一等字节。16 项来源中有 3 项已在本轮表内，下表另列 13 项轮外来源，只核使用的接口和版本。

### 45 项本地绑定

| 路径 | SHA256 |
|---|---|
| `QUESTION.md` | `e9d1b3f24c36bcdbaea067bd67054a690d701a57d19e481c09a92e488393b8a4` |
| `DISPATCH.json` | `63c8de94555e1356caff2611f10a33b80dd65a9c11fd16188ec720da4bd67c7a` |
| `DISPATCH_MESSAGE.md` | `2b2d27f5d75cd1a8d855097ad9e77ee94827a9b1cf56308a36484cd752bd42f9` |
| `THEORY.md` | `1e15f698a26dc46b4475bbcd8ff85404a4261564c7f164f50fd9ce3fbf9da6ac` |
| `construction_note.md` | `1f90e7086924b2c805fa297f9a4b0c7b95699f8a6f7e88db24740c14e229bc41` |
| `kernel_note.md` | `76770dcee3448ad612506e3309a2b9454a1f31ba9ca27af8c772b067c3f70a1b` |
| `obstruction_note.md` | `6fa55dd538bba47ba43cb219d12408ce2cf2fa7aa30464e88d36d06ff3598c94` |
| `RESULT_ZH.md` | `eb0598605e4b8fbfe78a8681a04a8dfcdf07e7856374ef25dceedc01a8fffede` |
| `FAILED.md` | `7851d282338c8ee82da65a7b7ab2180f93c609ca583ea2582dedc9498860279a` |
| `COSTS.md` | `3ec6b5af1f8d081aaff820e0fb0e46b033608136e83acec8da71f9e463c1a29f` |
| `SOURCE_BINDINGS.json` | `c75a949bb70413fad227a3c9456d26be6a3ecf9d531827da87fafdb97b24cddf` |
| `THEORY_first_draft.md` | `335e3876062acd058ae00c915f33adbddbd3d9af551ab1f974adf67591793d18` |
| `kernel_first_draft.md` | `1b25266f43d82ecad6bfa75ce3092cc002b70160e8199ce38f5f854718b896e9` |
| `obstruction_first_draft.md` | `38b29bf2246136cf4003710c42fc97ec43f8b0d1788365ed6d5975393c41ac03` |
| `kernel_before_full_356_357.md` | `961377d7db7d38ebcfeeabb2e25d25864bef315b29e1f29c9118253e31b65355` |
| `kernel_full_356_357.diff` | `d738e22b3aa758a07249c43cc87eb0f1c936d2709537efc4f851b4121cde80cf` |
| `kernel_before_equation_labels.md` | `84507c3987a5a4feb4c1801d5eaef2eb3e63188865f0fa91cf29ce1b69420cc9` |
| `kernel_equation_labels.diff` | `7a7c792c595a7b84483f35471093ee522acc7224522b302e26744b5a0e56a069` |
| `obstruction_before_345.md` | `5cb3d00b709358f2f6c282e8bb1fdd6b2b1473e9d605a391657ae750c2b01e95` |
| `obstruction_add_345.diff` | `f82c0a50b0697fdd28a16714fda232a0e1cc65052bbcbc47d8f10f8fa0e449dd` |
| `costs_before_diff_replay_note.md` | `6c31f6cf578cbdefbb09a53d5805d81240b7b99b57fb29baa90908289b4823ec` |
| `costs_diff_replay_note.diff` | `433f493a99a60b944674b5b26b8ec6e59e35c86a295796d8ccbd1297af541d98` |
| `original_baseline/QUESTION.md` | `e9d1b3f24c36bcdbaea067bd67054a690d701a57d19e481c09a92e488393b8a4` |
| `original_baseline/DISPATCH.json` | `63c8de94555e1356caff2611f10a33b80dd65a9c11fd16188ec720da4bd67c7a` |
| `original_baseline/DISPATCH_MESSAGE.md` | `2b2d27f5d75cd1a8d855097ad9e77ee94827a9b1cf56308a36484cd752bd42f9` |
| `original_baseline/THEORY.md` | `1e15f698a26dc46b4475bbcd8ff85404a4261564c7f164f50fd9ce3fbf9da6ac` |
| `original_baseline/construction_note.md` | `1f90e7086924b2c805fa297f9a4b0c7b95699f8a6f7e88db24740c14e229bc41` |
| `original_baseline/kernel_note.md` | `76770dcee3448ad612506e3309a2b9454a1f31ba9ca27af8c772b067c3f70a1b` |
| `original_baseline/obstruction_note.md` | `6fa55dd538bba47ba43cb219d12408ce2cf2fa7aa30464e88d36d06ff3598c94` |
| `original_baseline/RESULT_ZH.md` | `eb0598605e4b8fbfe78a8681a04a8dfcdf07e7856374ef25dceedc01a8fffede` |
| `original_baseline/FAILED.md` | `7851d282338c8ee82da65a7b7ab2180f93c609ca583ea2582dedc9498860279a` |
| `original_baseline/COSTS.md` | `3ec6b5af1f8d081aaff820e0fb0e46b033608136e83acec8da71f9e463c1a29f` |
| `original_baseline/SOURCE_BINDINGS.json` | `c75a949bb70413fad227a3c9456d26be6a3ecf9d531827da87fafdb97b24cddf` |
| `original_baseline/THEORY_first_draft.md` | `335e3876062acd058ae00c915f33adbddbd3d9af551ab1f974adf67591793d18` |
| `original_baseline/kernel_first_draft.md` | `1b25266f43d82ecad6bfa75ce3092cc002b70160e8199ce38f5f854718b896e9` |
| `original_baseline/obstruction_first_draft.md` | `38b29bf2246136cf4003710c42fc97ec43f8b0d1788365ed6d5975393c41ac03` |
| `original_baseline/kernel_before_full_356_357.md` | `961377d7db7d38ebcfeeabb2e25d25864bef315b29e1f29c9118253e31b65355` |
| `original_baseline/kernel_full_356_357.diff` | `d738e22b3aa758a07249c43cc87eb0f1c936d2709537efc4f851b4121cde80cf` |
| `original_baseline/kernel_before_equation_labels.md` | `84507c3987a5a4feb4c1801d5eaef2eb3e63188865f0fa91cf29ce1b69420cc9` |
| `original_baseline/kernel_equation_labels.diff` | `7a7c792c595a7b84483f35471093ee522acc7224522b302e26744b5a0e56a069` |
| `original_baseline/obstruction_before_345.md` | `5cb3d00b709358f2f6c282e8bb1fdd6b2b1473e9d605a391657ae750c2b01e95` |
| `original_baseline/obstruction_add_345.diff` | `f82c0a50b0697fdd28a16714fda232a0e1cc65052bbcbc47d8f10f8fa0e449dd` |
| `original_baseline/costs_before_diff_replay_note.md` | `6c31f6cf578cbdefbb09a53d5805d81240b7b99b57fb29baa90908289b4823ec` |
| `original_baseline/costs_diff_replay_note.diff` | `433f493a99a60b944674b5b26b8ec6e59e35c86a295796d8ccbd1297af541d98` |
| `review_baseline.json` | `06f35b3ee0356fe8eae45d7d1ff306f31519a9e1e208323700a47067e8489b80` |

### 13 项轮外绑定

| 路径 | SHA256 |
|---|---|
| `../../RESUME14_20261106.json` | `fea869260f9f3efc0c1772b0f9678d0e285c93fd45559ebb923cb40c262b3776` |
| `../../MIGRATION_20261106.json` | `13b38716825827457996670e9af1a5f9082b372307b1b1183ebf69fb831e0a6c` |
| `../../CONTINUE115_THREE_CAPACITY_BUDGET_AND_RATIONAL_PLANNING_ZH.md` | `5716eb3e5512bd63101cfef61b45171728451aca2f79195b16ca38e8343f9060` |
| `../round9_adjacent_composition/interval_witness.md` | `ce47110fad6e4dfb3410ec008fa7da73845b6896a46cd9a5ec1c07cad921b876` |
| `../round37_direct_seven_tail/THEORY.md` | `c69ffb7c1ecc93185802cdd4258a8a77e858f2b92b582dec816020671ce4bfac` |
| `../round53_true_merge_guard/THEORY.md` | `1930e81c2fb9d826ceb0a4d682e863f0ce025c17a6791c9b8a968619e8476374` |
| `../round54_global_eight_atom/THEORY.md` | `6d7acbbd8202b570870877d117e5ad86214001fa2b623350300bcefc9e234979` |
| `../round59_global_range_obstruction/THEORY.md` | `e2002c9f8ce2b5e9868ef658be3b2160d500182e97ad62e4ff2530f3b39837f5` |
| `../round59_global_range_obstruction/COORDINATOR_ACCEPTANCE.json` | `47a5728adcd6ecd3c96d9e79a3ac3c88d791e2a5d9d36d8ab55f275a4ba4f403` |
| `../round78_all_capacity_pair_prices/THEORY.md` | `bbc9d3a940b8f853fc9f37887ef31112029ac7addd29814501e1f5d0721f7a03` |
| `../round78_all_capacity_pair_prices/kernel_note.md` | `0acd5a444ae3f902ea05bec24449f4a56a528b887f145e8055a506ec53525bae` |
| `../round78_all_capacity_pair_prices/COORDINATOR_ACCEPTANCE.json` | `8ff9dec1eaf24c8cee29a9d17dd0f92535cb25bffccfc574c9257c2b5ac4aeac` |
| `../round4_total_upper/RESULT_ZH.md` | `be59bf78a5d3231fa7a72160cdf46a3597d8d07d2a2b22faf6a28e4fd2a7bc8d` |
