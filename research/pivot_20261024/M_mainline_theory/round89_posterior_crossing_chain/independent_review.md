# M89 唯一正式非作者复核意见

**PASS — pass_strict_partial_M89。** 本轮的成对真实后验能量比较、同链价格化简、固定终态末刀、支持敏感几何子域，以及固定端态的后验分离下界均通过。主稿明确子域内 \(\Xi_N\le64T_NB\) 与同一原链 \(\tau_N\le64T_NB\) 成立；整个冻结余域的 \(\Xi_N\) 正反端、原 \(\tau_N\) 正反端及余域非空仍开放。

本人未参与 M89 作者推导。本轮正式非作者复核首次且唯一一次。科学阻断、科学修正、形式修正、措辞修正、排版修正、待修均为 0。首次报告与最终独立副本使用相同字节。作者预基线范围措辞澄清 1 项、公式显示修正 3 处单独保留；它们不属于本次正式修正，历史改前稿中的三处未闭公式未被篡改。

已先读 QUESTION、DISPATCH，再核 CONTINUE139/140 与 M88 接收及精确余域。RESUME14、迁移授权的版本匹配；开始和交付前 live STOP 均不存在，未见更新暂停。仅作解析及文本存证；科学数值、实例风险评价、交叉块程序枚举、扫描、采样、模拟、训练、外检、安装、付费和上传均为零。没有另派复核者、操作其他聊天或修改作者稿、冻结物及全局控制。

## 原完整基线与实际前缀

所有原最优在有限确定性原指标分区集上可达，允许先补细端再补粗端，保持嵌套及原风险上界。交叉块是非空原行交集，质量正且至少 \(\gamma\)；每个饱和四端父内至多七块。全部候选只在该父内并组完整块。

\(H>0\) 来自冻结域：若原行均纯，按至多四个标签分组就有 \(U_{N-1}=0\)。所有原分母正且至少 \(H\)。令 \(I=R(W)\)，细化单调性给
\[
 H\le I\le R(D_7)\le t_6z<TBH.
\]
精确风险恒等式是 \(R(Q)=I+\Delta(Q;W)\)，每个候选状态都把同一个完整 \(I\) 加回。真实父均值包含各正质量子块的支持，因此实际 KL 有限；未将 \(I\) 替代成原 \(H\)，也未在后继状态重置它。

\(v<Bn\) 使任何合法六胞细化都有 \(R(Q_6)\le t_4v<TBn\)。这只支付六层的原 \(n\)，没有误称六层已按 \(H\) 结清。给定七层状态，可在同父内并回到至多六胞，再并回至多五胞；每个四端父保持非空，因此只要总胞数超过四就有合法对。反向读出时是同一原分裂树。四端到至多六胞目标最多增加两胞，故中间五层可实现。\(v<B^2H\le Bm\) 支付这个重选五层。

M88 的同一四端单位祖先给二、三层风险
\(2B^2t_4v+24U_j\le26TB\,U_j\)，原四端本身付 \(t_4v\)。这些祖先确以 \(E_4\) 为细化端，后续各证书可与它们接成一条树；没有把原 \(E_5\) 识别为独立五端或重选后的五层。

## 成对真实 Jensen 能量的两向比较

独立核算了左向界，不能仅由熵超加性推出它。固定 \(s=a+b\) 与 \(c\) 后，质量为 \(s,c\) 的加权 Jensen–Shannon 函数对两端后验联合凸。把第一端后验按 \(a/s,b/s\) 混合，随后用齐次性，恰得到
\[
 J(A\cup B,C)
 \le J\!\left(A,\frac{a}{s}C\right)
    +J\!\left(B,\frac{b}{s}C\right).
\]
保持两端后验不变，对 \(t>0\) 的质量缩放求导，
\[
 \frac{d}{dt}J(A,tC)
 =m_C D_{\rm KL}(p_C\Vert p_{A+tC})\ge0.
\]
零质量端取连续值，含零坐标时也不需有限的零点导数。因此右侧不超过 \(J(A,C)+J(B,C)\)。逐块加入、展开每次真实新增费用，给
\[
 \Delta_G\le\sum_{\{A,C\}\subset G}J(A,C).
\]
缩放只属于证明向量不等式，实际候选没有缩放、复制或分流任何原行。

反向用齐次熵超加性：
\[
 \sum_{\{A,C\}\subset G}F(A\cup C)
 \le F\!\left((r-1)\sum_{C\subset G}x_C\right)
 =(r-1)F(G).
\]
每个单块费出现 \(r-1\) 次，减去后得成对费总和 \(\le(r-1)\Delta_G\)。这同样只是质量向量比较，不是假装重叠对子组成实际分区。\(r=1\) 时各增量均为零；相同后验的不同指标也给零增量。

由于每父最多七块，同一 \(Q\) 上
\[
 \Delta(Q)\le\mathcal E(Q)\le6\Delta(Q),\qquad
 R(Q)\le I+\mathcal E(Q)\le6R(Q).
\]
后一式保留非负 \(I\)。对每条允许端态和相容链先逐项比较、取最大，再在相同候选全集取最小，确得
\(\Xi_N\le\Xi_N^{\rm pair}\le6\Xi_N\)。没有分别最小化各容量后拼接。对两簇 \(A,C\) 的跨簇原块双和上界也可分别在两端反复应用同一展开，方向正确。

## 固定终态、末刀与 \(\Lambda_N\)

恰八胞的固定 \(S\) 分布在四个原父中，必有同父合法对。并回费用最小的一对达到 \(R(S)+j(S)\)。任何至多七胞祖先都至少并进一对；先并该对再继续并组，费用不降，故不能低于这个值。即使祖先闲置多个容量仍成立。若 \(S\) 已至多七胞，保持即最优，\(j(S)=0\)。

\(N\ge9\) 时，对原 \(\Xi_N\) 链取其实际 \(Q_8=S\)，上述精确祖先界给 \(\Lambda_N\le\Xi_N\)。反向取 \(\Lambda_N\) 的最优终态及最廉价七层祖先，继续同父并回六层，由 \(t_4v<TBn\) 自动支付，给
\[
 \Lambda_N\le\Xi_N\le\max\{TB,\Lambda_N\}.
\]
\(N=8\) 单独取至多七胞状态的 \(R(S)/z\)，用同样六层祖先构造得到对应夹逼，完全没有八层或 \(H\) 终点条件。故仅对阈值常数 \(C\ge1\)，两种价格的 \(\le CTB\) 判断等价；没有证明或宣称价格恒等。

若八端有 \(a\) 个活跃父，第 \(i\) 父有 \(r_i\ge2\) 个子胞、局部并回费 \(G_i\)，对子超加比较给
\[
 \binom{r_i}{2}j(S)\le
 \sum_{\alpha<\beta}J(C_\alpha,C_\beta)
 \le(r_i-1)G_i.
\]
于是 \(G_i\ge r_i j(S)/2\)。活跃父子胞数和恰为 \(4+a\)，其余单胞父的 \(G_i=0\)，所以
\(j(S)\le2[R(E_4)-R(S)]/(4+a)\)。
四父各二胞与 \(3,2,2,1\) 的系数分别是 \(1/4\)、\(2/7\)，均针对同一实际终态。它没有把 \(R(E_4)-R(S)\) 换成 \(v-m\) 或 \(t_4(v-m)\)。

## 支持激活费与真实中心证书

对每簇的坐标 Jensen 分解，各坐标项非负。指定父色 \(c\) 的项至多
\(-M_Gq_G(c)\ln q_G(c)\le d_G\)，不要求各交叉块的 MAP 都是 \(c\)。对非主坐标的正最小值 \(l\)、正最大值 \(h\)，真实均值至少 \(a_{Gj}l\)，故
\[
 \Delta_G\le d_G+
 \sum_{j\ne c}d_{Gj}\,[\ln\kappa_{Gj}+\ln(1/a_{Gj})].
\]
全零坐标直接取零，不定义虚假商。支持激活质量是真实块质量比例，零坐标没有被概率地板替代。簇对原父的非主量仅作重新分组，因而总和由原 \(D_4\le2t_4v/B<2TBH\) 支付。正向补稿的 KL 方差分解和 \(\chi^2\) 上界也正确，前提是参考支持包含各块支持；无 \(\infty-\infty\)。

在 \(\kappa\le2\)、支持费 \(\le TBH\) 时，八端损失由 \([2(1+\ln2)+1]TBH\) 支付。基线 \(I\) 另加回。此界只付八层，恰八胞时仍需同父末刀费用条件；主稿、结果和失败说明都保留了这一要求。成对能量小的 \(N=8\) 七端证书及 \(N\ge9\) 八端加廉价末刀证书分别给所列 \(2TBz\)、\(3TBz\) 等完整费用，64 足够覆盖早层。

关于未拆最小父的参考中心，已核 M87/M86 接收范围：每个允许饱和 \(D_7\) 中 \(a\) 唯一单代表，这里的 \(M_a\) 是原 MAP 类质量。对该实际七端胞 \(A_*\) 及四端 \(a\) 父，有
\[
 M_*\ge M_a-2t_6z,\qquad
 g\le M_a+2t_4v.
\]
由冻结 \(M_a>ne^B,\ B>53T\)，有 \(M_a>16t_4v,\ M_a>8Tn\)，因此 \(g/M_*\le2\)。非主量 \(d_*\le t_6z\) 及同一大胞对数下界给
\[
 F(A_*)\ge\Phi(M_*/4,d_*)
 \ge d_*\ln\frac{M_a}{8t_6z}>\frac B2d_*,
 \qquad d_*\le2t_6z/B.
\]
\(d_*=0\) 直接处理；\(r_a>1/2\) 使主参考坐标为正。

若所有 \(V_a\) 交叉块在非主坐标满足
\(p_C(j)\le\kappa_0r_j\)，则零参考坐标也被迫全零，KL 支持合法。令 \(\epsilon=1-r_a\)。主项每单位质量至多 \(2\epsilon\)，非主项总量至多
\(\kappa_0g\epsilon\ln\kappa_0\)。参考中心方差分解于是给
\[
 \Delta(V_a;W)\le
 4(\kappa_0\ln\kappa_0+2)t_6z/B
 <4(\kappa_0\ln\kappa_0+2)TH.
\]
纯参考中心时所有相关块纯 \(a\)，损失为零。条件不要求块来自同一个七端指标，未拆父仍是原 \(V_a\) 整父。

保留 \(V_a\)，其余三个父各至多两簇，总胞数至多七。按固定次序做这三个父的分裂，依次成为五、六、七层；少于三刀时保持。正向补稿完整常数为
\[
 C_0=1+2(1+\ln\kappa)+K+
       4(\kappa_0\ln\kappa_0+2).
\]
首项支付 \(I\)，不是将其改作零。六层仍由细化单调性付原 \(n\)，七层用 \(z\ge H\)，需要八层时保持。显式 \(\kappa,\kappa_0\le2,\ K\le1\) 给
\(C_0\le12+10\ln2<22\)；主稿较粗的 \(<20TBH\) 结算亦成立，故全链统一 64 足够。没有从原余域自动推出这些后验支配或支持条件。

## 真实后验分离下界与范围

自然对数 Pinsker 给 \(D(p\Vert r)\ge\frac12\|p-r\|_1^2\)，可由 log-sum 降至二元并用二阶导数 \(\ge4\) 积分得到。代入两个正质量块的真实混合中心并加权，有
\[
 J(A,C)\ge\frac{m_Am_C}{2(m_A+m_C)}
                  \|p_A-p_C\|_1^2.
\]
闭单纯形边界合法，真实混合中心不会丢失正支持。

固定端态中，若所选父内分离团总块数超过容量 \(k\)，至少一对所选块被并在同一输出胞，嵌套损失分解使总损失支配该对 \(J\)。多碰撞加强也成立：每个输出胞的 \(t\) 个所选块可组成 \(\lfloor t/2\rfloor\) 个不交对，总数至少 \(\lceil(r-k)/2\rceil\)。若各块质量至少 \(\mu\)、父内真实后验距离至少 \(\varepsilon\)，每对贡献至少 \(\mu\varepsilon^2/4\)。把这些对及其他单块作为真实中间细化，得到
\[
 R(Q)\ge I+
 \frac{\mu\varepsilon^2}{4}
           \left\lceil\frac{r-k}{2}\right\rceil .
\]
对子不跨父，不重复块；完整 \(I\) 仍加回。这对固定端态的全部父内并组有效，不能直接越过外层允许端态最小化。稿件没有真实族核实全称余域、原分母和全部相邻价格，故没有达到接口否定，更不否定允许拆块或另取祖先的原全链。

所有肯定证书在 \(N=8\) 按真实 \(z\) 支付第七层；在 \(N\ge9\) 则第八层按 \(H\)，保持至 \(N-1\) 用各自原 \(U_k\ge H\) 支付。空分裂、闲置容量、后验相同、零坐标、MAP 并列和所列条件等号均有合法处理。范围与摘要、失败说明、成本台账一致。

## 实物与版本核验

完整读取本轮冻结输入、主稿、两作者稿、结果、失败、成本、三份真实首稿和 positive 实际改前完整稿。三份首稿到首次完整稿的 development diff，以及一次预基线措辞／显示差异均用对应真实字节和原头重建，精确相同。改前的三处关闭符遗漏仍在历史实物中，当前稿已补齐；正文不等式没有被该修订改变。

18 当前原件与基线 current/original 摘要逐项匹配，18 份 original_baseline 副本逐字节相同且 inode 独立。基线自身匹配派发 SHA256。14 项来源全部匹配，3 本地冻结输入计入本地表，11 轮外来源单列。旧 M88/M87/M86 只按已接收的祖先、原量界及全称残余使用，不另作旧轮正式复核。

最优端态、分簇、末刀及有限最小值都只用于解析存在性，没有运行最多 28 块的组合搜索。源读取、解析评价与拒绝、精度、存储、日志及消息路由实际发生并保留成本，不宣称免费求解或多项式部署保证。数学终审、外部原创性和真实网络质量、规模、总成本义务未被本证明支付。

## 37 项本地实物

| 路径 | 摘要 |
|---|---|
| `COSTS.md` | `dcb368429a0c88e13bffe43795b5eda6525d5075cd5d607493f13c87dcbbf381` |
| `DISPATCH.json` | `c586ba8d57d867928551c705f966fc1138cfbf83d65c6e009113e3a0ca174e96` |
| `DISPATCH_MESSAGE.md` | `8d3e48a9fed839bdd72576b88d236d23bcd4e9c4a9d7c58f6df6945bfb5468d4` |
| `FAILED.md` | `65e0eddc05440e72e7f6040068e4ed2058bd5d9b4fdba1630514f0a534cef1b7` |
| `QUESTION.md` | `2c6a8ac1f9db8d0a59afbd1c26a6ea8fc0265fd2cc6defb9db315592e5067406` |
| `RESULT_ZH.md` | `5b7339d8a84769cb955bce7c433306ab7aca24997a97619e1322c806af7e9bf5` |
| `SOURCE_BINDINGS.json` | `c27b59496e09f9c21f9047b436e6e8c636b2eba273151f236baa530e4a352948` |
| `THEORY.md` | `0694cb1573ec5f7de39722607d3b6ba9b7b95f8a7a83451b9d5102c4982c2dd2` |
| `THEORY_first_draft.md` | `01747723f7855718a1832529a9d5bb168e838f3dc1a769e573a1fffb4b322e60` |
| `development_THEORY.diff` | `337655e6a51e2be529591cedd7d29d99afff1612008542211fda154d5893367f` |
| `development_obstruction_note.diff` | `a8368acf7afb70f721eb78722ae0623e6f26d58a5eda7ce9f21d8e0b4ec58bc3` |
| `development_positive_first_full.diff` | `d6126a5dbc59b34b6425911f43f77e86981fc7d0a06c8e61cfe05f9446f12782` |
| `obstruction_first_draft.md` | `250a9dd218302f83df1986225496178c9cce96ddfc38c50e74d4322de58a7094` |
| `obstruction_note.md` | `8bf55ae8860944a3f93c2370e8692fe2520dcee9b73f863e77cdffae1ff812a3` |
| `positive_before_display_scope.md` | `81a3bdb4d409cdacf64904228c7923fc58fb7ef340addf32cc85216a6c3bc3e8` |
| `positive_display_scope.diff` | `dcee0325ba32da0b9266aa093e9c1995ce43d74c3bc2bf56f726ccc5fd114445` |
| `positive_first_draft.md` | `82afb9866ed9e5a5ba1db58781efce2ed3f029393012b8e3d0e5606845b0a68f` |
| `positive_note.md` | `dedf52ab0f41e0538076d437da7e6776c906ecd7f1e912ae7c795622853c0084` |
| `original_baseline/COSTS.md` | `dcb368429a0c88e13bffe43795b5eda6525d5075cd5d607493f13c87dcbbf381` |
| `original_baseline/DISPATCH.json` | `c586ba8d57d867928551c705f966fc1138cfbf83d65c6e009113e3a0ca174e96` |
| `original_baseline/DISPATCH_MESSAGE.md` | `8d3e48a9fed839bdd72576b88d236d23bcd4e9c4a9d7c58f6df6945bfb5468d4` |
| `original_baseline/FAILED.md` | `65e0eddc05440e72e7f6040068e4ed2058bd5d9b4fdba1630514f0a534cef1b7` |
| `original_baseline/QUESTION.md` | `2c6a8ac1f9db8d0a59afbd1c26a6ea8fc0265fd2cc6defb9db315592e5067406` |
| `original_baseline/RESULT_ZH.md` | `5b7339d8a84769cb955bce7c433306ab7aca24997a97619e1322c806af7e9bf5` |
| `original_baseline/SOURCE_BINDINGS.json` | `c27b59496e09f9c21f9047b436e6e8c636b2eba273151f236baa530e4a352948` |
| `original_baseline/THEORY.md` | `0694cb1573ec5f7de39722607d3b6ba9b7b95f8a7a83451b9d5102c4982c2dd2` |
| `original_baseline/THEORY_first_draft.md` | `01747723f7855718a1832529a9d5bb168e838f3dc1a769e573a1fffb4b322e60` |
| `original_baseline/development_THEORY.diff` | `337655e6a51e2be529591cedd7d29d99afff1612008542211fda154d5893367f` |
| `original_baseline/development_obstruction_note.diff` | `a8368acf7afb70f721eb78722ae0623e6f26d58a5eda7ce9f21d8e0b4ec58bc3` |
| `original_baseline/development_positive_first_full.diff` | `d6126a5dbc59b34b6425911f43f77e86981fc7d0a06c8e61cfe05f9446f12782` |
| `original_baseline/obstruction_first_draft.md` | `250a9dd218302f83df1986225496178c9cce96ddfc38c50e74d4322de58a7094` |
| `original_baseline/obstruction_note.md` | `8bf55ae8860944a3f93c2370e8692fe2520dcee9b73f863e77cdffae1ff812a3` |
| `original_baseline/positive_before_display_scope.md` | `81a3bdb4d409cdacf64904228c7923fc58fb7ef340addf32cc85216a6c3bc3e8` |
| `original_baseline/positive_display_scope.diff` | `dcee0325ba32da0b9266aa093e9c1995ce43d74c3bc2bf56f726ccc5fd114445` |
| `original_baseline/positive_first_draft.md` | `82afb9866ed9e5a5ba1db58781efce2ed3f029393012b8e3d0e5606845b0a68f` |
| `original_baseline/positive_note.md` | `dedf52ab0f41e0538076d437da7e6776c906ecd7f1e912ae7c795622853c0084` |
| `review_baseline.json` | `8c4ce1c5476c8c8b1d3117ee37fc4188d2ef484c51a300973a61b9003f2bc228` |

## 11 项轮外来源

| 路径 | 摘要 |
|---|---|
| `../../RESUME14_20261106.json` | `fea869260f9f3efc0c1772b0f9678d0e285c93fd45559ebb923cb40c262b3776` |
| `../../MIGRATION_20261106.json` | `13b38716825827457996670e9af1a5f9082b372307b1b1183ebf69fb831e0a6c` |
| `../../CONTINUE139_POSTERIOR_CROSSING_CHAIN_AND_EFFICIENT_HIDDEN_ORDER_ZH.md` | `ec6df87ff75b2ff460ffd5f69275ee3429b7661833e4f1d67d0f69ad1b75aeca` |
| `../../CONTINUE140_POSTERIOR_CROSSING_CHAIN_AND_ULTRAFINE_ORDER_GEOMETRY_ZH.md` | `6628552315a9c67c2106eb0cb729c15ebd3192ffb16a2b4daa0421614b84d337` |
| `../round88_four_five_early_stop_prefix/COORDINATOR_ACCEPTANCE.md` | `f8049b0ccd5363c86199d023a6c9134597c7e8e310dbac3fa3429105e0df6754` |
| `../round88_four_five_early_stop_prefix/THEORY.md` | `a44f582b906da9eb8d294b3efc2bd3c4c3bc5b942a95ce6b02455ce346d73daa` |
| `../round88_four_five_early_stop_prefix/FAILED.md` | `3d9386103867f98be0ccbc491fd35e4dae257099169190d72a0dcea876faecd5` |
| `../round88_four_five_early_stop_prefix/positive_note.md` | `cd51bfa9c2ae017ea714f943030e6c3b19a23d40c9ceee1a3cfed1b16866a588` |
| `../round88_four_five_early_stop_prefix/obstruction_note.md` | `ef31dca74a56d2364ef391665b889b14a41b25701decdbf40f0c91e5f56fd781` |
| `../round87_two_edge_common_middle/THEORY.md` | `c349bcf8c3ec9c2316ed2bcc95b9be632a78b9b0ec49dde57f4f1c3736251dbc` |
| `../round86_four_label_seventh_capacity/THEORY.md` | `bd3e43e989208ecd7a101444483f90fa5ba303fe8ccd0d71c135950eceb5be3a` |

