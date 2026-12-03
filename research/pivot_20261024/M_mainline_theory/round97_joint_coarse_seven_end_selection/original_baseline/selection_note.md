# M97 联合选择作者稿：七端同 MAP 合父的误差加权来源费

本稿给真正联合重选的严格部分。先选一份原七端 \(E\)，再将其同 MAP 整胞并成粗端 \(P_E\)。这同一对原分区满足
\[
                         Q_{P_E}=Q_E,\qquad \Xi(P_E,E)=0.
 \tag{1}
\]
剩余粗费不是免费：本稿以聚合七端的误差加权来源量 \(\Psi(E)\) 支付，证明
\[
 R(P_E)\le \min\{\,2J+\Psi(E),\ J+4\Psi(E)\,\},\qquad J=R(E).
 \tag{2}
\]
因此同一联合见证给
\[
 \Lambda_7\le
 \max\left\{\frac{\min(2J+\Psi,J+4\Psi)}v,\frac{2J}{BH}\right\}.
 \tag{3}
\]
这允许有价离开精确 \(G\) 极小候选；没有把不同 \(P,E\) 的三个最小值拼起来。

在固定补集 \(D^*\) 中，取原平坦最优七端，\(J=U_7<BH/4\)，从而
\[
                         \Lambda_7<\frac12+\frac{\Psi(E)}v.
 \tag{4}
\]
另给一个显式、尚未证明在 \(D^*\) 非空的条件子域：若该七端每个非纯胞的质量与聚合错误率满足下文的固定指数8关系，则同一联合见证有 \(\Lambda_7<5/2\)，且给完整真实八层链 \(\tau_N<98B\)。全 \(D^*\) 的联合常数界仍未闭合，未给合法全联合反例。

本稿为共同作者推导，不是正式非作者复核。真实初始文字 [selection_first_draft.md](selection_first_draft.md) 保持原字节。

## 1　冻结原量纲与联合见证

保持 [QUESTION.md](QUESTION.md) 的正有理具名不可分原质量、声明 \(\gamma\)、四坐标闭后验及全部原确定性非连续 at-most 分母：
\[
 B^2=1+\ln(1/\gamma),\quad H=\sum_i m_i h(p_i),\quad
 v=U_4,\quad T=\max_{2\le k\le N-2}t_k,
\]
\[
 N\ge9,\quad H>0,\quad BH<v<B^2H,\quad
 U_7>v/B\ge U_8,\quad U_{N-1}>0.
 \tag{5}
\]
所有原正式层 \(2,\ldots,N-1\) 收费；\(N=9\) 的末层为8，只有真实 \(t_2,\ldots,t_7\)。不改声明 \(\gamma\)，不重新归一化原子源。

固定一次合法原行 MAP 选择 \(c_i\)，令 \(e_i=1-\max p_i\)、
\(L=\{e_i\le1/B\}\)。候选粗端的非空胞所选 MAP 必须互异；其双预算为
\[
 A(P)=\max\{R(P)/v,\ M(Q_P\cap L)/(BH)\}.
\]
由于 \(R(P)\ge v\)，任何候选均有 \(A(P)\ge1\)，故 \(G\ge1\)、\(T+G\ge2\)。

任取一份原 at-most 七胞分区
\[
                  E=\{V_1,\ldots,V_s\},\qquad1\le s\le7.
\]
记每个非空整胞的质量、聚合后验及所选 MAP 为
\[
 w_\ell=M(V_\ell)>0,\qquad p^\ell,\qquad a_\ell,
\]
并定义
\[
 \varepsilon_\ell=1-p^\ell(a_\ell)\in[0,3/4],\qquad
 J_\ell=w_\ell h(p^\ell),\qquad J=\sum_\ell J_\ell .
 \tag{6}
\]
这里 \(\varepsilon_\ell\) 是七端聚合胞的错误率，不能换成原行 \(e_i\)；\(J\) 是完整七端费，不能换成原内部熵 \(H\)。原行在本构造中不被拆开。

## 2　由七端同时选出零新增来源的粗端

对每个实际出现的所选标签 \(a\)，令
\[
 D_a=\bigcup_{\ell:a_\ell=a}V_\ell,\qquad
 M_a=\sum_{\ell:a_\ell=a}w_\ell,
 \qquad P_E=\{D_a:M_a>0\}.
 \tag{7}
\]
至多有四个非空 \(D_a\)。每个 \(p^\ell\) 都以 \(a\) 为合法 MAP，因此其加权平均也以 \(a\) 为合法 MAP。给 \(D_a\) 选该标签后，各粗胞所选 MAP 互异。并列时一直采用这同一次选择，不要求 MAP 唯一。

每条原行在 \(E\) 中和在 \(P_E\) 中遇到的胞标签完全相同，所以
\[
 Q_{P_E}=Q_E,\qquad
 Y=(Q_E\cap L)\setminus Q_{P_E}=\varnothing.
 \tag{8}
\]
这给 (1)，包括全部缺标签、重复胞后验和原行平局。若七端已经只有四个以内互异胞标签，仍用同一并组规则；若某色只有一胞，该色不发生合并。

相对七端的每条错配行，在其胞所选 MAP 上概率至多一半。完整胞熵支配其非主质量，故
\[
                        M(Q_E)\le2J.
 \tag{9}
\]
因而同一个粗端的低错错配项至多 \(2J/(BH)\)。这项付款与粗费 (2) 同属 \(P_E\)，不是另用原行 MAP 分区来提供零错配。

## 3　真实整胞合并的误差加权来源量

定义
\[
 \Psi(E)=\sum_{\ell=1}^s
        w_\ell\varepsilon_\ell
              \ln\frac{M_{a_\ell}}{w_\ell}\ge0,
 \qquad E_{\mathrm{agg}}=\sum_\ell w_\ell\varepsilon_\ell\le J.
 \tag{10}
\]
每个 \(w_\ell\ge\gamma\)，因为它是非空原行并；但下列精细界本身不需要用 \(\gamma\) 替换实际质量比。若 \(\varepsilon_\ell=0\)，该项为零；若该色只有一个胞，对数也为零。没有对零质量取对数。

固定一个颜色 \(a\)，记其合并后后验为 \(\bar p^a\)。真实合并增量为
\[
 \Delta_a=F(D_a)-\sum_{\ell:a_\ell=a}J_\ell
          =\sum_{\ell:a_\ell=a}w_\ell
                         D(p^\ell\Vert\bar p^a).
 \tag{11}
\]
全部被并的是原 \(E\) 整胞，内部 \(J_\ell\) 已保留。对非 \(a\) 坐标，
\(\bar p^a_b\ge(w_\ell/M_a)p^\ell_b\)，因此这些坐标的总 KL 贡献不超过该色的 \(\Psi_a\)。若合并后某坐标为零，全部对应分子亦为零，连续解释合法。

对 MAP 坐标，利用 \(p^\ell_a\ln p^\ell_a\le0\)，得到贡献不超过
\[
 -M_a\bar p^a_a\ln\bar p^a_a
             \le M_a(1-\bar p^a_a)
             =\sum_{\ell:a_\ell=a}w_\ell\varepsilon_\ell.
\]
故
\[
                         \Delta_a\le E_{\mathrm{agg},a}+\Psi_a,
 \qquad
                         R(P_E)\le2J+\Psi(E).
 \tag{12}
\]
只用 \(E_{\mathrm{agg}}\le J\) 作最后宽付；没有删除误差的其他三个标签熵。

## 4　零误差时准确消失的增量界

另有在 \(\Psi\) 小时更强的
\[
                              \Delta_a\le4\Psi_a.                \tag{13}
\]
为证之，仅在当前颜色组内引入证明权重
\(\alpha_\ell=w_\ell/M_a\)，其和为1，并令
\(\bar\varepsilon=\sum\alpha_\ell\varepsilon_\ell\)。
这是齐次恒等式的记号，不是将原源或原分母重新归一化。

由 \(\ln x\le x-1\)，MAP 坐标 KL 的归一值满足
\[
 \begin{aligned}
 \sum_\ell\alpha_\ell(1-\varepsilon_\ell)
       \ln\frac{1-\varepsilon_\ell}{1-\bar\varepsilon}
 &\le
 \frac{\operatorname{Var}_\alpha(\varepsilon)}
      {1-\bar\varepsilon}.
 \end{aligned}                                                   \tag{14}
\]
分母至少 \(1/4\)。又由 \(\varepsilon_\ell\ge0\)，
\[
 \begin{aligned}
 \operatorname{Var}_\alpha(\varepsilon)
 &=\sum_\ell\alpha_\ell\varepsilon_\ell^2
       -\left(\sum_\ell\alpha_\ell\varepsilon_\ell\right)^2\\
 &\le\sum_\ell\alpha_\ell(1-\alpha_\ell)\varepsilon_\ell^2\\
 &\le\frac34\sum_\ell
       \alpha_\ell\varepsilon_\ell(1-\alpha_\ell)\\
 &\le\frac34\sum_\ell
       \alpha_\ell\varepsilon_\ell\ln(1/\alpha_\ell).
 \end{aligned}                                                   \tag{15}
\]
第二行只删除非负交叉乘积，第三行用 \(\varepsilon_\ell\le3/4\)，最后用 \(1-x\le-\ln x\)。组内单胞时 \(\alpha=1\)，所有相应量为零。

将 (14)–(15) 乘回 \(M_a\)，MAP 坐标贡献至多 \(3\Psi_a\)。非主坐标按 §3 至多 \(\Psi_a\)，得到 (13)。对各色求和，
\[
                         R(P_E)\le J+4\Psi(E).
 \tag{16}
\]
所有父级界均为非严格号，包含纯父、单胞父和零 \(\Psi\) 端点。合并 (12)、(16) 得 (2)。

## 5　同一个联合见证的完整预算

对 (7) 的同一粗端，(8) 给 \(\Xi=0\)，(9) 给低错错配预算。于是
\[
 A(P_E)\le
 \max\left\{\frac{\min(2J+\Psi,J+4\Psi)}v,\frac{2J}{BH}\right\}.
\]
右边已支配 \(J/(BH)\)，从而证明 (3)。其中没有出现一个未付费的 \(A/G\) 比较；\(P_E\) 可以比 \(G\) 最优粗端昂贵，其真实 \(A(P_E)\) 已在总联合预算中。

现在只在冻结补集 \(D^*\) 使用 F0 未触发的已收推论
\[
                             U_7<BH/4.
\]
取原平坦最优七端，故 \(J=U_7\)。其胞 MAP 可在合法选择中择取，原行 MAP 仍保持同一次固定标记。由于 \(BH<v\)，
\[
 \frac{2J}{BH}<\frac12,\qquad \frac{2J}{v}<\frac12,
\]
由 (3) 得 (4)。

因此若在某源上有这样一份七端满足
\[
                         \Psi(E)\le K(T+G)v                      \tag{17}
\]
且 \(K\) 是已给定绝对常数，则同一联合见证有
\[
                    \Lambda_7\le(K+1)(T+G).
 \tag{18}
\]
这里使用 \(T+G\ge2\) 宽付常数项。条件 (17) 尚未由整个 \(D^*\) 推出，不能把它本身当作完整肯定端。它支付的是新构造真实粗费，而不是固定 \(G\) 候选的旧来源量 \(\Xi\)。

若另证 (18) 对全 \(D^*\) 成立，才能按冻结接口将 M96 参数桥与 F0…F7 出口组合。本稿只在明确条件子域调用，不宣称已经覆盖全 \(D^*\)。

## 6　固定指数的显式条件子域及可行性限制

一个不直接写作“\(\Psi\) 小”的可核条件是：存在一份原平坦最优七端及允许胞 MAP，使对每个非纯胞
\[
                         w_\ell\ge
                            M_{a_\ell}\,\varepsilon_\ell^8.
 \tag{19}
\]
纯胞的对应条件按 \(\varepsilon_\ell^8=0\) 自动成立，且其 \(\Psi\) 项为零。对于 \(0<\varepsilon_\ell\le3/4\)，(19) 给
\[
 \ln(M_{a_\ell}/w_\ell)
       \le8\ln(1/\varepsilon_\ell).
\]
聚合胞的完整熵满足
\(h(p^\ell)\ge\varepsilon_\ell\ln(1/\varepsilon_\ell)\)，因此
\[
                              \Psi(E)\le8J.                     \tag{20}
\]
由较适合此范围的 (12)，\(R(P_E)\le10J\)。在 \(D^*\) 上，
\[
        A(P_E)<5/2,\qquad J/(BH)<1/4,\qquad \Xi(P_E,E)=0,
\]
从而
\[
                              \Lambda_7<5/2.                    \tag{21}
\]
这同一联合见证按 M96 已收参数桥给
\[
 \tau_N
 \le B\{29A(P_E)+24+5J/(BH)\}
 <98B\le49B(T+G).
 \tag{22}
\]
实际链由已收七核加单池接口在容量八内实现，N9末八层和更大N全部原后缀均付清；不另构造收费外第九层。这里只对 (19) 成立的源陈述 (21)–(22)。

没有证明该子域在 \(D^*\) 中非空。特别，任何合法 \(P_E\) 都有 \(R(P_E)\ge v\)，由 (12) 推出
\[
                       \Psi(E)\ge v-2J>v/2.
 \tag{23}
\]
所以小 \(\Psi\) 并非可任意设定。更一般，若 (19) 的固定指数8换成固定 \(\kappa\)，则 \(\Psi\le\kappa J\)、\(v\le(\kappa+2)J\)。在 \(D^*\) 的 \(J<v/4\) 下，必须 \(\kappa>2\)。取指数8仅避免这个立即矛盾，绝不构成非空性证明，也不能根据未找出源来宣布 \(D^*\) 为空。

## 7　未闭的整体交换与实际发展

初始考虑先固定 \(G\) 候选再修复七端；这样仍落回 M96 的 \(BU_7/v\) 来源预算，没有新的联合支付。随后改为先选 \(E\)，用其胞 MAP 真实构造 \(P_E\)，取得 \(Q_{P_E}=Q_E\) 和 \(\Xi=0\)。新难点转为同色整胞合并的完整增量，而不是把源依赖来源量隐藏掉。

式 (12) 先按 MAP 与非主坐标逐项付费；式 (13)–(16) 再以真实组内错误率方差控制主坐标贡献，给零误差时准确消失的加强。这里只用解析恒等式和不等式，没有执行后验实例或原分区枚举。

仍未证明原 \(G\) 候选的双预算能够统一控制某份七端的 \(\Psi\)。一种可能阻碍是：一个原七端的小同色胞有很大的质量比，原 \(G\) 候选可通过将部分原行放在其他父内改变这种合并费用；该另候选是否能与便宜七端同时修复，尚无统一交换证明。低错错配、粗费、七端完整费三个量不能分别各取最佳。也未排除其他联合 \(P,E\) 构造，所以本稿没有全联合下界，更没有全部真实链的负端。

本稿的新严格部分是实际同端合父构造、两种误差加权来源增量界，以及明确条件下的联合常数；不是重复一个坏 \(G\) 候选或单个宏核比例。F0…F7 是本轮冻结固定族，不随本稿新子域改变；条件未触发不当作负端。

## 8　真实保管与成本

已读 M97 三冻结、CONTINUE156、M96接收与所要求的主稿/附稿/FAILED/COSTS/唯一正式原报告；旧结果只作为已收依赖，没有再作正式复核。开始时所检 live STOP/PAUSE 不存在，后续更新优先。一次以旧惯用文件名定位 M96 报告未找到，随后用 rg 定位真实 review_report_original.md 并读取；这是行政路径定位，不是科学执行失败。

[selection_first_draft.md](selection_first_draft.md) 是新完整推导前的实际初始稿。本件为首次完整 selection_note；首次全文后若修改，先保留真实原字节与精确diff，再按实际批次更新记录。当前科学不等式修正、范围措辞修正、公式显示修正均为0。作者交流是共同作者核算，不冒充唯一正式非作者复核。

科学数值、源实例、风险求值、原行/胞/分区/路径执行枚举、扫描、采样、模拟、训练/R31与外检均零；安装、付费、上传均零。来源读取、解析评价/拒绝、联合见证选择、精度、路由、日志、文本保存及机械核验另计。原声明 \(\gamma\)、全部原 \(U_k,H,T\)、同一实际链、闭单纯形端点和合法 MAP 平局保留。主 M97 全域正负端、一般G、四标签全源组合、数学终审、外部原创性与实际网络质量/规模/总成本仍开放。
