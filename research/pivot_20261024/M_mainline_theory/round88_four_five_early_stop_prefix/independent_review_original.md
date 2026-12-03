# M88 唯一正式非作者复核意见

**PASS — pass_strict_partial_M88；完整早停接口及完整原链的正反端仍开放。** 本轮明确充分子域的 \(\sigma_6\le64T_NB\)、两份署名补稿的参数化常数，以及冻结残余源的原四／五端必要约束均通过。本报告不认证所有冻结源都满足任一充分条件，不认证残余非空，也不把固定构造失败当作 \(\sigma_6\) 或 \(\tau_N\) 下界。

本人未参与 M88 作者工作。本轮正式非作者复核为首次且唯一一次；科学阻断 0、科学修正 0、形式修正 0、措辞修正 0、排版修正 0，待修 0。首次原报告与最终报告保存相同字节，未由最终意见重构首次意见。作者预基线范围加强 1 项（三个未拆大胞扩大为四个大胞）单独保留，不记作纠错。

已先读 QUESTION、DISPATCH，并核 RESUME14、迁移及 CONTINUE137/138；live STOP 在开始和交付前均不存在，未见更新暂停。旧理论只核被调用的原适用范围，不重新正式复审旧轮。无第二位复核者，无其他聊天操作，无作者文件或全局文件写入。科学数值、实例评价、程序枚举、扫描、采样、模拟、训练、网络检索、安装、付费及上传均为零。

## 同一实际前缀与重选五端

原分区有限，最优边存在。先补细端，再在细端并组内补粗端，可把原 \(4/5\) 边及 \(5/6\) 边饱和，同时保持相容和原风险上界。\(N\ge8\) 足够进行这些整行分裂。补足后 \(E_4\to E_5\) 恰拆一个父；没有把两份独立五端等同。

\(H=0\) 会使按至多四个纯标签分组的 \(U_{N-1}\) 为零，故冻结域 \(H>0\)。全部 \(U_k\ge H\)，\(t_k,T\ge1\)。\(v<B^2H\le Bm\) 支付 \(E_4\) 内任意一次真二分后的第五层；它与最后一层的熵尺度支付是不同条件。

M85 的实际单位祖先引理适用于 \(E_4\) 原胞，各非空单位质量仍至少 \(\gamma\)。按聚合 MAP 并父及同一质量序取 \(P_2,P_3\)，得到
\[
 P_2\preceq P_3\preceq E_4,\qquad
 R(P_j)\le2B^2t_4v+24U_j\le26TB\,U_j .
\]
所用 \(U_2,U_3\) 是原源允许拆开这些单位的全部非连续最优值；引理通过原最优胞中的坐标碰撞支付固定祖先，不要求最优胞服从单位约束。四层付 \(t_4v\)。两次后续操作每次仅增加至多一胞，因此中间容量至多五，末容量至多六。第一刀后费用不增，按 \(TBm\) 支付。这是所有新证书共用的同一前缀；不同证书各选自己的一条树，不逐层混拼。

## 交叉质量证书与阈值

对固定 \(E_4,A_6\)，任一至多六胞细化在 \(V_i\) 内产生 \(l_i\ge1\) 个子胞，\(\sum l_i\le6\)。这些子胞的预测值涉及至多 \(l_i\) 个不同的 \(A_6\) 指标，正确总质量不超过该行最大的 \(l_i\) 列和。单列第 2 至第 \(l_i\) 个交叉集合，余下整行合为一胞并预测最大列，恰达到该界。总新增胞数 \(\sum(l_i-1)\le2\)，可逐次剥离实现；零交叉集合不必占胞，质量并列任选。因此 \(\delta_4\) 确为固定四端全部至多六胞细化的最小指标预测误差，不只是某个预设切割族的误差。

令 \(C\) 为原 \(A_6\) 指标，\(Z\) 为所得细化指标。熵链式法则及条件化给
\[
 H(Y\mid Z)\le H(C\mid Z)+H(Y\mid C,Z)
             \le H(C\mid Z)+H(Y\mid C).
\]
引入预测错误标志，错误时最多有五个其他指标，故
\[
 R(P_6)\le t_5n+h_2(\delta_4)+\delta_4\ln5 .
\]
这使用原联合分布及完整内部熵，未改变原标签或拆分原行。由 \(t_5n<BH/53\)，当后两项不超过 \(TBH\) 时，第六层小于 \(2TBH\)，整个前缀价格不超过 \(26TB\)。

保持原 \(E_5\) 时，五个非空父只剩一个新增胞的容量，故最优增益就是五行第二大质量的最大值，得到稿中的 \(\delta_5\)。其构造也是同一 \(E_4\) 的至多六胞细化，因此 \(\delta_4\le\delta_5\) 的方向正确。

令 \(a=TBH\)。下述原端约束保证 \(0<a<1\)。在 \(L=\ln(e/a)\ge1\) 下，
\[
 h_2(x)+x\ln5\le x\ln(5e/x),\qquad
 x=\frac{a}{4L}\ \Longrightarrow\
 x\ln(5e/x)=\frac{a[L+\ln(20L)]}{4L}\le a.
\]
用到 \(\ln(20L)\le3L\) 及该上界函数在 \(0<x\le1\) 单调增加；\(x=0\) 用连续值。因此显式 \(\delta_4\) 阈值及等号端点有效。预测指标不同可以对应相近真实后验，以上是风险上界，不能倒推下界；主稿和摘要均保留此边界。

## 两 MAP 恢复及单坏胞两刀

定点核 M85 §2：两 MAP 引理针对任意原行子集及任意正质量，限制的是固定原 MAP 的取值，不是后验仅有两点支撑。二元代理选择同一原指标二分，且其单行内部熵、父风险分别不超过 \(H_G,F(G)\)。恢复使用原 MAP 条件熵和真实错误事件，将完整四标签费控制为
\[
 20\sqrt{H_GF(G)}+H_G\ln3 .
\]
第三、第四坐标和纯行允许，\(H_G=0\) 时至多两个纯 MAP 组直接零费，空主体无需承接胞。这里正确沿用已接收引理，未把代理风险冒充真实风险。

尾漏整行质量 \(\eta>0\) 时有 \(\eta\ge\gamma\)，与本父二分的一侧合并满足
\[
 F(L)+\Phi(x,\eta)\le\eta\ln4+\eta[1+\ln(1/\eta)]
                 \le4B^2\eta .
\]
主体空时原 \(L\) 单列即可；没有额外第三胞。两个被选父不交，故 Cauchy 使用的是
\(\sum H_{V_i}\le H\)、\(\sum F(V_i)\le t_4v\)，给出主稿的
\(J+20\sqrt{Ht_4v}+H\ln3+4B^2\eta\)；未重置原 \(H\)。

当 \(J+4B^2\eta\le TBH\) 时，\(\sqrt{Ht_4v}<\sqrt{t_4}\,BH\le TBH\)，终费小于 \(23TBH\)。正向补稿条件 \(J\le KTBH,\eta\le KTH/B\) 给 \(J+4B^2\eta\le5KTBH\)，所以其 \(32(1+K)TB\) 常数对所有固定 \(K\ge0\) 有余量。选原 \(E_5\) 的一个父时，把平方根中的 \(t_4v\) 换为 \(t_4m\) 合法，实际第五层仍为原 \(E_5\)。

单坏胞两刀先真正分离 \(L\)，再在余主体做一次二元恢复，终态容量至多六。\(L\) 的费用是自身完整 \(F(L)\)，不另外支付附入费用，也不把其内部熵丢掉。\(J+F(L)\le TBH\) 给主稿同样的 \(23TBH\)；补稿的固定 \(K\) 版本也成立。未声称任意三 MAP 胞都自动含有这样的廉价集合。以上不同选择各自形成实际前缀。

## 冷暖分裂与污染留暖

对每个选定父，正确部分可按任一指定标签取原 MAP 子集，其余污染行完整留在该父暖侧。每父仅一次分裂，两个父不交。纯正确行属于冷侧，空暖侧仍可保留污染组。

已接收的两档估计给正确部分总费 \(\le4BH_C\)。暖侧质量 \(x_i\le e^B H_{C_i}\)。对 \(y_i>0\)，
\[
 \Phi(x_i,y_i)
 \le y_i[1+\ln(1+x_i/y_i)]
 \le(B+1)y_i+H_{C_i}.
\]
最后一步用 \(1+e^Bt\le e^B(1+t)\) 及 \(\ln(1+t)\le t\)。加上污染自身费 \(y_i\ln4\)，求和得到
\[
 R(P_6)\le J+(4B+1)H_C+(B+1+\ln4)\delta
          \le J+5BH+(B+1+\ln4)\delta .
\]
零污染项直接取零，不做零除法。\(B+1+\ln4<4B\) 对 \(B\ge1\) 足够，因此主稿 \(J\le TBH,\delta\le TH\) 给终费 \(<10TBH\)。障碍补稿的 \(J\le KTBH,\delta\le KTH\) 给
\(\sigma_6\le\max\{26,5+5K\}TB\)。该证书允许任意污染 MAP，确未将另一证书的主体划分借来免费使用。

## 全称残余的四／五端约束

\(53Tn<BH\) 与 \(n\ge H\) 推出 \(B>53T\ge53\)。冻结残余已有所有原类质量 \(>8Tn\)。若原最优六层缺一种聚合 MAP，该原类所有行均错配，质量最多 \(2n\)，矛盾；因此其四色齐全，M86 obstruction §3 的小最小类完整原链证书适用。冻结域明确排除该旧证书，所以 \(M_a>ne^B\)。这是研究域限制的反面条件，不是把旧七层结算误说成新六层结算。

由 \(M_a\le1/4\)，有
\[
 0<TBH\le TBn<TBe^{-B}/4<B^2e^{-B}/212<1.
\]
对 \(I_4=t_4v,\ I_5=t_4m\le I_4\)，\(v<Bn\) 给
\[
 \ln\frac{M_a}{16I_4}>B-\ln(16TB)>B-2\ln B>B/2 .
\]
主稿和补稿各自使用的对数估计均有效；这里只用了符号单调性和常数不等式，未执行数值验证。

任一 \(E_4\) 的错配整行质量 \(\le2I_4<M_a\)，故四种原 MAP 都必须被代表，恰四胞时四色各一。各胞质量 \(g_j\ge M_a-2I_4>M_a/2\)。记非聚合 MAP 概率质量为 \(d_j\le I_4\)。坐标合并、\(\Phi\) 单调性及来源熵下界给
\[
 F(E_{4,j})\ge\Phi(g_j/4,d_j)
 \ge d_j\ln\frac{M_a}{8I_4}>\frac B2d_j
\]
（\(d_j=0\) 直接零项）。求和得 \(D_4\le2t_4v/B\)。错配整行在聚合 MAP 之外至少贡献自身质量一半，故 \(Y_4\le2D_4\le4t_4v/B<4Tn\)，没有混淆概率质量和整行质量。

原五端三个未拆胞，加上被拆父的较重子胞，质量均至少 \(M_a/4\)。后者非原父颜色质量最多 \(I_4<M_a/16\)，严格少于其质量一半，故仍以原父颜色为唯一 MAP，四大胞四色各一。现在其各自非主质量 \(d\le I_5\)，同样用
\(\ln[M_a/(16I_5)]>B/2\)，并按原五端完整总费 \(I_5\) 求和，得到
\[
 D_{5,\mathrm{large}}\le2t_4m/B,\qquad
 Y_{5,\mathrm{large}}\le4t_4m/B .
\]
这核实了预基线从三个大胞到四个大胞的加强，未重复使用总费。

若第五个子胞选异于原父的 MAP，其在原父颜色上的概率至多 \(1/2\)，故质量 \(\le2d_{\rm parent}\le2D_4\le4t_4v/B\)。聚合并列也满足这个不等式。原父主色严格过半，两个子胞不可能都异色；没有给同色第五胞强加小质量条件。结论对所有允许最优边、补足及 MAP 选择成立。

上述全称约束没有把 \(v/B>H\) 改成相反方向。它们尚不能强迫污染量降至 \(TH\)，也不能把大胞全部完整费降至 \(BH\)。原源若未被证书支付，必须让所有合法选择的相应充分阈值都失败；这是证书覆盖的补集，不是所有实际前缀的风险下界。所有新肯定证书的第六层均按原 \(H\) 支付，保持至 \(N-1\) 便包括 \(N=8\) 的真实第七层。空胞、重复状态、纯子源、零坐标和所有阈值等号均有合法归属。

## 实物、来源与费用记录

已完整核本轮三冻结、主稿、两份作者稿、摘要、失败说明、成本、三份真实首稿、实际改前完整稿及其差异。三份 development diff 按实际首稿和对应首次完整稿重建；四大胞加强差异用原路径的 BSD 系统 diff -u 重建，包含时间戳，逐字节相同，没有用另一种空白行对齐格式代替原差异。

18 个当前主件与基线 current/original 摘要全部一致；18 个 original_baseline 副本与原件逐字节相同且 inode 独立，不是仅存摘要。初始基线自身匹配派发的 34d916d0f3f58586a8a68094a49c0a429a96b93d081e63a1fbda0fa23cf46dd6。14 项来源均核实，其中 3 个本地冻结输入已计入本地表，11 个轮外来源单列。M87 的已读证明按接收版本核摘要和调用范围，不作新一轮旧证明审计。

作者已有的误后缀路径读取 1 次及 difflib 对 BSD 格式比对误报 1 次不计科学失败。本复核另发生一次对 CONTINUE137 文件名的错误路径读取，随后从实际文件清单定位并完整读回；未写文件，未影响结论，不是科学运行。所有实际文稿存储、读取和消息路由成本保留；原最优和子集选择仅证明有限集合中存在，未执行实例搜索，也未宣称免费精确算法或多项式成本。项目数学终审、外部原创性和真实网络质量、规模、总成本义务仍保留。

## 37 项本地实物

| 路径 | 摘要 |
|---|---|
| `COSTS.md` | `fd956e92f241554a1bb8d8ae1865759c4ddb473d9841a139df7e1752d9a00b31` |
| `DISPATCH.json` | `df6ef542adcb8b8c5b3e2bcd629b1a0a63954d54a6c6bcac489ec7692aab349f` |
| `DISPATCH_MESSAGE.md` | `e212a5018acac51cb6f973b47b08a78721b70a8521f2709358baa9797f9dd875` |
| `FAILED.md` | `3d9386103867f98be0ccbc491fd35e4dae257099169190d72a0dcea876faecd5` |
| `QUESTION.md` | `7085c7a1a0a906b97b4e83ef94df7c158b3651502f8c6b248fb424dc21ef22f5` |
| `RESULT_ZH.md` | `4a8081df4cddc4a1f65f3840833b5a979785441c3a12f4b412c584a01fd22d64` |
| `SOURCE_BINDINGS.json` | `ca7158709982c5d94fefa192cd52fb4e6871d95970b7a5179bac466bde2b17cb` |
| `THEORY.md` | `a44f582b906da9eb8d294b3efc2bd3c4c3bc5b942a95ce6b02455ce346d73daa` |
| `THEORY_first_draft.md` | `aabe6b1b677b649cf0a89735cd3ec53dd06e7ca8a38be4eeccca43f320a89570` |
| `development_THEORY.diff` | `a59827a6a9f03d43cd1bb8fafb12e25804dea29fa06ca41348aeb9e14b0df95f` |
| `development_obstruction_first_full.diff` | `c24b8985f7dd3748c75f223320912599b9072481edef636fb7263f625eb8d43a` |
| `development_positive_note.diff` | `046640b10e8e98ae9551b5eaccfeb363c7a4a0afa62d9bd6384eaa1eade32cd3` |
| `obstruction_before_four_large_cells.md` | `27b1646e0bce32e7f871cc9b441c81c0e8df6d5817603cbf5b5fc20fdf4e48bb` |
| `obstruction_first_draft.md` | `94765520a0b321a9134b682bc7bb3b8534e55feb0f3f24c1d4145e6576e89009` |
| `obstruction_four_large_cells.diff` | `41bc32790db74062f0a073a7f20f6b3dec1ef56990d10ad3a2f690721f81efb7` |
| `obstruction_note.md` | `ef31dca74a56d2364ef391665b889b14a41b25701decdbf40f0c91e5f56fd781` |
| `positive_first_draft.md` | `f0db0e789f814b4d070e390a227836af2d442457d21bcd2abc9024585025796d` |
| `positive_note.md` | `cd51bfa9c2ae017ea714f943030e6c3b19a23d40c9ceee1a3cfed1b16866a588` |
| `original_baseline/COSTS.md` | `fd956e92f241554a1bb8d8ae1865759c4ddb473d9841a139df7e1752d9a00b31` |
| `original_baseline/DISPATCH.json` | `df6ef542adcb8b8c5b3e2bcd629b1a0a63954d54a6c6bcac489ec7692aab349f` |
| `original_baseline/DISPATCH_MESSAGE.md` | `e212a5018acac51cb6f973b47b08a78721b70a8521f2709358baa9797f9dd875` |
| `original_baseline/FAILED.md` | `3d9386103867f98be0ccbc491fd35e4dae257099169190d72a0dcea876faecd5` |
| `original_baseline/QUESTION.md` | `7085c7a1a0a906b97b4e83ef94df7c158b3651502f8c6b248fb424dc21ef22f5` |
| `original_baseline/RESULT_ZH.md` | `4a8081df4cddc4a1f65f3840833b5a979785441c3a12f4b412c584a01fd22d64` |
| `original_baseline/SOURCE_BINDINGS.json` | `ca7158709982c5d94fefa192cd52fb4e6871d95970b7a5179bac466bde2b17cb` |
| `original_baseline/THEORY.md` | `a44f582b906da9eb8d294b3efc2bd3c4c3bc5b942a95ce6b02455ce346d73daa` |
| `original_baseline/THEORY_first_draft.md` | `aabe6b1b677b649cf0a89735cd3ec53dd06e7ca8a38be4eeccca43f320a89570` |
| `original_baseline/development_THEORY.diff` | `a59827a6a9f03d43cd1bb8fafb12e25804dea29fa06ca41348aeb9e14b0df95f` |
| `original_baseline/development_obstruction_first_full.diff` | `c24b8985f7dd3748c75f223320912599b9072481edef636fb7263f625eb8d43a` |
| `original_baseline/development_positive_note.diff` | `046640b10e8e98ae9551b5eaccfeb363c7a4a0afa62d9bd6384eaa1eade32cd3` |
| `original_baseline/obstruction_before_four_large_cells.md` | `27b1646e0bce32e7f871cc9b441c81c0e8df6d5817603cbf5b5fc20fdf4e48bb` |
| `original_baseline/obstruction_first_draft.md` | `94765520a0b321a9134b682bc7bb3b8534e55feb0f3f24c1d4145e6576e89009` |
| `original_baseline/obstruction_four_large_cells.diff` | `41bc32790db74062f0a073a7f20f6b3dec1ef56990d10ad3a2f690721f81efb7` |
| `original_baseline/obstruction_note.md` | `ef31dca74a56d2364ef391665b889b14a41b25701decdbf40f0c91e5f56fd781` |
| `original_baseline/positive_first_draft.md` | `f0db0e789f814b4d070e390a227836af2d442457d21bcd2abc9024585025796d` |
| `original_baseline/positive_note.md` | `cd51bfa9c2ae017ea714f943030e6c3b19a23d40c9ceee1a3cfed1b16866a588` |
| `review_baseline.json` | `34d916d0f3f58586a8a68094a49c0a429a96b93d081e63a1fbda0fa23cf46dd6` |

## 11 项轮外来源

| 路径 | 摘要 |
|---|---|
| `../../RESUME14_20261106.json` | `fea869260f9f3efc0c1772b0f9678d0e285c93fd45559ebb923cb40c262b3776` |
| `../../MIGRATION_20261106.json` | `13b38716825827457996670e9af1a5f9082b372307b1b1183ebf69fb831e0a6c` |
| `../../CONTINUE137_FOUR_FIVE_EARLY_STOP_AND_HIDDEN_LOW_ENTROPY_ORDER_ZH.md` | `73f14ce5aae53536edaf8d3023cf209c4689784fc6a4e706f0a15b7748b8ebde` |
| `../../CONTINUE138_FOUR_FIVE_EARLY_STOP_AND_EFFICIENT_HIDDEN_ORDER_ZH.md` | `b9975ecdbb10daef154d7d322effd477ed54b3d0c82d70c8489929785d48bbec` |
| `../round87_two_edge_common_middle/COORDINATOR_ACCEPTANCE.md` | `5e05623b7938d1a715d8d754b3008f55d1d444ecd81d2cc432b13d78b2218b20` |
| `../round87_two_edge_common_middle/THEORY.md` | `c349bcf8c3ec9c2316ed2bcc95b9be632a78b9b0ec49dde57f4f1c3736251dbc` |
| `../round87_two_edge_common_middle/FAILED.md` | `0b0969961fd1f55161f5cd0e09adbb373e859f9c7e7b90d5319ae63ff6cf6d4c` |
| `../round87_two_edge_common_middle/positive_note.md` | `05c7ec84576df6aa96eb69f7f2b9d5383659a1e9b1e1e9e026a3308557baee31` |
| `../round87_two_edge_common_middle/obstruction_note.md` | `8d451619b132a2fb15178263b3fb78bb1134fb52143a20c6c4e308ed7a620feb` |
| `../round86_four_label_seventh_capacity/obstruction_note.md` | `5397179a086eadcf8c73fd82b3056d0334a9a74701a9d0105f138261f3b177af` |
| `../round85_four_label_capacity_five_bridge/THEORY.md` | `629270f515f1cb4ee5ddd60de042bc301f350d040673c59894c3bb92c9c9dd29` |

