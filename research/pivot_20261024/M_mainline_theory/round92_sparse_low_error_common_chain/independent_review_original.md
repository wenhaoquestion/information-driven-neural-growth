# M92 唯一正式非作者独立复核报告

结论：**PASS_full_frozen_M92_same_chain_C64**。本报告认证冻结 QUESTION/DISPATCH 所规定结构域内、对全部原容量同时成立的正端结论
\[
\tau_N\le 64T_NB.
\]
这是完整冻结域的同一原行嵌套链结论，不是只到六层的前缀，也不是把各层不同见证拼在一起的估计。它不宣称任意四标签源均满足该界，不证明旧余域非空、无界源族或 M91 的 A/B 两端。未使用的 \(|L|\le7\) 假设不影响题定定理成立；不能据此省略其余强余域前提。

本人未参与 M92 作者推导。本轮正式独立复核次数为 **1**，没有第二复核者。正式科学问题／科学修正 **0/0**，形式修正 **0**，措辞修正 **0**，显示／排版修正 **0**，报告自校修正 **0**；待修事项 **0**，阻断 **0**。这是实际首次正式意见；首次报告保持原字节，最终报告为其独立同字节副本，不以事后报告替代首次意见。本报告不代替协调接收。

已按 RESUME14、CONTINUE145/146 核对本轮授权与范围，复核开始及定稿前均未发现 live STOP 或更新暂停。本轮只进行解析推导和文稿／字节／哈希核对：科学数值、实例评价、枚举、扫描、采样、模拟、训练、外部检索全部为 **0**。未修改作者稿、原件副本、基线、控制文件或旧轮材料。

## 一、实际读取和依赖边界

已通读三冻结输入、主稿、两篇作者稿、结果、失败说明、成本、三份真实首稿以及三份 positive 实际改前稿；读取并重建三份 development diff 和三份 positive 后续 diff。已读取基线和来源清单，逐项核验 22 当前文件、22 实物原副本、基线自身及 17 轮外路径。全部原副本均实际读取字节，与对应原件完全相等，且为独立文件，不只是账册中重复一项摘要。

旧理论只核对所调用的已接收范围：M86/M87 的原 MAP 父恢复、同质量序二三层祖先、整池错误余量和高错池合并；M88 的独立 E4 四色和整行错配界；M89/M91 的继承余域及未解范围。对 M87/M88 调用处作了定点读核，并核验已读旧版本与当前来源摘要一致；没有重新正式复审旧轮，也没有将 M91 九行专属结论移植为本轮一般 N 的前提。

## 二、完整低错父恢复

固定同一允许的原行 MAP 选择，令 \(L=\{e_i\le1/B\}\)、\(S=L^c\)。在独立的原 \(E_4\) 上，四胞的预测标签各一，全部整行错配质量
\[
Y_4\le 4t_4v/B,\qquad R(E_4)\le t_4v.
\]
这里不要求 E4 与用于末段的 A6 相互嵌套。

对每个原 MAP 类 \(A_j\)，把 \(A_j\cap L\) 分为位于 E4 同色父内的 \(G_j^0\) 与错位部分 \(D_j\)。二者共享原 MAP 标签；\(\sum_jF(G_j^0)\le R(E_4)\)，\(\sum_jM_{D_j}\le Y_4\)，\(E(D_j)\le M_{D_j}/B\)，且完整聚合熵 \(F(D_j)\le M_{D_j}\ln4\)。代入同 MAP 恢复式后得到
\[
\sum_jF(A_j\cap L)
 \le 2t_4v+(B+3+\ln4)Y_4
 \le \left(6+\frac{4(3+\ln4)}B\right)t_4v
 <7t_4v.
\]
最后一步由 \(B>53T\ge53\) 给出。空的正确部分或错位部分不破坏该式。这里支付的是各完整多行聚合胞的熵，没有把它换成行内熵和，也没有声称 \(A_j\cap L\) 本来就处在 E4 的一个父中。

## 三、统一池允许低错成员，交叠没有重计

选定原 A5/A6 见证及其六个正确核 \(K_i\)，令 Q 是 A6 的全部错配原行。已接收余域结论在 \(s=T\) 下给出
\[
M_Q\le2Tn,\qquad BE(Q)-M_Q>51Tn>0.
\]
本轮取 \(W=S\cup Q\)，应使用实际不交分解
\[
W=Q\ \dot\cup\ (S\setminus Q).
\]
因此
\[
BE(W)-M_W
 =BE(Q)-M_Q+\sum_{i\in S\setminus Q}m_i(Be_i-1)>0.
\]
Q 内的低错行允许存在；它们已经在 Q 的整体正余量里付过费。等号行 \(e_i=1/B\) 亦无问题，不能错误地要求 W 中每一行都严格高错。由逐行 \(e_i\le H(p_i)\) 得 \(E(W)\le H\)，从而
\[
0<M_W<BE(W)\le BH<v.
\]
Q/S 的交叠未重复收费，既未删除原行也未分流。

## 四、六个剩余核全部非空，并保留完整内部熵

实际剩余单位恰为
\[
C_i=V_i\setminus W=K_i\cap L.
\]
每个双代表正确核的平均错误率严格小于 \(1/B\)，故至少有一个低错原行保留。两个单代表核的质量至少 \(M_a-2Tn\)，错误质量至多 \(H\le n\)；利用 \(M_a>ne^B\)、\(B>53T\) 得
\[
\frac{E(K_i)}{M_{K_i}}
 <\frac1{e^B-2T}<\frac1B.
\]
故这两个核也非空。六个 C 单位均保留同一原 MAP 标签；不是将一个空核补成虚拟质量。

按集合单调性和原 A6 的完整风险，
\[
\sum_iF(C_i)\le\sum_iF(K_i)\le R(A_6)\le t_5n<BH/53.
\]
这一式允许 C 含多行，支付全部聚合内部熵。令 \(G_j=A_j\setminus W\)，则 a、b 各由一个 C 组成，c、d 各由两个 C 组成，四个 G 均非空，并由上一节恢复式有 \(\sum_jF(G_j)<7t_4v\)。

## 五、同一真实树的全部层账单

主稿给出的实际分区为
\[
\begin{aligned}
P_4&=(G_a\cup W)\mid G_b\mid G_c\mid G_d,\\
P_5&=G_a\mid G_b\mid G_c\mid G_d\mid W,\\
P_6&=C_a\mid C_b\mid C_{c1}\mid C_{c2}\mid G_d\mid W,\\
P_7&=C_a\mid C_b\mid C_{c1}\mid C_{c2}\mid C_{d1}\mid C_{d2}\mid W .
\end{aligned}
\]
这些是 4、5、6、7 个实际非空原行集合，逐层只有拆分。W 可能含原 a 行，但接收胞 \(G_a=A_a\setminus W\) 与 W 不交；高错池界只使用其质量上界 \(M_{G_a}\le M_a\)，没有隐含要求 W 与整个 \(A_a\) 不交。

令 \(x=M_W\)。由 \(\Phi(M_a,x)\le8Bv\)、\(F(W)\le x\ln4\)，第四层完整风险小于 \(20TBv\)。第五层使用 \(v<Bm\)、\(BH\le m\)，得到 \(R(P_5)<9TBm\)。第六层必须另按自己的原分母 n 估计：使用 \(v<Bn\)、\(H\le n\)，得到 \(R(P_6)<9TBn\)；没有以第五层的 m 代付第六层。

第七层则直接为
\[
R(P_7)=\sum_iF(C_i)+F(W)
 <(1/53+\ln4)BH<2BH.
\]
在所有 \(k=7,\ldots,N-1\) 保持 P7，按各自原 \(U_k\ge H\) 分别结账，得到 \(R(P_k)<2B U_k\le2TB U_k\)。原 z、第八层及所有更后容量都保留；H 只作为原分母的下界，未重定义任何 \(U_k\)。

二、三层从同一原 MAP 四父的质量排序祖先出发，同步把 W 的原行移到含 a 的祖先胞。移入已在目的父内的行无需重复操作；实际移动量不超过 x。沿这同一棵树有
\[
R(P_k)\le2B^2H+24U_k+4B^2x<30B U_k,\qquad k=2,3,
\]
因为 \(U_k\ge u>Bv>B^2H\) 且 \(x<BH\)。删除可能出现的空祖先胞保持 at-most 容量合法。这样实际 \(P_2\preceq P_3\preceq P_4\) 与上述末段相接，所有层同时由常数 64 覆盖。使用的是完整原 \(T_N\)，没有只取部分相邻预算替代它。

## 六、附录、历史发展与闭边界

正向附录的统一证明与主稿同源同链。边界附录较紧的第四层常数 12 也成立：上述第四层除以 TBv 后小于 \(7/B+\ln4/(TB)+8/T<12\)。其余阈值、容量与末段费用没有依赖未经支付的内部熵。

实际首份完整 positive 稿的三支亦核对成立：六个低错行时各正确核恰一行；七个低错行中一个错配行时把它并入统一高错池，其整体余量仍为正；七个全正确低错行时，唯一双行正确核的完整合对费由原 A6 支付，第七层保留这对、第八层才拆开。各支的同一前缀和七／八层账单均可实现。后来的统一池证明是记录所称的科学证明强化，不是掩盖三支的已发现科学错误。

三份首稿及其 development diff、positive 首完整稿到统一中间稿、两处显示修正、显示计数澄清，均按实际端点字节复现。特别地，positive_display_fix.diff 的历史目标标签为 positive_note.md，其对应修后字节现在保存于 positive_before_display_count.md；采用 SOURCE_BINDINGS 中保留的真实 from/to labels 重建后精确相等，没有把历史 diff 的头改成归档文件名。

预基线记录与实物一致：证明科学强化 1；科学错误修正 0，独立范围修正 0；显示修正合计 9，其中统一改写移除 7 处、其后修复 2 处；行政计数澄清 1。记录中的历史 diff 头误判和执行前 JS 语法拒绝属于行政事件，没有科学执行或数学失败。本次正式复核没有新增上述修正。

原质量下限 \(\gamma\) 未规范化替换。所有原行不可拆，原 \(U_k\) 的非连续、at-most 量词与并列选择保留。低错行的 MAP 标签是唯一的；高错行并列可固定任一允许选择，旧余域的量词保障相应见证，统一池恒等式不依赖破并列的特殊选择。闭后验中的零坐标、纯行、重复行和空的辅助集合均允许。冻结正分母／强余域排除了本证明中需要除法的零熵退化点；没有向题外零分母情形外推。成本页保留原最优见证、MAP 选择、原行迁移和真实分裂的费用与存在性范围，未把存在证明说成免费算法。

## 七、实际 SHA256 绑定

下列路径均相对于本轮目录。共 **45 个本地路径＋17 个轮外路径＝62 个不同实际路径**。22 项当前摘要与 original_sha256 一致，22 个副本逐字一致；基线没有审中修订。本报告及其副本不自绑定。

### 本地 45 项

| 路径 | SHA256 |
| --- | --- |
| `COSTS.md` | `850869921c70dd245c83c25d0fc1d0f1f82bbd309f7716eafe74073ae3dc5ea3` |
| `DISPATCH.json` | `ef2f3abf428a45f94c3e0e52fd2f599ebe031b0895b3e9f1a6a6fefd9efb5186` |
| `DISPATCH_MESSAGE.md` | `e49f5b51783d4bb87d32a8f7e466105d0d0c5b74f9c183f542768f0aaf32d80e` |
| `FAILED.md` | `48b15217b1b5d548e5ff27beddd2b658e022156edc81f4bd1b515efd6d70f855` |
| `QUESTION.md` | `0b4df6e9cce2f94a026c75036fd4e3d5235e759f7dbe2e11f1305de475832d7c` |
| `RESULT_ZH.md` | `8e7ae1e41662f74b2552ed0da57c43b6726b984c52e99a88f35752b3fa8bee3e` |
| `SOURCE_BINDINGS.json` | `1cd07f53b92903dfcda9d02c29c5668926e30b87dcaca602ac6820b3618dab7e` |
| `THEORY.md` | `616773db29fdbee16fcffca2d67cf07d6522f0b558a87d6d7a285e1040f5a433` |
| `THEORY_first_draft.md` | `8e615764ee4f762de21a717821ca6cdd1e4ee5b0ad43ed7175d4a621b1d23787` |
| `development_THEORY.diff` | `10af4947405944be1f15e0322c4780515ca33638f54e4d668ec3b7d837f41598` |
| `development_obstruction_note.diff` | `3300d18c860e5083eb970d1799afa1d82e9e4598a1a4b3d3b5a473bc9faca5e0` |
| `development_positive_note.diff` | `bd7204e9f4f984bfa9ba97e27c909ae14326c40c6f0653d7b2efe96efb3c9dfd` |
| `obstruction_first_draft.md` | `f633588e35de97d85685472ca80f542c4778bbd35018b893f7fc4d5dd24c79cd` |
| `obstruction_note.md` | `dcd0bca76f7d9f50d5f440a5e2ac282a7d34b59281c54ca53c380d1404df91c4` |
| `positive_before_display_count.md` | `d00c0ac6a592578f5c8fbc34c795c4d5820850fd2859463132349f43d0c5339d` |
| `positive_before_display_fix.md` | `5a470e728966be29b1e6fbd108d1a42b5590820af293940c7878082c1649d1e3` |
| `positive_before_uniform_pool.md` | `b378fbddacf11b648f6fbd85c18f126c3de9a960aec0e4f765391a803ca0a546` |
| `positive_display_count.diff` | `28ad299f824340eda5ed2b99a881b6468b60b3b39d814b3c6a7c27ba1153077b` |
| `positive_display_fix.diff` | `427c48a22db7d40ee104e6e95f4eb911a182272e1fb99d26e4e8bc4608b5e708` |
| `positive_first_draft.md` | `7ca6e6cb5b6d2d192e8ede5136a94172134a26c459dcbe21b75580e0c8ff8c03` |
| `positive_note.md` | `6c2bde0652db8a9494131a3c0893cde9b683b14100a3389463282482d0e7b1d0` |
| `positive_uniform_pool.diff` | `5a75f32c12ddabb28f69a81ff9921595f70f39e43359cbfd9a97e804e8b04b54` |
| `original_baseline/COSTS.md` | `850869921c70dd245c83c25d0fc1d0f1f82bbd309f7716eafe74073ae3dc5ea3` |
| `original_baseline/DISPATCH.json` | `ef2f3abf428a45f94c3e0e52fd2f599ebe031b0895b3e9f1a6a6fefd9efb5186` |
| `original_baseline/DISPATCH_MESSAGE.md` | `e49f5b51783d4bb87d32a8f7e466105d0d0c5b74f9c183f542768f0aaf32d80e` |
| `original_baseline/FAILED.md` | `48b15217b1b5d548e5ff27beddd2b658e022156edc81f4bd1b515efd6d70f855` |
| `original_baseline/QUESTION.md` | `0b4df6e9cce2f94a026c75036fd4e3d5235e759f7dbe2e11f1305de475832d7c` |
| `original_baseline/RESULT_ZH.md` | `8e7ae1e41662f74b2552ed0da57c43b6726b984c52e99a88f35752b3fa8bee3e` |
| `original_baseline/SOURCE_BINDINGS.json` | `1cd07f53b92903dfcda9d02c29c5668926e30b87dcaca602ac6820b3618dab7e` |
| `original_baseline/THEORY.md` | `616773db29fdbee16fcffca2d67cf07d6522f0b558a87d6d7a285e1040f5a433` |
| `original_baseline/THEORY_first_draft.md` | `8e615764ee4f762de21a717821ca6cdd1e4ee5b0ad43ed7175d4a621b1d23787` |
| `original_baseline/development_THEORY.diff` | `10af4947405944be1f15e0322c4780515ca33638f54e4d668ec3b7d837f41598` |
| `original_baseline/development_obstruction_note.diff` | `3300d18c860e5083eb970d1799afa1d82e9e4598a1a4b3d3b5a473bc9faca5e0` |
| `original_baseline/development_positive_note.diff` | `bd7204e9f4f984bfa9ba97e27c909ae14326c40c6f0653d7b2efe96efb3c9dfd` |
| `original_baseline/obstruction_first_draft.md` | `f633588e35de97d85685472ca80f542c4778bbd35018b893f7fc4d5dd24c79cd` |
| `original_baseline/obstruction_note.md` | `dcd0bca76f7d9f50d5f440a5e2ac282a7d34b59281c54ca53c380d1404df91c4` |
| `original_baseline/positive_before_display_count.md` | `d00c0ac6a592578f5c8fbc34c795c4d5820850fd2859463132349f43d0c5339d` |
| `original_baseline/positive_before_display_fix.md` | `5a470e728966be29b1e6fbd108d1a42b5590820af293940c7878082c1649d1e3` |
| `original_baseline/positive_before_uniform_pool.md` | `b378fbddacf11b648f6fbd85c18f126c3de9a960aec0e4f765391a803ca0a546` |
| `original_baseline/positive_display_count.diff` | `28ad299f824340eda5ed2b99a881b6468b60b3b39d814b3c6a7c27ba1153077b` |
| `original_baseline/positive_display_fix.diff` | `427c48a22db7d40ee104e6e95f4eb911a182272e1fb99d26e4e8bc4608b5e708` |
| `original_baseline/positive_first_draft.md` | `7ca6e6cb5b6d2d192e8ede5136a94172134a26c459dcbe21b75580e0c8ff8c03` |
| `original_baseline/positive_note.md` | `6c2bde0652db8a9494131a3c0893cde9b683b14100a3389463282482d0e7b1d0` |
| `original_baseline/positive_uniform_pool.diff` | `5a75f32c12ddabb28f69a81ff9921595f70f39e43359cbfd9a97e804e8b04b54` |
| `review_baseline.json` | `757e701c3ba912aabb44941fcb548180c1fd182c034904d7f70f47ea86ebd593` |

### 轮外 17 项

| 路径 | SHA256 |
| --- | --- |
| `../../RESUME14_20261106.json` | `fea869260f9f3efc0c1772b0f9678d0e285c93fd45559ebb923cb40c262b3776` |
| `../../MIGRATION_20261106.json` | `13b38716825827457996670e9af1a5f9082b372307b1b1183ebf69fb831e0a6c` |
| `../../CONTINUE145_SPARSE_LOW_ERROR_CHAIN_AND_TWO_REPORT_REFITTED_RISK_ZH.md` | `a0be200f0a642d834d7d1059d6b44292dc50ed7311fefab197be51873de35b54` |
| `../../CONTINUE146_THREE_REPORT_REFITTED_RISK_AND_SPARSE_LOW_ERROR_CHAIN_ZH.md` | `c21772e22b9a318feef20459df680bfb23acfea3b95940995370e403cdb6d1e8` |
| `../round91_nine_row_critical_realizability/COORDINATOR_ACCEPTANCE.md` | `dba54cf4f07ecf5ef96dfd8d1485adcf9005cc0716abd4ebc0f18c4c55268483` |
| `../round91_nine_row_critical_realizability/THEORY.md` | `abe71c915652ad85887d6fd69c915274f8db10493ab34ae2d050a7c49657ac28` |
| `../round91_nine_row_critical_realizability/FAILED.md` | `85bd9b9d19c31aae0dd17f4850f58d3a38afce5ab2d89ac3494e29f8a80e4a00` |
| `../round89_posterior_crossing_chain/QUESTION.md` | `2c6a8ac1f9db8d0a59afbd1c26a6ea8fc0265fd2cc6defb9db315592e5067406` |
| `../round89_posterior_crossing_chain/COORDINATOR_ACCEPTANCE.md` | `1c6524ca544fc3d711af507ee50e9112cee3b72fca620ea0ee6c9c0d44f02ba9` |
| `../round89_posterior_crossing_chain/THEORY.md` | `0694cb1573ec5f7de39722607d3b6ba9b7b95f8a7a83451b9d5102c4982c2dd2` |
| `../round89_posterior_crossing_chain/FAILED.md` | `65e0eddc05440e72e7f6040068e4ed2058bd5d9b4fdba1630514f0a534cef1b7` |
| `../round88_four_five_early_stop_prefix/THEORY.md` | `a44f582b906da9eb8d294b3efc2bd3c4c3bc5b942a95ce6b02455ce346d73daa` |
| `../round88_four_five_early_stop_prefix/COORDINATOR_ACCEPTANCE.md` | `f8049b0ccd5363c86199d023a6c9134597c7e8e310dbac3fa3429105e0df6754` |
| `../round87_two_edge_common_middle/THEORY.md` | `c349bcf8c3ec9c2316ed2bcc95b9be632a78b9b0ec49dde57f4f1c3736251dbc` |
| `../round87_two_edge_common_middle/COORDINATOR_ACCEPTANCE.md` | `5e05623b7938d1a715d8d754b3008f55d1d444ecd81d2cc432b13d78b2218b20` |
| `../round86_four_label_seventh_capacity/THEORY.md` | `bd3e43e989208ecd7a101444483f90fa5ba303fe8ccd0d71c135950eceb5be3a` |
| `../round86_four_label_seventh_capacity/COORDINATOR_ACCEPTANCE.md` | `9df8a632b894ca20d28394e41a6a2777e2c538b660f85dde01370a850a94d446` |

## 八、最终状态

完整冻结 M92 正端通过；正式修正和待修均为 0。本轮报告写入及字节复验完成后即停止，不开启新题、域外推广或第二次正式复核。

